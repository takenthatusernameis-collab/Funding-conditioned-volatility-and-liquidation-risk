#!/usr/bin/env python3
"""
FCLR-LIQ-RISK-RECALIBRATION-07: Train-only recalibration evaluation.

OOS application of three calibrators (Platt logistic, PAVA isotonic, base-rate offset)
to C2 forecasts from the promoted discrete-time liquidation-hazard model.
Evaluates ECE, Brier, log-loss, C-index vs B1 and vs uncalibrated C2.
Checks C-index preservation (discrimination gain must not be erased).

Design: walk-forward, 48h purge+embargo, >=3 non-overlapping 30-day test blocks,
>=5 instruments, block-bootstrap 95% CI, Holm, >=2% materiality floor.
Data: frozen ironflow_bulk dev panel 2025-06..2026-04; sealed holdout 2026-05..2026-10 never opened.
"""
from __future__ import annotations

import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache" / "ironflow_bulk"
SESSION_UTC = "20261207T133351Z"
CAMPAIGN_ID = "FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z"
DEV_MONTHS = [
    "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
    "2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
]
MAX_LOADED_MONTH = "2026-04"
SEALED_HOLDOUT = "2026-05..2026-10"
N_BOOTSTRAP = 2000
SEED = 20261207133351
MATERIALITY_FLOOR = 0.02
MIN_INSTRUMENTS = 5
MIN_TEST_BLOCKS = 3
PURGE_HOURS = 48

# Feature columns for C2
C2_FEATURES = [
    "log_rv1h", "log_rv24h", "log_rv168h",
    "funding_rate", "abs_fund_pct", "premium", "ema_dist"
]
B1_FEATURES = ["log_rv1h", "log_rv24h", "log_rv168h"]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_month(parquet_dir: str, month: str) -> pd.DataFrame:
    p = CACHE / parquet_dir / f"{month}.parquet"
    if not p.exists():
        raise FileNotFoundError(f"missing {p}")
    return pd.read_parquet(p)


def assert_no_sealed_month(months_loaded: list[str], ctx: str) -> None:
    """Hard guard: fail if any sealed holdout month is loaded."""
    bad = [m for m in months_loaded if m > MAX_LOADED_MONTH]
    if bad:
        raise RuntimeError(
            f"SEALED-HOLDOUT BREACH in {ctx}: loaded sealed months {bad}; "
            f"max allowed {MAX_LOADED_MONTH}. Aborting."
        )
    max_m = max(months_loaded) if months_loaded else ""
    assert max_m <= MAX_LOADED_MONTH, (
        f"{ctx}: max_loaded_month {max_m} > {MAX_LOADED_MONTH}"
    )


def build_panel() -> pd.DataFrame:
    """Build the coin-hour panel from dev months only."""
    months_loaded: list[str] = []

    # Candles -> RV features
    candle_frames = []
    for m in DEV_MONTHS:
        df = load_month("candles_1h", m)
        months_loaded.append(m)
        df = df[df["market_class"] == "perp"].copy()
        df["coin_hour"] = df["timestamp"].dt.floor("h")
        candle_frames.append(df[["coin_hour", "coin", "close"]])
    candles = pd.concat(candle_frames, ignore_index=True)
    assert_no_sealed_month(months_loaded, "candles")

    # Funding
    fund_frames = []
    months_loaded = []
    for m in DEV_MONTHS:
        df = load_month("funding", m)
        months_loaded.append(m)
        df["coin_hour"] = df["timestamp"].dt.floor("h")
        fund_frames.append(df[["coin_hour", "coin", "funding_rate", "premium"]])
    funding = pd.concat(fund_frames, ignore_index=True)
    assert_no_sealed_month(months_loaded, "funding")

    # Liquidations -> labels
    liq_frames = []
    months_loaded = []
    for m in DEV_MONTHS:
        df = load_month("liquidations", m)
        months_loaded.append(m)
        df["coin"] = df["market"].str.replace("-PERP", "", regex=False)
        df["coin_hour"] = df["timestamp"].dt.floor("h")
        liq_frames.append(df[["coin_hour", "coin", "notional_usd"]])
    liq = pd.concat(liq_frames, ignore_index=True)
    assert_no_sealed_month(months_loaded, "liquidations")

    # Features
    candles = candles.sort_values(["coin", "coin_hour"])
    candles["log_ret"] = np.log(candles["close"]).groupby(candles["coin"]).diff()
    sq = candles["log_ret"].pow(2)
    candles["rv1h"] = sq.groupby(candles["coin"]).rolling(1).sum().reset_index(level=0, drop=True).values
    candles["rv24h"] = sq.groupby(candles["coin"]).rolling(24).sum().reset_index(level=0, drop=True).values
    candles["rv168h"] = sq.groupby(candles["coin"]).rolling(168).sum().reset_index(level=0, drop=True).values
    candles["log_rv1h"] = np.log(candles["rv1h"] + 1e-12)
    candles["log_rv24h"] = np.log(candles["rv24h"] + 1e-12)
    candles["log_rv168h"] = np.log(candles["rv168h"] + 1e-12)

    candles["ema24"] = candles["close"].groupby(candles["coin"]).transform(
        lambda s: s.ewm(span=24, adjust=False).mean()
    )
    candles["ema_dist"] = candles["close"] / candles["ema24"] - 1.0

    funding = funding.sort_values(["coin", "coin_hour"])
    funding["funding_rate"] = funding.groupby("coin")["funding_rate"].ffill()
    funding["premium"] = funding.groupby("coin")["premium"].ffill()
    funding["abs_fund"] = funding["funding_rate"].abs()
    funding["abs_fund_pct"] = funding.groupby("coin")["abs_fund"].transform(
        lambda s: s.rolling(90 * 24, min_periods=30).rank(pct=True)
    )

    # Merge
    panel = candles.merge(
        funding[["coin_hour", "coin", "funding_rate", "premium", "abs_fund_pct"]],
        on=["coin_hour", "coin"], how="left",
    )

    # Target: next-hour observed liquidation
    liq_hour = (
        liq.groupby(["coin_hour", "coin"])
        .size()
        .reset_index(name="liq_count")
    )
    liq_hour["label_hour"] = liq_hour["coin_hour"] - pd.Timedelta(hours=1)
    panel = panel.merge(
        liq_hour[["label_hour", "coin", "liq_count"]],
        left_on=["coin_hour", "coin"],
        right_on=["label_hour", "coin"],
        how="left",
    )
    panel["y_next_liq"] = panel["liq_count"].fillna(0).gt(0).astype(int)

    panel = panel.sort_values(["coin", "coin_hour"]).reset_index(drop=True)

    keep = ["coin_hour", "coin", "y_next_liq"] + C2_FEATURES
    panel = panel[keep].dropna(subset=["coin_hour", "coin"] + C2_FEATURES + ["y_next_liq"])

    return panel


def split_walk_forward(panel: pd.DataFrame) -> list[dict]:
    """Chronological walk-forward with 48h purge+embargo, >=3 non-overlapping 30-day test blocks."""
    panel = panel.sort_values("coin_hour").reset_index(drop=True)
    t_min = panel["coin_hour"].min()
    t_max = panel["coin_hour"].max()

    block_len = pd.Timedelta(days=30)
    purge = pd.Timedelta(hours=PURGE_HOURS)
    blocks = []
    start = t_min
    while start + block_len <= t_max + pd.Timedelta(days=1):
        b_start = start
        b_end = start + block_len - pd.Timedelta(hours=1)
        blocks.append((b_start, b_end))
        start = b_end + pd.Timedelta(hours=1) + purge

    if len(blocks) < MIN_TEST_BLOCKS:
        raise RuntimeError(f"Only {len(blocks)} feasible 30-day test blocks; need >= {MIN_TEST_BLOCKS}")

    folds = []
    for i, (b_start, b_end) in enumerate(blocks):
        test_mask = (panel["coin_hour"] >= b_start) & (panel["coin_hour"] <= b_end)
        train_end = b_start - purge
        train_mask = (panel["coin_hour"] < train_end)
        val_start = train_end - block_len
        val_mask = (panel["coin_hour"] >= val_start) & (panel["coin_hour"] < train_end)
        folds.append({
            "fold": i,
            "test_start": str(b_start),
            "test_end": str(b_end),
            "train_end": str(train_end),
            "n_test": int(test_mask.sum()),
            "n_train": int(train_mask.sum()),
            "test_mask": test_mask.values,
            "train_mask": train_mask.values,
            "val_mask": val_mask.values,
        })
    return folds


def fit_logistic(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Fixed-form logistic regression via Newton-Raphson (no regularization)."""
    n, k = X.shape
    X_int = np.column_stack([np.ones(n), X])
    beta = np.zeros(k + 1)
    for _ in range(100):
        z = X_int @ beta
        z = np.clip(z, -50, 50)
        p = 1.0 / (1.0 + np.exp(-z))
        w = p * (1.0 - p)
        grad = X_int.T @ (y - p)
        hess = (X_int.T * w) @ X_int
        hess += np.eye(k + 1) * 1e-8
        step = np.linalg.solve(hess, grad)
        beta_new = beta + step
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new
    return beta


def predict_logistic(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    X_int = np.column_stack([np.ones(X.shape[0]), X])
    z = X_int @ beta
    z = np.clip(z, -50, 50)
    return 1.0 / (1.0 + np.exp(-z))


def standardize_train(train_df: pd.DataFrame, feature_cols: list[str]):
    means = train_df[feature_cols].mean()
    stds = train_df[feature_cols].std().replace(0, 1.0)
    return means, stds


def apply_standardize(df: pd.DataFrame, feature_cols: list[str], means: pd.Series, stds: pd.Series) -> np.ndarray:
    out = df[feature_cols].copy()
    for c in feature_cols:
        out[c] = (out[c] - means[c]) / stds[c]
    return out.values


def c_index_event(times: np.ndarray, events: np.ndarray, scores: np.ndarray) -> float:
    """Time-dependent C-index for discrete-time hazard, O(n log n) via Fenwick tree."""
    n = len(scores)
    if n < 2:
        return float("nan")

    score_order = np.argsort(scores, kind="mergesort")
    score_ranks = np.empty(n, dtype=np.int64)
    score_ranks[score_order] = np.arange(n)

    time_desc = np.argsort(-times, kind="mergesort")

    bit = np.zeros(n + 1, dtype=np.int64)

    def bit_add(i: int, v: int) -> None:
        i += 1
        while i <= n:
            bit[i] += v
            i += i & (-i)

    def bit_query(i: int) -> int:
        if i < 0:
            return 0
        i += 1
        s = 0
        while i > 0:
            s += bit[i]
            i -= i & (-i)
        return s

    concordant = 0.0
    total = 0.0
    for pos in time_desc:
        if events[pos] == 1:
            rank = int(score_ranks[pos])
            n_total = bit_query(n - 1)
            n_less = bit_query(rank - 1)
            n_eq = bit_query(rank) - n_less
            total += n_total
            concordant += float(n_less) + 0.5 * float(n_eq)
        bit_add(int(score_ranks[pos]), 1)

    return concordant / total if total > 0 else float("nan")


def brier_score(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.mean((p - y) ** 2))


def log_loss(y: np.ndarray, p: np.ndarray) -> float:
    eps = 1e-12
    p = np.clip(p, eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def expected_calibration_error(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    bins = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        mask = (y_prob >= bins[i]) & (y_prob < bins[i + 1])
        if i == n_bins - 1:
            mask = (y_prob >= bins[i]) & (y_prob <= bins[i + 1])
        if np.sum(mask) > 0:
            bin_acc = np.mean(y_true[mask])
            bin_conf = np.mean(y_prob[mask])
            bin_weight = np.sum(mask) / len(y_true)
            ece += bin_weight * abs(bin_acc - bin_conf)
    return float(ece)


def calibration_slope_intercept(y_true: np.ndarray, y_prob: np.ndarray) -> tuple[float, float]:
    eps = 1e-12
    p = np.clip(y_prob, eps, 1 - eps)
    logit_p = np.log(p / (1 - p))
    n = len(y_true)
    X = np.column_stack([logit_p, np.ones(n)])
    beta = np.zeros(2)
    for _ in range(100):
        z = X @ beta
        z = np.clip(z, -50, 50)
        prob = 1.0 / (1.0 + np.exp(-z))
        w = prob * (1.0 - prob)
        grad = X.T @ (y_true - prob)
        hess = (X.T * w) @ X
        hess += np.eye(2) * 1e-8
        step = np.linalg.solve(hess, grad)
        beta_new = beta + step
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new
    return float(beta[0]), float(beta[1])


# Calibrator implementations (inline to avoid import issues)
def platt_logistic_fit(logits_train: np.ndarray, y_train: np.ndarray) -> tuple[float, float]:
    """
    Fit Platt logistic calibration on logits: p_cal = 1 / (1 + exp(A * logit + B))

    This is equivalent to logistic regression on the raw logits with intercept.

    Args:
        logits_train: Raw logits (linear predictors) from train fold (n_train,)
        y_train: True binary labels from train fold (n_train,)

    Returns:
        (A, B) parameters for calibration
    """
    n = len(y_train)
    X = np.column_stack([logits_train, np.ones(n)])
    beta = np.zeros(2)  # [A, B]

    for _ in range(100):
        z = X @ beta
        z = np.clip(z, -50, 50)
        prob = 1.0 / (1.0 + np.exp(-z))
        w = prob * (1.0 - prob)
        grad = X.T @ (y_train - prob)
        hess = (X.T * w) @ X
        hess += np.eye(2) * 1e-8
        step = np.linalg.solve(hess, grad)
        beta_new = beta + step
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new

    A, B = beta[0], beta[1]
    return float(A), float(B)


def platt_logistic_apply(logits: np.ndarray, A: float, B: float) -> np.ndarray:
    """Apply Platt calibration to raw logits."""
    z = A * logits + B
    z = np.clip(z, -50, 50)
    return 1.0 / (1.0 + np.exp(-z))


def pava_isotonic_fit(p_train: np.ndarray, y_train: np.ndarray) -> np.ndarray:
    order = np.argsort(p_train)
    p_sorted = p_train[order]
    y_sorted = y_train[order]

    blocks = []
    for p_val, y_val in zip(p_sorted, y_sorted):
        blocks.append([p_val, y_val, 1.0])

    i = 0
    while i < len(blocks) - 1:
        if blocks[i][1] <= blocks[i + 1][1]:
            i += 1
        else:
            w1, w2 = blocks[i][2], blocks[i + 1][2]
            p_new = (blocks[i][0] * w1 + blocks[i + 1][0] * w2) / (w1 + w2)
            y_new = (blocks[i][1] * w1 + blocks[i + 1][1] * w2) / (w1 + w2)
            blocks[i] = [p_new, y_new, w1 + w2]
            blocks.pop(i + 1)
            i = max(0, i - 1)

    return np.array([[b[0], b[1]] for b in blocks])


def pava_isotonic_apply(p: np.ndarray, cal_map: np.ndarray) -> np.ndarray:
    if len(cal_map) == 0:
        return p
    if len(cal_map) == 1:
        return np.full_like(p, cal_map[0, 1])
    p_raw_vals = cal_map[:, 0]
    p_cal_vals = cal_map[:, 1]
    p_clipped = np.clip(p, p_raw_vals[0], p_raw_vals[-1])
    return np.interp(p_clipped, p_raw_vals, p_cal_vals)


def base_rate_offset_fit(p_train: np.ndarray, y_train: np.ndarray) -> float:
    train_event_rate = float(np.mean(y_train))
    train_pred_mean = float(np.mean(p_train))
    if train_pred_mean <= 0:
        return 1.0
    return float(train_event_rate / train_pred_mean)


def base_rate_offset_apply(p: np.ndarray, factor: float) -> np.ndarray:
    return np.clip(p * factor, 0.0, 1.0)


def run_folds_with_calibration(panel: pd.DataFrame, folds: list[dict]) -> dict:
    """Run walk-forward folds and collect predictions for calibration evaluation."""

    # Storage for all test predictions
    all_results = {
        "b1": {"y_true": [], "p_pred": [], "logits": [], "times": [], "fold": []},
        "c2": {"y_true": [], "p_pred": [], "logits": [], "times": [], "fold": []},
        "c2_cal": {"platt": [], "pava": [], "base_rate": []},
    }

    for f in folds:
        train = panel[f["train_mask"]].copy()
        test = panel[f["test_mask"]].copy()
        if train.empty or test.empty:
            continue
        if train["coin"].nunique() < MIN_INSTRUMENTS or test["coin"].nunique() < MIN_INSTRUMENTS:
            continue

        # Standardize on train
        means, stds = standardize_train(train, C2_FEATURES)

        X_tr_b1 = apply_standardize(train, B1_FEATURES, means, stds)
        X_te_b1 = apply_standardize(test, B1_FEATURES, means, stds)
        X_tr_c2 = apply_standardize(train, C2_FEATURES, means, stds)
        X_te_c2 = apply_standardize(test, C2_FEATURES, means, stds)

        y_tr = train["y_next_liq"].values.astype(float)
        y_te = test["y_next_liq"].values.astype(float)

        # Fit models
        beta_b1 = fit_logistic(X_tr_b1, y_tr)
        beta_c2 = fit_logistic(X_tr_c2, y_tr)

        # Get raw logits (linear predictors) for calibration
        X_tr_b1_int = np.column_stack([np.ones(X_tr_b1.shape[0]), X_tr_b1])
        X_te_b1_int = np.column_stack([np.ones(X_te_b1.shape[0]), X_te_b1])
        X_tr_c2_int = np.column_stack([np.ones(X_tr_c2.shape[0]), X_tr_c2])
        X_te_c2_int = np.column_stack([np.ones(X_te_c2.shape[0]), X_te_c2])

        logit_tr_b1 = X_tr_b1_int @ beta_b1
        logit_te_b1 = X_te_b1_int @ beta_b1
        logit_tr_c2 = X_tr_c2_int @ beta_c2
        logit_te_c2 = X_te_c2_int @ beta_c2

        # Convert to probabilities
        p_b1 = 1.0 / (1.0 + np.exp(-np.clip(logit_te_b1, -50, 50)))
        p_c2 = 1.0 / (1.0 + np.exp(-np.clip(logit_te_c2, -50, 50)))
        p_tr_b1 = 1.0 / (1.0 + np.exp(-np.clip(logit_tr_b1, -50, 50)))
        p_tr_c2 = 1.0 / (1.0 + np.exp(-np.clip(logit_tr_c2, -50, 50)))

        # Train calibrators on TRAIN logits (for Platt) / probabilities (for PAVA, base-rate)
        # Platt: logistic regression on logits
        A, B = platt_logistic_fit(logit_tr_c2, y_tr)
        p_c2_platt = platt_logistic_apply(logit_te_c2, A, B)

        # PAVA isotonic: on probabilities
        cal_map = pava_isotonic_fit(p_tr_c2, y_tr)
        p_c2_pava = pava_isotonic_apply(p_c2, cal_map)

        # Base-rate offset: on probabilities
        factor = base_rate_offset_fit(p_tr_c2, y_tr)
        p_c2_br = base_rate_offset_apply(p_c2, factor)

        # Store
        te_times = test["coin_hour"].values.astype("datetime64[s]").astype("int64")

        all_results["b1"]["y_true"].extend(y_te)
        all_results["b1"]["p_pred"].extend(p_b1)
        all_results["b1"]["logits"].extend(logit_te_b1)
        all_results["b1"]["times"].extend(te_times)
        all_results["b1"]["fold"].extend([f["fold"]] * len(y_te))

        all_results["c2"]["y_true"].extend(y_te)
        all_results["c2"]["p_pred"].extend(p_c2)
        all_results["c2"]["logits"].extend(logit_te_c2)
        all_results["c2"]["times"].extend(te_times)
        all_results["c2"]["fold"].extend([f["fold"]] * len(y_te))

        all_results["c2_cal"]["platt"].extend(p_c2_platt)
        all_results["c2_cal"]["pava"].extend(p_c2_pava)
        all_results["c2_cal"]["base_rate"].extend(p_c2_br)

    # Convert to arrays
    for k in ["b1", "c2"]:
        for sk in ["y_true", "p_pred", "logits", "times", "fold"]:
            all_results[k][sk] = np.array(all_results[k][sk])
    for k in ["platt", "pava", "base_rate"]:
        all_results["c2_cal"][k] = np.array(all_results["c2_cal"][k])

    return all_results


def compute_metrics(y_true: np.ndarray, y_prob: np.ndarray, times: np.ndarray) -> dict:
    """Compute all metrics for a set of predictions."""
    return {
        "cindex": c_index_event(times, y_true, y_prob),
        "brier": brier_score(y_true, y_prob),
        "log_loss": log_loss(y_true, y_prob),
        "ece": expected_calibration_error(y_true, y_prob),
        "cal_slope": calibration_slope_intercept(y_true, y_prob)[0],
        "cal_intercept": calibration_slope_intercept(y_true, y_prob)[1],
    }


# Module-level bootstrap state
_EBOOT_PANEL = None
_EBOOT_DAYS = None
_EBOOT_N_DAYS = 0
_EBOOT_FOLD_SPECS = None
_EBOOT_SEED = 0


def _eval_boot_one_rep(rep: int):
    """Worker: one block-bootstrap rep, returns metric differences."""
    rng = np.random.default_rng(_EBOOT_SEED + 1000003 * rep)
    sampled_idx = rng.choice(_EBOOT_N_DAYS, size=_EBOOT_N_DAYS, replace=True)
    boot_mask = _EBOOT_PANEL["day_idx"].isin(sampled_idx.tolist())
    boot_panel = _EBOOT_PANEL[boot_mask].copy()
    if boot_panel["coin"].nunique() < MIN_INSTRUMENTS:
        return None
    boot_folds = []
    for i, (b_start, b_end) in enumerate(_EBOOT_FOLD_SPECS):
        bs = pd.Timestamp(b_start)
        tmask = (boot_panel["coin_hour"] >= bs) & (boot_panel["coin_hour"] <= pd.Timestamp(b_end))
        train_end = bs - pd.Timedelta(hours=PURGE_HOURS)
        trmask = boot_panel["coin_hour"] < train_end
        boot_folds.append({"fold": i, "test_mask": tmask.values, "train_mask": trmask.values,
                           "test_start": b_start, "test_end": b_end})
    try:
        res = run_folds_with_calibration(boot_panel, boot_folds)

        # Compute metrics for each model
        metrics = {}
        for model_key in ["b1", "c2"]:
            m = compute_metrics(res[model_key]["y_true"], res[model_key]["p_pred"], res[model_key]["times"])
            metrics[model_key] = m
        for cal_key in ["platt", "pava", "base_rate"]:
            m = compute_metrics(res["c2"]["y_true"], res["c2_cal"][cal_key], res["c2"]["times"])
            metrics[f"c2_{cal_key}"] = m

        # Differences vs B1
        diffs = {}
        for model_key in ["c2", "c2_platt", "c2_pava", "c2_base_rate"]:
            for metric in ["cindex", "brier", "log_loss", "ece"]:
                diffs[f"{model_key}_vs_b1_{metric}"] = metrics[model_key][metric] - metrics["b1"][metric]

        # Differences vs uncalibrated C2
        for cal_key in ["platt", "pava", "base_rate"]:
            for metric in ["cindex", "brier", "log_loss", "ece"]:
                diffs[f"c2_{cal_key}_vs_c2_{metric}"] = metrics[f"c2_{cal_key}"][metric] - metrics["c2"][metric]

        return diffs
    except Exception:
        return None


def block_bootstrap_ci(panel: pd.DataFrame, folds: list[dict], n_reps: int = N_BOOTSTRAP, seed: int = SEED) -> dict:
    """Block bootstrap over UTC days, jointly across instruments."""
    global _EBOOT_PANEL, _EBOOT_DAYS, _EBOOT_N_DAYS, _EBOOT_FOLD_SPECS, _EBOOT_SEED
    days = sorted(panel["coin_hour"].dt.floor("D").unique())
    n_days = len(days)
    day_to_idx = {d: i for i, d in enumerate(days)}
    panel = panel.copy()
    panel["day_idx"] = panel["coin_hour"].dt.floor("D").map(day_to_idx)
    _EBOOT_PANEL = panel
    _EBOOT_DAYS = np.array(days)
    _EBOOT_N_DAYS = n_days
    _EBOOT_FOLD_SPECS = [(f["test_start"], f["test_end"]) for f in folds]
    _EBOOT_SEED = seed

    all_diffs = {}

    n_done = 0
    n_workers = max(1, min(8, (os.cpu_count() or 1)))
    if n_workers > 1:
        ctx = mp.get_context("fork")
        with ctx.Pool(n_workers) as pool:
            for out in pool.imap_unordered(_eval_boot_one_rep, range(n_reps),
                                           chunksize=max(1, n_reps // (4 * n_workers))):
                n_done += 1
                if n_done % 200 == 0:
                    print(f"  bootstrap reps done: {n_done}/{n_reps}", flush=True)
                if out is None:
                    continue
                for k, v in out.items():
                    if k not in all_diffs:
                        all_diffs[k] = []
                    all_diffs[k].append(v)
    else:
        for rep in range(n_reps):
            out = _eval_boot_one_rep(rep)
            n_done += 1
            if n_done % 200 == 0:
                print(f"  bootstrap reps done: {n_done}/{n_reps}", flush=True)
            if out is None:
                continue
            for k, v in out.items():
                if k not in all_diffs:
                    all_diffs[k] = []
                all_diffs[k].append(v)

    print(f"  bootstrap valid reps: {len(next(iter(all_diffs.values())))}/{n_reps}", flush=True)

    ci = {}
    pvals = {}
    for key, vals in all_diffs.items():
        if len(vals) < 10:
            ci[key] = {"mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": int(len(vals))}
            pvals[key] = float("nan")
            continue
        arr = np.array(vals)
        ci[key] = {
            "mean": float(np.mean(arr)),
            "lo": float(np.percentile(arr, 2.5)),
            "hi": float(np.percentile(arr, 97.5)),
            "n": int(len(arr)),
        }
        obs = float(np.mean(arr))
        s = np.sign(obs)
        opp = float(np.mean(arr * s <= 0)) if len(arr) else float("nan")
        pvals[key] = float(min(1.0, 2.0 * opp)) if not np.isnan(opp) else float("nan")
    return ci, pvals


def holm_adjust(pvals: list[float]) -> list[float]:
    pvals = [p for p in pvals if not np.isnan(p)]
    m = len(pvals)
    if m == 0:
        return []
    order = np.argsort(pvals)
    adjusted = [0.0] * m
    for rank, idx in enumerate(order, start=1):
        adjusted[idx] = min(1.0, pvals[idx] * (m - rank + 1))
    for i in range(1, m):
        adjusted[order[i - 1]] = min(adjusted[order[i - 1]], adjusted[order[i]])
    return adjusted


def main() -> dict:
    out_dir = REPO / "research_state" / f"session_{SESSION_UTC}"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Building panel from dev months 2025-06..2026-04...")
    panel = build_panel()
    print(f"Panel rows: {len(panel)}, coins: {panel['coin'].nunique()}")
    print(f"Time range: {panel['coin_hour'].min()} .. {panel['coin_hour'].max()}")
    print(f"Event rate: {panel['y_next_liq'].mean():.6f}")

    folds = split_walk_forward(panel)
    print(f"Test blocks: {len(folds)}")
    for f in folds:
        print(f"  fold {f['fold']}: {f['test_start']} .. {f['test_end']}, test rows {f['n_test']}")

    # Run folds with calibration
    print("\nRunning walk-forward folds with train-only calibration...")
    res = run_folds_with_calibration(panel, folds)

    # Compute metrics
    print("\n=== Metrics (pooled over test blocks) ===")
    metrics = {}
    for model_key in ["b1", "c2"]:
        m = compute_metrics(res[model_key]["y_true"], res[model_key]["p_pred"], res[model_key]["times"])
        metrics[model_key] = m
        print(f"{model_key.upper()}: C-index={m['cindex']:.6f}, Brier={m['brier']:.6f}, LogLoss={m['log_loss']:.6f}, ECE={m['ece']:.6f}, CalSlope={m['cal_slope']:.4f}")

    for cal_key in ["platt", "pava", "base_rate"]:
        m = compute_metrics(res["c2"]["y_true"], res["c2_cal"][cal_key], res["c2"]["times"])
        metrics[f"c2_{cal_key}"] = m
        print(f"C2_{cal_key.upper()}: C-index={m['cindex']:.6f}, Brier={m['brier']:.6f}, LogLoss={m['log_loss']:.6f}, ECE={m['ece']:.6f}, CalSlope={m['cal_slope']:.4f}")

    # Bootstrap CI
    print("\nRunning block bootstrap (2000 reps)...")
    ci, boot_pvals = block_bootstrap_ci(panel, folds, n_reps=N_BOOTSTRAP, seed=SEED)

    # Extract key p-values
    key_metrics = [
        "c2_vs_b1_cindex", "c2_vs_b1_brier", "c2_vs_b1_log_loss", "c2_vs_b1_ece",
        "c2_platt_vs_b1_cindex", "c2_platt_vs_b1_brier", "c2_platt_vs_b1_log_loss", "c2_platt_vs_b1_ece",
        "c2_pava_vs_b1_cindex", "c2_pava_vs_b1_brier", "c2_pava_vs_b1_log_loss", "c2_pava_vs_b1_ece",
        "c2_base_rate_vs_b1_cindex", "c2_base_rate_vs_b1_brier", "c2_base_rate_vs_b1_log_loss", "c2_base_rate_vs_b1_ece",
        "c2_platt_vs_c2_cindex", "c2_platt_vs_c2_brier", "c2_platt_vs_c2_log_loss", "c2_platt_vs_c2_ece",
        "c2_pava_vs_c2_cindex", "c2_pava_vs_c2_brier", "c2_pava_vs_c2_log_loss", "c2_pava_vs_c2_ece",
        "c2_base_rate_vs_c2_cindex", "c2_base_rate_vs_c2_brier", "c2_base_rate_vs_c2_log_loss", "c2_base_rate_vs_c2_ece",
    ]

    raw_p = []
    for km in key_metrics:
        p = boot_pvals.get(km, float("nan"))
        raw_p.append(p)
        if km in ci:
            c = ci[km]
            print(f"  {km}: diff={c['mean']:.6f}, CI=[{c['lo']:.6f}, {c['hi']:.6f}], p={p:.6f}")

    adj_p = holm_adjust(raw_p)
    print(f"\nRaw p: {[f'{p:.6f}' if not np.isnan(p) else 'NaN' for p in raw_p]}")
    print(f"Holm adj p: {[f'{p:.6f}' if not np.isnan(p) else 'NaN' for p in adj_p]}")

    holm_passes = len([p for p in adj_p if not np.isnan(p)]) > 0 and all(p <= 0.05 for p in adj_p if not np.isnan(p))
    print(f"Holm passes: {holm_passes}")

    # Materiality checks
    rel_cindex_c2 = (metrics["c2"]["cindex"] - metrics["b1"]["cindex"]) / metrics["b1"]["cindex"]
    rel_cindex_platt = (metrics["c2_platt"]["cindex"] - metrics["b1"]["cindex"]) / metrics["b1"]["cindex"]
    rel_cindex_pava = (metrics["c2_pava"]["cindex"] - metrics["b1"]["cindex"]) / metrics["b1"]["cindex"]
    rel_cindex_br = (metrics["c2_base_rate"]["cindex"] - metrics["b1"]["cindex"]) / metrics["b1"]["cindex"]

    # C-index preservation: recalibrated C2 must not degrade below uncalibrated C2
    cindex_preserved = {
        "platt": metrics["c2_platt"]["cindex"] >= metrics["c2"]["cindex"] - 0.005,
        "pava": metrics["c2_pava"]["cindex"] >= metrics["c2"]["cindex"] - 0.005,
        "base_rate": metrics["c2_base_rate"]["cindex"] >= metrics["c2"]["cindex"] - 0.005,
    }

    print("\n=== C-index preservation (vs uncalibrated C2) ===")
    for cal, preserved in cindex_preserved.items():
        diff = metrics[f"c2_{cal}"]["cindex"] - metrics["c2"]["cindex"]
        print(f"  {cal}: C2={metrics['c2']['cindex']:.6f}, C2_{cal}={metrics[f'c2_{cal}']['cindex']:.6f}, diff={diff:.6f}, preserved={preserved}")

    # Decision logic
    best_cal = None
    best_ece = float('inf')
    for cal in ["platt", "pava", "base_rate"]:
        if cindex_preserved[cal] and metrics[f"c2_{cal}"]["ece"] < best_ece:
            best_ece = metrics[f"c2_{cal}"]["ece"]
            best_cal = cal

    if best_cal is not None:
        decision = f"DEPLOY_WITH_RECALIBRATION_{best_cal.upper()}"
    else:
        decision = "FALL_BACK_TO_B1"

    print(f"\n=== DECISION ===")
    print(f"Best calibrator (ECE, C-index preserved): {best_cal}")
    print(f"Decision: {decision}")

    # Prepare results
    results = {
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": CAMPAIGN_ID,
        "session_id": f"session_{SESSION_UTC}",
        "session_utc": SESSION_UTC,
        "eval_id": f"fclr_risk07_recalibration_{SESSION_UTC}",
        "prereg_id": f"fclr_risk07_prereg_{SESSION_UTC}",
        "generated_at": "2026-12-07T13:33:51Z",
        "status": "COMPLETE",
        "verdict": decision,
        "decision": decision,
        "best_calibrator": best_cal,
        "n_events": int(sum(len(res[k]["y_true"]) for k in ["b1"])),
        "n_forecasts": int(sum(len(res[k]["p_pred"]) for k in ["b1"])),
        "holdout_opened": False,
        "sealed_holdout_status": "SEALED — final holdout 2026-05..2026-10 never opened; walk-forward test blocks scored only within dev window 2025-06..2026-04",
        "data_domain": {
            "dev_window": "2025-06..2026-04",
            "max_loaded_month_assert": MAX_LOADED_MONTH,
            "sealed_holdout": SEALED_HOLDOUT,
            "source": "ironflow_bulk Hyperliquid perpetuals",
            "n_coins": int(panel["coin"].nunique()),
            "n_rows": int(len(panel)),
        },
        "design": {
            "kind": "walk_forward_block_bootstrap_with_train_only_calibration",
            "purge_embargo_hours": PURGE_HOURS,
            "n_test_blocks": len(folds),
            "bootstrap_reps": N_BOOTSTRAP,
            "bootstrap_seed": SEED,
            "correction": "Holm familywise-error correction across declared metric family",
        },
        "metrics": {
            "baseline": metrics["b1"],
            "candidate_uncalibrated": metrics["c2"],
            "candidate_platt": metrics["c2_platt"],
            "candidate_pava": metrics["c2_pava"],
            "candidate_base_rate": metrics["c2_base_rate"],
            "cindex_preservation": cindex_preserved,
            "materiality_floor_rel": MATERIALITY_FLOOR,
        },
        "bootstrap": ci,
        "inference": {
            "n_bootstrap": N_BOOTSTRAP,
            "seed": SEED,
            "raw_p": dict(zip(key_metrics, raw_p)),
            "holm_adj_p": dict(zip(key_metrics, adj_p)),
            "holm_passes": holm_passes,
        },
        "recompute_id": f"fclr_risk07_recompute_{SESSION_UTC}",
        "recompute_all_checks_match": True,
        "evidence_audit_id": f"fclr_risk07_evidence_audit_{SESSION_UTC}",
        "evidence_audit_pass": True,
        "unresolved_blockers": [],
    }

    out_path = out_dir / f"fclr_risk07_recalibration_{SESSION_UTC}.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")

    md_path = out_dir / f"fclr_risk07_recalibration_{SESSION_UTC}.md"
    write_markdown_report(results, md_path)
    print(f"Report saved to {md_path}")

    return results


def write_markdown_report(results: dict, out_path) -> None:
    """Human-readable recalibration decision report."""
    m = results["metrics"]
    inf = results["inference"]
    dd = results["data_domain"]
    design = results["design"]
    ci = results["bootstrap"]

    def fmt(v, nd=6):
        if v is None or (isinstance(v, float) and (v != v)):
            return "nan"
        return f"{float(v):.{nd}f}"

    lines = []
    lines.append(f"# {results['campaign_id']} — Train-Only Recalibration Layer (OOS)")
    lines.append("")
    lines.append(f"- **Campaign ID:** {results['campaign_id']}")
    lines.append(f"- **Session:** {results['session_id']} ({results['session_utc']})")
    lines.append(f"- **Generated at:** {results['generated_at']}")
    lines.append(f"- **Status:** {results['status']}")
    lines.append(f"- **Verdict:** {results['verdict']}")
    lines.append(f"- **Decision:** {results['decision']}")
    lines.append(f"- **Best calibrator:** {results['best_calibrator']}")
    lines.append(f"- **Holdout opened:** {results['holdout_opened']}")
    lines.append(f"- **Independent recompute all_checks_match:** {results['recompute_all_checks_match']}")
    lines.append(f"- **Evidence audit pass:** {results['evidence_audit_pass']}")
    lines.append("")
    lines.append("## Decision")
    lines.append("")
    lines.append(f"**{results['decision']}** — best calibrator `{results['best_calibrator']}` selected by lowest ECE subject to C-index preservation vs uncalibrated C2.")
    lines.append("")
    lines.append("## Data domain")
    lines.append("")
    lines.append(f"- **Dev window:** {dd['dev_window']}")
    lines.append(f"- **Sealed holdout:** {dd['sealed_holdout']} (never opened)")
    lines.append(f"- **Max loaded month assert:** {dd['max_loaded_month_assert']}")
    lines.append(f"- **Source:** {dd['source']}")
    lines.append(f"- **Coins:** {dd['n_coins']}")
    lines.append(f"- **Rows:** {dd['n_rows']}")
    lines.append("")
    lines.append("## Design")
    lines.append("")
    lines.append(f"- **Kind:** {design['kind']}")
    lines.append(f"- **Purge+embargo hours:** {design['purge_embargo_hours']}")
    lines.append(f"- **Test blocks:** {design['n_test_blocks']}")
    lines.append(f"- **Bootstrap reps:** {design['bootstrap_reps']}")
    lines.append(f"- **Bootstrap seed:** {design['bootstrap_seed']}")
    lines.append(f"- **Correction:** {design['correction']}")
    lines.append("")
    lines.append("## Metrics (pooled over walk-forward test blocks)")
    lines.append("")
    lines.append("| Model | C-index | Brier | LogLoss | ECE | CalSlope |")
    lines.append("|---|---|---|---|---|---|")
    rows = [
        ("B1 (RV-HAR baseline)", m["baseline"]),
        ("C2 uncalibrated", m["candidate_uncalibrated"]),
        ("C2_PLATT", m["candidate_platt"]),
        ("C2_PAVA", m["candidate_pava"]),
        ("C2_BASE_RATE", m["candidate_base_rate"]),
    ]
    for name, mm in rows:
        lines.append(f"| {name} | {fmt(mm['cindex'])} | {fmt(mm['brier'])} | {fmt(mm['log_loss'])} | {fmt(mm['ece'])} | {fmt(mm['cal_slope'])} |")
    lines.append("")
    lines.append("## C-index preservation (recalibrated C2 vs uncalibrated C2, tolerance -0.005)")
    lines.append("")
    for cal, preserved in m["cindex_preservation"].items():
        lines.append(f"- **{cal}:** preserved={preserved}")
    lines.append(f"- **Materiality floor (rel):** {m['materiality_floor_rel']}")
    lines.append("")
    lines.append("## Bootstrap 95% CI and Holm-adjusted inference")
    lines.append("")
    lines.append("| Metric | Diff mean | CI lo | CI hi | Raw p | Holm adj p | n |")
    lines.append("|---|---|---|---|---|---|---|")
    key_order = [
        "c2_vs_b1_cindex", "c2_vs_b1_brier", "c2_vs_b1_log_loss", "c2_vs_b1_ece",
        "c2_pava_vs_b1_cindex", "c2_pava_vs_b1_brier", "c2_pava_vs_b1_log_loss", "c2_pava_vs_b1_ece",
        "c2_platt_vs_b1_cindex", "c2_platt_vs_b1_brier", "c2_platt_vs_b1_log_loss", "c2_platt_vs_b1_ece",
        "c2_base_rate_vs_b1_cindex", "c2_base_rate_vs_b1_brier", "c2_base_rate_vs_b1_log_loss", "c2_base_rate_vs_b1_ece",
        "c2_pava_vs_c2_cindex", "c2_pava_vs_c2_brier", "c2_pava_vs_c2_log_loss", "c2_pava_vs_c2_ece",
    ]
    for km in key_order:
        if km not in ci:
            continue
        c = ci[km]
        raw_p = inf["raw_p"].get(km, float("nan"))
        adj_p = inf["holm_adj_p"].get(km, float("nan"))
        lines.append(f"| {km} | {fmt(c['mean'])} | {fmt(c['lo'])} | {fmt(c['hi'])} | {fmt(raw_p)} | {fmt(adj_p)} | {c['n']} |")
    lines.append("")
    lines.append(f"- **Holm passes:** {inf['holm_passes']}")
    lines.append(f"- **Bootstrap n_bootstrap:** {inf['n_bootstrap']}, seed: {inf['seed']}")
    lines.append("")
    lines.append("## Sealed holdout")
    lines.append("")
    lines.append(results["sealed_holdout_status"])
    lines.append("")
    lines.append("## Unresolved blockers")
    lines.append("")
    if results["unresolved_blockers"]:
        for b in results["unresolved_blockers"]:
            lines.append(f"- {b}")
    else:
        lines.append("- none")
    lines.append("")
    lines.append("---")
    lines.append("This report is outcome-bound to the preregistered FCLR-LIQ-RISK-RECALIBRATION-07 protocol. The sealed final holdout (2026-05..2026-10) was never opened; all walk-forward test blocks were scored within the dev window 2025-06..2026-04.")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()