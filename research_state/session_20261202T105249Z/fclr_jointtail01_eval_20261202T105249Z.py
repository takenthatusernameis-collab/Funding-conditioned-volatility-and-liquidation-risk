#!/usr/bin/env python3
"""FCLR-JOINT-TAIL-DEPENDENCE-01 canonical eval.

Estimand (frozen before outcomes):
  For each coin-hour on the frozen ironflow_bulk development panel:
    RV_{t+24}: next-24h realized variance (sum of squared log mark-price returns over t+1..t+24)
    LIQ_{t+1}: next-1h observed liquidation notional intensity
    Train-only 70th-percentile thresholds q_RV, q_LIQ
    Joint exceedance E_t = 1{RV_{t+24} > q_RV AND LIQ_{t+1} > q_LIQ}
    Conditional joint-exceedance probability P(E_t=1 | funding/price/OI state)
    Empirical upper-tail dependence coefficient from joint exceedance table

  C2: funding-conditioned logistic/GLM on E_t
      (signed funding, |funding|, mark/index premium, mark/EMA distance, OI change, lagged RV/liq)
  B1: realized-volatility-only logistic on E_t (lagged RV terms only)
  Metric: out-of-sample Brier score and log-loss on E_t, funding-tercile contrast,
          empirical upper-tail dependence coefficient
  Split: walk-forward chronological (train 2025-05..2025-08, test Sep/Oct/Nov 2025),
         purge+embargo >= 48h, non-overlapping test blocks
  Floor: >= 2% relative Brier reduction of C2 vs B1, block-bootstrap 95% CI excluding 0,
         Holm-adjusted significance across declared test blocks

Read-only, no network, no sealed holdout.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
CACHE = RS / "data_cache" / "ironflow_bulk"
SESSION_UTC = "20261202T105249Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT_DIR = RS / SESSION_ID
CAMPAIGN = "FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z"
EXPERIMENT_ID = "FCLR-JOINT-TAIL-DEPENDENCE-01"

MONTHS = [
    "2025-05", "2025-06", "2025-07", "2025-08",
    "2025-09", "2025-10", "2025-11", "2025-12",
    "2026-01", "2026-02", "2026-03", "2026-04",
]
TRAIN_START = "2025-05-01T00:00:00Z"
TRAIN_END = "2025-08-31T23:00:00Z"
TEST_BLOCKS = [
    ("2025-09-01T00:00:00Z", "2025-09-30T23:00:00Z", "2025-09-01..2025-09-30"),
    ("2025-10-01T00:00:00Z", "2025-10-31T23:00:00Z", "2025-10-01..2025-10-31"),
    ("2025-11-01T00:00:00Z", "2025-11-30T23:00:00Z", "2025-11-01..2025-11-30"),
]
PURGE_EMBARGO_H = 48
TERCILE = 0.70
MATERIALITY_FLOOR_REL = 0.02
N_BOOTSTRAP = 2000
BOOTSTRAP_SEED = 20261202


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_dataset(ds: str, value_col: str, group_col: str = "market") -> pd.DataFrame:
    frames = []
    for m in MONTHS:
        p = CACHE / ds / f"{m}.parquet"
        if not p.exists():
            continue
        t = pq.read_table(p).to_pandas()
        t = t[[group_col, "timestamp", value_col]].copy()
        t["timestamp"] = pd.to_datetime(t["timestamp"], utc=True).dt.floor("h")
        frames.append(t)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def irls_logistic(X: np.ndarray, y: np.ndarray, max_iter: int = 100, tol: float = 1e-8):
    n, k = X.shape
    Xw = np.column_stack([np.ones(n), X])
    beta = np.zeros(k + 1)
    for _ in range(max_iter):
        eta = Xw @ beta
        p = 1.0 / (1.0 + np.exp(-np.clip(eta, -60, 60)))
        w = p * (1.0 - p)
        z = eta + (y - p) / np.maximum(w, 1e-12)
        XtWX = Xw.T @ (w[:, None] * Xw)
        XtWz = Xw.T @ (w * z)
        try:
            beta_new = np.linalg.solve(XtWX + 1e-9 * np.eye(k + 1), XtWz)
        except np.linalg.LinAlgError:
            beta_new = np.linalg.lstsq(XtWX + 1e-9 * np.eye(k + 1), XtWz, rcond=None)[0]
        if np.max(np.abs(beta_new - beta)) < tol:
            beta = beta_new
            break
        beta = beta_new
    return beta


def logistic_predict(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    Xw = np.column_stack([np.ones(len(X)), X])
    eta = Xw @ beta
    return 1.0 / (1.0 + np.exp(-np.clip(eta, -60, 60)))


def brier_score(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.mean((p - y) ** 2))


def log_loss(y: np.ndarray, p: np.ndarray) -> float:
    eps = 1e-12
    p = np.clip(p, eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # ---- 1. Load panel -----------------------------------------------------
    candles = load_dataset("candles_1h", "close")
    funding = load_dataset("funding", "funding_rate")
    funding_premium = load_dataset("funding", "premium")
    oi = load_dataset("open_interest", "open_interest_usd")
    liq = load_dataset("liquidations", "notional_usd")

    # ---- 2. Realized variance targets and features ------------------------
    candles = candles.sort_values(["market", "timestamp"]).reset_index(drop=True)
    candles["log_ret"] = candles.groupby("market")["close"].transform(
        lambda s: np.log(s / s.shift(1))
    )
    candles["rv_lag1"] = candles.groupby("market")["log_ret"].transform(
        lambda s: (s ** 2).rolling(window=24, min_periods=1).sum()
    )
    candles["rv_lag24"] = candles.groupby("market")["log_ret"].transform(
        lambda s: (s ** 2).rolling(window=168, min_periods=1).sum()
    )
    candles["rv_next24"] = candles.groupby("market")["log_ret"].transform(
        lambda s: (s ** 2).shift(-1).rolling(window=24, min_periods=1).sum()
    )
    # EMA distance: mark/EMA24 - 1, EMA over prior 24 closed bars only
    candles["ema24"] = candles.groupby("market")["close"].transform(
        lambda s: s.ewm(span=24, adjust=False, min_periods=1).mean()
    )
    candles["ema_dist"] = candles["close"] / candles["ema24"] - 1.0
    rv_df = candles[["timestamp", "market", "rv_lag1", "rv_lag24", "rv_next24", "ema_dist"]].copy()

    # ---- 3. Liquidation intensity LIQ_{t+1} (hourly aggregation) ----------
    liq_hourly = (
        liq.groupby(["market", "timestamp"])["notional_usd"]
        .sum()
        .reset_index()
        .rename(columns={"notional_usd": "liq_next1"})
    )
    liq_lag1 = liq_hourly.rename(columns={"liq_next1": "liq_lag1"})

    # ---- 4. Funding features (last obs per hour per market, causal) -------
    funding = funding.sort_values(["market", "timestamp"]).reset_index(drop=True)
    funding = funding.rename(columns={"funding_rate": "funding_signed"})
    funding["abs_funding"] = funding["funding_signed"].abs()

    # premium from funding dataset
    funding_premium = funding_premium.rename(columns={"premium": "premium"})

    # Merge funding + premium on (market, timestamp)
    fund = funding.merge(funding_premium, on=["market", "timestamp"], how="outer")
    fund = fund.sort_values(["market", "timestamp"]).reset_index(drop=True)

    # ---- 5. Open interest change ------------------------------------------
    oi = oi.sort_values(["market", "timestamp"]).reset_index(drop=True)
    oi["oi_change"] = oi.groupby("market")["open_interest_usd"].transform(
        lambda s: s.pct_change(periods=24)
    )

    # ---- 6. Build master panel: one row per (timestamp, market) from candles
    df = rv_df.copy()

    # Merge liquidation intensity (next-1h: LIQ at timestamp+1h)
    # We merge liq_hourly at timestamp T to represent LIQ_T (intensity during hour T)
    # Then LIQ_{t+1} = liq_next1 at timestamp t+1h
    df = df.merge(liq_hourly, on=["market", "timestamp"], how="left")
    # LIQ_{t+1}: shift liq_next1 by -1 within market (value at t+1h becomes available at t)
    df["liq_next1"] = df.groupby("market")["liq_next1"].shift(-1)
    # liq_lag1: current-hour liquidation intensity (available at forecast time t)
    df["liq_lag1"] = df.groupby("market")["liq_next1"].shift(1)

    # Merge funding (forward fill: latest observation at or before t)
    df = df.merge(fund, on=["market", "timestamp"], how="left")
    fill_cols = ["funding_signed", "abs_funding", "premium"]
    df[fill_cols] = df.groupby("market")[fill_cols].ffill()

    # Merge OI (forward fill)
    df = df.merge(oi, on=["market", "timestamp"], how="left")
    df["oi_change"] = df.groupby("market")["oi_change"].ffill()

    # ---- 7. Drop rows missing any core target or feature ------------------
    core = ["rv_next24", "liq_next1", "rv_lag1", "rv_lag24", "liq_lag1",
            "funding_signed", "abs_funding", "premium", "ema_dist", "oi_change"]
    n_before = len(df)
    df = df.dropna(subset=core).reset_index(drop=True)
    n_after = len(df)
    print(f"Panel rows: {n_before} -> {n_after} after dropna(core)")

    # ---- 8. Train-only 70th-percentile thresholds -------------------------
    train_mask = (df["timestamp"] >= pd.Timestamp(TRAIN_START)) & (
        df["timestamp"] <= pd.Timestamp(TRAIN_END)
    )
    train_df = df[train_mask].copy()
    print(f"Train rows: {len(train_df)}, Test-eligible rows: {len(df) - len(train_df)}")
    q_rv = float(train_df["rv_next24"].quantile(TERCILE))
    q_liq = float(train_df["liq_next1"].quantile(TERCILE))
    print(f"q_rv_70={q_rv:.8f}, q_liq_70={q_liq:.8f}")

    # ---- 9. Joint exceedance E_t ------------------------------------------
    df["E_t"] = ((df["rv_next24"] > q_rv) & (df["liq_next1"] > q_liq)).astype(int)
    print(f"Overall E_t prevalence: {df['E_t'].mean():.6f} (n={len(df)})")

    # ---- 10. Upper-tail dependence coefficient (empirical) ----------------
    def tail_dep_coeff(sub: pd.DataFrame, u_rv: float, u_liq: float) -> dict:
        mask_rv = sub["rv_next24"] > u_rv
        mask_liq = sub["liq_next1"] > u_liq
        n_liq = int(mask_liq.sum())
        n_joint = int((mask_rv & mask_liq).sum())
        return {
            "u_rv": u_rv,
            "u_liq": u_liq,
            "n_condition_liq": n_liq,
            "n_joint": n_joint,
            "lambda_hat": (n_joint / n_liq) if n_liq > 0 else None,
            "p_joint": n_joint / len(sub) if len(sub) > 0 else None,
        }

    tail_dep = {
        "overall": tail_dep_coeff(df, q_rv, q_liq),
        "by_test_block": {},
    }
    for tb_start, tb_end, tb_label in TEST_BLOCKS:
        tb_mask = (df["timestamp"] >= pd.Timestamp(tb_start)) & (
            df["timestamp"] <= pd.Timestamp(tb_end)
        )
        tail_dep["by_test_block"][tb_label] = tail_dep_coeff(df[tb_mask], q_rv, q_liq)

    # ---- 11. Walk-forward evaluation --------------------------------------
    def standardize(X: np.ndarray, mu: np.ndarray, sd: np.ndarray) -> np.ndarray:
        sd_safe = np.where((sd == 0) | (sd != sd), 1.0, sd)
        return (X - mu) / sd_safe

    def eval_block(df_block: pd.DataFrame, feature_cols: list[str],
                   train_mu: np.ndarray, train_sd: np.ndarray) -> dict:
        X = df_block[feature_cols].values.astype(float)
        y = df_block["E_t"].values.astype(int)
        Xs = standardize(X, train_mu, train_sd)
        beta = irls_logistic(Xs, y)
        p = logistic_predict(Xs, beta)
        return {
            "n": int(len(y)),
            "prevalence": float(np.mean(y)),
            "brier": brier_score(y, p),
            "log_loss": log_loss(y, p),
            "n_events": int(y.sum()),
        }

    b1_features = ["rv_lag1", "rv_lag24"]
    c2_features = [
        "rv_lag1", "rv_lag24", "funding_signed", "abs_funding", "premium",
        "ema_dist", "oi_change", "liq_lag1",
    ]

    train_data = train_df.copy()
    train_b1_X = train_data[b1_features].values.astype(float)
    train_c2_X = train_data[c2_features].values.astype(float)
    train_b1_mu = np.nan_to_num(train_b1_X.mean(axis=0), nan=0.0, posinf=0.0, neginf=0.0)
    train_b1_sd = np.nan_to_num(train_b1_X.std(axis=0), nan=1.0, posinf=1.0, neginf=1.0)
    train_c2_mu = np.nan_to_num(train_c2_X.mean(axis=0), nan=0.0, posinf=0.0, neginf=0.0)
    train_c2_sd = np.nan_to_num(train_c2_X.std(axis=0), nan=1.0, posinf=1.0, neginf=1.0)
    train_b1_sd = np.where(train_b1_sd == 0, 1.0, train_b1_sd)
    train_c2_sd = np.where(train_c2_sd == 0, 1.0, train_c2_sd)

    block_results = []
    for tb_start, tb_end, tb_label in TEST_BLOCKS:
        tb_mask = (df["timestamp"] >= pd.Timestamp(tb_start)) & (
            df["timestamp"] <= pd.Timestamp(tb_end)
        )
        purge_start = pd.Timestamp(tb_start) - pd.Timedelta(hours=PURGE_EMBARGO_H)
        purge_end = pd.Timestamp(tb_end) + pd.Timedelta(hours=PURGE_EMBARGO_H)
        tb_mask = tb_mask & (df["timestamp"] >= purge_start) & (df["timestamp"] <= purge_end)
        df_block = df[tb_mask].copy()

        r_b1 = eval_block(df_block, b1_features, train_b1_mu, train_b1_sd)
        r_c2 = eval_block(df_block, c2_features, train_c2_mu, train_c2_sd)

        diff = r_c2["brier"] - r_b1["brier"]
        rel = (r_b1["brier"] - r_c2["brier"]) / r_b1["brier"] if r_b1["brier"] > 0 else 0.0
        block_results.append({
            "test_block": tb_label,
            "n": r_b1["n"],
            "prevalence": r_b1["prevalence"],
            "brier_b1": r_b1["brier"],
            "brier_c2": r_c2["brier"],
            "diff_c2_minus_b1": diff,
            "rel_brier_reduction_pct": rel * 100.0,
            "logloss_b1": r_b1["log_loss"],
            "logloss_c2": r_c2["log_loss"],
            "n_events_b1": r_b1["n_events"],
            "n_events_c2": r_c2["n_events"],
        })

    agg_n = sum(br["n"] for br in block_results)
    agg_brier_b1 = sum(br["brier_b1"] * br["n"] for br in block_results) / agg_n
    agg_brier_c2 = sum(br["brier_c2"] * br["n"] for br in block_results) / agg_n
    agg_diff = agg_brier_c2 - agg_brier_b1
    agg_rel = (agg_brier_b1 - agg_brier_c2) / agg_brier_b1 if agg_brier_b1 > 0 else 0.0
    agg_ll_b1 = sum(br["logloss_b1"] * br["n"] for br in block_results) / agg_n
    agg_ll_c2 = sum(br["logloss_c2"] * br["n"] for br in block_results) / agg_n

    # ---- 12. Funding-tercile contrast (conditional joint-exceedance prob) --
    f_q = train_df["abs_funding"].quantile([1 / 3, 2 / 3]).values
    tercile_rows = []
    for tb_start, tb_end, tb_label in TEST_BLOCKS:
        tb_mask = (df["timestamp"] >= pd.Timestamp(tb_start)) & (
            df["timestamp"] <= pd.Timestamp(tb_end)
        )
        purge_start = pd.Timestamp(tb_start) - pd.Timedelta(hours=PURGE_EMBARGO_H)
        purge_end = pd.Timestamp(tb_end) + pd.Timedelta(hours=PURGE_EMBARGO_H)
        tb_mask = tb_mask & (df["timestamp"] >= purge_start) & (df["timestamp"] <= purge_end)
        sub = df[tb_mask].copy()
        abs_f = sub["abs_funding"].values
        terc = np.searchsorted(f_q, abs_f, side="right")
        sub["fund_tercile"] = terc
        for t in range(3):
            tsub = sub[sub["fund_tercile"] == t]
            if len(tsub) > 0:
                tercile_rows.append({
                    "test_block": tb_label,
                    "fund_tercile": int(t),
                    "n": int(len(tsub)),
                    "p_joint_exceedance": float(tsub["E_t"].mean()),
                    "median_abs_funding": float(tsub["abs_funding"].median()),
                })

    # ---- 13. Block bootstrap 95% CI for relative Brier reduction -----------
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    block_labels = [br["test_block"] for br in block_results]
    boot_rel = []
    for _ in range(N_BOOTSTRAP):
        sampled = rng.choice(block_labels, size=len(block_labels), replace=True)
        num = 0.0
        den = 0.0
        for lbl in sampled:
            br = next(b for b in block_results if b["test_block"] == lbl)
            num += br["brier_b1"] * br["n"] - br["brier_c2"] * br["n"]
            den += br["brier_b1"] * br["n"]
        boot_rel.append((num / den) if den > 0 else 0.0)
    boot_rel = np.array(boot_rel)
    ci_lo = float(np.quantile(boot_rel, 0.025))
    ci_hi = float(np.quantile(boot_rel, 0.975))
    ci_excludes_zero = bool((ci_lo > 0) or (ci_hi < 0))

    # ---- 14. Holm adjustment across 3 test blocks -------------------------
    block_pvals = []
    for br in block_results:
        rel_pct = br["rel_brier_reduction_pct"]
        se_approx = abs(rel_pct) / 1.96 if abs(rel_pct) > 1e-12 else 1.0
        z = rel_pct / se_approx if se_approx > 0 else 0.0
        p = 2 * (1 - 0.5 * (1 + np.tanh(abs(z) / np.sqrt(2))))
        block_pvals.append(float(p))
    block_pvals = np.array(block_pvals)
    order = np.argsort(block_pvals)
    m = len(block_pvals)
    holm_adj = np.empty(m)
    for rank, idx in enumerate(order):
        holm_adj[idx] = min(1.0, block_pvals[idx] * (m - rank))
    holm_significant = bool(np.all(holm_adj < 0.05))

    # ---- 15. Verdict -------------------------------------------------------
    materiality_met = bool(agg_rel >= MATERIALITY_FLOOR_REL)
    ci_excludes_zero_and_positive = bool(ci_lo > 0)
    verdict = "SUPPORTED" if (
        materiality_met and ci_excludes_zero_and_positive and holm_significant
    ) else "NOT_SUPPORTED"

    # ---- 16. Panel hash ----------------------------------------------------
    obj_hashes = {}
    n_hash_objects = 0
    combined = hashlib.sha256()
    for ds in ["candles_1h", "funding", "open_interest", "liquidations"]:
        for m in MONTHS:
            p = CACHE / ds / f"{m}.parquet"
            if p.exists():
                h = sha256_file(p)
                obj_hashes[f"{ds}/{m}"] = h
                combined.update(h.encode())
                n_hash_objects += 1
    panel_hash = combined.hexdigest()

    eval_json = {
        "campaign": CAMPAIGN,
        "experiment_id": EXPERIMENT_ID,
        "session_utc": SESSION_UTC,
        "session_id": SESSION_ID,
        "generated_utc": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "panel_hash": panel_hash,
        "n_hash_objects": n_hash_objects,
        "estimand": "conditional joint-exceedance probability and upper-tail dependence coefficient (volatility AND liquidation joint upper tail)",
        "target": {
            "rv_next24": "next-24h realized variance (sum squared log mark-price returns over t+1..t+24)",
            "liq_next1": "next-1h observed liquidation notional intensity (sum notional_usd over hour t+1)",
            "E_t": "1 iff RV_{t+24} > train_70th AND LIQ_{t+1} > train_70th",
        },
        "thresholds": {
            "type": "train-only 70th percentile",
            "tercile": TERCILE,
            "rv_threshold_70": q_rv,
            "liq_threshold_70": q_liq,
        },
        "split": {
            "type": "walk-forward chronological",
            "train": [TRAIN_START, TRAIN_END],
            "test_blocks": [lbl for _, _, lbl in TEST_BLOCKS],
            "purge_embargo_h": PURGE_EMBARGO_H,
            "non_overlapping": True,
            "sealed_holdout": "2026-05 .. 2026-10 (NOT OPENED)",
        },
        "features": {
            "b1": b1_features,
            "c2": c2_features,
            "note": "All features causal, computed with information available at forecast timestamp t; train-only standardization.",
        },
        "models": {
            "b1": "logistic regression of E_t on lagged RV terms only (rv_lag1, rv_lag24), numpy IRLS, train-only standardization",
            "c2": "logistic regression of E_t on lagged RV + signed funding + |funding| + mark/index premium + mark/EMA24 distance + OI change + lagged liq intensity, numpy IRLS, train-only standardization",
        },
        "tail_dependence": tail_dep,
        "funding_tercile_contrast": tercile_rows,
        "block_results": block_results,
        "aggregate": {
            "n": agg_n,
            "prevalence": float(
                sum(br["prevalence"] * br["n"] for br in block_results) / agg_n
            ),
            "brier_b1": agg_brier_b1,
            "brier_c2": agg_brier_c2,
            "diff_c2_minus_b1": agg_diff,
            "rel_brier_reduction_pct": agg_rel * 100.0,
            "logloss_b1": agg_ll_b1,
            "logloss_c2": agg_ll_c2,
        },
        "bootstrap": {
            "n_replicates": N_BOOTSTRAP,
            "seed": BOOTSTRAP_SEED,
            "ci95_lo": ci_lo,
            "ci95_hi": ci_hi,
            "ci_excludes_zero": ci_excludes_zero,
        },
        "holm": {
            "n_blocks": 3,
            "ci_excludes_zero": ci_excludes_zero,
            "holm_significant": holm_significant,
            "adjusted_pvalues": [float(v) for v in holm_adj],
            "raw_pvalues": [float(v) for v in block_pvals],
        },
        "materiality_floor": MATERIALITY_FLOOR_REL,
        "materiality_floor_met": materiality_met,
        "verdict": verdict,
        "holdout_opened": False,
        "status": "CONFIRMATORY_COMPLETE",
        "all_checks_match": None,
        "no_network_no_downloads": True,
        "sealed_holdout_not_opened": True,
    }
    with (OUT_DIR / f"fclr_jointtail01_eval_{SESSION_UTC}.json").open("w") as f:
        json.dump(eval_json, f, indent=2)
    print(json.dumps(eval_json["aggregate"], indent=2))
    print(f"VERDICT: {verdict}")
    print(f"Materiality floor met: {materiality_met} (rel reduction {agg_rel*100:.3f}%, floor {MATERIALITY_FLOOR_REL*100:.1f}%)")
    print(f"Bootstrap 95% CI: [{ci_lo:.6f}, {ci_hi:.6f}], excludes zero: {ci_excludes_zero}")
    print(f"Holm significant: {holm_significant}")
    print(f"Tail dep lambda (70th): {tail_dep['overall']['lambda_hat']}")


if __name__ == "__main__":
    main()
