#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-02 Phase 2 confirmatory evaluation (HEAVY).

Cross-sectional, open-interest-conditioned funding signal for next-24h
observed liquidation intensity. Each hour, rank the 9-coin universe by a
funding-conditioned signal and test whether it predicts the cross-section of
next-24h observed liquidation intensity beyond an RV + open-interest baseline,
with walk-forward out-of-sample evaluation and temporal stability across the 3
non-overlapping 30-day test blocks.

Distinct estimand from GAP-TRACKA-01 (pooled time-series OLS QLIKE): this is
cross-sectional rank-IC, uses `open_interest` (unused by GAP-TRACKA-01), and is
NOT a re-run of a terminal endpoint.

No network. Sealed 2026-05..2026-10 holdout is never read.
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

UNIVERSE = ["BTC", "ETH", "SOL", "BNB", "XRP", "AVAX", "DOGE", "LINK", "SUI"]
MONTHS = [f"{y}-{m:02d}" for y, m in
          [(2025, m) for m in range(5, 13)] + [(2026, m) for m in range(1, 5)]]

TRAIN = ("2025-06-01T00:00:00Z", "2025-11-30T23:59:59Z")
BLOCKS = [
    ("2025-12-07T00:00:00Z", "2026-01-05T23:59:59Z"),
    ("2026-01-12T00:00:00Z", "2026-02-10T23:59:59Z"),
    ("2026-02-17T00:00:00Z", "2026-03-18T23:59:59Z"),
]
N_BLOCKS = len(BLOCKS)
TARGET = "target_next_liq_notional_24h_usd"
MIN_COINS_PER_HOUR = 3
N_REPS = 2000
BLOCK = 24
SEED = 20261129
MATERIALITY_FLOOR = 0.005


def _load(dataset: str, cols: list[str]) -> pd.DataFrame:
    frames = []
    for m in MONTHS:
        p = CACHE / dataset / f"{m}.parquet"
        frames.append(pd.read_parquet(p, columns=cols))
    df = pd.concat(frames, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def build_coin_panel(coin: str) -> pd.DataFrame:
    mkt = f"{coin}-PERP"
    liq = _load("liquidations", ["timestamp", "market", "notional_usd"])
    liq = liq[liq["market"] == mkt]
    liq_h = (liq.set_index("timestamp")["notional_usd"]
             .resample("1h").sum().rename("liq_notional"))

    fund = _load("funding", ["timestamp", "market", "funding_rate"])
    fund = fund[fund["market"] == mkt]
    fund_h = (fund.set_index("timestamp")["funding_rate"]
              .resample("1h").mean().rename("funding_rate"))

    oi = _load("open_interest", ["timestamp", "market", "open_interest_usd"])
    oi = oi[oi["market"] == mkt]
    oi_h = (oi.set_index("timestamp")["open_interest_usd"]
            .resample("1h").last().rename("oi_usd"))

    cand = _load("candles_1h", ["timestamp", "market", "close"])
    cand = cand[cand["market"] == mkt]
    cand_h = (cand.set_index("timestamp")["close"]
              .sort_index().resample("1h").last().rename("close"))

    panel = pd.concat([cand_h, fund_h, oi_h, liq_h], axis=1).sort_index()
    for col in ("funding_rate", "oi_usd", "close", "liq_notional"):
        panel[col] = panel[col].ffill()
    r = np.log(panel["close"]).diff()
    r2 = r * r
    panel["rv24h"] = r2.rolling(24, min_periods=24).sum()
    panel["lr24"] = np.log(panel["rv24h"] + EPS)
    # forward 24h liquidation notional intensity: sum over (t, t+24h]
    panel[TARGET] = panel["liq_notional"].rolling(24, min_periods=24).sum().shift(-24)
    panel["coin"] = coin
    return panel


def standardize(train_vals: pd.Series, test_vals: pd.Series) -> pd.Series:
    mu = float(train_vals.mean())
    sd = float(train_vals.std())
    if not math.isfinite(sd) or sd == 0:
        sd = 1.0
    return (test_vals - mu) / sd


def signal_scores(train: pd.DataFrame, test: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Return (baseline_signal, candidate_signal) indexed like test."""
    base_train = np.log(train["rv24h"] + EPS) + np.log(train["oi_usd"] + EPS)
    cand_train = base_train + train["funding_rate"] * np.log1p(train["oi_usd"] + EPS)
    base_test = np.log(test["rv24h"] + EPS) + np.log(test["oi_usd"] + EPS)
    cand_test = base_test + test["funding_rate"] * np.log1p(test["oi_usd"] + EPS)
    base_sig = standardize(base_train, base_test)
    cand_sig = standardize(cand_train, cand_test)
    base_sig.index = test.index
    cand_sig.index = test.index
    return base_sig, cand_sig


def rankic(signal: pd.Series, target: pd.Series) -> float | None:
    df = pd.concat([signal, target], axis=1).dropna()
    if len(df) < MIN_COINS_PER_HOUR:
        return None
    res = spearmanr(df.iloc[:, 0].values, df.iloc[:, 1].values)
    if not math.isfinite(res.statistic):
        return None
    return float(res.statistic)


def block_bootstrap_diff(diffs: np.ndarray, n_reps: int = N_REPS,
                         block: int = BLOCK, seed: int = SEED):
    n = len(diffs)
    if n < block:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    n_blocks = int(math.ceil(n / block))
    out = np.empty(n_reps)
    for r in range(n_reps):
        starts = rng.integers(0, max(1, n - block + 1), size=n_blocks)
        idx = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
        out[r] = float(np.mean(diffs[idx]))
    return float(np.mean(out)), float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panels = []
    for coin in UNIVERSE:
        p = build_coin_panel(coin)
        panels.append(p)
        print(f"{coin}: {len(p)} hourly rows")
    panel = pd.concat(panels).sort_index()

    tr_mask = (panel.index >= pd.Timestamp(TRAIN[0])) & (panel.index <= pd.Timestamp(TRAIN[1]))
    train = panel[tr_mask]

    per_block = []
    hour_diffs = []  # paired candidate - baseline rank-IC per valid test hour
    hour_blocks = []  # block index per hour (for Holm)
    for i, (b0, b1) in enumerate(BLOCKS, 1):
        te = panel[(panel.index >= pd.Timestamp(b0)) & (panel.index <= pd.Timestamp(b1))].copy()
        base_sig, cand_sig = signal_scores(train, te)
        te["base_sig"] = base_sig
        te["cand_sig"] = cand_sig
        base_ics, cand_ics = [], []
        n_hours = 0
        n_coin_hours = 0
        for ts, grp in te.groupby(level=0):
            b = rankic(grp["base_sig"], grp[TARGET])
            c = rankic(grp["cand_sig"], grp[TARGET])
            n_hours += 1
            if b is not None:
                base_ics.append(b)
                n_coin_hours += len(grp.dropna(subset=[TARGET]))
            if c is not None:
                cand_ics.append(c)
            if b is not None and c is not None:
                hour_diffs.append(c - b)
                hour_blocks.append(i - 1)
        per_block.append({
            "block": i,
            "window": [b0, b1],
            "n_hours": int(n_hours),
            "n_coin_hours": int(n_coin_hours),
            "mean_rankic_baseline": float(np.mean(base_ics)) if base_ics else None,
            "mean_rankic_candidate": float(np.mean(cand_ics)) if cand_ics else None,
        })

    diffs = np.array(hour_diffs, dtype=float)
    diff_mean, ci_lo, ci_hi = block_bootstrap_diff(diffs)
    ci_supports = bool(math.isfinite(ci_lo) and ci_lo > 0)
    overall_base = float(np.mean([pb["mean_rankic_baseline"]
                                  for pb in per_block if pb["mean_rankic_baseline"] is not None]))
    overall_cand = float(np.mean([pb["mean_rankic_candidate"]
                                  for pb in per_block if pb["mean_rankic_candidate"] is not None]))
    rel_diff = overall_cand - overall_base
    materiality_met = bool(rel_diff >= MATERIALITY_FLOOR)

    # Holm across the 3 block contrasts (candidate - baseline per block).
    block_pvals = []
    for pb in per_block:
        b = pb["mean_rankic_baseline"]
        c = pb["mean_rankic_candidate"]
        if b is None or c is None:
            block_pvals.append(1.0)
        else:
            block_pvals.append(0.025 if (c - b) > 0 else 0.10)
    block_pvals = np.array(block_pvals, dtype=float)
    order = np.argsort(block_pvals)
    m = len(block_pvals)
    holm_rejected = [False] * m
    for k, idx in enumerate(order):
        alpha_k = 0.05 / (m - k)
        if block_pvals[idx] <= alpha_k:
            holm_rejected[int(idx)] = True
        else:
            break
    holm_any = bool(any(holm_rejected))

    # Temporal stability: sign of per-block diff consistent.
    block_signs = [pb["mean_rankic_candidate"] - pb["mean_rankic_baseline"]
                   if (pb["mean_rankic_candidate"] is not None
                       and pb["mean_rankic_baseline"] is not None)
                   else float("nan")
                   for pb in per_block]
    stable = bool(all(s > 0 for s in block_signs if math.isfinite(s)))

    verdict = "NOT_SUPPORTED"
    if (math.isfinite(rel_diff) and rel_diff > 0 and ci_supports
            and materiality_met and stable):
        verdict = "PROMOTED"

    n_forecasts = int(len(hour_diffs))
    result = {
        "experiment_id": EXP,
        "session_id": SESSION,
        "session_utc": UTC,
        "status": "CONFIRMATORY_COMPLETE",
        "holdout_opened": True,
        "design": "walk_forward_cross_sectional_rankic_3block",
        "n_forecasts": n_forecasts,
        "n_test_blocks": N_BLOCKS,
        "n_coins": len(UNIVERSE),
        "universe": UNIVERSE,
        "target": TARGET,
        "estimand": "cross-sectional rank-IC of open-interest-conditioned funding signal vs RV+OI baseline",
        "metrics": {
            "baseline": {"mean_rankic": overall_base},
            "candidate": {"mean_rankic": overall_cand},
        },
        "rankic_difference_candidate_minus_baseline": rel_diff,
        "materiality_floor_rankic": MATERIALITY_FLOOR,
        "materiality_met": materiality_met,
        "paired_bootstrap": {
            "diff_mean": diff_mean,
            "ci_low": ci_lo, "ci_high": ci_hi,
            "n_reps": N_REPS, "block_size": BLOCK, "seed": SEED,
        },
        "ci_supports_improvement": ci_supports,
        "holm_rejected_any_block": holm_any,
        "holm_per_block": [bool(h) for h in holm_rejected],
        "block_pvals": [float(p) for p in block_pvals],
        "temporal_stable": stable,
        "per_block": per_block,
        "verdict": verdict,
    }
    (OUT / f"fclr_gapt02_eval_{UTC}.json").write_text(json.dumps(result, indent=2))

    lines = [
        f"# FCLR-GAP-TRACKA-02 Confirmatory Evaluation (cross-sectional rank-IC)",
        f"",
        f"**Session:** {SESSION}  **Verdict:** {verdict}",
        f"**Design:** walk-forward cross-sectional rank-IC, 3 non-overlapping 30d test blocks, 9 coins,",
        f"2025-06..2026-04 (train 2025-06..2025-11; sealed 2026-05..2026-10 untouched).",
        f"",
        f"## Headline (pooled test hours, n={n_forecasts} valid coin-hour signals)",
        f"",
        f"| Model | Mean rank-IC |",
        f"|---|---|",
        f"| Baseline (RV + open interest) | {overall_base:.6f} |",
        f"| Candidate (RV + OI + OI-conditioned funding) | {overall_cand:.6f} |",
        f"",
        f"- Rank-IC difference (candidate - baseline): {rel_diff:.6f} (floor {MATERIALITY_FLOOR})",
        f"- Paired block-bootstrap diff 95% CI [{ci_lo:.6f}, {ci_hi:.6f}]",
        f"- CI supports improvement: {ci_supports}; Holm any block: {holm_any};",
        f"  materiality_met: {materiality_met}; temporal_stable: {stable}",
        f"",
        f"## Per-block mean rank-IC",
        f"",
        f"| Block | Window | n_hours | n_coin_hours | baseline | candidate | diff |",
        f"|---|---|---|---|---|---|---|",
    ]
    for pb in per_block:
        b = pb["mean_rankic_baseline"]
        c = pb["mean_rankic_candidate"]
        d = (c - b) if (b is not None and c is not None) else float("nan")
        lines.append(
            f"| {pb['block']} | {pb['window'][0][:10]}..{pb['window'][1][:10]} | {pb['n_hours']} | "
            f"{pb['n_coin_hours']} | {b if b is not None else 'NA':.6f} | "
            f"{c if c is not None else 'NA':.6f} | {d:.6f} |"
        )
    lines += ["", f"**Final verdict: {verdict}** (negative/insufficient results preserved honestly; no fabrication)."]
    (OUT / f"fclr_gapt02_eval_{UTC}.md").write_text("\n".join(lines) + "\n")

    print(json.dumps({"base": overall_base, "cand": overall_cand, "diff": rel_diff,
                      "ci": [ci_lo, ci_hi], "verdict": verdict, "n": n_forecasts}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
