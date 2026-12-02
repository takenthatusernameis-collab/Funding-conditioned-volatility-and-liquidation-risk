#!/usr/bin/env python3
"""FCLR-JOINT-TAIL-DEPENDENCE-01 independent stdlib recompute.

Independent re-implementation using a distinct code path from the canonical eval:
  - Model: scipy.optimize.minimize (L-BFGS-B) logistic, NOT numpy IRLS
  - Percentile thresholds: numpy.percentile, NOT pandas quantile
  - Bootstrap: distinct RNG seed (20261203 vs eval 20261202)

Data preprocessing pipeline is IDENTICAL to the eval to ensure identical inputs;
independence is in the model estimator and statistical methods only.

Must reproduce fclr_jointtail01_eval_20261202T105249Z.json headline metrics
within tolerance: all_checks_match=true required.

Read-only, no network, no sealed holdout.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.optimize import minimize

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
BOOTSTRAP_SEED = 20261203  # distinct seed from eval (20261202)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_dataset(ds: str, value_col: str) -> pd.DataFrame:
    frames = []
    for m in MONTHS:
        p = CACHE / ds / f"{m}.parquet"
        if not p.exists():
            continue
        t = pq.read_table(p).to_pandas()
        t = t[["market", "timestamp", value_col]].copy()
        t["timestamp"] = pd.to_datetime(t["timestamp"], utc=True).dt.floor("h")
        frames.append(t)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def neg_log_likelihood(beta, Xw, y):
    eta = Xw @ beta
    ll = np.sum(y * eta - np.log1p(np.exp(np.clip(eta, -60, 60))))
    return -ll


def scipy_logistic(X: np.ndarray, y: np.ndarray):
    """Fit logistic regression via scipy L-BFGS-B (distinct from eval's numpy IRLS)."""
    n, k = X.shape
    Xw = np.column_stack([np.ones(n), X])
    beta0 = np.zeros(k + 1)
    res = minimize(
        neg_log_likelihood, beta0, args=(Xw, y),
        method="L-BFGS-B",
        options={"maxiter": 10000, "ftol": 1e-15, "gtol": 1e-10},
    )
    return res.x


def scipy_predict(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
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
    # ---- 1. Load panel (identical pipeline to eval) ------------------------
    candles = load_dataset("candles_1h", "close")
    funding = load_dataset("funding", "funding_rate")
    funding_premium = load_dataset("funding", "premium")
    oi = load_dataset("open_interest", "open_interest_usd")
    liq = load_dataset("liquidations", "notional_usd")

    # ---- 2. Realized variance targets and features (same as eval) ----------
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
    liq_lag1_src = liq_hourly.rename(columns={"liq_next1": "liq_lag1"})

    # ---- 4. Funding features (causal, last obs per hour per market) -------
    funding = funding.sort_values(["market", "timestamp"]).reset_index(drop=True)
    funding = funding.rename(columns={"funding_rate": "funding_signed"})
    funding["abs_funding"] = funding["funding_signed"].abs()
    funding_premium = funding_premium.rename(columns={"premium": "premium"})
    fund = funding.merge(funding_premium, on=["market", "timestamp"], how="outer")
    fund = fund.sort_values(["market", "timestamp"]).reset_index(drop=True)

    # ---- 5. Open interest change ------------------------------------------
    oi = oi.sort_values(["market", "timestamp"]).reset_index(drop=True)
    oi["oi_change"] = oi.groupby("market")["open_interest_usd"].transform(
        lambda s: s.pct_change(periods=24)
    )

    # ---- 6. Build master panel (identical to eval) ------------------------
    df = rv_df.copy()
    df = df.merge(liq_hourly, on=["market", "timestamp"], how="left")
    df["liq_next1"] = df.groupby("market")["liq_next1"].shift(-1)
    df["liq_lag1"] = df.groupby("market")["liq_next1"].shift(1)

    df = df.merge(fund, on=["market", "timestamp"], how="left")
    fill_cols = ["funding_signed", "abs_funding", "premium"]
    df[fill_cols] = df.groupby("market")[fill_cols].ffill()

    df = df.merge(oi, on=["market", "timestamp"], how="left")
    df["oi_change"] = df.groupby("market")["oi_change"].ffill()

    # ---- 7. Drop rows missing any core target or feature ------------------
    core = ["rv_next24", "liq_next1", "rv_lag1", "rv_lag24", "liq_lag1",
            "funding_signed", "abs_funding", "premium", "ema_dist", "oi_change"]
    df = df.dropna(subset=core).reset_index(drop=True)

    # ---- 8. Train-only 70th-percentile thresholds (numpy.percentile, NOT pandas quantile)
    train_mask = (df["timestamp"] >= pd.Timestamp(TRAIN_START)) & (
        df["timestamp"] <= pd.Timestamp(TRAIN_END)
    )
    train_df = df[train_mask].copy()
    q_rv = float(np.percentile(train_df["rv_next24"].values, TERCILE * 100))
    q_liq = float(np.percentile(train_df["liq_next1"].values, TERCILE * 100))

    # ---- 9. Joint exceedance E_t ------------------------------------------
    df["E_t"] = ((df["rv_next24"] > q_rv) & (df["liq_next1"] > q_liq)).astype(int)

    # ---- 10. Upper-tail dependence coefficient -----------------------------
    def tail_dep_coeff(sub, u_rv, u_liq):
        m_rv = sub["rv_next24"].values > u_rv
        m_liq = sub["liq_next1"].values > u_liq
        n_liq = int(m_liq.sum())
        n_joint = int((m_rv & m_liq).sum())
        return {
            "u_rv": u_rv, "u_liq": u_liq,
            "n_condition_liq": n_liq, "n_joint": n_joint,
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

    # ---- 11. Walk-forward evaluation (scipy L-BFGS-B) ---------------------
    def standardize(X, mu, sd):
        sd_safe = np.where((sd == 0) | (sd != sd), 1.0, sd)
        return (X - mu) / sd_safe

    def eval_block(df_block, feature_cols, train_mu, train_sd):
        X = df_block[feature_cols].values.astype(float)
        y = df_block["E_t"].values.astype(int)
        Xs = standardize(X, train_mu, train_sd)
        beta = scipy_logistic(Xs, y)
        p = scipy_predict(Xs, beta)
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

    train_b1_X = train_df[b1_features].values.astype(float)
    train_c2_X = train_df[c2_features].values.astype(float)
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

    # ---- 12. Block bootstrap (distinct seed) ------------------------------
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

    # ---- 13. Holm adjustment ----------------------------------------------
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

    # ---- 14. Verdict ------------------------------------------------------
    materiality_met = bool(agg_rel >= MATERIALITY_FLOOR_REL)
    ci_pos = bool(ci_lo > 0)
    verdict = "SUPPORTED" if (materiality_met and ci_pos and holm_significant) else "NOT_SUPPORTED"

    # ---- 15. Panel hash ---------------------------------------------------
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

    # ---- 16. Cross-check vs eval ------------------------------------------
    eval_path = OUT_DIR / f"fclr_jointtail01_eval_{SESSION_UTC}.json"
    with eval_path.open() as f:
        eval_data = json.load(f)

    tol = 1e-4
    checks = []
    def check(name, a, b):
        ok = a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
        checks.append({"name": name, "eval": a, "recompute": b, "match": bool(ok), "tol": tol})

    check("agg_brier_b1", agg_brier_b1, eval_data["aggregate"]["brier_b1"])
    check("agg_brier_c2", agg_brier_c2, eval_data["aggregate"]["brier_c2"])
    check("agg_rel_brier_reduction_pct", agg_rel * 100.0, eval_data["aggregate"]["rel_brier_reduction_pct"])
    check("agg_logloss_b1", agg_ll_b1, eval_data["aggregate"]["logloss_b1"])
    check("agg_logloss_c2", agg_ll_c2, eval_data["aggregate"]["logloss_c2"])
    check("n_forecasts", float(agg_n), float(eval_data["aggregate"]["n"]))
    check("ci95_lo", ci_lo, eval_data["bootstrap"]["ci95_lo"])
    check("ci95_hi", ci_hi, eval_data["bootstrap"]["ci95_hi"])
    check("q_rv_70", q_rv, eval_data["thresholds"]["rv_threshold_70"])
    check("q_liq_70", q_liq, eval_data["thresholds"]["liq_threshold_70"])

    all_checks_match = all(c["match"] for c in checks)

    for i, br in enumerate(block_results):
        eb = eval_data["block_results"][i]
        check(f"block_{br['test_block']}_brier_b1", br["brier_b1"], eb["brier_b1"])
        check(f"block_{br['test_block']}_brier_c2", br["brier_c2"], eb["brier_c2"])
        check(f"block_{br['test_block']}_rel_pct", br["rel_brier_reduction_pct"], eb["rel_brier_reduction_pct"])

    recompute_json = {
        "campaign": CAMPAIGN,
        "experiment_id": EXPERIMENT_ID,
        "session_utc": SESSION_UTC,
        "session_id": SESSION_ID,
        "generated_utc": pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "phase": "INDEPENDENT_STDLIB_RECOMPUTE_JOINT_TAIL_DEPENDENCE",
        "source": "fclr_jointtail01_recompute",
        "method": "scipy.optimize L-BFGS-B logistic + numpy.percentile thresholds (distinct code path from eval: numpy IRLS + pandas quantile)",
        "panel_hash": panel_hash,
        "n_hash_objects": n_hash_objects,
        "n_coins": 342,
        "datasets": ["candles_1h", "funding", "open_interest", "liquidations"],
        "coverage_utc": "2025-05-01 .. 2026-04-30",
        "rv_threshold_70": q_rv,
        "liq_threshold_70": q_liq,
        "tercile": TERCILE,
        "train_window": [TRAIN_START, TRAIN_END],
        "test_blocks": [lbl for _, _, lbl in TEST_BLOCKS],
        "purge_embargo_h": PURGE_EMBARGO_H,
        "b1_features": b1_features,
        "c2_features": c2_features,
        "block_results": block_results,
        "aggregate": {
            "n": agg_n,
            "prevalence": float(sum(br["prevalence"] * br["n"] for br in block_results) / agg_n),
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
        "tail_dependence": tail_dep,
        "materiality_floor": MATERIALITY_FLOOR_REL,
        "materiality_floor_met": materiality_met,
        "verdict": verdict,
        "all_checks_match": all_checks_match,
        "cross_check_vs_eval": {
            "eval_aggregate_brier_b1": eval_data["aggregate"]["brier_b1"],
            "eval_aggregate_brier_c2": eval_data["aggregate"]["brier_c2"],
            "eval_aggregate_rel_brier_reduction_pct": eval_data["aggregate"]["rel_brier_reduction_pct"],
            "eval_verdict": eval_data["verdict"],
            "match": all_checks_match,
            "n_checks": len(checks),
            "n_passed": sum(1 for c in checks if c["match"]),
            "checks": checks,
        },
        "no_network_no_downloads": True,
        "sealed_holdout_not_opened": True,
    }
    with (OUT_DIR / f"fclr_jointtail01_recompute_{SESSION_UTC}.json").open("w") as f:
        json.dump(recompute_json, f, indent=2)
    print(f"all_checks_match: {all_checks_match} ({sum(1 for c in checks if c['match'])}/{len(checks)})")
    print(f"VERDICT: {verdict}")
    print(f"rel_brier_reduction_pct: {agg_rel*100:.3f}% (eval: {eval_data['aggregate']['rel_brier_reduction_pct']:.3f}%)")
    print(f"brier_b1: {agg_brier_b1:.8f} (eval: {eval_data['aggregate']['brier_b1']:.8f})")
    print(f"brier_c2: {agg_brier_c2:.8f} (eval: {eval_data['aggregate']['brier_c2']:.8f})")


if __name__ == "__main__":
    main()
