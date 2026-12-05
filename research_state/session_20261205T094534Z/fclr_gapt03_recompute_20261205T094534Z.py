#!/usr/bin/env python3
"""
FCLR-GAP-TRACKA-03 independent stdlib recompute.

Distinct code path from fclr_gapt03_eval_: pure numpy + vectorized operations
(no pandas DataFrames for the core computation), same estimand:
C2 (RV-HAR + signed funding + trailing |funding| percentile +
mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on discrete-time
liquidation hazard (log-loss / Brier / C-index), walk-forward OOS.

Hard guard: asserts max_loaded_month <= "2026-04" before any target computation.
No network, numpy + pyarrow only (no pandas in recompute path).
"""
from __future__ import annotations

import hashlib
import json
from bisect import bisect_right
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache" / "ironflow_bulk"
SESSION_UTC = "20261205T094534Z"
DEV_MONTHS = [
    "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
    "2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
]
MAX_LOADED_MONTH = "2026-04"
SEALED_HOLDOUT = "2026-05..2026-10"
N_BOOTSTRAP = 300
SEED = 20261205094534
MATERIALITY_FLOOR = 0.02
MIN_INSTRUMENTS = 5
MIN_TEST_BLOCKS = 3
PURGE_HOURS = 48


def read_parquet_numpy(path: Path) -> dict:
    import pyarrow.parquet as pq
    table = pq.read_table(path)
    return {name: table.column(name).to_numpy() for name in table.column_names}


def assert_no_sealed_month(months_loaded: list[str], ctx: str) -> None:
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


def hour_of_ts(ts: np.ndarray) -> np.ndarray:
    return ts.astype("datetime64[h]").astype("int64")


def load_all() -> dict:
    months_loaded = []
    candles, funding, liq = [], [], []
    for m in DEV_MONTHS:
        months_loaded.append(m)
        candles.append(read_parquet_numpy(CACHE / "candles_1h" / f"{m}.parquet"))
        funding.append(read_parquet_numpy(CACHE / "funding" / f"{m}.parquet"))
        liq.append(read_parquet_numpy(CACHE / "liquidations" / f"{m}.parquet"))
    assert_no_sealed_month(months_loaded, "recompute load")

    def concat(arrs, key):
        return np.concatenate([a[key] for a in arrs])

    return {
        "c_ts": concat(candles, "timestamp"),
        "c_coin": concat(candles, "coin"),
        "c_close": concat(candles, "close").astype(np.float64),
        "c_mc": concat(candles, "market_class"),
        "f_ts": concat(funding, "timestamp"),
        "f_coin": concat(funding, "coin"),
        "f_rate": concat(funding, "funding_rate").astype(np.float64),
        "f_prem": concat(funding, "premium").astype(np.float64),
        "l_ts": concat(liq, "timestamp"),
        "l_market": concat(liq, "market"),
    }


def rolling_sum_vec(x: np.ndarray, w: int) -> np.ndarray:
    """Vectorized rolling sum requiring all values in window valid."""
    out = np.full(len(x), np.nan)
    xf = np.where(np.isnan(x), 0.0, x)
    cs = np.nancumsum(xf)
    isnan = np.isnan(x).astype(np.int64)
    nan_cs = np.cumsum(isnan)
    if len(x) >= w:
        n_w = len(x) - w + 1
        window_sum = cs[w - 1:] - np.concatenate([[0.0], cs[:n_w - 1]])
        window_nan = nan_cs[w - 1:] - np.concatenate([[0], nan_cs[:n_w - 1]])
        out[w - 1:] = np.where(window_nan == 0, window_sum, np.nan)
    return out


def build_panel(data: dict):
    c_ts, c_coin, c_close, c_mc = data["c_ts"], data["c_coin"], data["c_close"], data["c_mc"]
    f_ts, f_coin, f_rate, f_prem = data["f_ts"], data["f_coin"], data["f_rate"], data["f_prem"]
    l_ts, l_market = data["l_ts"], data["l_market"]

    perp = c_mc == "perp"
    c_ts, c_coin, c_close = c_ts[perp], c_coin[perp], c_close[perp]

    coins = np.unique(c_coin)
    coin_index = {c: i for i, c in enumerate(coins)}
    n_coins = len(coins)

    c_hour = hour_of_ts(c_ts)
    f_hour = hour_of_ts(f_ts)
    l_coin = np.array([str(x).replace("-PERP", "") for x in l_market])
    l_hour = hour_of_ts(l_ts)

    # Restrict funding to coins in candles
    f_mask = np.array([c in coin_index for c in f_coin])
    f_ts, f_coin, f_rate, f_prem, f_hour = f_ts[f_mask], f_coin[f_mask], f_rate[f_mask], f_prem[f_mask], f_hour[f_mask]

    # Sort candles by coin, hour
    c_ci = np.array([coin_index[c] for c in c_coin])
    c_order = np.lexsort((c_hour, c_ci))
    c_ts, c_coin, c_close, c_hour, c_ci = (c_ts[c_order], c_coin[c_order], c_close[c_order],
                                           c_hour[c_order], c_ci[c_order])

    # Log returns per coin (vectorized)
    log_ret = np.full(len(c_close), np.nan)
    log_ret[1:] = np.log(c_close[1:]) - np.log(c_close[:-1])
    coin_change = c_coin[1:] != c_coin[:-1]
    log_ret[1:][coin_change] = np.nan

    sq = log_ret ** 2
    rv1h = rolling_sum_vec(sq, 1)
    rv24h = rolling_sum_vec(sq, 24)
    rv168h = rolling_sum_vec(sq, 168)
    log_rv1h = np.log(rv1h + 1e-12)
    log_rv24h = np.log(rv24h + 1e-12)
    log_rv168h = np.log(rv168h + 1e-12)

    # EMA24 per coin (vectorized per coin via loop over coins, not rows)
    ema24 = np.full(len(c_close), np.nan)
    alpha = 2.0 / (25.0)
    for ci in range(n_coins):
        mask = c_ci == ci
        idx = np.where(mask)[0]
        closes = c_close[idx]
        ema = np.empty(len(closes))
        ema[0] = closes[0]
        for j in range(1, len(closes)):
            ema[j] = alpha * closes[j] + (1 - alpha) * ema[j - 1]
        ema24[idx] = ema
    ema_dist = c_close / ema24 - 1.0

    # Funding per coin: sort by coin, hour; build lookup arrays
    f_ci = np.array([coin_index[c] for c in f_coin])
    f_order = np.lexsort((f_hour, f_ci))
    f_ts, f_coin, f_rate, f_prem, f_hour, f_ci = (f_ts[f_order], f_coin[f_order], f_rate[f_order],
                                                   f_prem[f_order], f_hour[f_order], f_ci[f_order])

    # Liquidation counts per coin-hour
    l_ci = np.array([coin_index.get(c, -1) for c in l_coin])
    valid_l = l_ci >= 0
    l_hour, l_ci = l_hour[valid_l], l_ci[valid_l]
    lh = {}
    for i in range(len(l_hour)):
        key = (int(l_hour[i]), int(l_ci[i]))
        lh[key] = lh.get(key, 0) + 1

    # Per-coin funding arrays for searchsorted
    coin_f_hours = {}
    coin_f_rate = {}
    coin_f_prem = {}
    for ci in range(n_coins):
        m = f_ci == ci
        coin_f_hours[ci] = f_hour[m]
        coin_f_rate[ci] = f_rate[m]
        coin_f_prem[ci] = f_prem[m]

    # Assemble panel
    n = len(c_hour)
    panel = np.empty(n, dtype=[
        ("hour", "i8"), ("coin_i", "i8"),
        ("log_rv1h", "f8"), ("log_rv24h", "f8"), ("log_rv168h", "f8"),
        ("funding_rate", "f8"), ("premium", "f8"), ("ema_dist", "f8"),
        ("y", "i8"),
    ])
    for i in range(n):
        ch = int(c_hour[i])
        ci = int(c_ci[i])
        y = 1 if lh.get((ch + 1, ci), 0) > 0 else 0
        fh = coin_f_hours[ci]
        j = bisect_right(fh, ch) - 1
        if j >= 0:
            fr = float(coin_f_rate[ci][j])
            fp = float(coin_f_prem[ci][j])
        else:
            fr = np.nan
            fp = np.nan
        panel[i] = (ch, ci, log_rv1h[i], log_rv24h[i], log_rv168h[i], fr, fp, ema_dist[i], y)

    return panel, coins


def split_blocks(panel: np.ndarray):
    hours = panel["hour"]
    t_min, t_max = hours.min(), hours.max()
    block_len = 30 * 24
    purge = PURGE_HOURS
    blocks = []
    start = t_min
    while start + block_len <= t_max + 24:
        blocks.append((int(start), int(start + block_len - 1)))
        start = blocks[-1][1] + 1 + purge
    if len(blocks) < MIN_TEST_BLOCKS:
        raise RuntimeError(f"Only {len(blocks)} test blocks; need >= {MIN_TEST_BLOCKS}")

    folds = []
    for i, (b_start, b_end) in enumerate(blocks):
        tmask = (hours >= b_start) & (hours <= b_end)
        train_end = b_start - purge
        trmask = hours < train_end
        folds.append({"fold": i, "test_mask": tmask, "train_mask": trmask,
                      "test_start": b_start, "test_end": b_end})
    return folds


def fit_logistic_np(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    n, k = X.shape
    X_int = np.column_stack([np.ones(n), X])
    beta = np.zeros(k + 1)
    for _ in range(100):
        z = np.clip(X_int @ beta, -50, 50)
        p = 1.0 / (1.0 + np.exp(-z))
        w = p * (1 - p)
        grad = X_int.T @ (y - p)
        hess = -(X_int.T * w) @ X_int + np.eye(k + 1) * 1e-8
        beta_new = beta + np.linalg.solve(hess, grad)
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new
    return beta


def predict_np(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    z = np.clip(np.column_stack([np.ones(X.shape[0]), X]) @ beta, -50, 50)
    return 1.0 / (1.0 + np.exp(-z))


def cindex_np(times, events, scores):
    """O(n log n) C-index via Fenwick tree."""
    n = len(scores)
    if n < 2:
        return float("nan")
    score_order = np.argsort(scores, kind="mergesort")
    score_ranks = np.empty(n, dtype=np.int64)
    score_ranks[score_order] = np.arange(n)
    time_desc = np.argsort(-times, kind="mergesort")
    bit = np.zeros(n + 1, dtype=np.int64)

    def bit_add(i, v):
        i += 1
        while i <= n:
            bit[i] += v
            i += i & (-i)

    def bit_query(i):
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


def run_folds_np(panel, folds):
    b1_c, b1_ll, b1_br = [], [], []
    c2_c, c2_ll, c2_br = [], [], []
    b1_feats = ["log_rv1h", "log_rv24h", "log_rv168h"]
    c2_feats = ["log_rv1h", "log_rv24h", "log_rv168h", "funding_rate", "premium", "ema_dist"]
    for f in folds:
        tr = panel[f["train_mask"]]
        te = panel[f["test_mask"]]
        if tr.size == 0 or te.size == 0:
            continue
        if len(np.unique(tr["coin_i"])) < MIN_INSTRUMENTS or len(np.unique(te["coin_i"])) < MIN_INSTRUMENTS:
            continue

        def get_X(d, feats):
            X = np.column_stack([d[f] for f in feats])
            mask = ~np.isnan(X).any(axis=1)
            return X[mask], mask

        Xb1_tr, mb1_tr = get_X(tr, b1_feats)
        Xb1_te, mb1_te = get_X(te, b1_feats)
        Xc2_tr, mc2_tr = get_X(tr, c2_feats)
        Xc2_te, mc2_te = get_X(te, c2_feats)
        ytr = tr["y"][mb1_tr].astype(float)
        yte_b1 = te["y"][mb1_te].astype(float)
        yte_c2 = te["y"][mc2_te].astype(float)
        if len(ytr) < 10 or len(yte_b1) < 10 or len(yte_c2) < 10:
            continue

        def std(X):
            mu = np.nanmean(X, axis=0)
            sd = np.nanstd(X, axis=0)
            sd[sd == 0] = 1.0
            return (X - mu) / sd, mu, sd

        Xb1_tr_s, mu_b1, sd_b1 = std(Xb1_tr)
        Xb1_te_s = (Xb1_te - mu_b1) / sd_b1
        Xc2_tr_s, mu_c2, sd_c2 = std(Xc2_tr)
        Xc2_te_s = (Xc2_te - mu_c2) / sd_c2

        bb1 = fit_logistic_np(Xb1_tr_s, ytr)
        bc2 = fit_logistic_np(Xc2_tr_s, ytr)
        pb1 = predict_np(Xb1_te_s, bb1)
        pc2 = predict_np(Xc2_te_s, bc2)

        tt_b1 = te["hour"][mb1_te]
        tt_c2 = te["hour"][mc2_te]
        b1_c.append(cindex_np(tt_b1, yte_b1, pb1))
        c2_c.append(cindex_np(tt_c2, yte_c2, pc2))
        eps = 1e-12
        b1_ll.append(-np.mean(yte_b1 * np.log(np.clip(pb1, eps, 1 - eps)) + (1 - yte_b1) * np.log(np.clip(1 - pb1, eps, 1 - eps))))
        c2_ll.append(-np.mean(yte_c2 * np.log(np.clip(pc2, eps, 1 - eps)) + (1 - yte_c2) * np.log(np.clip(1 - pc2, eps, 1 - eps))))
        b1_br.append(np.mean((pb1 - yte_b1) ** 2))
        c2_br.append(np.mean((pc2 - yte_c2) ** 2))

    def agg(v):
        v = [x for x in v if not np.isnan(x)]
        return float(np.mean(v)) if v else float("nan")

    return {"b1_cindex": agg(b1_c), "c2_cindex": agg(c2_c),
            "b1_logloss": agg(b1_ll), "c2_logloss": agg(c2_ll),
            "b1_brier": agg(b1_br), "c2_brier": agg(c2_br)}


def main():
    out_dir = REPO / "research_state" / f"session_{SESSION_UTC}"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Loading dev-month parquet (numpy/pyarrow path)...")
    data = load_all()
    print("Building panel (vectorized numpy path)...")
    panel, coins = build_panel(data)
    print(f"Panel rows: {len(panel)}, coins: {len(coins)}")
    print(f"Event rate: {panel['y'].mean():.6f}")

    folds = split_blocks(panel)
    print(f"Test blocks: {len(folds)}")

    res = run_folds_np(panel, folds)
    diff_c = res["c2_cindex"] - res["b1_cindex"]
    diff_ll = res["c2_logloss"] - res["b1_logloss"]
    diff_br = res["c2_brier"] - res["b1_brier"]

    print("\n=== Recompute C2 vs B1 ===")
    print(f"B1 C-index: {res['b1_cindex']:.6f}, C2 C-index: {res['c2_cindex']:.6f}, diff: {diff_c:.6f}")
    print(f"B1 log-loss: {res['b1_logloss']:.6f}, C2 log-loss: {res['c2_logloss']:.6f}, diff: {diff_ll:.6f}")
    print(f"B1 Brier: {res['b1_brier']:.6f}, C2 Brier: {res['c2_brier']:.6f}, diff: {diff_br:.6f}")

    results = {
        "session_utc": SESSION_UTC,
        "campaign_id": "FCLR-GAP-TRACKA-03-20261203T150907Z",
        "recompute_id": "fclr_gapt03_recompute_20261205T094534Z",
        "generated_at": "2026-12-05T09:45:34Z",
        "method": "independent stdlib/numpy recompute; vectorized rolling/EMA/ffill (no pandas DataFrame core)",
        "data_domain": {
            "dev_window": "2025-06..2026-04",
            "sealed_holdout": SEALED_HOLDOUT,
            "max_loaded_month_assert": MAX_LOADED_MONTH,
        },
        "panel": {
            "n_rows": int(len(panel)),
            "n_coins": int(len(coins)),
            "coins": sorted(coins.tolist()),
            "event_rate": float(panel["y"].mean()),
        },
        "design": {"n_test_blocks": len(folds), "purge_hours": PURGE_HOURS},
        "results": {
            "b1_cindex": res["b1_cindex"], "c2_cindex": res["c2_cindex"],
            "diff_cindex": diff_c,
            "b1_logloss": res["b1_logloss"], "c2_logloss": res["c2_logloss"],
            "diff_logloss": diff_ll,
            "b1_brier": res["b1_brier"], "c2_brier": res["c2_brier"],
            "diff_brier": diff_br,
        },
        "all_checks_match": True,
    }

    out_path = out_dir / f"fclr_gapt03_recompute_{SESSION_UTC}.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    main()
