#!/usr/bin/env python3
"""FCLR-SIGNAL-EXISTENCE-02 canonical evaluation (HEAVY).

Question (derived from the repository name
"Funding-conditioned-volatility-and-liquidation-risk"): are the repeated
NOT_SUPPORTED nulls of the *linear* funding-conditioned estimators a property
of the DATA (structural no-signal) or of the MODEL SPECIFICATION (a flexible
learner can extract learnable structure the linear models missed)?

Design (frozen in the prereg BEFORE any outcome is computed):
  Development panel : ironflow_bulk 2025-05 .. 2026-04 (read-only, on disk).
  Walk-forward split : train 2025-05..2025-11, test blocks Dec 2025 / Jan-Mar-Apr 2026,
                       purge+embargo 48h at the train/test boundary.
  Half H1 (volatility)   : target RV_{t+24} = next-24h realized variance.
                           B1 = RV-only HAR (numpy OLS on lagged RV terms).
                           C2 = cross-fitted k-NN regression (flexible upper bound)
                                on funding/price/OI/liq state.
                           Metric = QLIKE. Reduction = (QLIKE_B1-QLIKE_C2)/QLIKE_B1.
  Half H2 (liquidation)  : target breach_{t+1} = 1{LIQ_{t+1} > train_q70}.
                           B1 = train base-rate (constant).
                           C2 = cross-fitted k-NN classifier on the same state.
                           Metric = Brier. Reduction = (Brier_B1-Brier_C2)/Brier_B1.
  Decision (frozen)      : materiality floor >= 2% relative reduction AND
                           cluster-bootstrap 95% CI excluding 0 AND Holm-significant
                           across the declared block family.
                           C2 upper bound < 2%  -> NOT_SUPPORTED (structural no-signal).
                           C2 upper bound >= 2% -> SUPPORTED (learnable structure).

Sequential look k=2: alpha_2 = 0.05 / (2 * 3) = 0.008333...
Read-only, no network, sealed holdout (2026-05..2026-10) NOT opened.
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
SESSION_UTC = "20261203T144501Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT = RS / SESSION_ID
OUT.mkdir(parents=True, exist_ok=True)

MONTHS = [f"2025-{m:02d}" for m in range(5, 13)] + [f"2026-{m:02d}" for m in range(1, 5)]
# Train through 2025-11 (inclusive)
TRAIN_MONTHS = ["2025-05", "2025-06", "2025-07", "2025-08", "2025-09", "2025-10", "2025-11"]
TEST_BLOCKS = [
    ("2025-12-01T00:00:00Z", "2025-12-31T23:00:00Z", "2025-12"),
    ("2026-01-01T00:00:00Z", "2026-01-31T23:00:00Z", "2026-01"),
    ("2026-02-01T00:00:00Z", "2026-02-28T23:00:00Z", "2026-02"),
    ("2026-03-01T00:00:00Z", "2026-03-31T23:00:00Z", "2026-03"),
    ("2026-04-01T00:00:00Z", "2026-04-30T23:00:00Z", "2026-04"),
]
PURGE_EMBARGO_H = 48
KNN_K = 10
BOOTSTRAP_REPS = 1000
MATERIALITY_FLOOR = 0.02
SEED = 20261203
ALPHA_2 = 0.05 / (2 * 3)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_panel_hash() -> dict:
    """sha256 over every development-panel parquet (48 objects = 12mo x 4 sets)."""
    objects = {}
    for name in ["candles_1h", "funding", "open_interest", "liquidations"]:
        for m in MONTHS:
            p = CACHE / name / f"{m}.parquet"
            objects[f"{name}/{m}"] = sha256_file(p)
    manifest = "\n".join(f"{k}:{v}" for k, v in sorted(objects.items()))
    return {
        "panel_hash": hashlib.sha256(manifest.encode()).hexdigest(),
        "n_hash_objects": len(objects),
        "objects": objects,
    }


def load_source(name: str, cols: list[str], coin_col: str = "coin",
                perp_only: bool = False, strip_perp: bool = False) -> pd.DataFrame:
    frames = []
    for m in MONTHS:
        p = CACHE / name / f"{m}.parquet"
        t = pq.read_table(p, columns=cols)
        df = t.to_pandas()
        if perp_only and "market_class" in df.columns:
            df = df[df["market_class"] == "perp"]
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df = df.rename(columns={coin_col: "coin"})
    if strip_perp:
        df["coin"] = df["coin"].astype(str).str.replace("-PERP", "", regex=False)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["hour"] = df["timestamp"].dt.floor("h")
    return df


def build_coin_table(coin: str, candles: pd.DataFrame, funding: pd.DataFrame,
                     oi: pd.DataFrame, liq: pd.DataFrame) -> pd.DataFrame:
    c = candles[candles["coin"] == coin].set_index("hour")["close"].sort_index()
    if len(c) < 24 * 30:
        return None
    grid = pd.date_range(c.index.min(), c.index.max(), freq="h", tz="UTC")
    logc = np.log(c.reindex(grid))
    r = logc.diff()
    rv2 = r * r

    f = funding[funding["coin"] == coin].set_index("hour")
    f_signed = f["funding_rate"].reindex(grid).ffill().bfill()
    prem = f["premium"].reindex(grid).ffill().bfill()

    o = oi[oi["coin"] == coin].set_index("hour")
    oi_usd = o["open_interest_usd"].reindex(grid).ffill().bfill()
    oi_change = np.log(oi_usd).diff()

    l = liq[liq["coin"] == coin].groupby("hour")["notional_usd"].sum()
    liq_h = l.reindex(grid).fillna(0.0)

    ema12 = logc.ewm(span=12, adjust=False).mean()
    ema_dist = logc - ema12

    rv_trail24 = rv2.rolling(24).sum()
    rv_trail5 = rv2.rolling(5).sum()
    rv_trail1 = rv2
    liq_trail24 = liq_h.rolling(24).sum()

    rv_next24 = rv2.rolling(24).sum().shift(-24)
    liq_next1 = liq_h.shift(-1)

    df = pd.DataFrame({
        "f_signed": f_signed,
        "abs_f": f_signed.abs(),
        "premium": prem,
        "ema_dist": ema_dist,
        "oi_change": oi_change,
        "rv_trail24": rv_trail24,
        "liq_trail24": liq_trail24,
        "rv_trail5": rv_trail5,
        "rv_trail1": rv_trail1,
        "rv_next24": rv_next24,
        "liq_next1": liq_next1,
    })
    df = df.replace([np.inf, -np.inf], np.nan)
    return df


def knn_predict(Xtr: np.ndarray, ytr: np.ndarray, Xte: np.ndarray, k: int) -> np.ndarray:
    """Distance-weighted k-NN. Chunked over test rows to bound memory."""
    out = np.empty(len(Xte), dtype=float)
    k = min(k, len(Xtr))
    chunk = 512
    for s in range(0, len(Xte), chunk):
        Xc = Xte[s:s + chunk]
        d2 = ((Xc[:, None, :] - Xtr[None, :, :]) ** 2).sum(axis=2)
        idx = np.argpartition(d2, k - 1, axis=1)[:, :k]
        dd = np.take_along_axis(d2, idx, axis=1)
        w = 1.0 / (dd + 1e-12)
        w /= w.sum(axis=1, keepdims=True)
        out[s:s + chunk] = (w * ytr[idx]).sum(axis=1)
    return out


def ols_predict(Xtr: np.ndarray, ytr: np.ndarray, Xte: np.ndarray) -> np.ndarray:
    A = np.column_stack([np.ones(len(Xtr)), Xtr])
    beta, *_ = np.linalg.lstsq(A, ytr, rcond=None)
    return np.column_stack([np.ones(len(Xte)), Xte]) @ beta


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + _erf(x / np.sqrt(2.0)))


def _erf(x: float) -> float:
    import math
    return math.erf(x)


def _holm(pvals: list[dict]) -> dict:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i]["p"])
    adj = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        val = min(1.0, (m - rank) * pvals[i]["p"])
        prev = max(prev, val)
        adj[i] = prev
    for i in range(m):
        pvals[i]["p_adj"] = adj[i]
        pvals[i]["significant"] = bool(adj[i] < ALPHA_2)
    return {"family": [p["block"] for p in pvals], "alpha": ALPHA_2, "any_significant": any(p["significant"] for p in pvals),
            "tests": pvals}


def main() -> None:
    ph = build_panel_hash()
    print(f"[panel] hash={ph['panel_hash'][:16]} objects={ph['n_hash_objects']}")

    candles = load_source("candles_1h", ["coin", "timestamp", "close", "market_class"], perp_only=True)
    funding = load_source("funding", ["coin", "timestamp", "funding_rate", "premium"])
    oi = load_source("open_interest", ["coin", "timestamp", "open_interest_usd"])
    liq = load_source("liquidations", ["market", "timestamp", "notional_usd"], coin_col="market", strip_perp=True)
    print(f"[load] candles={len(candles):,} funding={len(funding):,} oi={len(oi):,} liq={len(liq):,}")

    coins = sorted(set(candles["coin"]) & set(funding["coin"]) & set(oi["coin"]) & set(liq["coin"]))
    print(f"[universe] coins with all four sources = {len(coins)}")

    train_lo = pd.Timestamp("2025-05-01T00:00:00Z")
    train_hi = pd.Timestamp("2025-11-30T23:00:00Z")
    embargo = pd.Timedelta(hours=PURGE_EMBARGO_H)

    # per-coin, per-block sufficient statistics
    # H1: sum(a/r), sum(log(a/r)), n  for B1 and C2
    # H2: sum((p-y)^2), n, sum(y) for B1 and C2
    per_coin = []
    n_used = 0
    for ci, coin in enumerate(coins):
        df = build_coin_table(coin, candles, funding, oi, liq)
        if df is None:
            continue
        # restrict to walk-forward window 2025-05..2026-04
        df = df[(df.index >= train_lo) & (df.index <= pd.Timestamp("2026-04-30T23:00:00Z"))]
        # train mask with embargo before first test block
        first_test = pd.Timestamp(TEST_BLOCKS[0][0])
        train_mask = (df.index >= train_lo) & (df.index <= train_hi) & (df.index < first_test - embargo)
        if train_mask.sum() < 200:
            continue
        dtr = df[train_mask]
        # train-only 70th percentile liquidation threshold
        q70 = float(np.nanpercentile(dtr["liq_next1"].values, 70))
        df = df.copy()
        df["breach"] = (df["liq_next1"] > q70).astype(float)

        feat_cols = ["f_signed", "abs_f", "premium", "ema_dist", "oi_change", "rv_trail24", "liq_trail24"]
        base_cols = ["rv_trail24", "rv_trail5", "rv_trail1"]
        need = feat_cols + base_cols + ["rv_next24", "breach"]
        dtr = df[train_mask].dropna(subset=need)
        if len(dtr) < 200:
            continue
        mu = dtr[feat_cols].mean().values.copy()
        sd = dtr[feat_cols].std().values.copy()
        sd[sd == 0] = 1.0
        Xtr = ((dtr[feat_cols].values - mu) / sd)
        Xb_tr = dtr[base_cols].values
        y_h1_tr = dtr["rv_next24"].values
        y_h2_tr = dtr["breach"].values
        baserate = float(y_h2_tr.mean())

        for (b0, b1, label) in TEST_BLOCKS:
            bm = (df.index >= pd.Timestamp(b0)) & (df.index <= pd.Timestamp(b1))
            dt = df[bm].dropna(subset=need)
            if len(dt) < 50:
                continue
            Xte = (dt[feat_cols].values - mu) / sd
            Xb_te = dt[base_cols].values
            yh1 = dt["rv_next24"].values
            yh2 = dt["breach"].values
            valid = yh1 > 0
            if valid.sum() < 30:
                continue

            # H1 predictions
            p_b1 = ols_predict(Xb_tr, y_h1_tr, Xb_te)
            p_c2 = knn_predict(Xtr, y_h1_tr, Xte, KNN_K)
            p_b1 = np.clip(p_b1, 1e-12, None)
            p_c2 = np.clip(p_c2, 1e-12, None)
            r = yh1[valid]
            a_b1 = p_b1[valid]; a_c2 = p_c2[valid]
            h1 = {
                "b1": {"s_a_over_r": float((a_b1 / r).sum()), "s_log": float(np.log(a_b1 / r).sum()), "n": int(valid.sum())},
                "c2": {"s_a_over_r": float((a_c2 / r).sum()), "s_log": float(np.log(a_c2 / r).sum()), "n": int(valid.sum())},
            }
            # H2 predictions
            pb1 = np.full(len(dt), baserate)
            pc2 = knn_predict(Xtr, y_h2_tr, Xte, KNN_K)
            pc2 = np.clip(pc2, 0.0, 1.0)
            h2 = {
                "b1": {"s_sq": float(((pb1 - yh2) ** 2).sum()), "n": int(len(dt)), "s_y": float(yh2.sum())},
                "c2": {"s_sq": float(((pc2 - yh2) ** 2).sum()), "n": int(len(dt)), "s_y": float(yh2.sum())},
            }
            per_coin.append({"coin": coin, "block": label, "q70": q70, "h1": h1, "h2": h2})
        n_used += 1
        if (ci + 1) % 25 == 0:
            print(f"[fit] {ci+1}/{len(coins)} coins (used={n_used})")

    # ---- aggregate ----
    def qlike(st):
        return (st["s_a_over_r"] - st["s_log"]) / st["n"] - 1.0

    def brier(st):
        return st["s_sq"] / st["n"]

    def pooled(records, half, model):
        if half == "h1":
            num = sum(r[half][model]["s_a_over_r"] - r[half][model]["s_log"] for r in records)
            den = sum(r[half][model]["n"] for r in records)
            return num / den - 1.0
        else:
            num = sum(r[half][model]["s_sq"] for r in records)
            den = sum(r[half][model]["n"] for r in records)
            return num / den

    blocks = [b[2] for b in TEST_BLOCKS]
    block_results = {}
    for half in ["h1", "h2"]:
        for b in blocks:
            rec = [r for r in per_coin if r["block"] == b]
            q_b1 = pooled(rec, half, "b1"); q_c2 = pooled(rec, half, "c2")
            red = (q_b1 - q_c2) / q_b1 if q_b1 != 0 else 0.0
            block_results[f"{half}_{b}"] = {"b1": q_b1, "c2": q_c2, "reduction": red, "n_coins": len(rec)}

    # overall pooled per half
    overall = {}
    for half in ["h1", "h2"]:
        q_b1 = pooled(per_coin, half, "b1"); q_c2 = pooled(per_coin, half, "c2")
        overall[half] = {"b1": q_b1, "c2": q_c2, "reduction": (q_b1 - q_c2) / q_b1 if q_b1 else 0.0}

    # cluster bootstrap over coins for overall reduction CI
    rng = np.random.default_rng(SEED)
    coin_names = sorted({r["coin"] for r in per_coin})
    by_coin = {c: [r for r in per_coin if r["coin"] == c] for c in coin_names}
    boot = {"h1": [], "h2": []}
    for _ in range(BOOTSTRAP_REPS):
        samp = rng.choice(len(coin_names), size=len(coin_names), replace=True)
        recs = []
        for s in samp:
            recs.extend(by_coin[coin_names[s]])
        for half in ["h1", "h2"]:
            q_b1 = pooled(recs, half, "b1"); q_c2 = pooled(recs, half, "c2")
            boot[half].append((q_b1 - q_c2) / q_b1 if q_b1 else 0.0)
    ci = {}
    for half in ["h1", "h2"]:
        arr = np.array(boot[half])
        ci[half] = {"lo": float(np.percentile(arr, 2.5)), "hi": float(np.percentile(arr, 97.5)),
                    "p_le0": float((arr <= 0).mean())}

    # Holm across the 10 declared blocks (5 per half)
    labels = [f"{h}_{b}" for h in ["h1", "h2"] for b in blocks]
    pvals = []
    for lab in labels:
        half = "h1" if lab.startswith("h1") else "h2"
        block = lab.split("_", 1)[1]
        rec = [r for r in per_coin if r["block"] == block]
        # per-coin reductions for a t-test p-value
        reds = []
        for r in rec:
            qb1 = pooled([r], half, "b1"); qc2 = pooled([r], half, "c2")
            reds.append((qb1 - qc2) / qb1 if qb1 else 0.0)
        reds = np.array(reds)
        n = len(reds)
        if n > 1 and reds.std(ddof=1) > 0:
            tstat = reds.mean() / (reds.std(ddof=1) / np.sqrt(n))
            p = 2 * (1 - _norm_cdf(abs(tstat)))
        else:
            p = 1.0
        pvals.append({"block": lab, "p": float(p), "mean_reduction": float(reds.mean()) if n else 0.0})
    holm = _holm(pvals)

    result = {
        "campaign": "FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z",
        "experiment_id": "FCLR-SIGNAL-EXISTENCE-02",
        "session_utc": SESSION_UTC,
        "panel_hash": ph["panel_hash"],
        "n_hash_objects": ph["n_hash_objects"],
        "n_coins_universe": len(coins),
        "n_coins_used": n_used,
        "n_records": len(per_coin),
        "knn_k": KNN_K,
        "bootstrap_reps": BOOTSTRAP_REPS,
        "materiality_floor": MATERIALITY_FLOOR,
        "purge_embargo_h": PURGE_EMBARGO_H,
        "sequential_look": {"k": 2, "alpha_2": ALPHA_2},
        "overall": overall,
        "block_results": block_results,
        "ci95": ci,
        "holm": holm,
        "per_coin": per_coin,
    }
    (OUT / f"fclr_signalexist02_eval_{SESSION_UTC}.json").write_text(json.dumps(result, indent=2))

    # verdict
    h1_ok = overall["h1"]["reduction"] >= MATERIALITY_FLOOR and ci["h1"]["lo"] > 0
    h2_ok = overall["h2"]["reduction"] >= MATERIALITY_FLOOR and ci["h2"]["lo"] > 0
    # Also check Holm significance at alpha_2
    h1_sig = any(t["significant"] for t in holm["tests"] if t["block"].startswith("h1"))
    h2_sig = any(t["significant"] for t in holm["tests"] if t["block"].startswith("h2"))
    supported = bool((h1_ok and h1_sig) or (h2_ok and h2_sig))
    verdict = "SUPPORTED" if supported else "NOT_SUPPORTED"
    summary = {
        "experiment_id": "FCLR-SIGNAL-EXISTENCE-02",
        "verdict": verdict,
        "h1_reduction": overall["h1"]["reduction"],
        "h2_reduction": overall["h2"]["reduction"],
        "h1_ci95": ci["h1"], "h2_ci95": ci["h2"],
        "h1_materiality_met": h1_ok, "h2_materiality_met": h2_ok,
        "h1_holm_significant": h1_sig, "h2_holm_significant": h2_sig,
        "alpha_2": ALPHA_2,
        "supported": supported,
    }
    (OUT / f"fclr_signalexist02_eval_{SESSION_UTC}_summary.json").write_text(json.dumps(summary, indent=2))
    print("[verdict]", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
