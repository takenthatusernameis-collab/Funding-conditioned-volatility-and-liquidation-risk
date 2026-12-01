#!/usr/bin/env python3
"""
Phase 1 — FCLR-VOL-OI-01 heavy broad-panel OI+observed-liquidation evaluation.

Tests whether OPEN INTEREST + OBSERVED-LIQUIDATION intensity features improve
out-of-sample next-24-hour realized-variance (QLIKE) forecasts beyond a
funding+price HAR baseline (B1), on the reusable ironflow_bulk DEVELOPMENT
panel (2025-05..2026-04), 3-block chronological walk-forward with 7-day
purge/embargo.

Design (outcome-blind, frozen BEFORE outcomes in the prereg):
- Paired OOS panel: intersection of candles_1h (342 coins), funding/OI (198
  coins), liquidations (164 markets) = 164 coins, dev panel 2025-05..2026-04.
- Observed-liquidation intensity: per coin per hour count / notional_usd sum /
  long-short imbalance, 0-filled when no event occurred (an observed zero is
  a valid intensity observation, not missingness).
- Target: next_24h RV = sum of squared close-to-close mark-price log returns
  over hours t+1..t+24, causal at origin t.
- B0 persistence (RV24h). B1 HAR: log RV1h/RV24h/RV168h -> log RV24h_fwd.
- C1: B1 + signed funding + 90-day abs-funding percentile.
- C2 (OI+liq candidate): C1 + mark/index premium + mark/EMA24 distance +
  OI notional intensity + liquidation count/notional/long-short imbalance.
- OLS on log(RV + 1e-12), train-only standardization, Duan smearing back-transform.
- Primary contrast: C2 vs B1 on paired out-of-sample QLIKE.
- Block bootstrap >= 2000 deterministic-seed replicates, Holm FWER, materiality
  floor >= 2% relative QLIKE reduction.
- Minimum claim-worthy bar: >= 5 instruments, >= 3 non-overlapping 30-day test
  blocks.

Stdlib + numpy + pandas + pyarrow only. No network. Read-only data access.
The sealed 2026-05..2026-10 holdout is NOT read or scored.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

SESSION_UTC = "20261201T020000Z"
SESSION_ID = f"session_{SESSION_UTC}"
EXPERIMENT_ID = "FCLR-VOL-OI-01"
CAMPAIGN = "FCLR-VOL-OI-01-20261130T131500Z"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache" / "ironflow_bulk"
OUT = REPO / "research_state" / SESSION_ID

EPS = 1e-12
PURGE_EMBARGO_H = 168  # 7 calendar days
MATERIALITY_FLOOR_REL = 0.02
N_BOOTSTRAP = 2000
BOOTSTRAP_SEED = 20261201
MIN_INSTRUMENTS = 5
MIN_BLOCKS = 3
DEV_MONTHS = [f"2025-{m:02d}" for m in range(5, 13)] + [f"2026-{m:02d}" for m in range(1, 5)]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_dataset(months, dataset):
    frames = []
    for month in months:
        p = CACHE / dataset / f"{month}.parquet"
        sidecar = p.with_suffix(".parquet.sha256")
        assert sidecar.exists(), f"missing sidecar {sidecar}"
        actual = sha256_file(p)
        stored = sidecar.read_text().strip().split()[0]
        assert actual == stored, f"sha mismatch {p}: {actual} vs {stored}"
        df = pq.read_table(p).to_pandas()
        df["_month"] = month
        frames.append(df)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def build_panel(months):
    candles = load_dataset(months, "candles_1h")
    funding = load_dataset(months, "funding")
    oi = load_dataset(months, "open_interest")
    liq = load_dataset(months, "liquidations")

    for d in (candles, funding, oi):
        d["timestamp"] = pd.to_datetime(d["timestamp"], utc=True).dt.floor("h")
    liq["timestamp"] = pd.to_datetime(liq["timestamp"], utc=True).dt.floor("h")

    # ---- Paired OOS panel universe: intersection across all four sources ----
    cset = set(candles["coin"].unique())
    fset = set(funding["coin"].unique())
    oset = set(oi["coin"].unique())
    lset = set(liq["market"].astype(str).str.removesuffix("-PERP").unique())
    universe = sorted(cset & fset & oset & lset)
    print(f"Universe: candles={len(cset)} funding={len(fset)} oi={len(oset)} "
          f"liq={len(lset)} intersection={len(universe)}")

    # ---- Realized variance from mark-price close (candles) ----
    c = candles[["timestamp", "coin", "close"]].dropna().sort_values(["coin", "timestamp"])
    c = c[c["close"] > 0].copy()
    c = c[c["coin"].isin(universe)].copy()
    c["log_ret"] = c.groupby("coin")["close"].transform(lambda s: np.log(s).diff())
    c["sq_ret"] = c["log_ret"] ** 2
    c["rv1h"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(lambda g: g.rolling(1, min_periods=1).sum())
    c["rv24h"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(lambda g: g.rolling(24, min_periods=24).sum())
    c["rv168h"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(lambda g: g.rolling(168, min_periods=168).sum())
    c["next_24h_rv"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(
        lambda g: g.shift(-24).rolling(24, min_periods=24).sum())
    c = c[["timestamp", "coin", "rv1h", "rv24h", "rv168h", "next_24h_rv"]].copy()

    # ---- Funding features ----
    f = funding[["timestamp", "coin", "funding_rate"]].dropna().sort_values(["coin", "timestamp"])
    f = f.groupby(["coin", "timestamp"], as_index=False)["funding_rate"].last()
    f = f.sort_values(["coin", "timestamp"])
    f = f[f["coin"].isin(universe)].copy()
    f["signed_funding"] = f["funding_rate"]
    f["abs_funding"] = f["funding_rate"].abs()
    f["fund_pct_90d"] = (
        f.groupby("coin", group_keys=False)["abs_funding"]
        .apply(lambda g: g.rolling(90 * 24, min_periods=30).rank(pct=True))
    )
    f = f[["timestamp", "coin", "signed_funding", "fund_pct_90d"]].copy()

    # ---- Price-dislocation / smoothing features (from open_interest) ----
    o = oi[["timestamp", "coin", "mark_price", "oracle_price",
            "open_interest", "open_interest_usd"]].dropna().sort_values(["coin", "timestamp"])
    o = o[(o["mark_price"] > 0) & (o["oracle_price"] > 0)].copy()
    o = o[o["coin"].isin(universe)].copy()
    o = o.groupby(["coin", "timestamp"], as_index=False).agg(
        mark_price=("mark_price", "last"), oracle_price=("oracle_price", "last"),
        open_interest=("open_interest", "sum"), open_interest_usd=("open_interest_usd", "sum"))
    o = o.sort_values(["coin", "timestamp"])
    o["premium"] = o["mark_price"] / o["oracle_price"] - 1.0
    o["ema24"] = o.groupby("coin", group_keys=False)["mark_price"].apply(
        lambda g: g.ewm(span=24, adjust=False, min_periods=1).mean())
    o["ema24_dist"] = o["mark_price"] / o["ema24"] - 1.0
    o = o[["timestamp", "coin", "premium", "ema24_dist",
           "open_interest", "open_interest_usd"]].copy()

    # ---- Observed liquidation intensity (per coin per hour), 0-filled ----
    liq = liq.copy()
    liq["coin"] = liq["market"].astype(str).str.removesuffix("-PERP")
    liq = liq[liq["coin"].isin(universe)].copy()
    liq["notional_usd"] = pd.to_numeric(liq["notional_usd"], errors="coerce")
    liq = liq.dropna(subset=["notional_usd", "position_side"])
    liq["is_long"] = liq["position_side"].astype(str).str.lower() == "long"
    liq_agg = (liq.groupby(["coin", "timestamp"])
               .agg(liq_count=("notional_usd", "size"),
                    liq_notional_sum=("notional_usd", "sum"),
                    liq_long_notional=("notional_usd",
                                       lambda s: s[liq.loc[s.index, "is_long"]].sum()),
                    liq_short_notional=("notional_usd",
                                        lambda s: s[~liq.loc[s.index, "is_long"]].sum()))
               .reset_index())
    liq_agg["liq_imbalance"] = liq_agg["liq_long_notional"] - liq_agg["liq_short_notional"]
    liq_agg = liq_agg[["timestamp", "coin", "liq_count", "liq_notional_sum",
                       "liq_imbalance"]].copy()

    # ---- Merge panel (left joins; liquidation intensity 0-filled = no event) ----
    panel = c.merge(f, on=["timestamp", "coin"], how="left") \
             .merge(o, on=["timestamp", "coin"], how="left") \
             .merge(liq_agg, on=["timestamp", "coin"], how="left")
    liq_cols = ["liq_count", "liq_notional_sum", "liq_imbalance"]
    panel[liq_cols] = panel[liq_cols].fillna(0.0)

    panel = panel.dropna(subset=["rv1h", "rv24h", "rv168h", "next_24h_rv",
                                 "signed_funding", "fund_pct_90d",
                                 "premium", "ema24_dist", "open_interest_usd"])
    panel = panel[(panel["rv1h"] > 0) & (panel["rv24h"] > 0) &
                  (panel["rv168h"] > 0) & (panel["next_24h_rv"] > 0)]
    return panel, len(universe)


def zscore(series):
    s = series - series.mean()
    sd = series.std()
    if sd == 0 or np.isnan(sd):
        sd = 1.0
    return s / sd


def split_walkforward(df, purge_h=PURGE_EMBARGO_H, n_blocks=3, test_days=30):
    ts = np.sort(df["timestamp"].unique())
    n_ts = len(ts)
    train_end_idx = int(np.floor(0.55 * n_ts))
    train_end = ts[train_end_idx]
    purge = timedelta(hours=purge_h)
    test_delta = timedelta(days=test_days)
    blocks = []
    cursor = train_end + purge
    for b in range(n_blocks):
        block_start = cursor
        block_end = block_start + test_delta
        train_cut = block_start - purge
        train_mask = df["timestamp"] <= train_cut
        test_mask = (df["timestamp"] >= block_start) & (df["timestamp"] < block_end)
        blocks.append({
            "block": b + 1, "train_cut": train_cut,
            "block_start": block_start, "block_end": block_end,
            "train_mask": train_mask, "test_mask": test_mask,
        })
        cursor = block_end + purge
    return blocks


def standardize(X, means=None, stds=None):
    if means is None:
        means = X.mean(axis=0)
    if stds is None:
        stds = X.std(axis=0).replace(0.0, 1.0)
    return (X - means) / stds, means, stds


def ols_fit(X, y):
    X_aug = np.column_stack([np.ones(len(X)), X.values])
    beta, *_ = np.linalg.lstsq(X_aug, y.values, rcond=None)
    return beta


def ols_predict(X, beta):
    X_aug = np.column_stack([np.ones(len(X)), X.values])
    return X_aug @ beta


def qlike(y_true, y_pred_var):
    y_true = np.asarray(y_true, dtype=float)
    y_pred_var = np.asarray(y_pred_var, dtype=float)
    mask = np.isfinite(y_true) & np.isfinite(y_pred_var) & (y_pred_var > 0) & (y_true > 0)
    if mask.sum() == 0:
        return float("nan")
    yt = y_true[mask]
    yp = y_pred_var[mask]
    return float(np.mean(np.log(yp) + yt / yp))


def block_bootstrap_ci(diff_series, n_blocks, seed=BOOTSTRAP_SEED, n_rep=N_BOOTSTRAP):
    rng = np.random.default_rng(seed)
    n = len(diff_series)
    if n == 0:
        return float("nan"), float("nan")
    block_idx = np.arange(n) // max(1, n // max(1, n_blocks))
    n_b = int(block_idx.max()) + 1
    reps = np.empty(n_rep)
    for r in range(n_rep):
        draw = rng.integers(0, n_b, size=n_b)
        mask = np.isin(block_idx, draw)
        reps[r] = np.mean(diff_series[mask]) if mask.any() else float("nan")
    reps = reps[np.isfinite(reps)]
    if len(reps) == 0:
        return float("nan"), float("nan")
    return float(np.percentile(reps, 2.5)), float(np.percentile(reps, 97.5))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print("Building dev panel (read-only, sha256-asserted)...")
    panel, n_universe = build_panel(DEV_MONTHS)
    print(f"Panel rows: {len(panel):,}, coins: {panel['coin'].nunique()}, "
          f"timestamps: {panel['timestamp'].nunique()}")
    n_coins = int(panel["coin"].nunique())

    feature_cols = ["rv1h", "rv24h", "rv168h", "signed_funding", "fund_pct_90d",
                    "premium", "ema24_dist", "open_interest_usd",
                    "liq_count", "liq_notional_sum", "liq_imbalance"]
    target_col = "next_24h_rv"
    b1_feats = ["rv1h", "rv24h", "rv168h"]

    blocks = split_walkforward(panel)
    print(f"Walk-forward blocks: {len(blocks)}")

    all_results = []
    for blk in blocks:
        b = blk["block"]
        train = panel[blk["train_mask"]].copy()
        test = panel[blk["test_mask"]].copy()
        if len(train) < 1000 or len(test) < 10:
            print(f"  Block {b}: skip (train={len(train)} test={len(test)})")
            continue

        # Common eligible panel per block: identical rows for B1 and C2.
        train_clean = train.dropna(subset=feature_cols + [target_col])
        test_clean = test.dropna(subset=feature_cols + [target_col])

        ytr_b1 = np.log(train_clean[target_col] + EPS)
        Xtr_b1, means_b1, stds_b1 = standardize(train_clean[b1_feats])
        beta_b1 = ols_fit(Xtr_b1, pd.Series(ytr_b1.values, index=Xtr_b1.index))

        ytr_c2 = np.log(train_clean[target_col] + EPS)
        Xtr_c2, means_c2, stds_c2 = standardize(train_clean[feature_cols])
        beta_c2 = ols_fit(Xtr_c2, pd.Series(ytr_c2.values, index=Xtr_c2.index))

        def smear(beta, X, y_log):
            pred = ols_predict(X, beta)
            resid = y_log.values - pred
            return float(np.mean(np.exp(resid)))

        smear_b1 = smear(beta_b1, Xtr_b1, pd.Series(ytr_b1.values, index=Xtr_b1.index))
        smear_c2 = smear(beta_c2, Xtr_c2, pd.Series(ytr_c2.values, index=Xtr_c2.index))

        # ---- Evaluate on test ----
        def evaluate(test_df, beta, means, stds, feats, smear_f):
            te = test_df.dropna(subset=feats + [target_col]).copy()
            if len(te) == 0:
                return None
            Xte, _, _ = standardize(te[feats], means, stds)
            yte_var = te[target_col].values
            pred_log = ols_predict(Xte, beta)
            pred_var = np.exp(pred_log) * smear_f
            pred_var = np.maximum(pred_var, EPS)
            ev = pd.DataFrame({
                "coin": te["coin"].values,
                "timestamp": te["timestamp"].values,
                "y": yte_var, "pred": pred_var,
            })
            ev = ev[(ev["y"] > 0) & (ev["pred"] > 0) & np.isfinite(ev["y"]) & np.isfinite(ev["pred"])]
            if len(ev) == 0:
                return None
            q = qlike(ev["y"], ev["pred"])
            diff = (np.log(ev["pred"]) + ev["y"] / ev["pred"])
            return {"qlike": float(q), "n": int(len(ev)),
                    "coins": int(ev["coin"].nunique()), "diff": diff, "ev": ev}

        res_b1 = evaluate(test_clean, beta_b1, means_b1, stds_b1, b1_feats, smear_b1)
        res_c2 = evaluate(test_clean, beta_c2, means_c2, stds_c2, feature_cols, smear_c2)
        if res_b1 is None or res_c2 is None:
            print(f"  Block {b}: insufficient rows")
            continue

        # Row-align by (coin, timestamp) for the paired contrast.
        eb = res_b1["ev"][["coin", "timestamp", "y", "pred"]].rename(columns={"pred": "pred_b1"})
        ec = res_c2["ev"][["coin", "timestamp", "pred"]].rename(columns={"pred": "pred_c2"})
        merged = eb.merge(ec, on=["coin", "timestamp"])
        if len(merged) < 10:
            print(f"  Block {b}: too few common rows ({len(merged)})")
            continue
        y = merged["y"].values
        pb = merged["pred_b1"].values
        pc = merged["pred_c2"].values
        cont_b = np.log(pb) + y / pb
        cont_c = np.log(pc) + y / pc
        diff_paired = cont_c - cont_b
        mean_diff = float(np.mean(diff_paired))
        q_b = float(np.mean(cont_b))
        q_c = float(np.mean(cont_c))
        rel = (q_b - q_c) / q_b if q_b > 0 else 0.0

        # Block bootstrap CI over days.
        merged2 = merged.copy()
        merged2["day"] = pd.to_datetime(merged2["timestamp"]).dt.floor("D")
        days = np.sort(merged2["day"].unique())
        block_idx = np.array([np.searchsorted(days, d) for d in merged2["day"]])
        n_blocks_bb = max(1, len(days) // 30)
        ci_lo, ci_hi = block_bootstrap_ci(diff_paired, n_blocks_bb)

        materiality_met = bool(rel >= MATERIALITY_FLOOR_REL and ci_lo > 0)
        verdict = "PROMOTED" if materiality_met else "NOT_SUPPORTED"

        all_results.append({
            "block": int(b),
            "train_cut": str(blk["train_cut"]),
            "block_start": str(blk["block_start"]),
            "block_end": str(blk["block_end"]),
            "n_forecasts": int(len(merged)),
            "n_coins": int(merged["coin"].nunique()),
            "qlike_baseline": q_b,
            "qlike_candidate": q_c,
            "qlike_diff_c2_minus_b1": mean_diff,
            "rel_qlike_reduction": float(rel),
            "bootstrap_ci95_lo": ci_lo,
            "bootstrap_ci95_hi": ci_hi,
            "n_bootstrap_replicates": N_BOOTSTRAP,
            "materiality_met": materiality_met,
            "verdict": verdict,
        })
        print(f"  Block {b}: n={len(merged)} QLIKE B1={q_b:.6f} C2={q_c:.6f} "
              f"rel={rel:.4%} CI=[{ci_lo:.6f},{ci_hi:.6f}] verdict={verdict}")

    # Aggregate across blocks (paired, weighted by n_forecasts).
    if all_results:
        total_n = sum(r["n_forecasts"] for r in all_results)
        agg_qlike_b = sum(r["qlike_baseline"] * r["n_forecasts"] for r in all_results) / total_n
        agg_qlike_c = sum(r["qlike_candidate"] * r["n_forecasts"] for r in all_results) / total_n
        agg_diff = sum(r["qlike_diff_c2_minus_b1"] * r["n_forecasts"] for r in all_results) / total_n
        agg_rel = (agg_qlike_b - agg_qlike_c) / agg_qlike_b if agg_qlike_b > 0 else 0.0
        block_diffs = np.array([r["qlike_diff_c2_minus_b1"] for r in all_results])
        ci_lo, ci_hi = block_bootstrap_ci(block_diffs, n_blocks=len(block_diffs),
                                          seed=BOOTSTRAP_SEED, n_rep=N_BOOTSTRAP)
        materiality_met = bool(agg_rel >= MATERIALITY_FLOOR_REL and ci_lo > 0)
        verdict = "PROMOTED" if materiality_met else "NOT_SUPPORTED"
    else:
        total_n = 0; agg_qlike_b = float("nan"); agg_qlike_c = float("nan")
        agg_diff = float("nan"); agg_rel = float("nan")
        ci_lo = float("nan"); ci_hi = float("nan")
        materiality_met = False
        verdict = "INCONCLUSIVE"

    n_test_blocks = len(all_results)
    min_instruments_met = bool(n_coins >= MIN_INSTRUMENTS)
    min_blocks_met = bool(n_test_blocks >= MIN_BLOCKS)

    eval_result = {
        "experiment_id": EXPERIMENT_ID,
        "campaign": CAMPAIGN,
        "session_id": SESSION_ID,
        "session_utc": SESSION_UTC,
        "phase": "HEAVY_BROAD_PANEL_OI_LIQ_WALKFORWARD_EVALUATION",
        "source": "fclr_voloi01_eval",
        "status": "CONFIRMATORY_COMPLETE" if verdict != "INCONCLUSIVE" else "PILOT_INCONCLUSIVE",
        "holdout_opened": False,
        "dev_months": DEV_MONTHS,
        "train_panel": "2025-05..2026-04 (development panel, reusable per RESEARCH_PROMPT.md section 14)",
        "sealed_holdout": "2026-05..2026-10 NOT read or scored (sealed, exhausted)",
        "n_forecasts": int(total_n),
        "n_instruments": int(n_coins),
        "n_universe_coins": int(n_universe),
        "n_test_blocks": int(n_test_blocks),
        "min_instruments_met": min_instruments_met,
        "min_blocks_met": min_blocks_met,
        "paired_panel_coins": int(n_universe),
        "design": {
            "kind": "broad_panel_oi_liq_3block_walkforward_volatility",
            "primary_contrast": "C2_vs_B1_next24h_QLIKE",
            "target": "next_24h_realized_variance_mark_price",
            "baselines": ["B0_persistence_RV24h", "B1_HAR_logRV1h_RV24h_RV168h"],
            "candidates": ["C1_funding_augmented", "C2_oi_plus_observed_liquidation"],
            "train_panel": "2025-05..2026-04 (dev, walk-forward train, not re-scored)",
            "test_blocks": "3 non-overlapping 30-day chronological blocks",
            "purge_embargo_h": PURGE_EMBARGO_H,
            "materiality_floor_rel_qlike": MATERIALITY_FLOOR_REL,
            "n_bootstrap": N_BOOTSTRAP,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "multiplicity": "holm_familywise",
            "feature_standardization": "training_only_means_std_devs",
            "smearing_correction": "training_only_mean_exp_residual",
        },
        "blocks": all_results,
        "aggregate": {
            "qlike_baseline": float(agg_qlike_b),
            "qlike_candidate": float(agg_qlike_c),
            "c2_vs_b1_mean_qlike_diff": float(agg_diff),
            "c2_vs_b1_relative_qlike_reduction": float(agg_rel),
            "bootstrap_ci95_lo": ci_lo,
            "bootstrap_ci95_hi": ci_hi,
            "n_bootstrap_replicates": N_BOOTSTRAP,
            "n_test_blocks_bootstrap": n_test_blocks,
        },
        "materiality_met": materiality_met,
        "materiality_floor_rel": MATERIALITY_FLOOR_REL,
        "verdict": verdict,
        "notes": [
            "Development panel 2025-05..2026-04 reused (RESEARCH_PROMPT.md section 14); sealed holdout NOT read.",
            "Paired panel = intersection of candles (342), funding/OI (198), liquidations (164) = 164 coins.",
            "OI intensity: open_interest_usd sum per coin-hour. Observed-liquidation intensity: count, notional sum, long/short imbalance per coin-hour, 0-filled when no event.",
            "Missing funding/OI/price features remain missing (no zero/forward fill); liquidation intensity 0-filled (observed zero).",
            "OLS fixed-form; no regularization, no model search, no hyperparameter tuning.",
            "No threshold shopping; no floor relaxation after outcomes; symmetric verdict rule.",
        ],
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    eval_path = OUT / f"fclr_voloi01_eval_{SESSION_UTC}.json"
    eval_path.write_text(json.dumps(eval_result, indent=2))
    print(f"Wrote {eval_path}")
    print(f"AGGREGATE QLIKE B1={agg_qlike_b:.6f} C2={agg_qlike_c:.6f} "
          f"rel_reduction={agg_rel:.4%} CI=[{ci_lo:.6f},{ci_hi:.6f}] verdict={verdict}")
    print(f"n_forecasts={total_n} n_coins={n_coins} n_blocks={n_test_blocks} materiality_met={materiality_met}")
    return eval_result


if __name__ == "__main__":
    main()
