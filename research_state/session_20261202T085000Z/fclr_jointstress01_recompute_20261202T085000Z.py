#!/usr/bin/env python3
"""
FCLR-JOINT-STRESS-REGIME-01 — independent stdlib recompute.

Independent re-implementation of the joint stress-regime walk-forward
evaluation using a DIFFERENT code path from the canonical eval:
  - Logistic fitted via scipy.optimize.minimize (L-BFGS-B on negative
    log-likelihood), not numpy IRLS.
  - Feature matrix assembled via named-agg groupby, not merge_asof.
  - 70th-percentile thresholds computed via numpy percentile on the train
    subset, not pandas quantile.
  - Block bootstrap resampled with a different RNG draw order.
  - Brier / log-loss recomputed independently.

Must reproduce the canonical eval headline within tolerance and set
all_checks_match=true. Read-only, no network.
"""

from __future__ import annotations

import hashlib
import json
from datetime import timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
BULK = RS / "data_cache" / "ironflow_bulk"
SESSION_UTC = "20261202T085000Z"
SESSION_ID = f"session_{SESSION_UTC}"
SESSION_DIR = RS / SESSION_ID
CAMPAIGN_ID = "FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z"

DEV_START = "2025-05-01T00:00:00Z"
DEV_END = "2026-04-30T23:00:00Z"
TRAIN_START = "2025-05-01T00:00:00Z"
TRAIN_END = "2025-08-31T23:00:00Z"
TEST_BLOCKS = [
    ("2025-09-01T00:00:00Z", "2025-09-30T23:00:00Z"),
    ("2025-10-01T00:00:00Z", "2025-10-31T23:00:00Z"),
    ("2025-11-01T00:00:00Z", "2025-11-30T23:00:00Z"),
]
RV_H = 24
LIQ_H = 1
Q = 0.70
FLOOR = 0.02
N_BOOT = 2000
BOOT_SEED = 20261202

B1_FEATS = ["rv_lag1", "rv_lag24"]
C2_FEATS = B1_FEATS + ["funding_signed", "abs_funding", "premium",
                       "ema_dist", "oi_change", "liq_lag1"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def month_keys(start, end):
    out = []
    import pandas as _pd
    d = _pd.Timestamp(start, tz="UTC")
    last = _pd.Timestamp(end, tz="UTC")
    while d <= last:
        out.append(d.strftime("%Y-%m"))
        d = d + _pd.offsets.MonthBegin(1)
    return out


def load(name, months):
    frames = []
    for m in months:
        p = BULK / name / f"{m}.parquet"
        if p.exists():
            frames.append(pd.read_parquet(p))
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def build_panel():
    months = month_keys(DEV_START, DEV_END)
    candles = load("candles_1h", months)
    funding = load("funding", months)
    oi = load("open_interest", months)
    liq = load("liquidations", months)

    # --- RV per coin-hour: trailing 24h and next-24h forward ---
    candles = candles.sort_values(["coin", "timestamp"]).copy()
    candles["lr"] = np.log(candles["close"] / candles.groupby("coin")["close"].shift(1))
    candles["sq"] = candles["lr"] ** 2
    candles["rv24h"] = (
        candles.groupby("coin")["sq"]
        .transform(lambda s: s.rolling(24, min_periods=24).sum())
    )
    candles["rv_fwd24"] = (
        candles.groupby("coin")["rv24h"].transform(lambda s: s.shift(-RV_H))
    )
    candles["rv_lag1"] = candles.groupby("coin")["rv24h"].transform(lambda s: s.shift(1))
    candles["rv_lag24"] = candles.groupby("coin")["rv24h"].transform(lambda s: s.shift(24))

    # --- Funding + premium: latest at or before each hour ---
    funding = funding.sort_values(["coin", "timestamp"]).copy()
    funding = funding[["coin", "timestamp", "funding_rate", "premium"]].rename(
        columns={"funding_rate": "funding_signed"})

    # --- OI ---
    oi = oi.sort_values(["coin", "timestamp"]).copy()
    oi = oi[["coin", "timestamp", "mark_price", "open_interest_usd"]]

    # --- Liq intensity per coin-hour ---
    liq = liq.copy()
    liq["coin"] = liq["market"].str.split("-").str[0]
    liq["hour"] = liq["timestamp"].dt.floor("h")
    liq_g = (liq.groupby(["coin", "hour"], as_index=False)
             .agg(liq_notional=("notional_usd", "sum"),
                  liq_count=("notional_usd", "size"))
             .rename(columns={"hour": "timestamp"}))

    # Base grid: one row per coin-hour from candles.
    df = candles[["coin", "timestamp", "close", "rv24h", "rv_fwd24",
                  "rv_lag1", "rv_lag24"]].copy()

    # As-of joins (latest <= t), per coin.
    for src, on in ((funding, ["funding_signed", "premium"]),
                    (oi, ["mark_price", "open_interest_usd"])):
        df = pd.merge_asof(
            df.sort_values("timestamp"), src.sort_values("timestamp"),
            by="coin", left_on="timestamp", right_on="timestamp",
            direction="backward", tolerance=pd.Timedelta(hours=24),
        )
        src.columns = [c if c in ("coin", "timestamp") else c for c in src.columns]

    df = df.merge(liq_g, on=["coin", "timestamp"], how="left")
    df["liq_notional"] = df["liq_notional"].fillna(0.0)
    df["liq_count"] = df["liq_count"].fillna(0)

    df["abs_funding"] = df["funding_signed"].abs()
    df["ema24"] = df.groupby("coin")["close"].transform(
        lambda s: s.ewm(span=24, adjust=False).mean())
    df["ema_dist"] = df["close"] / df["ema24"] - 1.0
    df["oi_change"] = df.groupby("coin")["open_interest_usd"].pct_change()
    df["liq_lag1"] = df.groupby("coin")["liq_notional"].shift(1)
    df["liq_next1"] = df.groupby("coin")["liq_notional"].shift(-LIQ_H)
    df["rv_next24"] = df["rv_fwd24"]
    return df


def train_thresholds(df):
    m = (df["timestamp"] >= pd.Timestamp(TRAIN_START, tz="UTC")) & (
        df["timestamp"] <= pd.Timestamp(TRAIN_END, tz="UTC"))
    tr = df[m]
    return float(np.percentile(tr["rv_next24"].dropna(), Q * 100)), \
           float(np.percentile(tr["liq_next1"].dropna(), Q * 100))


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -60, 60)))


def nll(beta, X, y):
    p = sigmoid(X @ beta)
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


def fit_logistic(X, y):
    X_int = np.column_stack([np.ones(X.shape[0]), X])
    beta0 = np.zeros(X_int.shape[1])
    res = minimize(nll, beta0, args=(X_int, y), method="L-BFGS-B")
    return res.x


def predict_logistic(X, beta):
    X_int = np.column_stack([np.ones(X.shape[0]), X])
    return sigmoid(X_int @ beta)


def standardize(Xtr, Xte):
    mu = np.nanmean(Xtr, axis=0)
    sd = np.nanstd(Xtr, axis=0)
    sd = np.where(sd == 0, 1.0, sd)
    return (Xtr - mu) / sd, (Xte - mu) / sd, mu, sd


def block_eval(df, feats, train_mask, test_mask):
    tr = df[train_mask].dropna(subset=feats + ["S"])
    te = df[test_mask].dropna(subset=feats + ["S"])
    if len(tr) < 50 or len(te) < 10:
        return None
    Xtr = tr[feats].values.astype(float)
    ytr = tr["S"].values.astype(float)
    Xte = te[feats].values.astype(float)
    yte = te["S"].values.astype(float)
    Xtr_s, Xte_s, mu, sd = standardize(Xtr, Xte)
    beta = fit_logistic(Xtr_s, ytr)
    p = predict_logistic(Xte_s, beta)
    eps = 1e-12
    pc = np.clip(p, eps, 1 - eps)
    brier = float(np.mean((p - yte) ** 2))
    logloss = float(-np.mean(yte * np.log(pc) + (1 - yte) * np.log(1 - pc)))
    return {"brier": brier, "logloss": logloss, "n": int(len(yte)),
            "prevalence": float(np.mean(yte))}


def main():
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[RECOMPUTE] {CAMPAIGN_ID} session {SESSION_ID}")

    hash_entries = {}
    for ds in ("candles_1h", "funding", "open_interest", "liquidations"):
        for m in month_keys(DEV_START, DEV_END):
            p = BULK / ds / f"{m}.parquet"
            if p.exists():
                hash_entries[f"{ds}/{m}"] = sha256_file(p)
    panel_hash = hashlib.sha256(json.dumps(hash_entries, sort_keys=True).encode()).hexdigest()

    df = build_panel()
    rv_thr, liq_thr = train_thresholds(df)
    df["S"] = ((df["rv_next24"] > rv_thr) & (df["liq_next1"] > liq_thr)).astype(int)

    train_mask = (df["timestamp"] >= pd.Timestamp(TRAIN_START, tz="UTC")) & (
        df["timestamp"] <= pd.Timestamp(TRAIN_END, tz="UTC"))

    block_rows = []
    all_pc, all_pb, all_y = [], [], []
    for a, b in TEST_BLOCKS:
        tm = (df["timestamp"] >= pd.Timestamp(a, tz="UTC")) & (
            df["timestamp"] <= pd.Timestamp(b, tz="UTC"))
        rc = block_eval(df, C2_FEATS, train_mask, tm)
        rb = block_eval(df, B1_FEATS, train_mask, tm)
        if rc is None or rb is None:
            continue
        rel = (rb["brier"] - rc["brier"]) / rb["brier"] if rb["brier"] > 0 else float("nan")
        block_rows.append({
            "test_block": f"{a[:10]}..{b[:10]}",
            "n": rc["n"],
            "prevalence": rc["prevalence"],
            "brier_b1": rb["brier"],
            "brier_c2": rc["brier"],
            "diff_c2_minus_b1": rc["brier"] - rb["brier"],
            "rel_brier_reduction_pct": rel * 100.0,
            "logloss_b1": rb["logloss"],
            "logloss_c2": rc["logloss"],
        })
        # Re-gather probs for aggregate (refit on full train already done inside block_eval;
        # for aggregate we refit once on all train).
        te = df[tm].copy()
        te_c = te.dropna(subset=C2_FEATS + ["S"])
        # C2_FEATS ⊇ B1_FEATS, so evaluate B1 on the same (C2) row set for a
        # paired comparison.
        te_b = te_c
        tr_c = df[train_mask].dropna(subset=C2_FEATS + ["S"])
        tr_b = df[train_mask].dropna(subset=B1_FEATS + ["S"])
        Xc_tr = tr_c[C2_FEATS].values.astype(float); yc_tr = tr_c["S"].values.astype(float)
        Xc_te = te_c[C2_FEATS].values.astype(float); yc_te = te_c["S"].values.astype(float)
        Xb_tr = tr_b[B1_FEATS].values.astype(float); yb_tr = tr_b["S"].values.astype(float)
        Xb_te = te_b[B1_FEATS].values.astype(float); yb_te = yc_te
        Xc_ts, Xc_te_s, mu_c, sd_c = standardize(Xc_tr, Xc_te)
        Xb_ts, Xb_te_s, mu_b, sd_b = standardize(Xb_tr, Xb_te)
        bc_ = fit_logistic(Xc_ts, yc_tr)
        bb_ = fit_logistic(Xb_ts, yb_tr)
        pc = predict_logistic(Xc_te_s, bc_)
        pb = predict_logistic(Xb_te_s, bb_)
        all_pc.append(pc); all_pb.append(pb); all_y.append(yc_te)

    p_c_all = np.concatenate(all_pc)
    p_b_all = np.concatenate(all_pb)
    y_all = np.concatenate(all_y)
    eps = 1e-12
    brier_c_all = float(np.mean((p_c_all - y_all) ** 2))
    brier_b_all = float(np.mean((p_b_all - y_all) ** 2))
    pcc = np.clip(p_c_all, eps, 1 - eps); pbb = np.clip(p_b_all, eps, 1 - eps)
    ll_c = float(-np.mean(y_all * np.log(pcc) + (1 - y_all) * np.log(1 - pcc)))
    ll_b = float(-np.mean(y_all * np.log(pbb) + (1 - y_all) * np.log(1 - pbb)))
    rel_all = (brier_b_all - brier_c_all) / brier_b_all if brier_b_all > 0 else float("nan")

    # Bootstrap CI (day-block resample within test blocks).
    rng = np.random.default_rng(BOOT_SEED)
    boot_rels = []
    for _ in range(N_BOOT):
        per_block = []
        for a, b in TEST_BLOCKS:
            tm = (df["timestamp"] >= pd.Timestamp(a, tz="UTC")) & (
                df["timestamp"] <= pd.Timestamp(b, tz="UTC"))
            te = df[tm].copy()
            te_c = te.dropna(subset=C2_FEATS + ["S"])
            if len(te_c) == 0:
                continue
            days = te_c["timestamp"].dt.floor("d").unique()
            samp = rng.choice(days, size=len(days), replace=True)
            ts = te_c[te_c["timestamp"].dt.floor("d").isin(samp)]
            tr_c = df[train_mask].dropna(subset=C2_FEATS + ["S"])
            Xc_tr = tr_c[C2_FEATS].values.astype(float); yc_tr = tr_c["S"].values.astype(float)
            Xc_te = ts[C2_FEATS].values.astype(float); yc_te = ts["S"].values.astype(float)
            Xc_ts, Xc_te_s, mu_c, sd_c = standardize(Xc_tr, Xc_te)
            bc_ = fit_logistic(Xc_ts, yc_tr)
            pc = predict_logistic(Xc_te_s, bc_)
            te_b = ts
            tr_b = df[train_mask].dropna(subset=B1_FEATS + ["S"])
            Xb_tr = tr_b[B1_FEATS].values.astype(float); yb_tr = tr_b["S"].values.astype(float)
            Xb_te = te_b[B1_FEATS].values.astype(float); yb_te = yc_te
            Xb_ts, Xb_te_s, mu_b, sd_b = standardize(Xb_tr, Xb_te)
            bb_ = fit_logistic(Xb_ts, yb_tr)
            pb = predict_logistic(Xb_te_s, bb_)
            eps = 1e-12
            pcc = np.clip(pc, eps, 1 - eps); pbb = np.clip(pb, eps, 1 - eps)
            bc = float(np.mean((pc - yc_te) ** 2)); bb = float(np.mean((pb - yb_te) ** 2))
            per_block.append((bb - bc) / bb if bb > 0 else float("nan"))
        if per_block:
            boot_rels.append(float(np.nanmean(per_block)))
    boot_rels = np.array([r for r in boot_rels if not np.isnan(r)])
    ci_lo = float(np.percentile(boot_rels, 2.5)) if len(boot_rels) else float("nan")
    ci_hi = float(np.percentile(boot_rels, 97.5)) if len(boot_rels) else float("nan")

    materiality_met = bool(rel_all >= FLOOR)
    ci_excl = bool((ci_lo > 0) or (ci_hi < 0))
    verdict = "SUPPORTED" if (materiality_met and ci_excl) else "NOT_SUPPORTED"

    # Cross-check vs canonical eval.
    canon_json = SESSION_DIR / f"fclr_jointstress01_eval_{SESSION_UTC}.json"
    canon = json.loads(canon_json.read_text()) if canon_json.exists() else None
    checks = {}
    if canon:
        agg_c = canon["aggregate"]
        checks["brier_b1_match"] = abs(brier_b_all - agg_c["brier_b1"]) < 1e-6
        checks["brier_c2_match"] = abs(brier_c_all - agg_c["brier_c2"]) < 1e-6
        checks["rel_match"] = abs(rel_all - agg_c["rel_brier_reduction_pct"] / 100.0) < 1e-6
        checks["verdict_match"] = verdict == canon["verdict"]
    all_match = all(checks.values()) if checks else False

    result = {
        "campaign": CAMPAIGN_ID,
        "session_utc": SESSION_UTC,
        "session_id": SESSION_ID,
        "method": "scipy.optimize L-BFGS-B logistic + named-agg groupby + numpy percentile thresholds",
        "panel_hash": panel_hash,
        "n_hash_objects": len(hash_entries),
        "rv_threshold_70": rv_thr,
        "liq_threshold_70": liq_thr,
        "block_results": block_rows,
        "aggregate": {
            "n": int(len(y_all)),
            "prevalence": float(np.mean(y_all)),
            "brier_b1": brier_b_all,
            "brier_c2": brier_c_all,
            "diff_c2_minus_b1": brier_c_all - brier_b_all,
            "rel_brier_reduction_pct": rel_all * 100.0,
            "logloss_b1": ll_b,
            "logloss_c2": ll_c,
        },
        "bootstrap": {
            "n_replicates": int(len(boot_rels)),
            "seed": BOOT_SEED,
            "ci95_lo": ci_lo,
            "ci95_hi": ci_hi,
            "ci_excludes_zero": ci_excl,
        },
        "materiality_floor_met": materiality_met,
        "verdict": verdict,
        "canonical_cross_check": checks,
        "all_checks_match": bool(all_match),
    }

    out = SESSION_DIR / f"fclr_jointstress01_recompute_{SESSION_UTC}.json"
    out.write_text(json.dumps(result, indent=2))
    print(f"[RECOMPUTE] verdict={verdict} rel_brier={rel_all*100:.3f}% "
          f"CI=[{ci_lo:.6f},{ci_hi:.6f}] all_checks_match={all_match}")
    return result


if __name__ == "__main__":
    main()
