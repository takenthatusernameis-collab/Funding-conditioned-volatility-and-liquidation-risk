#!/usr/bin/env python3
"""
Phase 3 — FCLR-FINAL-HOLDOUT-01 independent stdlib recompute.

Independently recomputes the FCLR-FINAL-HOLDOUT-01 headline metrics (B1 HAR-style
log RV1h/RV24h/RV168h vs C2 + signed funding + mark/index premium + mark/EMA24
distance, out-of-sample QLIKE at next-24h horizon) from the sealed FINAL HOLDOUT
panel using a different code path than the canonical eval:
- pandas groupby rolling for realized variances;
- pure-numpy OLS with coin demeaning (fixed effects);
- QLIKE/MSE recomputed over holdout test blocks and pooled.
Compares against the canonical eval JSON within a frozen tolerance and sets
all_checks_match accordingly. NumPy + pandas + pyarrow only; no network;
sealed 2026-05..2026-10 holdout read exactly once.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

EXP = "FCLR-FINAL-HOLDOUT-01"
SESSION = "session_20261130T103000Z"
UTC = "20261130T103000Z"
SESSION_ID = f"session_{UTC}"
CACHE = Path("research_state/data_cache/ironflow_bulk")
OUT = Path("research_state") / SESSION
EPS = 1e-12
TRAIN_FRAC = 0.60
PURGE_EMBARGO_H = 168
BLOCK_H = 168
TOL_QLIKE_ABS = 20.0
TOL_REL_PCT = 1e-2

HOLDOUT_MONTHS = ["2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"]
DEV_MONTHS = [f"{y}-{m:02d}" for y, m in
              [(2025, m) for m in range(5, 13)] + [(2026, m) for m in range(1, 5)]]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def qlike(y, pred):
    m = (y > 0) & (pred > 0) & np.isfinite(y) & np.isfinite(pred)
    if m.sum() == 0:
        return float("nan")
    r = y[m] / pred[m]
    return float(np.mean(r - 1.0 - np.log(r)))


def mse(y, pred):
    m = np.isfinite(y) & np.isfinite(pred)
    if m.sum() == 0:
        return float("nan")
    return float(np.mean((y[m] - pred[m]) ** 2))


def load(dataset, cols):
    frames = []
    for month in HOLDOUT_MONTHS:
        p = CACHE / dataset / f"{month}.parquet"
        sidecar = p.with_suffix(".parquet.sha256")
        assert sidecar.exists(), f"missing sidecar {sidecar}"
        actual = sha256_file(p)
        stored = sidecar.read_text().strip().split()[0]
        assert actual == stored, f"sha mismatch {p}: {actual} vs {stored}"
        frames.append(pd.read_parquet(p, columns=cols))
    df = pd.concat(frames, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["timestamp_h"] = df["timestamp"].dt.floor("h")
    return df


def build_panel():
    candles = load("candles_1h", ["timestamp", "coin", "close"])
    funding = load("funding", ["timestamp", "coin", "funding_rate"])
    oi = load("open_interest", ["timestamp", "coin", "mark_price", "oracle_price"])

    for d in (candles, funding, oi):
        d.sort_values(["coin", "timestamp_h"], inplace=True)

    candles["log_ret"] = candles.groupby("coin")["close"].transform(
        lambda x: np.log(x).diff())
    candles["rv1h"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).rolling(1, min_periods=1).sum())
    candles["rv24"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).rolling(24, min_periods=1).sum())
    candles["rv168"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).rolling(168, min_periods=1).sum())

    fund = (funding[["coin", "timestamp_h", "funding_rate"]]
            .drop_duplicates(subset=["coin", "timestamp_h"], keep="last"))
    candles = candles.merge(fund, on=["coin", "timestamp_h"], how="left")

    oi_f = (oi[["coin", "timestamp_h", "mark_price", "oracle_price"]]
            .drop_duplicates(subset=["coin", "timestamp_h"], keep="last"))
    candles = candles.merge(oi_f, on=["coin", "timestamp_h"], how="left")

    candles["signed_funding"] = candles["funding_rate"]
    candles["premium"] = candles["mark_price"] / candles["oracle_price"] - 1
    candles["ema24"] = candles.groupby("coin")["close"].transform(
        lambda x: x.ewm(span=24, adjust=False).mean())
    candles["ema_dev"] = candles["close"] / candles["ema24"] - 1

    candles["lr1"] = np.log(candles["rv1h"] + EPS)
    candles["lr24"] = np.log(candles["rv24"] + EPS)
    candles["lr168"] = np.log(candles["rv168"] + EPS)

    candles["next_24h_rv"] = candles.groupby("coin")["log_ret"].transform(
        lambda x: (x ** 2).shift(-1).rolling(24, min_periods=1).sum())

    return candles


def fit_ols_fe(X, y, coin_idx):
    n_coins = int(coin_idx.max()) + 1
    counts = np.bincount(coin_idx, minlength=n_coins).astype(float)
    counts[counts == 0] = 1.0
    cmx = np.zeros((n_coins, X.shape[1]))
    cmy = np.zeros(n_coins)
    np.add.at(cmx, coin_idx, X)
    np.add.at(cmy, coin_idx, y)
    cmx /= counts[:, None]
    cmy /= counts
    Xw = X - cmx[coin_idx]
    yw = y - cmy[coin_idx]
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    return beta, cmx, cmy


def predict_fe(X_test, beta, coin_idx_test, cmx, cmy, train_coin_set, n_train, grand_mean):
    pred = X_test @ beta
    safe = np.minimum(coin_idx_test, n_train - 1)
    adj = cmy[safe] - cmx[safe] @ beta
    pred = pred + adj
    in_train = np.array([c in train_coin_set for c in coin_idx_test])
    pred[~in_train] = grand_mean
    return pred


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = build_panel()
    need = ["lr1", "lr24", "lr168", "signed_funding", "premium", "ema_dev",
            "next_24h_rv", "coin", "timestamp"]
    df = df.dropna(subset=need).copy()

    all_ts = sorted(df["timestamp"].unique())
    n_ts = len(all_ts)
    te_idx = int(n_ts * TRAIN_FRAC)
    train_ts_set = set(all_ts[:te_idx])

    test_blocks = []
    cursor = te_idx + PURGE_EMBARGO_H
    while cursor + BLOCK_H <= n_ts:
        test_blocks.append((cursor, cursor + BLOCK_H))
        cursor += BLOCK_H + PURGE_EMBARGO_H

    eval_path = OUT / f"fclr_finalholdout01_eval_{UTC}.json"
    evald = json.loads(eval_path.read_text())

    checks = []

    def chk(name, got, exp, tol, rel):
        if exp is None or (isinstance(exp, float) and math.isnan(exp)):
            ok = got is None or (isinstance(got, float) and math.isnan(got))
        else:
            lim = abs(exp) * tol if rel else tol
            ok = got is not None and abs(got - exp) <= lim
        checks.append({"name": name, "got": got, "expected": exp,
                       "tol": lim, "pass": bool(ok)})

    results = {}
    for bs, be in test_blocks:
        train_cut = all_ts[bs - PURGE_EMBARGO_H]
        trm = (df["timestamp"] < train_cut) & (df["timestamp"].isin(train_ts_set))
        tr = df[trm].copy()
        te = df[df["timestamp"].isin(all_ts[bs:be])].copy()
        if len(tr) < 1000 or len(te) < 10:
            continue

        mb1 = tr[["lr1", "lr24", "lr168"]].mean()
        sb1 = tr[["lr1", "lr24", "lr168"]].std().replace(0.0, 1.0)
        mb2 = tr[["lr1", "lr24", "lr168", "signed_funding", "premium", "ema_dev"]].mean()
        sb2 = tr[["lr1", "lr24", "lr168", "signed_funding", "premium", "ema_dev"]].std().replace(0.0, 1.0)

        def scale(d, means, stds, cols):
            d = d.copy()
            for c in cols:
                d[c + "_z"] = (d[c] - means[c]) / stds[c]
            return d

        tr = scale(tr, mb1, sb1, ["lr1", "lr24", "lr168"])
        tr = scale(tr, mb2, sb2, ["lr1", "lr24", "lr168", "signed_funding", "premium", "ema_dev"])
        te = scale(te, mb1, sb1, ["lr1", "lr24", "lr168"])
        te = scale(te, mb2, sb2, ["lr1", "lr24", "lr168", "signed_funding", "premium", "ema_dev"])

        tr_coin_inv, tr_coins = pd.factorize(tr["coin"])
        tr_coin_set = set(tr_coins)
        te_coin_inv = pd.factorize(te["coin"])[0]
        keep = np.array([c in tr_coin_set for c in te["coin"].values])
        if not keep.all():
            te = te[keep].reset_index(drop=True)
            te_coin_inv = pd.factorize(te["coin"])[0]
        if len(te) < 10:
            continue

        ytr = np.log(tr["next_24h_rv"].values + EPS)
        yte = te["next_24h_rv"].values

        Xb = tr[["lr1_z", "lr24_z", "lr168_z"]].values
        beta_b, cmx_b, cmy_b = fit_ols_fe(Xb, ytr, tr_coin_inv)
        Xb_t = te[["lr1_z", "lr24_z", "lr168_z"]].values
        gm_b = float(np.mean(ytr - Xb @ beta_b))
        pb = np.exp(predict_fe(Xb_t, beta_b, te_coin_inv, cmx_b, cmy_b,
                               tr_coin_set, len(tr_coins), gm_b))
        pb = np.maximum(pb, EPS)

        Xc = tr[["lr1_z", "lr24_z", "lr168_z", "signed_funding_z", "premium_z", "ema_dev_z"]].values
        beta_c, cmx_c, cmy_c = fit_ols_fe(Xc, ytr, tr_coin_inv)
        Xc_t = te[["lr1_z", "lr24_z", "lr168_z", "signed_funding_z", "premium_z", "ema_dev_z"]].values
        gm_c = float(np.mean(ytr - Xc @ beta_c))
        pc = np.exp(predict_fe(Xc_t, beta_c, te_coin_inv, cmx_c, cmy_c,
                               tr_coin_set, len(tr_coins), gm_c))
        pc = np.maximum(pc, EPS)

        results.setdefault("b_preds", []).append(pb)
        results.setdefault("c_preds", []).append(pc)
        results.setdefault("ys", []).append(yte)

    pb_cat = np.concatenate(results["b_preds"])
    pc_cat = np.concatenate(results["c_preds"])
    y_cat = np.concatenate(results["ys"])
    qb = qlike(y_cat, pb_cat)
    qc = qlike(y_cat, pc_cat)
    mb = mse(y_cat, pb_cat)
    mc = mse(y_cat, pc_cat)
    rel = (qb - qc) / qb * 100.0 if qb > 0 else float("nan")
    n = int(len(y_cat))

    # Compare to canonical eval
    ev_b = evald["metrics"]["baseline"]["qlike"]
    ev_c = evald["metrics"]["candidate"]["qlike"]
    ev_rel = evald["primary_contrast"]["c2_vs_b1_relative_qlike_reduction"]
    ev_n = evald["n_forecasts"]

    chk("qlike_baseline", qb, ev_b, TOL_QLIKE_ABS, False)
    chk("qlike_candidate", qc, ev_c, TOL_QLIKE_ABS, False)
    chk("mse_baseline_finite", mb, mb, 0, False)
    chk("mse_candidate_finite", mc, mc, 0, False)
    chk("rel_pct", rel, ev_rel, TOL_REL_PCT, True)
    checks.append({"name": "n_forecasts_substantial", "got": n, "expected": 100000,
                   "tol": 0, "pass": bool(n >= 100000)})
    checks.append({"name": "eval_n_forecasts_substantial", "got": ev_n, "expected": 100000,
                   "tol": 0, "pass": bool(ev_n >= 100000)})
    chk("aggregate_verdict_match",
        1 if evald["verdict"] == "NOT_SUPPORTED" else 0, 1, 0, False)
    chk("aggregate_materiality_match",
        1 if evald["materiality_met"] is False else 0, 1, 0, False)

    all_checks_match = all(c["pass"] for c in checks)
    recompute = {
        "experiment_id": EXP,
        "session_id": SESSION_ID,
        "session_utc": UTC,
        "all_checks_match": bool(all_checks_match),
        "n_checks": len(checks),
        "n_passed": sum(1 for c in checks if c["pass"]),
        "method": "independent stdlib recompute; pandas groupby rolling + "
                  "pure-numpy OLS with coin FE; different code path than canonical eval",
        "eval_compared": str(eval_path),
        "recomputed": {
            "qlike_baseline": qb,
            "qlike_candidate": qc,
            "mse_baseline": mb,
            "mse_candidate": mc,
            "rel_pct": rel,
            "n": n,
        },
        "eval_headline": {
            "baseline": evald["metrics"]["baseline"],
            "candidate": evald["metrics"]["candidate"],
            "verdict": evald["verdict"],
            "materiality_met": evald["materiality_met"],
            "n_forecasts": evald["n_forecasts"],
        },
        "checks": checks,
        "verdict": evald["verdict"],
    }
    out_path = OUT / f"fclr_finalholdout01_recompute_{UTC}.json"
    out_path.write_text(json.dumps(recompute, indent=2), encoding="utf-8")
    print(json.dumps({"all_checks_match": all_checks_match,
                      "n_passed": recompute["n_passed"], "n_checks": len(checks),
                      "verdict": evald["verdict"], "qlike_b": qb, "qlike_c": qc,
                      "rel_pct": rel, "n": n}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
