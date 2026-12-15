#!/usr/bin/env python3
"""Panel-only rebuild of Arm A TRACKA-VOL-FULLHIST (session_20261215T195500Z).

Bottleneck removed: the sealed Arm-A panel parquet
``tracka_vol_fullhist_panel_2026-11-13T02:44:48Z.parquet`` (sha256
2939f8c3... recorded in its build report) is absent from disk, so
``fclr_campaign_gate.py`` permanently FAILs A3_panel/A3_report (17/19).
This script reproduces ONLY the panel construction of
``scripts/fclr_build_tracka_vol_fullhist.py`` sections 1-5 (same frozen
constants, same feature/target code) from the on-disk ironflow_bulk cache,
loads months 2025-05..2026-01 only (panel decision points end
2026-01-17; the reserved 2026-01-18..2026-04-30 window is never read and
the sealed 2026-05..2026-10 window is never touched), verifies every
loaded input sha256 against the original build report, asserts the
original row counts, and writes a NEW timestamped panel + build report.
NO model is fit and NO outcome is scored: the sealed NOT_MET verdict and
its evaluation summary are unchanged.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
CACHE = RS / "data_cache" / "ironflow_bulk"
SESSION = "session_20261215T195500Z"
STAMP = "2026-12-15T19:55:00Z"
ORIG_REPORT = RS / "tracka_vol_fullhist_panel_build_report_2026-11-13T02:44:48Z.json"
SESSION_DIR = RS / SESSION

COINS = ["BTC", "ETH", "SOL", "HYPE", "ENA", "WLD", "FARTCOIN", "TRUMP", "NEAR", "XRP"]
HORIZONS = [6, 24, 72, 168]
WARMUP_START = "2025-05-25 14:00:00"
TRAIN_START = "2025-06-02 00:00:00"
TRAIN_END = "2025-09-30 23:00:00"
EMBARGO_START = "2025-10-01 00:00:00"
EMBARGO_END = "2025-10-07 23:00:00"
BLOCKS = [
    (0, "2025-10-08 00:00:00", "2025-11-06 23:00:00"),
    (1, "2025-11-13 00:00:00", "2025-12-12 23:00:00"),
    (2, "2025-12-19 00:00:00", "2026-01-17 23:00:00"),
]
LOAD_END = "2026-01-31 23:00:00"  # 168h targets at last panel t (2026-01-17) mature 2026-01-24
RESERVED_START = "2026-01-18 00:00:00"
MONTHS = ["2025-05", "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
          "2025-11", "2025-12", "2026-01"]


def ts(s: str) -> pd.Timestamp:
    return pd.Timestamp(s, tz="UTC")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            chunk = fh.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def fail(msg: str) -> None:
    raise SystemExit(f"FAIL_CLOSED: {msg}")


def load_months(dataset: str, months: list[str], expected: dict) -> tuple[pd.DataFrame, dict]:
    frames, checksums = [], {}
    for m in months:
        p = CACHE / dataset / f"{m}.parquet"
        if not p.exists():
            fail(f"missing cached object {p}")
        sha = sha256_file(p)
        exp = expected.get(f"{dataset}/{m}.parquet")
        if exp != sha:
            fail(f"input sha mismatch {dataset}/{m}.parquet: got {sha} expected(original report) {exp}")
        checksums[f"{dataset}/{m}.parquet"] = sha
        frames.append(pd.read_parquet(p))
    out = pd.concat(frames, ignore_index=True)
    out["market"] = out["market"].astype(str)
    return out, checksums


def main() -> None:
    t0 = time.time()
    orig = json.loads(ORIG_REPORT.read_text())
    orig_sha = orig["panel_sha256"]
    exp_inputs = orig["inputs_hashes"]

    candles, candle_sums = load_months("candles_1h", MONTHS, exp_inputs["candles"])
    funding, funding_sums = load_months("funding", MONTHS, exp_inputs["funding"])
    funding["timestamp"] = funding["timestamp"].dt.floor("1h")
    oi_df, oi_sums = load_months("open_interest", MONTHS, exp_inputs["open_interest"])

    # Coverage over the loaded grid (builder asserted to 2026-04-30; here the
    # loaded horizon ends 2026-01-31, which covers every panel decision
    # point and every 168h target maturity).
    full_grid = pd.date_range(ts(WARMUP_START), ts(LOAD_END), freq="1h")
    coverage = {}
    for coin in COINS:
        mkt = coin + "-PERP"
        c = candles[candles["market"] == mkt].set_index("timestamp")["close"]
        f = funding[funding["market"] == mkt].set_index("timestamp")["funding_rate"]
        o = oi_df[oi_df["market"] == mkt].set_index("timestamp")["open_interest_usd"]
        coverage[mkt] = {
            "candle_hours": int(c.reindex(full_grid).notna().sum()),
            "funding_hours": int(f.reindex(full_grid).notna().sum()),
            "oi_hours": int(o.reindex(full_grid).notna().sum()),
            "full_grid_hours": int(len(full_grid)),
        }
        if coverage[mkt]["candle_hours"] != coverage[mkt]["full_grid_hours"]:
            fail(f"incomplete candle coverage {mkt}: {coverage[mkt]}")
        if coverage[mkt]["funding_hours"] != coverage[mkt]["full_grid_hours"]:
            fail(f"incomplete funding coverage {mkt}: {coverage[mkt]}")

    coin_close = {}
    for coin in COINS:
        mkt = coin + "-PERP"
        c = candles[candles["market"] == mkt][["timestamp", "close"]].sort_values("timestamp")
        coin_close[coin] = c.set_index("timestamp")["close"].asfreq("1h")
    closes = pd.DataFrame(coin_close)
    closes = closes.loc[ts(WARMUP_START):ts(LOAD_END)]
    if closes.isna().any().any():
        fail("missing candle hours in universe")
    rets = np.log(closes / closes.shift(1))
    sq = rets ** 2

    def trailing(win: int) -> pd.DataFrame:
        return sq.rolling(win, min_periods=win).sum()

    rv1h, rv24h, rv168h = trailing(1), trailing(24), trailing(168)
    ema24 = closes.ewm(span=24, adjust=False).mean()
    ema_dist = closes / ema24 - 1.0

    def asof_hourly(col: str) -> pd.DataFrame:
        fr = funding[["timestamp", "market", col]].copy()
        fr["hour"] = fr["timestamp"].dt.floor("1h")
        fr = fr.sort_values(["market", "hour"]).drop_duplicates(["market", "hour"], keep="last")
        result = pd.DataFrame(index=closes.index, columns=COINS, dtype=float)
        for coin in COINS:
            mkt = coin + "-PERP"
            s = fr[fr["market"] == mkt].set_index("hour")[col].reindex(closes.index)
            result[coin] = s.where(s.notna()).ffill()
        return result

    funding_rate = asof_hourly("funding_rate")
    premium = asof_hourly("premium")
    abs_funding = funding_rate.abs()

    oi_piv = oi_df.pivot(index="timestamp", columns="market",
                         values="open_interest_usd").sort_index()
    oi_piv = oi_piv.reindex(closes.index)
    log_oi = pd.DataFrame(
        np.log(oi_piv[[c + "-PERP" for c in COINS]].to_numpy() + 1.0),
        index=closes.index, columns=COINS)
    dlog_oi_24 = log_oi - log_oi.shift(24)

    fwd_rv = {h: sq.rolling(h, min_periods=h).sum().shift(-h) for h in HORIZONS}

    panel_frames = []
    for coin in COINS:
        df = pd.DataFrame({
            "coin": coin,
            "close": closes[coin],
            "rv1h": rv1h[coin], "rv24h": rv24h[coin], "rv168h": rv168h[coin],
            "funding_rate": funding_rate[coin], "abs_funding": abs_funding[coin],
            "premium": premium[coin], "ema_dist": ema_dist[coin],
            "log_open_interest": log_oi[coin], "dlog_open_interest_24h": dlog_oi_24[coin],
        })
        for h in HORIZONS:
            df[f"target_rv{h}h_fwd"] = fwd_rv[h][coin]
        df = df.loc[ts(TRAIN_START):ts("2026-01-17 23:00:00")].copy()
        df["split"] = "embargo"
        df.loc[(df.index >= ts(TRAIN_START)) & (df.index <= ts(TRAIN_END)), "split"] = "train"
        for bid, bstart, bend in BLOCKS:
            df.loc[(df.index >= ts(bstart)) & (df.index <= ts(bend)), "split"] = f"test_b{bid}"
        panel_frames.append(df.reset_index(names=["t"]))
    panel = pd.concat(panel_frames, ignore_index=True)

    for bid, _bstart, bend in BLOCKS:
        bend_ts = ts(bend)
        for h in HORIZONS:
            cross = (panel["split"] == f"test_b{bid}") & \
                    (panel["t"] + pd.Timedelta(hours=h) > bend_ts)
            panel.loc[cross, f"target_rv{h}h_fwd"] = np.nan

    assert (panel["t"] < ts(RESERVED_START)).all(), "reserved window leaked into panel"
    feat_cols = ["rv1h", "rv24h", "rv168h", "funding_rate", "abs_funding",
                 "premium", "ema_dist", "log_open_interest", "dlog_open_interest_24h"]
    target_cols = [f"target_rv{h}h_fwd" for h in HORIZONS]
    before = len(panel)
    panel = panel[panel[feat_cols + target_cols].notna().all(axis=1)].copy()
    n_panel = len(panel)
    n_train = int((panel["split"] == "train").sum())
    n_test = {f"test_b{b}": int((panel["split"] == f"test_b{b}").sum()) for b in range(3)}

    # Fail closed unless the rebuild reproduces the original report exactly
    # on every recorded count.
    exp_panel = orig["panel"]
    checks = {
        "n_rows_match_original": n_panel == exp_panel["n_rows"],
        "rows_before_validity_match": before == exp_panel["rows_before_validity"],
        "n_train_match": n_train == exp_panel["n_train"],
        "n_test_blocks_match": n_test == exp_panel["n_test_blocks"],
        "max_t_before_reserved": bool((panel["t"] < ts(RESERVED_START)).all()),
        "inputs_sha_verified_vs_original_report": True,
    }
    if not all(checks.values()):
        fail(f"rebuild count/sha checks failed: {checks} vs original {exp_panel}")

    panel_path = RS / f"tracka_vol_fullhist_panel_{STAMP}.parquet"
    panel.to_parquet(panel_path, index=False)
    new_sha = sha256_file(panel_path)
    content_hash = hashlib.sha256(
        pd.util.hash_pandas_object(panel, index=False).to_numpy().tobytes()).hexdigest()

    report = {
        "experiment_id": "TRACKA-VOL-FULLHIST-20261112T201536Z",
        "campaign": "FCLR-FULLHISTORY-VOL-LIQ-20261112T201536Z",
        "arm": "A",
        "rebuild_of": str(ORIG_REPORT.relative_to(REPO)),
        "rebuild_session": SESSION,
        "rebuild_note": ("Panel-only rebuild (no model fit, no outcome scored) "
                         "because the original panel parquet is absent from disk; "
                         "sealed NOT_MET evaluation unchanged. Input sha256s verified "
                         "against the original build report; row counts asserted equal."),
        "prereg": "research_state/prereg_tracka_vol_fullhist_20261112T201536Z.json",
        "generated_utc": STAMP,
        "universe": COINS,
        "n_coins": len(COINS),
        "windows_utc": orig["windows_utc"],
        "coverage_loaded_grid": coverage,
        "coverage_gaps": orig["coverage_gaps"],
        "panel": {
            "path": str(panel_path.relative_to(REPO)),
            "sha256": new_sha,
            "original_panel_sha256_recorded": orig_sha,
            "original_panel_present_on_disk": False,
            "parquet_bytes_equal_original": new_sha == orig_sha,
            "content_hash_pandas_object": content_hash,
            "n_rows": int(n_panel),
            "rows_before_validity": int(before),
            "n_train": n_train,
            "n_test_blocks": n_test,
        },
        "panel_sha256": new_sha,
        "features": orig["features"],
        "epsilon": orig["epsilon"],
        "standardization": orig["standardization"],
        "inputs_hashes": {"candles": candle_sums, "funding": funding_sums,
                          "open_interest": oi_sums},
        "checks": checks,
        "runtime_seconds": round(time.time() - t0, 2),
    }
    report_path = RS / f"tracka_vol_fullhist_panel_build_report_{STAMP}.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")

    out = {
        "session": SESSION,
        "campaign": "FCLR-VOL-FWD-02-20261212T091813Z",
        "panel_path": str(panel_path.relative_to(REPO)),
        "panel_sha256": new_sha,
        "original_panel_sha256": orig_sha,
        "parquet_bytes_equal_original": new_sha == orig_sha,
        "content_hash_pandas_object": content_hash,
        "build_report": str(report_path.relative_to(REPO)),
        "checks": checks,
        "all_checks_match": all(checks.values()),
        "n_rows": n_panel, "rows_before_validity": before,
        "n_train": n_train, "n_test_blocks": n_test,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    (SESSION_DIR / f"arm_a_panel_rebuild_{STAMP}.json").write_text(
        json.dumps(out, indent=2) + "\n")
    (SESSION_DIR / f"arm_a_panel_rebuild_{STAMP}.md").write_text(
        f"# Arm-A panel rebuild — {SESSION}\n\n"
        f"- Panel: `{out['panel_path']}` sha256 `{new_sha}`\n"
        f"- Original recorded sha256: `{orig_sha}`; parquet bytes equal: "
        f"{out['parquet_bytes_equal_original']} (content hash `{content_hash}`)\n"
        f"- Rows {n_panel} (before validity {before}), train {n_train}, tests {n_test}\n"
        f"- Checks: {checks}\n"
        f"- No model fit, no outcome scored; sealed NOT_MET verdict unchanged.\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
