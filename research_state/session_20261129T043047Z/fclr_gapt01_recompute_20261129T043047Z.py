#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-01 Phase 3 INDEPENDENT recompute (numpy-only, no eval import).

Re-derives the baseline/candidate QLIKE headline from the frozen ironflow_bulk
cache using an independent implementation (pure numpy OLS + Duan smearing,
train-only standardization, forward 24h liquidation-notional target) and checks
agreement with the canonical Phase 2 evaluation JSON. Read-only, no network.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

EXP = "FCLR-GAP-TRACKA-01"
SESSION = "session_20261129T043047Z"
UTC = "20261129T043047Z"
EPS = 1e-12
CACHE = Path("research_state/data_cache/ironflow_bulk")
OUT = Path("research_state") / SESSION
UNIVERSE = ["BTC", "ETH", "SOL", "BNB", "XRP", "AVAX", "DOGE", "LINK", "SUI"]
MONTHS = [f"{y}-{m:02d}" for y, m in
          [(2025, m) for m in range(6, 13)] + [(2026, m) for m in range(1, 5)]]
TRAIN = ("2025-06-01T00:00:00Z", "2025-11-30T23:59:59Z")
BLOCKS = [
    ("2025-12-07T00:00:00Z", "2026-01-05T23:59:59Z"),
    ("2026-01-12T00:00:00Z", "2026-02-10T23:59:59Z"),
    ("2026-02-17T00:00:00Z", "2026-03-18T23:59:59Z"),
]
BASE = ["lr1", "lr24", "lr168"]
CAND = BASE + ["signed_funding", "abs_funding_trail"]
TARGET = "target_next_liq_notional_24h"


def load(ds, cols):
    fr = []
    for m in MONTHS:
        d = pd.read_parquet(CACHE / ds / f"{m}.parquet", columns=cols)
        fr.append(d)
    df = pd.concat(fr, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def coin_panel(coin):
    mkt = f"{coin}-PERP"
    liq = load("liquidations", ["timestamp", "market", "notional_usd"])
    liq = liq[liq.market == mkt].set_index("timestamp")["notional_usd"].resample("1h").sum()
    fund = load("funding", ["timestamp", "market", "funding_rate"])
    fund = fund[fund.market == mkt].set_index("timestamp")["funding_rate"].resample("1h").mean()
    cand = load("candles_1h", ["timestamp", "market", "close"])
    cand = cand[cand.market == mkt].set_index("timestamp")["close"].sort_index().resample("1h").last()
    p = pd.concat([cand.rename("close"), fund.rename("funding_rate"), liq.rename("liq")], axis=1).sort_index()
    p["funding_rate"] = p["funding_rate"].ffill()
    p["close"] = p["close"].ffill()
    r = np.log(p["close"]).diff()
    r2 = r * r
    p["lr1"] = np.log(r2 + EPS)
    p["lr24"] = np.log(r2.rolling(24, min_periods=24).sum() + EPS)
    p["lr168"] = np.log(r2.rolling(168, min_periods=168).sum() + EPS)
    p["signed_funding"] = p["funding_rate"]
    p["abs_funding_trail"] = p["funding_rate"].abs().rolling(24, min_periods=24).mean()
    p[TARGET] = p["liq"].rolling(24, min_periods=24).sum().shift(-24)
    p["coin"] = coin
    return p


def fit(train, feats):
    m = train[feats + [TARGET]].notna().all(axis=1) & (train[TARGET] > 0)
    tr = train[m]
    mu = tr[feats].mean().values.astype(float)
    sd = tr[feats].std().values.astype(float)
    sd[sd == 0] = 1.0
    X = (tr[feats].values.astype(float) - mu) / sd
    y = np.log1p(tr[TARGET].values.astype(float))
    Xi = np.hstack([np.ones((len(X), 1)), X])
    beta = np.linalg.lstsq(Xi, y, rcond=None)[0]
    smear = float(np.mean(np.exp(y - Xi @ beta)))
    return beta, mu, sd, smear


def pred(model, test, feats):
    beta, mu, sd, smear = model
    m = test[feats + [TARGET]].notna().all(axis=1)
    te = test[m]
    X = (te[feats].values.astype(float) - mu) / sd
    Xi = np.hstack([np.ones((len(X), 1)), X])
    pr = np.maximum(np.expm1(Xi @ beta) * smear, 0.0)
    return te.index, pr, te[TARGET].values.astype(float)


def qlike(y, p):
    m = (y > 0) & (p > 0) & np.isfinite(y) & np.isfinite(p)
    if m.sum() == 0:
        return float("nan")
    ra = y[m] / p[m]
    return float(np.mean(ra - 1.0 - np.log(ra)))


def main():
    panel = pd.concat([coin_panel(c) for c in UNIVERSE]).sort_index()
    tr = panel[(panel.index >= pd.Timestamp(TRAIN[0])) & (panel.index <= pd.Timestamp(TRAIN[1]))]
    bm = fit(tr, BASE)
    cm = fit(tr, CAND)
    Y, BP, CP = [], [], []
    for b0, b1 in BLOCKS:
        te = panel[(panel.index >= pd.Timestamp(b0)) & (panel.index <= pd.Timestamp(b1))]
        bi, bpr, yb = pred(bm, te, BASE)
        ci, cpr, _ = pred(cm, te, CAND)
        common = bi.intersection(ci)
        BP.append(pd.Series(bpr, index=bi).loc[common].values)
        CP.append(pd.Series(cpr, index=ci).loc[common].values)
        Y.append(pd.Series(yb, index=bi).loc[common].values)
    y = np.concatenate(Y)
    bp = np.concatenate(BP)
    cp = np.concatenate(CP)
    qb = qlike(y, bp)
    qc = qlike(y, cp)
    rel = (qb - qc) / qb if qb > 0 else float("nan")

    ev = json.load(open(OUT / f"fclr_gapt01_eval_{UTC}.json"))
    e_b = ev["metrics"]["baseline"]["qlike"]
    e_c = ev["metrics"]["candidate"]["qlike"]
    e_rel = ev["relative_qlike_improvement"]
    e_n = ev["n_forecasts"]

    tol = 1e-4
    checks = {
        "baseline_qlike_match": abs(qb - e_b) <= tol,
        "candidate_qlike_match": abs(qc - e_c) <= tol,
        "relative_improvement_match": abs(rel - e_rel) <= tol,
        "n_forecasts_match": int(len(y)) == int(e_n),
        "finite_metrics": bool(np.isfinite(qb) and np.isfinite(qc)),
        "verdict_consistent": (ev["verdict"] == "NOT_SUPPORTED" and rel < 0.02),
    }
    all_match = all(checks.values())
    out = {
        "experiment_id": EXP,
        "session_id": SESSION,
        "session_utc": UTC,
        "method": "independent numpy-only OLS + Duan smearing, train-only standardization, forward-24h liquidation-notional target",
        "n_checks": len(checks),
        "checks": checks,
        "recomputed": {"qlike_baseline": qb, "qlike_candidate": qc,
                       "relative_improvement": rel, "n_forecasts": int(len(y))},
        "canonical": {"qlike_baseline": e_b, "qlike_candidate": e_c,
                      "relative_improvement": e_rel, "n_forecasts": e_n},
        "tolerance": tol,
        "all_checks_match": all_match,
    }
    (OUT / f"fclr_gapt01_recompute_{UTC}.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({"all_checks_match": all_match, "checks": checks,
                      "recomputed": out["recomputed"]}, indent=2))
    return 0 if all_match else 1


if __name__ == "__main__":
    raise SystemExit(main())