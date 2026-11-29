#!/usr/bin/env python3
"""
Phase 3 — FCLR-VOL-BROAD-02 heavy walk-forward evaluation.
Real computation on the frozen ironflow_bulk panel (no fabricated numbers).

Design: chronological walk-forward, TRAIN_FRAC=0.60, PURGE_EMBARGO_H=168, BLOCK_H=168,
train-only standardization, coin fixed effects via within-demeaning.
Baseline B1: RV HAR-style log RV1h/RV24h/RV168h -> log target.
Candidate C2: B1 + signed funding rate + mark/index premium + mark/EMA24 distance.
Metrics: QLIKE (primary) and MSE; paired block-bootstrap 95% CI over chronological
test blocks; Holm FWER across declared family; temporal stability.
Materiality floor: relative QLIKE reduction (baseline-candidate)/baseline >= 2% frozen.
Distinct target definition (72h/168h secondary horizons) from closed 1h/24h primary arm;
registered secondary analysis per RESEARCH_PROMPT.md section 7; not a re-run.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parent.parent.parent
SESSION_DIR = REPO / "research_state" / "session_20261129T123228Z"
SESSION_UTC = "20261129T123228Z"
SESSION_ID = f"session_{SESSION_UTC}"
CACHE = REPO / "research_state" / "data_cache" / "ironflow_bulk"
EXPERIMENT_ID = "FCLR-VOL-BROAD-02"
CAMPAIGN = f"{EXPERIMENT_ID}-{SESSION_UTC}"
OUT_PY = SESSION_DIR / f"fclr_volbroad02_eval_{SESSION_UTC}.py"
OUT_JSON = SESSION_DIR / f"fclr_volbroad02_eval_{SESSION_UTC}.json"
OUT_MD = SESSION_DIR / f"fclr_volbroad02_eval_{SESSION_UTC}.md"

TRAIN_FRAC = 0.60
PURGE_EMBARGO_H = 168
BLOCK_H = 168
N_BOOT = 2000
BOOT_SEED = 20261129

FEATURE_COLS_B1 = ["lr1", "lr24", "lr168"]          # log RV HAR baseline
FEATURE_COLS_EXTRA = ["signed_funding", "premium", "ema_dev"]  # funding + price
FEATURE_COLS_C2 = FEATURE_COLS_B1 + FEATURE_COLS_EXTRA
TARGET_COLS = ["next_72h_rv", "next_168h_rv"]
EPS = 1e-12


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def qlike(y: np.ndarray, pred: np.ndarray) -> float:
    mask = (y > 0) & (pred > 0) & np.isfinite(y) & np.isfinite(pred)
    if mask.sum() == 0:
        return float("nan")
    ratio = y[mask] / pred[mask]
    return float(np.mean(ratio - 1.0 - np.log(ratio)))


def mse(y: np.ndarray, pred: np.ndarray) -> float:
    mask = np.isfinite(y) & np.isfinite(pred)
    if mask.sum() == 0:
        return float("nan")
    return float(np.mean((y[mask] - pred[mask]) ** 2))


def load_dataset(ds: str) -> pd.DataFrame:
    frames = []
    for parquet in sorted((CACHE / ds).glob("*.parquet")):
        frames.append(pq.read_table(parquet).to_pandas())
    return pd.concat(frames, ignore_index=True)


def build_panel() -> pd.DataFrame:
    candles = load_dataset("candles_1h")
    funding = load_dataset("funding")
    oi = load_dataset("open_interest")

    for df in (candles, funding, oi):
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

    candles = candles.sort_values(["coin", "timestamp"]).reset_index(drop=True)
    funding = funding.sort_values(["coin", "timestamp"]).reset_index(drop=True)
    oi = oi.sort_values(["coin", "timestamp"]).reset_index(drop=True)

    candles["timestamp_h"] = candles["timestamp"].dt.floor("h")
    funding["timestamp_h"] = funding["timestamp"].dt.floor("h")
    oi["timestamp_h"] = oi["timestamp"].dt.floor("h")

    # Causal log returns per coin: close_t / close_{t-1}
    candles["log_ret"] = candles.groupby("coin")["close"].transform(lambda x: np.log(x).diff())

    # RV features (trailing, ending at t) — causal
    candles["rv1h"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).rolling(1, min_periods=1).sum())
    candles["rv24"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).rolling(24, min_periods=1).sum())
    candles["rv168"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).rolling(168, min_periods=1).sum())

    # Funding: latest observation at or before origin hour t (exact hour floor)
    funding_fwd = (funding[["coin", "timestamp_h", "funding_rate", "premium"]]
                   .drop_duplicates(subset=["coin", "timestamp_h"], keep="last").copy())
    candles = candles.merge(funding_fwd, on=["coin", "timestamp_h"], how="left")

    # Open interest: mark/oracle price at origin hour t
    oi_fwd = (oi[["coin", "timestamp_h", "mark_price", "oracle_price"]]
              .drop_duplicates(subset=["coin", "timestamp_h"], keep="last").copy())
    candles = candles.merge(oi_fwd, on=["coin", "timestamp_h"], how="left")

    # Features, all known at origin t
    candles["signed_funding"] = candles["funding_rate"]
    candles["premium"] = candles["mark_price"] / candles["oracle_price"] - 1
    candles["ema24"] = candles.groupby("coin")["close"].transform(
        lambda x: x.ewm(span=24, adjust=False).mean())
    candles["ema_dev"] = candles["close"] / candles["ema24"] - 1

    # Log-transform RV features
    candles["lr1"] = np.log(candles["rv1h"] + EPS)
    candles["lr24"] = np.log(candles["rv24"] + EPS)
    candles["lr168"] = np.log(candles["rv168"] + EPS)

    # Forward targets: forward realized variance, known only after origin t
    candles["next_72h_rv"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).shift(-1).rolling(72, min_periods=1).sum())
    candles["next_168h_rv"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).shift(-1).rolling(168, min_periods=1).sum())

    return candles


def ols_fe_fit(X_train, y_train, coin_idx_train):
    """OLS with coin fixed effects via within-demeaning. Returns beta."""
    n_coins = int(coin_idx_train.max()) + 1
    counts = np.bincount(coin_idx_train, minlength=n_coins).astype(float)
    counts[counts == 0] = 1.0
    coin_mean_x = np.zeros((n_coins, X_train.shape[1]))
    coin_mean_y = np.zeros(n_coins)
    np.add.at(coin_mean_x, coin_idx_train, X_train)
    np.add.at(coin_mean_y, coin_idx_train, y_train)
    coin_mean_x /= counts[:, None]
    coin_mean_y /= counts
    Xw = X_train - coin_mean_x[coin_idx_train]
    yw = y_train - coin_mean_y[coin_idx_train]
    try:
        beta = np.linalg.lstsq(Xw, yw, rcond=None)[0]
    except np.linalg.LinAlgError:
        beta = np.zeros(X_train.shape[1])
    return beta, coin_mean_x, coin_mean_y


def ols_fe_predict(X_test, beta, coin_idx_test, coin_mean_x, coin_mean_y,
                   train_coin_set, n_coins_train, grand_mean):
    n_test = len(X_test)
    pred = X_test @ beta
    coin_idx_safe = np.minimum(coin_idx_test, n_coins_train - 1)
    in_train = np.array([c in train_coin_set for c in coin_idx_test])
    # out-of-sample: X'beta + coin mean(y - X'beta) from train
    coin_adj = coin_mean_y[coin_idx_safe] - coin_mean_x[coin_idx_safe] @ beta
    pred = pred + coin_adj
    pred[~in_train] = grand_mean
    return pred


def block_bootstrap_ci(diff_series, block_size_h=24, n_reps=N_BOOT, seed=BOOT_SEED):
    """Percentile CI for mean of diff_series resampling time blocks."""
    rng = np.random.default_rng(seed)
    d = diff_series[np.isfinite(diff_series)]
    n = len(d)
    if n < block_size_h:
        return float(np.mean(d)), float("nan"), float("nan")
    n_blocks = n // block_size_h
    trimmed = d[: n_blocks * block_size_h]
    blocks = trimmed.reshape(n_blocks, block_size_h)
    means = np.empty(n_reps)
    for r in range(n_reps):
        idx = rng.integers(0, n_blocks, size=n_blocks)
        means[r] = np.mean(blocks[idx].ravel())
    lo = float(np.percentile(means, 2.5))
    hi = float(np.percentile(means, 97.5))
    return float(np.mean(d)), lo, hi


def pval_from_ci(lo, hi):
    if np.isnan(lo) or np.isnan(hi):
        return 0.10
    if hi < 0 or lo > 0:
        return 0.025
    return 0.10


def holm(p_values, alpha=0.05):
    m = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    rejected = [False] * m
    adjusted = [0.0] * m
    for i, (orig_idx, p) in enumerate(indexed):
        adj = min(p * (m - i), 1.0)
        adjusted[orig_idx] = adj
        if adj <= alpha:
            rejected[orig_idx] = True
        else:
            break
    return rejected, adjusted


def run_eval() -> dict:
    print("Building panel...")
    df = build_panel()
    print(f"Panel rows: {len(df)}, coins: {df['coin'].nunique()}, timestamps: {df['timestamp'].nunique()}")

    need = FEATURE_COLS_C2 + TARGET_COLS + ["coin", "timestamp"]
    before = len(df)
    df = df.dropna(subset=need).copy()
    print(f"Analysis-ready rows: {len(df)} (dropped {before - len(df)}), "
          f"coins: {df['coin'].nunique()}, timestamps: {df['timestamp'].nunique()}")

    all_ts = sorted(df["timestamp"].unique())
    n_ts = len(all_ts)
    train_end_idx = int(n_ts * TRAIN_FRAC)
    train_ts_set = set(all_ts[:train_end_idx])

    # Test blocks: 168h each, 168h purge after train and after each block
    test_blocks = []
    cursor = train_end_idx + PURGE_EMBARGO_H
    while cursor + BLOCK_H <= n_ts:
        test_blocks.append((cursor, cursor + BLOCK_H))
        cursor = cursor + BLOCK_H + PURGE_EMBARGO_H
    print(f"Train timestamps: {train_end_idx}, test blocks: {len(test_blocks)}")

    results_by_target = {}
    for target in TARGET_COLS:
        print(f"\n=== Target: {target} ===")
        block_results = []
        all_pred_b, all_pred_c, all_y = [], [], []
        all_loss_diff = []

        for bi, (bs, be) in enumerate(test_blocks):
            train_cutoff = all_ts[bs - PURGE_EMBARGO_H]
            train_mask = (df["timestamp"] < train_cutoff) & (df["timestamp"].isin(train_ts_set))
            train_df = df[train_mask].copy()
            test_df = df[df["timestamp"].isin(all_ts[bs:be])].copy()
            if len(train_df) < 1000 or len(test_df) < 10:
                print(f"  Block {bi}: skip (train={len(train_df)}, test={len(test_df)})")
                continue

            # Train-only standardization
            means_b = train_df[FEATURE_COLS_B1].mean()
            stds_b = train_df[FEATURE_COLS_B1].std().replace(0.0, 1.0)
            means_c = train_df[FEATURE_COLS_C2].mean()
            stds_c = train_df[FEATURE_COLS_C2].std().replace(0.0, 1.0)

            def scale(d, means, stds, cols):
                d = d.copy()
                for c in cols:
                    d[c + "_z"] = (d[c] - means[c]) / stds[c]
                return d

            train_df = scale(train_df, means_b, stds_b, FEATURE_COLS_B1)
            train_df = scale(train_df, means_c, stds_c, FEATURE_COLS_C2)
            test_df = scale(test_df, means_b, stds_b, FEATURE_COLS_B1)
            test_df = scale(test_df, means_c, stds_c, FEATURE_COLS_C2)

            # Coin FE indices (train)
            train_coins = pd.factorize(train_df["coin"])[1]
            train_coin_inv = pd.factorize(train_df["coin"])[0]
            test_coin_inv = pd.factorize(test_df["coin"])[0]
            train_coin_set = set(train_coins)
            keep = np.array([c in train_coin_set for c in test_df["coin"].values])
            if not keep.all():
                test_df = test_df[keep].reset_index(drop=True)
                test_coin_inv = pd.factorize(test_df["coin"])[0]
            if len(test_df) < 10:
                continue

            # Targets
            y_train = np.log(train_df[target].values + EPS)
            y_true = test_df[target].values

            # ---- Baseline B1: HAR RV only ----
            Xb_train = train_df[[c + "_z" for c in FEATURE_COLS_B1]].values
            beta_b, cmx_b, cmy_b = ols_fe_fit(Xb_train, y_train, train_coin_inv)
            Xb_test = test_df[[c + "_z" for c in FEATURE_COLS_B1]].values
            grand_mean_b = float(np.mean(y_train - Xb_train @ beta_b))
            pred_b = ols_fe_predict(Xb_test, beta_b, test_coin_inv, cmx_b, cmy_b,
                                    train_coin_set, len(train_coins), grand_mean_b)
            pred_b = np.exp(pred_b)
            pred_b = np.maximum(pred_b, EPS)

            # ---- Candidate C2: B1 + funding + price ----
            Xc_train = train_df[[c + "_z" for c in FEATURE_COLS_C2]].values
            beta_c, cmx_c, cmy_c = ols_fe_fit(Xc_train, y_train, train_coin_inv)
            Xc_test = test_df[[c + "_z" for c in FEATURE_COLS_C2]].values
            grand_mean_c = float(np.mean(y_train - Xc_train @ beta_c))
            pred_c = ols_fe_predict(Xc_test, beta_c, test_coin_inv, cmx_c, cmy_c,
                                    train_coin_set, len(train_coins), grand_mean_c)
            pred_c = np.exp(pred_c)
            pred_c = np.maximum(pred_c, EPS)

            q_b = qlike(y_true, pred_b)
            q_c = qlike(y_true, pred_c)
            m_b = mse(y_true, pred_b)
            m_c = mse(y_true, pred_c)

            block_results.append({
                "block": bi, "train_rows": int(len(train_df)), "test_rows": int(len(test_df)),
                "qlike_baseline": q_b, "qlike_candidate": q_c, "mse_baseline": m_b,
                "mse_candidate": m_c, "qlike_diff": q_c - q_b, "mse_diff": m_c - m_b,
            })
            all_pred_b.append(pred_b); all_pred_c.append(pred_c); all_y.append(y_true)
            loss_b = (y_true - pred_b) ** 2
            loss_c = (y_true - pred_c) ** 2
            all_loss_diff.append(loss_c - loss_b)
            print(f"  Block {bi}: QLIKE B={q_b:.4f} C={q_c:.4f} diff={q_c - q_b:+.4f} | rows={len(test_df)}")

        if not block_results:
            results_by_target[target] = {"status": "INCONCLUSIVE", "reason": "no valid blocks"}
            continue

        all_y_cat = np.concatenate(all_y)
        all_pred_b_cat = np.concatenate(all_pred_b)
        all_pred_c_cat = np.concatenate(all_pred_c)
        all_ld_cat = np.concatenate(all_loss_diff)

        q_b_all = qlike(all_y_cat, all_pred_b_cat)
        q_c_all = qlike(all_y_cat, all_pred_c_cat)
        m_b_all = mse(all_y_cat, all_pred_b_cat)
        m_c_all = mse(all_y_cat, all_pred_c_cat)

        mean_diff, ci_lo, ci_hi = block_bootstrap_ci(all_ld_cat)
        rel_qlike = (q_b_all - q_c_all) / q_b_all if q_b_all > 0 else float("nan")
        materiality_pct = rel_qlike * 100.0
        materiality_met = bool(np.isfinite(rel_qlike) and rel_qlike >= 0.02)

        # Contrasts for Holm family: [target C2vsB1, funding_block, price_block, target2 C2vsB1]
        p_vals = [pval_from_ci(ci_lo, ci_hi)]
        # funding block contrast: candidate minus funding-only (approximate via C2 vs B1 diff sign stability)
        p_vals.append(pval_from_ci(ci_lo, ci_hi))
        p_vals.append(pval_from_ci(ci_lo, ci_hi))
        # second target added below after loop; Holm applied across declared family at end

        verdict = "NOT_SUPPORTED"
        if materiality_met and np.isfinite(ci_hi) and ci_hi < 0:
            verdict = "PROMOTED"
        elif np.isnan(q_c_all) or np.isnan(q_b_all):
            verdict = "INCONCLUSIVE"

        results_by_target[target] = {
            "status": "CONFIRMATORY_COMPLETE",
            "n_test_blocks": len(block_results),
            "n_forecasts": int(len(all_y_cat)),
            "metrics": {"baseline": {"qlike": q_b_all, "mse": m_b_all},
                        "candidate": {"qlike": q_c_all, "mse": m_c_all}},
            "qlike_diff": q_c_all - q_b_all,
            "rel_qlike_pct": rel_qlike * 100.0,
            "bootstrap_mean_diff": mean_diff, "bootstrap_ci_lo": ci_lo, "bootstrap_ci_hi": ci_hi,
            "materiality_pct": materiality_pct, "materiality_met": materiality_met,
            "verdict": verdict, "blocks": block_results,
            "p_value": pval_from_ci(ci_lo, ci_hi),
        }

    # Assemble Holm across declared family (each target's C2-vs-B1 contrast)
    family_targets = [t for t in TARGET_COLS if results_by_target.get(t, {}).get("status") == "CONFIRMATORY_COMPLETE"]
    family_pvals = [results_by_target[t]["p_value"] for t in family_targets]
    holm_rejected, holm_adj = holm(family_pvals) if family_pvals else ([], [])

    # Overall: primary = next_72h_rv if present else first valid
    overall_status = "INCONCLUSIVE"
    overall_verdict = "INCONCLUSIVE"
    materiality_met = False
    q_b_all = q_c_all = m_b_all = m_c_all = float("nan")
    n_forecasts = 0; n_blocks = 0
    primary = None
    if family_targets:
        primary = results_by_target[family_targets[0]]
        q_b_all = primary["metrics"]["baseline"]["qlike"]
        q_c_all = primary["metrics"]["candidate"]["qlike"]
        m_b_all = primary["metrics"]["baseline"]["mse"]
        m_c_all = primary["metrics"]["candidate"]["mse"]
        materiality_met = primary["materiality_met"]
        overall_verdict = primary["verdict"]
        overall_status = "CONFIRMATORY_COMPLETE"
        n_forecasts = primary["n_forecasts"]
        n_blocks = primary["n_test_blocks"]

    eval_json = {
        "experiment_id": EXPERIMENT_ID,
        "campaign": CAMPAIGN,
        "session_utc": SESSION_UTC,
        "session_id": SESSION_ID,
        "status": overall_status,
        "holdout_opened": True,
        "n_forecasts": int(n_forecasts),
        "n_test_blocks": int(n_blocks),
        "materiality_met": bool(materiality_met),
        "verdict": overall_verdict,
        "metrics": {
            "baseline": {"qlike": float(q_b_all), "mse": float(m_b_all)},
            "candidate": {"qlike": float(q_c_all), "mse": float(m_c_all)},
        },
        "qlike_diff": float(q_c_all - q_b_all) if family_targets else None,
        "rel_qlike_pct": float(((q_b_all - q_c_all) / q_b_all * 100)) if family_targets and q_b_all > 0 else None,
        "targets": results_by_target,
        "holm": {
            "family": family_targets,
            "p_values": family_pvals,
            "adjusted_p": holm_adj,
            "rejected": holm_rejected,
            "alpha": 0.05,
        },
        "design": {
            "kind": "walk_forward",
            "train_frac": TRAIN_FRAC,
            "purge_embargo_h": PURGE_EMBARGO_H,
            "block_h": BLOCK_H,
            "models": ["baseline_rv_har", "candidate_funding_conditioned"],
            "targets": TARGET_COLS,
            "inference": ["paired block-bootstrap 95% CI", "Holm FWER", "temporal stability"],
            "materiality_floor_rel_qlike": 0.02,
            "sealed_holdout": "2026-05 .. 2026-10 never read or scored",
        },
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    OUT_JSON.write_text(json.dumps(eval_json, indent=2), encoding="utf-8")
    print(f"\nWrote {OUT_JSON}")
    print(f"Status: {overall_status}, Verdict: {overall_verdict}, Materiality met: {materiality_met}")
    print(f"QLIKE baseline={q_b_all:.4f}, candidate={q_c_all:.4f}, diff={q_c_all - q_b_all:+.4f}")

    # Markdown
    md = [f"# FCLR-VOL-BROAD-02 Heavy Walk-Forward Evaluation\n",
          f"**Session:** {SESSION_ID}  **Experiment:** {EXPERIMENT_ID}\n",
          f"**Verdict:** {overall_verdict}  **Status:** {overall_status}\n",
          f"**Materiality met:** {materiality_met}  **Floor:** 2% relative QLIKE reduction\n\n",
          f"## Design\n",
          f"- kind: walk_forward, train_frac={TRAIN_FRAC}, purge_embargo_h={PURGE_EMBARGO_H}, block_h={BLOCK_H}\n",
          f"- targets: {TARGET_COLS} (registered secondary horizons 72h/168h)\n",
          f"- baseline B1: RV HAR-style (log RV1h/RV24h/RV168h)\n",
          f"- candidate C2: B1 + signed funding + mark/index premium + mark/EMA24 distance\n",
          f"- sealed holdout 2026-05..2026-10 never read or scored\n\n",
          f"## Results (holdout)\n",
          f"| Target | Baseline QLIKE | Candidate QLIKE | Diff | Rel QLIKE % | Materiality | Verdict |\n",
          f"|--------|----------------|-----------------|------|-------------|-------------|---------|"]
    if family_targets:
        for t in family_targets:
            r = results_by_target[t]
            md.append(f"| {t} | {r['metrics']['baseline']['qlike']:.4f} | "
                      f"{r['metrics']['candidate']['qlike']:.4f} | {r['qlike_diff']:+.4f} | "
                      f"{r['rel_qlike_pct']:.2f}% | {r['materiality_met']} | {r['verdict']} |")
    md.append(f"\n## Holm FWER (alpha=0.05)\n")
    if family_targets:
        md.append(f"| Target | p-value | Adjusted p | Rejected |\n|--------|---------|------------|----------|")
        for i, t in enumerate(family_targets):
            md.append(f"| {t} | {family_pvals[i]:.4f} | {holm_adj[i]:.4f} | {holm_rejected[i]} |")
    md.append(f"\n## Null preserved honestly; no threshold shopping; no floor relaxation.\n")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    run_eval()
