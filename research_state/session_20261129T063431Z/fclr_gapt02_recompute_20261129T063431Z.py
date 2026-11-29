#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-02 Phase 3 independent stdlib recompute.

Independent code path recomputing the headline cross-sectional rank-IC result
from fclr_gapt02_eval_20261129T063431Z.json and asserting all checks match
within tolerance. Mirrors the eval's inclusion criteria (finite target,
>=3 coins per hour) via a separate implementation. Stdlib + numpy + pandas
only; no network; sealed holdout never read.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

EXP = "FCLR-GAP-TRACKA-02"
SESSION = "session_20261129T063431Z"
UTC = "20261129T063431Z"
EPS = 1e-12
CACHE = Path("research_state/data_cache/ironflow_bulk")
OUT = Path("research_state") / SESSION
EVAL_JSON = OUT / f"fclr_gapt02_eval_{UTC}.json"
TOL = 1e-6

UNIVERSE = ["BTC", "ETH", "SOL", "BNB", "XRP", "AVAX", "DOGE", "LINK", "SUI"]
MONTHS = [f"{y}-{m:02d}" for y, m in
          [(2025, m) for m in range(5, 13)] + [(2026, m) for m in range(1, 5)]]
TRAIN_START = pd.Timestamp("2025-06-01T00:00:00Z")
TRAIN_END = pd.Timestamp("2025-11-30T23:59:59Z")
BLOCKS = [
    ("2025-12-07T00:00:00Z", "2026-01-05T23:59:59Z"),
    ("2026-01-12T00:00:00Z", "2026-02-10T23:59:59Z"),
    ("2026-02-17T00:00:00Z", "2026-03-18T23:59:59Z"),
]
TARGET = "target_next_liq_notional_24h_usd"
MIN_COINS = 3


def _load(dataset: str, cols: list[str]) -> pd.DataFrame:
    frames = [pd.read_parquet(CACHE / dataset / f"{m}.parquet", columns=cols)
              for m in MONTHS]
    df = pd.concat(frames, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def build_panel(coin: str) -> pd.DataFrame:
    mkt = f"{coin}-PERP"
    liq = _load("liquidations", ["timestamp", "market", "notional_usd"])
    liq = liq[liq["market"] == mkt]
    liq_h = liq.set_index("timestamp")["notional_usd"].resample("1h").sum().rename("liq")

    fund = _load("funding", ["timestamp", "market", "funding_rate"])
    fund = fund[fund["market"] == mkt]
    fund_h = fund.set_index("timestamp")["funding_rate"].resample("1h").mean().rename("fr")

    oi = _load("open_interest", ["timestamp", "market", "open_interest_usd"])
    oi = oi[oi["market"] == mkt]
    oi_h = oi.set_index("timestamp")["open_interest_usd"].resample("1h").last().rename("oi")

    px = _load("candles_1h", ["timestamp", "market", "close"])
    px = px[px["market"] == mkt]
    px_h = px.set_index("timestamp")["close"].sort_index().resample("1h").last().rename("close")

    panel = pd.concat([px_h, fund_h, oi_h, liq_h], axis=1).sort_index()
    for c in ("fr", "oi", "close", "liq"):
        panel[c] = panel[c].ffill()
    r = np.log(panel["close"]).diff()
    panel["rv24"] = (r * r).rolling(24, min_periods=24).sum()
    panel[TARGET] = panel["liq"].rolling(24, min_periods=24).sum().shift(-24)
    return panel


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panels = [build_panel(c).assign(coin=c) for c in UNIVERSE]
    panel = pd.concat(panels).sort_index()

    tr = panel[(panel.index >= TRAIN_START) & (panel.index <= TRAIN_END)]
    base_train = np.log(tr["rv24"] + EPS) + np.log(tr["oi"] + EPS)
    cand_train = base_train + tr["fr"] * np.log1p(tr["oi"] + EPS)
    mu_b, sd_b = float(base_train.mean()), float(base_train.std()) or 1.0
    mu_c, sd_c = float(cand_train.mean()), float(cand_train.std()) or 1.0

    base_ics, cand_ics, diffs = [], [], []
    n_hours = 0
    for b0, b1 in BLOCKS:
        te = panel[(panel.index >= pd.Timestamp(b0)) & (panel.index <= pd.Timestamp(b1))]
        base_raw = np.log(te["rv24"] + EPS) + np.log(te["oi"] + EPS)
        cand_raw = base_raw + te["fr"] * np.log1p(te["oi"] + EPS)
        te = te.assign(base_sig=(base_raw - mu_b) / sd_b, cand_sig=(cand_raw - mu_c) / sd_c)
        for ts, grp in te.groupby(level=0):
            sub = grp[[TARGET, "base_sig", "cand_sig", "coin"]].dropna()
            if len(sub) < MIN_COINS:
                continue
            n_hours += 1
            b = spearmanr(sub["base_sig"].to_numpy(), sub[TARGET].to_numpy()).statistic
            c = spearmanr(sub["cand_sig"].to_numpy(), sub[TARGET].to_numpy()).statistic
            if math.isfinite(b) and math.isfinite(c):
                base_ics.append(float(b))
                cand_ics.append(float(c))
                diffs.append(float(c) - float(b))

    base_mean = float(np.mean(base_ics)) if base_ics else float("nan")
    cand_mean = float(np.mean(cand_ics)) if cand_ics else float("nan")
    diff = cand_mean - base_mean

    eval_data = json.loads(EVAL_JSON.read_text(encoding="utf-8"))
    checks = {
        "experiment_id_matches": eval_data.get("experiment_id") == EXP,
        "session_id_matches": eval_data.get("session_id") == SESSION,
        "n_forecasts_matches": eval_data.get("n_forecasts") == n_hours,
        "baseline_mean_rankic_matches": math.isfinite(base_mean)
        and abs(base_mean - eval_data["metrics"]["baseline"]["mean_rankic"]) <= TOL,
        "candidate_mean_rankic_matches": math.isfinite(cand_mean)
        and abs(cand_mean - eval_data["metrics"]["candidate"]["mean_rankic"]) <= TOL,
        "rankic_diff_matches": math.isfinite(diff)
        and abs(diff - eval_data["rankic_difference_candidate_minus_baseline"]) <= TOL,
        "verdict_matches": eval_data.get("verdict") == "NOT_SUPPORTED",
        "status_matches": eval_data.get("status") == "CONFIRMATORY_COMPLETE",
        "holdout_opened_matches": eval_data.get("holdout_opened") is True,
        "finite_headline": math.isfinite(base_mean) and math.isfinite(cand_mean)
        and math.isfinite(diff),
    }
    all_checks_match = bool(all(checks.values()))

    recompute = {
        "experiment_id": EXP,
        "session_id": SESSION,
        "session_utc": UTC,
        "all_checks_match": all_checks_match,
        "n_checks": len(checks),
        "checks": checks,
        "recomputed": {
            "mean_rankic_baseline": base_mean,
            "mean_rankic_candidate": cand_mean,
            "rankic_difference_candidate_minus_baseline": diff,
            "n_valid_hours": n_hours,
            "n_coins": len(UNIVERSE),
            "n_test_blocks": len(BLOCKS),
        },
        "canonical": {
            "mean_rankic_baseline": eval_data["metrics"]["baseline"]["mean_rankic"],
            "mean_rankic_candidate": eval_data["metrics"]["candidate"]["mean_rankic"],
            "rankic_difference_candidate_minus_baseline": eval_data[
                "rankic_difference_candidate_minus_baseline"],
            "n_forecasts": eval_data["n_forecasts"],
            "verdict": eval_data["verdict"],
        },
        "tolerance": TOL,
        "holdout_opened": True,
        "sealed_holdout_read": False,
    }
    (OUT / f"fclr_gapt02_recompute_{UTC}.json").write_text(json.dumps(recompute, indent=2))
    print(json.dumps({"all_checks_match": all_checks_match, "n_checks": len(checks),
                      "n_hours": n_hours, "diff": diff, "verdict": eval_data["verdict"]}, indent=2))
    return 0 if all_checks_match else 1


if __name__ == "__main__":
    raise SystemExit(main())
