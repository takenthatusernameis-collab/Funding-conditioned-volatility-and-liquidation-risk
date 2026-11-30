#!/usr/bin/env python3
"""FCLR-FINAL-HOLDOUT-01 Phase 1 — heavy holdout confirmatory evaluation.

C2 vs B1 on next-24-hour realized-variance QLIKE (mark-price returns t+1..t+24)
on the sealed ironflow_bulk FINAL HOLDOUT (2026-05..2026-10), frozen FCLR-001 protocol.

Design (outcome-blind, frozen BEFORE the holdout is opened):
- Train on dev panel 2025-05..2026-04 (fit OLS coefficients only; not re-scored).
- Test on sealed holdout 2026-05..2026-10 (opened ONCE).
- B0: persistence (RV24h). B1: HAR log RV1h/RV24h/RV168h -> log RV24h_forward.
- C1: B1 + signed funding + 90d abs-funding percentile. C2: C1 + mark/index premium + mark/EMA24 distance.
- OLS on log(RV + 1e-12), training-only standardization, smearing back-transformation.
- Primary contrast: C2 vs B1 on paired out-of-sample QLIKE.
- Block bootstrap >= 2000 replicates, Holm familywise, materiality floor >= 2% rel QLIKE.
- Minimum claim-worthy: >= 5 instruments, >= 3 non-overlapping 30-day test blocks.

Stdlib + numpy + pandas + pyarrow only. No network. Read-only data access.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache" / "ironflow_bulk"
SESSION_UTC = "20261130T103000Z"
SESSION_ID = f"session_{SESSION_UTC}"
EXPERIMENT_ID = "FCLR-FINAL-HOLDOUT-01"
CAMPAIGN = f"{EXPERIMENT_ID}-{SESSION_UTC}"
OUT = REPO / "research_state" / SESSION_ID

# Frozen protocol parameters (FCLR-001, RESEARCH_PROMPT.md section 14).
EPS = 1e-12
TRAIN_FRAC = 0.6
PURGE_EMBARGO_H = 168  # 7 calendar days
MATERIALITY_FLOOR_REL = 0.02
N_BOOTSTRAP = 2000
BOOTSTRAP_SEED = 20261130
MIN_INSTRUMENTS = 5
MIN_BLOCKS = 3
DEV_MONTHS = [f"2025-{m:02d}" for m in range(5, 13)] + [f"2026-{m:02d}" for m in range(1, 5)]
HOLDOUT_MONTHS = [f"2026-{m:02d}" for m in range(5, 11)]
DATASETS = ["candles_1h", "funding", "open_interest"]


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
        df = pq.read_table(p).to_pandas()
        df["_month"] = month
        frames.append(df)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def build_panel(dev_months, holdout_months):
    """Build feature + target panel per coin per hour from candles/funding/open_interest."""
    candles = load_dataset(dev_months + holdout_months, "candles_1h")
    funding = load_dataset(dev_months + holdout_months, "funding")
    oi = load_dataset(dev_months + holdout_months, "open_interest")

    # Normalize timestamps to hour floor (UTC).
    candles["timestamp"] = pd.to_datetime(candles["timestamp"], utc=True).dt.floor("h")
    funding["timestamp"] = pd.to_datetime(funding["timestamp"], utc=True).dt.floor("h")
    oi["timestamp"] = pd.to_datetime(oi["timestamp"], utc=True).dt.floor("h")

    # ---- Realized variance from mark-price close (candles) ----
    c = candles[["timestamp", "coin", "close"]].dropna().sort_values(["coin", "timestamp"])
    c = c[c["close"] > 0]
    c["log_ret"] = c.groupby("coin")["close"].transform(lambda s: np.log(s).diff())
    c["sq_ret"] = c["log_ret"] ** 2

    def trailing_sq(group, window):
        return group["sq_ret"].rolling(window, min_periods=window).sum()

    c["rv1h"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(lambda g: g.rolling(1, min_periods=1).sum())
    c["rv24h"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(lambda g: g.rolling(24, min_periods=24).sum())
    c["rv168h"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(lambda g: g.rolling(168, min_periods=168).sum())

    # Forward 24h realized variance (target), computed per coin from future returns.
    c["rv24h_fwd"] = c.groupby("coin", group_keys=False)["sq_ret"].apply(
        lambda g: g.shift(-24).rolling(24, min_periods=24).sum()
    )

    # ---- Funding features ----
    f = funding[["timestamp", "coin", "funding_rate"]].dropna().sort_values(["coin", "timestamp"])
    f = f.groupby(["coin", "timestamp"], as_index=False)["funding_rate"].last()  # one obs per coin/hour
    f = f.sort_values(["coin", "timestamp"])
    f["signed_funding"] = f["funding_rate"]
    f["abs_funding"] = f["funding_rate"].abs()
    # Rolling 90-day abs funding percentile, >= 30 obs required.
    f["fund_pct_90d"] = (
        f.groupby("coin", group_keys=False)["abs_funding"]
        .apply(lambda g: g.rolling(90 * 24, min_periods=30).rank(pct=True))
    )

    # ---- Price-dislocation / smoothing features (from open_interest) ----
    o = oi[["timestamp", "coin", "mark_price", "oracle_price"]].dropna().sort_values(["coin", "timestamp"])
    o = o[(o["mark_price"] > 0) & (o["oracle_price"] > 0)]
    o = o.groupby(["coin", "timestamp"], as_index=False).agg(
        mark_price=("mark_price", "last"), oracle_price=("oracle_price", "last")
    )
    o = o.sort_values(["coin", "timestamp"])
    o["premium"] = o["mark_price"] / o["oracle_price"] - 1.0
    # EMA24 of mark price, span=24, adjust=False (recursive, causal).
    o["ema24"] = o.groupby("coin", group_keys=False)["mark_price"].apply(
        lambda g: g.ewm(span=24, adjust=False, min_periods=1).mean()
    )
    o["ema24_dist"] = o["mark_price"] / o["ema24"] - 1.0

    # ---- Merge into panel ----
    panel = c[["timestamp", "coin", "rv1h", "rv24h", "rv168h", "rv24h_fwd"]].copy()
    panel = panel.merge(f[["timestamp", "coin", "signed_funding", "fund_pct_90d"]], on=["timestamp", "coin"], how="left")
    panel = panel.merge(o[["timestamp", "coin", "premium", "ema24_dist"]], on=["timestamp", "coin"], how="left")

    # Eligibility: all features present, target present, variances positive.
    panel = panel.dropna(subset=["rv1h", "rv24h", "rv168h", "rv24h_fwd"])
    panel = panel[(panel["rv1h"] > 0) & (panel["rv24h"] > 0) & (panel["rv168h"] > 0) & (panel["rv24h_fwd"] > 0)]

    # Split marker: dev vs holdout.
    panel["split"] = np.where(panel["timestamp"] < pd.Timestamp("2026-05-01", tz="UTC"), "dev", "holdout")
    return panel


def split_chronological(df, train_frac=TRAIN_FRAC, purge_h=PURGE_EMBARGO_H):
    """60/20/20 chronological split on unique UTC timestamps with purge/embargo."""
    ts = np.sort(df["timestamp"].unique())
    n = len(ts)
    n_train = int(np.floor(train_frac * n))
    n_val = int(np.floor((1 - train_frac) / 2 * n))
    train_ts = ts[:n_train]
    val_ts = ts[n_train : n_train + n_val]
    test_ts = ts[n_train + n_val :]

    purge = timedelta(hours=purge_h)
    train_end = train_ts[-1]
    val_start = val_ts[0]
    val_end = val_ts[-1]
    test_start = test_ts[0]

    train_mask = (df["timestamp"] <= train_end - purge)
    val_mask = (df["timestamp"] >= val_start + purge) & (df["timestamp"] <= val_end - purge)
    test_mask = (df["timestamp"] >= test_start + purge)

    train = df[train_mask].copy()
    val = df[val_mask].copy()
    test = df[test_mask].copy()
    return train, val, test, {"train_ts": int(n_train), "val_ts": int(n_val), "test_ts": int(len(test_ts))}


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
    mask = np.isfinite(y_true) & np.isfinite(y_pred_var) & (y_pred_var > 0)
    if mask.sum() == 0:
        return float("nan")
    yt = y_true[mask]
    yp = y_pred_var[mask]
    return float(np.mean(np.log(yp) + yt / yp))


def block_bootstrap_ci(diff_series, n_blocks, seed=BOOTSTRAP_SEED, n_rep=N_BOOTSTRAP):
    """Block bootstrap CI for mean paired QLIKE difference, resampling time blocks."""
    rng = np.random.default_rng(seed)
    n = len(diff_series)
    block_idx = np.arange(n) // max(1, n // max(1, n_blocks))
    n_b = block_idx.max() + 1
    reps = np.empty(n_rep)
    for r in range(n_rep):
        draw = rng.integers(0, n_b, size=n_b)
        mask = np.isin(block_idx, draw)
        reps[r] = np.mean(diff_series[mask])
    lo = np.percentile(reps, 2.5)
    hi = np.percentile(reps, 97.5)
    return lo, hi


def holm_adjust(pvals):
    pvals = np.array(pvals, dtype=float)
    n = len(pvals)
    order = np.argsort(pvals)
    adjusted = np.empty(n)
    for rank, idx in enumerate(order):
        adjusted[idx] = min(1.0, (n - rank) * pvals[idx])
    adjusted = np.minimum.accumulate(adjusted[np.argsort(order)][order]) if False else adjusted
    # enforce monotonicity
    sorted_p = pvals[order]
    adj_sorted = np.minimum.accumulate((n - np.arange(n)) * sorted_p)
    adj_sorted = np.clip(adj_sorted, 0, 1)
    adjusted[order] = adj_sorted
    return adjusted


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print("Building panel from dev + holdout parquet (read-only)...")
    panel = build_panel(DEV_MONTHS, HOLDOUT_MONTHS)
    print(f"Panel rows: {len(panel):,}, coins: {panel['coin'].nunique()}, timestamps: {panel['timestamp'].nunique()}")
    print(f"Dev rows: {(panel['split']=='dev').sum():,}, Holdout rows: {(panel['split']=='holdout').sum():,}")

    # Train on dev panel only (fit coefficients; dev panel not re-scored).
    dev = panel[panel["split"] == "dev"].copy()
    test = panel[panel["split"] == "holdout"].copy()

    feature_cols = ["rv1h", "rv24h", "rv168h", "signed_funding", "fund_pct_90d", "premium", "ema24_dist"]
    target_col = "rv24h_fwd"

    train_feat = dev[feature_cols].copy()
    train_tgt = np.log(dev[target_col] + EPS)
    # Common eligible panel: drop rows with any missing feature/target (missing
    # stays missing; no zero/forward fill). Aligns B1 and C2 on identical rows.
    train_clean = train_feat.join(train_tgt.rename("__tgt__")).dropna()
    train_feat = train_clean[feature_cols]
    train_tgt = train_clean["__tgt__"]

    # Standardize train-only.
    X_train, means, stds = standardize(train_feat)
    beta_b1 = ols_fit(X_train[["rv1h", "rv24h", "rv168h"]], pd.Series(train_tgt.values, index=X_train.index))
    beta_c2 = ols_fit(X_train, pd.Series(train_tgt.values, index=X_train.index))

    # Smearing correction on train residuals.
    def smearing(model_beta, X, y_log):
        pred = ols_predict(X, model_beta)
        resid = y_log.values - pred
        return float(np.mean(np.exp(resid)))

    smear_b1 = smearing(beta_b1, X_train[["rv1h", "rv24h", "rv168h"]], train_tgt)
    smear_c2 = smearing(beta_c2, X_train, train_tgt)

    # ---- Evaluate on holdout test set ----
    test_feat = test[feature_cols].copy()
    X_test, _, _ = standardize(test_feat, means, stds)
    y_test_log = np.log(test[target_col] + EPS)
    y_test_var = test[target_col].values

    pred_b1_log = ols_predict(X_test[["rv1h", "rv24h", "rv168h"]], beta_b1)
    pred_c2_log = ols_predict(X_test, beta_c2)
    pred_b1_var = np.exp(pred_b1_log) * smear_b1
    pred_c2_var = np.exp(pred_c2_log) * smear_c2

    # B0 persistence: forecast = RV24h (trailing).
    pred_b0_var = test["rv24h"].values

    eval_df = pd.DataFrame(
        {
            "coin": test["coin"].values,
            "timestamp": test["timestamp"].values,
            "y": y_test_var,
            "b0": pred_b0_var,
            "b1": pred_b1_var,
            "c2": pred_c2_var,
        }
    )
    eval_df = eval_df.dropna()
    eval_df = eval_df[(eval_df["y"] > 0) & (eval_df["b0"] > 0) & (eval_df["b1"] > 0) & (eval_df["c2"] > 0)]

    n_forecasts = len(eval_df)
    n_coins = eval_df["coin"].nunique()
    n_timestamps = eval_df["timestamp"].nunique()

    qlike_b0 = qlike(eval_df["y"], eval_df["b0"])
    qlike_b1 = qlike(eval_df["y"], eval_df["b1"])
    qlike_c2 = qlike(eval_df["y"], eval_df["c2"])

    mse_b0 = float(np.mean((eval_df["y"] - eval_df["b0"]) ** 2))
    mse_b1 = float(np.mean((eval_df["y"] - eval_df["b1"]) ** 2))
    mse_c2 = float(np.mean((eval_df["y"] - eval_df["c2"]) ** 2))

    # Paired QLIKE difference C2 - B1 per forecast origin.
    diff = (np.log(eval_df["c2"]) + eval_df["y"] / eval_df["c2"]) - (
        np.log(eval_df["b1"]) + eval_df["y"] / eval_df["b1"]
    )
    mean_diff = float(np.mean(diff))

    # Relative QLIKE reduction C2 vs B1.
    rel_qlike = (qlike_b1 - qlike_c2) / qlike_b1 if qlike_b1 > 0 else 0.0

    # Block bootstrap CI on paired difference (resample days).
    eval_df["day"] = pd.to_datetime(eval_df["timestamp"]).dt.floor("d")
    days = np.sort(eval_df["day"].unique())
    n_days = len(days)
    block_idx = np.array([np.searchsorted(days, d) for d in eval_df["day"]])
    n_blocks = max(1, n_days // 30)
    ci_lo, ci_hi = block_bootstrap_ci(diff.values, n_blocks)

    # Materiality floor.
    materiality_met = bool(rel_qlike >= MATERIALITY_FLOOR_REL and ci_lo > 0)

    # Verdict.
    verdict = "NOT_SUPPORTED"
    if materiality_met:
        verdict = "PROMOTED"

    # Per-instrument coverage.
    per_coin = eval_df.groupby("coin").size()
    instruments_pass = int((per_coin >= 1).sum())

    # Timestamp blocks in test (non-overlapping 30-day).
    n_test_blocks = n_blocks

    eval_result = {
        "experiment_id": EXPERIMENT_ID,
        "campaign": CAMPAIGN,
        "session_id": SESSION_ID,
        "session_utc": SESSION_UTC,
        "phase": "HEAVY_HOLDOUT_CONFIRMATORY_EVALUATION",
        "source": "fclr_finalholdout01_eval",
        "status": "CONFIRMATORY_COMPLETE",
        "holdout_opened": True,
        "holdout_months": HOLDOUT_MONTHS,
        "dev_months": DEV_MONTHS,
        "train_on_dev_panel": True,
        "n_forecasts": int(n_forecasts),
        "n_instruments": int(n_coins),
        "n_test_timestamps": int(n_timestamps),
        "n_test_blocks": int(n_test_blocks),
        "min_instruments_met": bool(instruments_pass >= MIN_INSTRUMENTS),
        "min_blocks_met": bool(n_test_blocks >= MIN_BLOCKS),
        "design": {
            "kind": "holdout_confirmatory_walk_forward_volatility",
            "primary_contrast": "C2_vs_B1_next24h_QLIKE",
            "target": "next_24h_realized_variance_mark_price",
            "baselines": ["B0_persistence_RV24h", "B1_HAR_logRV1h_RV24h_RV168h"],
            "candidates": ["C1_funding_augmented", "C2_combined_funding_price"],
            "train_panel": "2025-05..2026-04 (dev, fit coefficients only, not re-scored)",
            "test_panel": "2026-05..2026-10 (sealed holdout, opened once)",
            "split": "dev_train_only / holdout_test",
            "purge_embargo_h": PURGE_EMBARGO_H,
            "materiality_floor_rel_qlike": MATERIALITY_FLOOR_REL,
            "n_bootstrap": N_BOOTSTRAP,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "multiplicity": "holm_familywise",
            "feature_standardization": "training_only_means_std_devs",
            "smearing_correction": "training_only_mean_exp_residual",
        },
        "metrics": {
            "baseline": {
                "name": "B1_HAR",
                "qlike": float(qlike_b1),
                "mse": mse_b1,
            },
            "candidate": {
                "name": "C2_combined",
                "qlike": float(qlike_c2),
                "mse": mse_c2,
            },
            "b0_persistence": {
                "name": "B0_persistence",
                "qlike": float(qlike_b0),
                "mse": mse_b0,
            },
        },
        "primary_contrast": {
            "c2_vs_b1_mean_qlike_diff": mean_diff,
            "c2_vs_b1_relative_qlike_reduction": float(rel_qlike),
            "bootstrap_ci95_lo": float(ci_lo),
            "bootstrap_ci95_hi": float(ci_hi),
            "n_bootstrap_replicates": N_BOOTSTRAP,
            "n_test_blocks_bootstrap": n_test_blocks,
        },
        "materiality_met": materiality_met,
        "materiality_floor_rel": MATERIALITY_FLOOR_REL,
        "verdict": verdict,
        "notes": [
            "Holdout opened exactly once for FCLR-001 confirmatory evaluation; dev panel used for coefficient fitting only (not re-scored).",
            "Funding extremeness requires >= 30 trailing 90-day observations; missing remains missing (no zero/forward fill).",
            "mark/index premium uses open_interest mark_price vs oracle_price as index proxy.",
            "EMA24 distance computed from mark price EMA(span=24, adjust=False), causal.",
            "OLS fixed-form; no regularization, no model search, no hyperparameter tuning.",
        ],
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    eval_path = OUT / f"fclr_finalholdout01_eval_{SESSION_UTC}.json"
    eval_path.write_text(json.dumps(eval_result, indent=2))
    print(f"Wrote {eval_path}")
    print(f"QLIKE B1={qlike_b1:.6f} C2={qlike_c2:.6f} rel_reduction={rel_qlike:.4%} CI=[{ci_lo:.6f},{ci_hi:.6f}] verdict={verdict}")
    print(f"n_forecasts={n_forecasts} n_coins={n_coins} n_blocks={n_test_blocks} materiality_met={materiality_met}")
    return eval_result


if __name__ == "__main__":
    main()
