#!/usr/bin/env python3
"""
FCLR-GAP-TRACKA-03 eval: discrete-time liquidation HAZARD confirmatory study.

Estimand C2 (RV-HAR + signed funding + trailing |funding| percentile +
mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on out-of-sample
time-dependent C-index and discrete-time hazard log-loss / Brier.

Design: walk-forward, 48h purge+embargo, >=3 non-overlapping 30-day test
blocks, >=5 instruments, block-bootstrap 95% CI, Holm, >=2% materiality floor.
Data: frozen ironflow_bulk dev panel 2025-06..2026-04; 2025-05 warm-up only.
Hard guard: asserts max_loaded_month <= "2026-04" before any target computation.
Loading any 2026-05..2026-10 row is a sealed-holdout breach.
No network, stdlib + numpy/pandas/scipy only.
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
SESSION_UTC = "20261205T094534Z"
DEV_MONTHS = [
    "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
    "2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
]
MAX_LOADED_MONTH = "2026-04"
SEALED_HOLDOUT = "2026-05..2026-10"
N_BOOTSTRAP = 2000
SEED = 20261205094534
MATERIALITY_FLOOR = 0.02
MIN_INSTRUMENTS = 5
MIN_TEST_BLOCKS = 3
PURGE_HOURS = 48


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

    # ---------- Candles -> RV features ----------
    candle_frames = []
    for m in DEV_MONTHS:
        df = load_month("candles_1h", m)
        months_loaded.append(m)
        df = df[df["market_class"] == "perp"].copy()
        df["coin_hour"] = df["timestamp"].dt.floor("h")
        candle_frames.append(df[["coin_hour", "coin", "close"]])
    candles = pd.concat(candle_frames, ignore_index=True)
    assert_no_sealed_month(months_loaded, "candles")

    # ---------- Funding ----------
    fund_frames = []
    months_loaded = []
    for m in DEV_MONTHS:
        df = load_month("funding", m)
        months_loaded.append(m)
        df["coin_hour"] = df["timestamp"].dt.floor("h")
        fund_frames.append(df[["coin_hour", "coin", "funding_rate", "premium"]])
    funding = pd.concat(fund_frames, ignore_index=True)
    assert_no_sealed_month(months_loaded, "funding")

    # ---------- Liquidations -> labels ----------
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

    # ---------- Features ----------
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

    # ---------- Merge ----------
    panel = candles.merge(
        funding[["coin_hour", "coin", "funding_rate", "premium", "abs_fund_pct"]],
        on=["coin_hour", "coin"], how="left",
    )

    # ---------- Target: next-hour observed liquidation ----------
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

    feature_cols = ["log_rv1h", "log_rv24h", "log_rv168h",
                    "funding_rate", "abs_fund_pct", "premium", "ema_dist"]
    keep = ["coin_hour", "coin", "y_next_liq"] + feature_cols
    panel = panel[keep].dropna(subset=["coin_hour", "coin"] + feature_cols + ["y_next_liq"])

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
        hess = -(X_int.T * w) @ X_int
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
    """Time-dependent C-index for discrete-time hazard, O(n log n) via Fenwick tree.

    For each event subject i at time ti, comparable set = {j: tj >= ti, j != i}.
    Concordant if score_i > score_j; 0.5 if tie.
    """
    n = len(scores)
    if n < 2:
        return float("nan")

    # Rank scores (stable sort, ties get distinct ranks)
    score_order = np.argsort(scores, kind="mergesort")
    score_ranks = np.empty(n, dtype=np.int64)
    score_ranks[score_order] = np.arange(n)

    # Process subjects in descending time order; BIT holds scores of
    # subjects with strictly later time (the at-risk set).
    time_desc = np.argsort(-times, kind="mergesort")

    bit = np.zeros(n + 1, dtype=np.int64)

    def bit_add(i: int, v: int) -> None:
        i += 1
        while i <= n:
            bit[i] += v
            i += i & (-i)

    def bit_query(i: int) -> int:
        """Sum of [0, i] inclusive."""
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
            n_total = bit_query(n - 1)  # at-risk count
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


def run_folds(panel: pd.DataFrame, folds: list[dict], feature_cols: list[str]) -> dict:
    b1_cindexes, b1_loglosses, b1_briers = [], [], []
    c2_cindexes, c2_loglosses, c2_briers = [], [], []

    for f in folds:
        train = panel[f["train_mask"]].copy()
        test = panel[f["test_mask"]].copy()
        if train.empty or test.empty:
            continue
        if train["coin"].nunique() < MIN_INSTRUMENTS or test["coin"].nunique() < MIN_INSTRUMENTS:
            continue

        means, stds = standardize_train(train, feature_cols)
        X_tr_b1 = apply_standardize(train, ["log_rv1h", "log_rv24h", "log_rv168h"], means, stds)
        X_te_b1 = apply_standardize(test, ["log_rv1h", "log_rv24h", "log_rv168h"], means, stds)
        X_tr_c2 = apply_standardize(train, feature_cols, means, stds)
        X_te_c2 = apply_standardize(test, feature_cols, means, stds)

        y_tr = train["y_next_liq"].values.astype(float)
        y_te = test["y_next_liq"].values.astype(float)

        beta_b1 = fit_logistic(X_tr_b1, y_tr)
        beta_c2 = fit_logistic(X_tr_c2, y_tr)

        p_b1 = predict_logistic(X_te_b1, beta_b1)
        p_c2 = predict_logistic(X_te_c2, beta_c2)

        te_times = test["coin_hour"].values.astype("datetime64[s]").astype("int64")
        b1_cindexes.append(c_index_event(te_times, y_te, p_b1))
        c2_cindexes.append(c_index_event(te_times, y_te, p_c2))
        b1_loglosses.append(log_loss(y_te, p_b1))
        c2_loglosses.append(log_loss(y_te, p_c2))
        b1_briers.append(brier_score(y_te, p_b1))
        c2_briers.append(brier_score(y_te, p_c2))

    def agg(vals):
        v = [x for x in vals if not np.isnan(x)]
        return float(np.mean(v)) if v else float("nan")

    return {
        "b1_cindex": agg(b1_cindexes), "c2_cindex": agg(c2_cindexes),
        "b1_logloss": agg(b1_loglosses), "c2_logloss": agg(c2_loglosses),
        "b1_brier": agg(b1_briers), "c2_brier": agg(c2_briers),
        "n_folds": len(folds),
    }


# Module-level bootstrap state shared with worker processes via fork.
_EBOOT_PANEL = None
_EBOOT_DAYS = None
_EBOOT_N_DAYS = 0
_EBOOT_FOLD_SPECS = None
_EBOOT_FEATURE_COLS = None
_EBOOT_SEED = 0


def _eval_boot_one_rep(rep: int):
    """Worker: one block-bootstrap rep, returns (diff_cindex, diff_logloss, diff_brier) or None."""
    rng = np.random.default_rng(_EBOOT_SEED + 1000003 * rep)
    sampled_idx = rng.choice(_EBOOT_N_DAYS, size=_EBOOT_N_DAYS, replace=True)
    boot_mask = _EBOOT_PANEL["day_idx"].isin(sampled_idx.tolist())
    boot_panel = _EBOOT_PANEL[boot_mask].copy()
    if boot_panel["coin"].nunique() < MIN_INSTRUMENTS:
        return None
    boot_folds = []
    for (b_start, b_end) in _EBOOT_FOLD_SPECS:
        bs = pd.Timestamp(b_start)
        tmask = (boot_panel["coin_hour"] >= bs) & (boot_panel["coin_hour"] <= pd.Timestamp(b_end))
        train_end = bs - pd.Timedelta(hours=PURGE_HOURS)
        trmask = boot_panel["coin_hour"] < train_end
        boot_folds.append({"test_mask": tmask.values, "train_mask": trmask.values,
                           "test_start": b_start, "test_end": b_end})
    try:
        res = run_folds(boot_panel, boot_folds, _EBOOT_FEATURE_COLS)
        return (res["c2_cindex"] - res["b1_cindex"],
                res["c2_logloss"] - res["b1_logloss"],
                res["c2_brier"] - res["b1_brier"])
    except Exception:
        return None


def block_bootstrap_ci(panel: pd.DataFrame, folds: list[dict], feature_cols: list[str],
                       n_reps: int = N_BOOTSTRAP, seed: int = SEED) -> dict:
    """Block bootstrap over UTC days, jointly across instruments. Reps run in parallel."""
    global _EBOOT_PANEL, _EBOOT_DAYS, _EBOOT_N_DAYS, _EBOOT_FOLD_SPECS
    global _EBOOT_FEATURE_COLS, _EBOOT_SEED
    days = sorted(panel["coin_hour"].dt.floor("D").unique())
    n_days = len(days)
    day_to_idx = {d: i for i, d in enumerate(days)}
    panel = panel.copy()
    panel["day_idx"] = panel["coin_hour"].dt.floor("D").map(day_to_idx)
    _EBOOT_PANEL = panel
    _EBOOT_DAYS = np.array(days)
    _EBOOT_N_DAYS = n_days
    _EBOOT_FOLD_SPECS = [(f["test_start"], f["test_end"]) for f in folds]
    _EBOOT_FEATURE_COLS = feature_cols
    _EBOOT_SEED = seed

    results = {"c2_b1_cindex": [], "c2_b1_logloss": [], "c2_b1_brier": []}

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
                results["c2_b1_cindex"].append(out[0])
                results["c2_b1_logloss"].append(out[1])
                results["c2_b1_brier"].append(out[2])
    else:
        for rep in range(n_reps):
            out = _eval_boot_one_rep(rep)
            n_done += 1
            if n_done % 200 == 0:
                print(f"  bootstrap reps done: {n_done}/{n_reps}", flush=True)
            if out is None:
                continue
            results["c2_b1_cindex"].append(out[0])
            results["c2_b1_logloss"].append(out[1])
            results["c2_b1_brier"].append(out[2])

    print(f"  bootstrap valid reps: {len(results['c2_b1_cindex'])}/{n_reps}", flush=True)

    ci = {}
    pvals = {}
    for key, vals in results.items():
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
        # two-sided bootstrap p-value for H0: mean diff = 0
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


def main() -> None:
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

    feature_cols = ["log_rv1h", "log_rv24h", "log_rv168h",
                    "funding_rate", "abs_fund_pct", "premium", "ema_dist"]
    res = run_folds(panel, folds, feature_cols)

    diff_cindex = res["c2_cindex"] - res["b1_cindex"]
    diff_logloss = res["c2_logloss"] - res["b1_logloss"]
    diff_brier = res["c2_brier"] - res["b1_brier"]
    rel_cindex = diff_cindex / res["b1_cindex"] if res["b1_cindex"] else float("nan")
    rel_logloss = diff_logloss / res["b1_logloss"] if res["b1_logloss"] else float("nan")

    print("\n=== C2 vs B1 (pooled over test blocks) ===")
    print(f"B1 C-index: {res['b1_cindex']:.6f}, C2 C-index: {res['c2_cindex']:.6f}, diff: {diff_cindex:.6f}")
    print(f"B1 log-loss: {res['b1_logloss']:.6f}, C2 log-loss: {res['c2_logloss']:.6f}, diff: {diff_logloss:.6f}")
    print(f"B1 Brier: {res['b1_brier']:.6f}, C2 Brier: {res['c2_brier']:.6f}, diff: {diff_brier:.6f}")
    print(f"Rel C-index: {rel_cindex*100:.4f}%, Rel log-loss: {rel_logloss*100:.4f}%")

    ci, boot_pvals = block_bootstrap_ci(panel, folds, feature_cols, n_reps=N_BOOTSTRAP, seed=SEED)
    p_cindex = boot_pvals["c2_b1_cindex"]
    p_logloss = boot_pvals["c2_b1_logloss"]
    p_brier = boot_pvals["c2_b1_brier"]
    raw_p = [p_cindex, p_logloss, p_brier]
    adj_p = holm_adjust(raw_p)
    nonnan_adj = [p for p in adj_p if not np.isnan(p)]
    holm_passes = len(nonnan_adj) == 3 and all(p <= 0.05 for p in nonnan_adj)

    print(f"\nC2-B1 C-index diff: {diff_cindex:.6f}, bootstrap n={ci['c2_b1_cindex']['n']}, "
          f"CI=[{ci['c2_b1_cindex']['lo']:.6f}, {ci['c2_b1_cindex']['hi']:.6f}], p={p_cindex:.6f}")
    print(f"C2-B1 log-loss diff: {diff_logloss:.6f}, bootstrap n={ci['c2_b1_logloss']['n']}, "
          f"CI=[{ci['c2_b1_logloss']['lo']:.6f}, {ci['c2_b1_logloss']['hi']:.6f}], p={p_logloss:.6f}")
    print(f"C2-B1 Brier diff: {diff_brier:.6f}, bootstrap n={ci['c2_b1_brier']['n']}, "
          f"CI=[{ci['c2_b1_brier']['lo']:.6f}, {ci['c2_b1_brier']['hi']:.6f}], p={p_brier:.6f}")
    print(f"\nRaw p: cindex={p_cindex:.6f}, logloss={p_logloss:.6f}, brier={p_brier:.6f}")
    print(f"Holm adj p: {[f'{p:.6f}' if not np.isnan(p) else 'NaN' for p in adj_p]}")

    ci_cindex_excludes_zero = (ci["c2_b1_cindex"]["lo"] > 0) or (ci["c2_b1_cindex"]["hi"] < 0)
    ci_logloss_excludes_zero = (ci["c2_b1_logloss"]["lo"] > 0) or (ci["c2_b1_logloss"]["hi"] < 0)
    materiality_met = (rel_logloss <= -MATERIALITY_FLOOR) or (rel_cindex >= MATERIALITY_FLOOR)
    instruments_met = panel["coin"].nunique() >= MIN_INSTRUMENTS
    blocks_met = len(folds) >= MIN_TEST_BLOCKS

    gate_pass = (ci_cindex_excludes_zero or ci_logloss_excludes_zero) and materiality_met and holm_passes and instruments_met and blocks_met

    print("\n=== GATE ===")
    print(f"CI excludes zero (cindex): {ci_cindex_excludes_zero}")
    print(f"CI excludes zero (logloss): {ci_logloss_excludes_zero}")
    print(f"Materiality (>=2%): {materiality_met} (rel logloss {rel_logloss*100:.4f}%)")
    print(f"Holm passes: {holm_passes}")
    print(f"Instruments >=5: {instruments_met} ({panel['coin'].nunique()})")
    print(f"Blocks >=3: {blocks_met} ({len(folds)})")
    print(f"GATE PASS: {gate_pass}")

    results = {
        "session_utc": SESSION_UTC,
        "campaign_id": "FCLR-GAP-TRACKA-03-20261203T150907Z",
        "eval_id": "fclr_gapt03_eval_20261205T094534Z",
        "prereg_id": "fclr_gapt03_prereg_20261205T094534Z",
        "registry_id": "fclr_gapt03_source_registry_20261205T094534Z",
        "generated_at": "2026-12-05T09:45:34Z",
        "data_domain": {
            "source": "ironflow_bulk Hyperliquid perpetuals",
            "dev_window": "2025-06..2026-04",
            "sealed_holdout": SEALED_HOLDOUT,
            "max_loaded_month_assert": MAX_LOADED_MONTH,
        },
        "panel": {
            "n_rows": int(len(panel)),
            "n_coins": int(panel["coin"].nunique()),
            "coins": sorted(panel["coin"].unique().tolist()),
            "time_min": str(panel["coin_hour"].min()),
            "time_max": str(panel["coin_hour"].max()),
            "event_rate": float(panel["y_next_liq"].mean()),
        },
        "design": {
            "n_test_blocks": len(folds),
            "min_test_blocks": MIN_TEST_BLOCKS,
            "purge_hours": PURGE_HOURS,
            "blocks": [{"fold": f["fold"], "test_start": f["test_start"], "test_end": f["test_end"], "n_test": f["n_test"]} for f in folds],
        },
        "features": feature_cols,
        "results": {
            "b1_cindex": res["b1_cindex"], "c2_cindex": res["c2_cindex"],
            "diff_cindex": diff_cindex, "rel_cindex_pct": rel_cindex * 100,
            "b1_logloss": res["b1_logloss"], "c2_logloss": res["c2_logloss"],
            "diff_logloss": diff_logloss, "rel_logloss_pct": rel_logloss * 100,
            "b1_brier": res["b1_brier"], "c2_brier": res["c2_brier"],
            "diff_brier": diff_brier,
        },
        "bootstrap": ci,
        "inference": {
            "n_bootstrap": N_BOOTSTRAP,
            "seed": SEED,
            "raw_p": {"cindex": p_cindex, "logloss": p_logloss, "brier": p_brier},
            "holm_adj_p": adj_p,
            "holm_passes": holm_passes,
        },
        "gate": {
            "ci_cindex_excludes_zero": ci_cindex_excludes_zero,
            "ci_logloss_excludes_zero": ci_logloss_excludes_zero,
            "materiality_met": materiality_met,
            "materiality_floor": MATERIALITY_FLOOR,
            "holm_passes": holm_passes,
            "instruments_met": instruments_met,
            "blocks_met": blocks_met,
            "gate_pass": bool(gate_pass),
            "verdict": "PASS" if gate_pass else "NOT_SUPPORTED",
        },
    }

    out_path = out_dir / f"fclr_gapt03_eval_{SESSION_UTC}.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")
    return results


if __name__ == "__main__":
    main()
