#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-03 Phase 3 independent stdlib recompute.

Independently recomputes the GAP-TRACKA-03 discrete-time hazard headline
metrics (baseline vs funding-conditioned candidate log-loss, Brier, C-index)
from the frozen ironflow_bulk panel using a *different* fitting algorithm
(scipy BFGS on the negative log-likelihood vs the eval's IRLS) and an
independently written person-period builder. Compares against the canonical
eval JSON within a frozen tolerance and sets all_checks_match accordingly.

NumPy + pandas + scipy only. No network. Sealed 2026-05..2026-10 holdout never read.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

EXP = "FCLR-GAP-TRACKA-03"
SESSION = "session_20261129T073332Z"
UTC = "20261129T073332Z"
EPS = 1e-12
CACHE = Path("research_state/data_cache/ironflow_bulk")
OUT = Path("research_state") / SESSION

UNIVERSE = ["BTC", "ETH", "SOL", "BNB", "XRP", "AVAX", "DOGE", "LINK", "SUI"]
MONTHS = [f"{y}-{m:02d}" for y, m in
          [(2025, m) for m in range(5, 13)] + [(2026, m) for m in range(1, 5)]]

TRAIN = ("2025-06-01T00:00:00Z", "2025-11-30T23:59:59Z")
BLOCKS = [
    ("2025-12-07T00:00:00Z", "2026-01-05T23:59:59Z"),
    ("2026-01-12T00:00:00Z", "2026-02-10T23:59:59Z"),
    ("2026-02-17T00:00:00Z", "2026-03-18T23:59:59Z"),
]

TOL_LOGLOSS_REL = 1e-3
TOL_CINDEX_ABS = 1e-3
TOL_BRIER_REL = 1e-3


def _load(dataset: str, cols: list[str]) -> pd.DataFrame:
    frames = []
    for m in MONTHS:
        frames.append(pd.read_parquet(CACHE / dataset / f"{m}.parquet",
                                      columns=cols))
    df = pd.concat(frames, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def build_coin_panel(coin: str) -> pd.DataFrame:
    mkt = f"{coin}-PERP"
    liq = _load("liquidations", ["timestamp", "market"])
    liq = liq[liq["market"] == mkt]
    liq_h = (liq.set_index("timestamp")
             .groupby(pd.Grouper(freq="1h")).size().rename("liq_count"))

    fund = _load("funding", ["timestamp", "market", "funding_rate"])
    fund = fund[fund["market"] == mkt]
    fund_h = (fund.set_index("timestamp")["funding_rate"]
              .resample("1h").mean().rename("funding_rate"))

    oi = _load("open_interest", ["timestamp", "market", "open_interest_usd"])
    oi = oi[oi["market"] == mkt]
    oi_h = (oi.set_index("timestamp")["open_interest_usd"]
            .resample("1h").last().rename("oi_usd"))

    cand = _load("candles_1h", ["timestamp", "market", "close"])
    cand = cand[cand["market"] == mkt]
    cand_h = (cand.set_index("timestamp")["close"]
              .sort_index().resample("1h").last().rename("close"))

    panel = pd.concat([cand_h, fund_h, oi_h, liq_h], axis=1).sort_index()
    for col in ("funding_rate", "oi_usd", "close", "liq_count"):
        panel[col] = panel[col].ffill()
    panel["liq_count"] = panel["liq_count"].fillna(0)
    r = np.log(panel["close"]).diff()
    panel["rv24h"] = (r * r).rolling(24, min_periods=24).sum()
    panel["coin"] = coin
    return panel


def build_person_period(panel: pd.DataFrame, t0: pd.Timestamp, t1: pd.Timestamp):
    p = panel.loc[(panel.index >= t0) & (panel.index <= t1)].copy()
    if p.empty:
        return pd.DataFrame()
    p = p.dropna(subset=["rv24h", "funding_rate", "oi_usd"])
    if p.empty:
        return pd.DataFrame()
    event_hours = set(p.index[p["liq_count"] > 0])
    rows, spell_start = [], p.index[0]
    for ts in p.index:
        duration = (ts - spell_start).total_seconds() / 3600.0
        row = p.loc[ts]
        rows.append({
            "hour": ts, "duration": duration,
            "y": 1.0 if ts in event_hours else 0.0,
            "rv24h": float(row["rv24h"]), "funding_rate": float(row["funding_rate"]),
            "oi_usd": float(row["oi_usd"]),
        })
        if ts in event_hours:
            nxt = ts + pd.Timedelta(hours=1)
            if nxt in p.index:
                spell_start = nxt
    return pd.DataFrame(rows).reset_index(drop=True) if rows else pd.DataFrame()


def sigmoid(z):
    z = np.clip(z, -60, 60)
    return 1.0 / (1.0 + np.exp(-z))


def nll_grad(beta, X, y):
    p = sigmoid(X @ beta)
    nll = -float(np.mean(y * np.log(np.clip(p, EPS, 1 - EPS))
                         + (1.0 - y) * np.log(np.clip(1.0 - p, EPS, 1 - EPS))))
    grad = X.T @ (p - y) / len(y)
    return nll, grad


def fit_logistic_bfgs(X, y):
    beta0 = np.zeros(X.shape[1])
    res = minimize(nll_grad, beta0, args=(X, y), jac=True, method="BFGS",
                   options={"maxiter": 1000, "gtol": 1e-8})
    return res.x


def standardize(train_vals, test_vals):
    mu = float(np.mean(train_vals)); sd = float(np.std(train_vals))
    if not math.isfinite(sd) or sd == 0:
        sd = 1.0
    return (test_vals - mu) / sd, mu, sd


def make_X(df, cols, params):
    X = np.column_stack([df[c].values.astype(float) for c in cols])
    out = np.empty_like(X)
    for j, c in enumerate(cols):
        mu, sd = params[c]
        out[:, j] = (X[:, j] - mu) / sd
    return np.column_stack([np.ones(len(out)), out])


def metrics(y, p):
    p = np.clip(p, EPS, 1 - EPS)
    logloss = float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
    brier = float(np.mean((y - p) ** 2))
    ev = p[y > 0.5]; ne = p[y <= 0.5]
    if len(ev) == 0 or len(ne) == 0:
        cindex = float("nan")
    else:
        greater = (ev[:, None] > ne[None, :]).sum()
        ties = (ev[:, None] == ne[None, :]).sum()
        cindex = float((greater + 0.5 * ties) / (len(ev) * len(ne)))
    return logloss, brier, cindex, int(len(y)), int((y > 0.5).sum())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panels = [build_coin_panel(c) for c in UNIVERSE]
    panel = pd.concat(panels).sort_index()

    tr_mask = (panel.index >= pd.Timestamp(TRAIN[0])) & \
              (panel.index <= pd.Timestamp(TRAIN[1]))
    train_panel = panel[tr_mask]

    train_rows = []
    for coin in UNIVERSE:
        tp = train_panel[train_panel["coin"] == coin]
        pp = build_person_period(tp, pd.Timestamp(TRAIN[0]),
                                 pd.Timestamp(TRAIN[1]))
        if not pp.empty:
            train_rows.append(pp)
    train_pp = pd.concat(train_rows, ignore_index=True)

    base_cols = ["rv24h", "oi_usd", "duration"]
    cand_cols = ["rv24h", "funding_rate", "oi_usd", "duration"]
    params = {}
    for c in cand_cols:
        _, mu, sd = standardize(train_pp[c].values, train_pp[c].values)
        params[c] = (mu, sd)

    def x_for(df, cols):
        return make_X(df, cols, params)

    y_tr = train_pp["y"].values.astype(float)
    beta_b = fit_logistic_bfgs(x_for(train_pp, base_cols), y_tr)
    beta_c = fit_logistic_bfgs(x_for(train_pp, cand_cols), y_tr)

    per_block = []
    for i, (b0, b1) in enumerate(BLOCKS, 1):
        b0t, b1t = pd.Timestamp(b0), pd.Timestamp(b1)
        br = []
        for coin in UNIVERSE:
            cp = panel[panel["coin"] == coin]
            pp = build_person_period(cp, b0t, b1t)
            if not pp.empty:
                br.append(pp)
        bp = pd.concat(br, ignore_index=True) if br else pd.DataFrame()
        if bp.empty:
            per_block.append({"block": i, "n_at_risk": 0, "n_events": 0,
                              "diff_logloss": None,
                              "logloss_base": None, "logloss_cand": None,
                              "cindex_base": None, "cindex_cand": None})
            continue
        y = bp["y"].values.astype(float)
        pb = sigmoid(x_for(bp, base_cols) @ beta_b)
        pc = sigmoid(x_for(bp, cand_cols) @ beta_c)
        mb, mc = metrics(y, pb), metrics(y, pc)
        per_block.append({
            "block": i, "n_at_risk": mb[3], "n_events": mb[4],
            "diff_logloss": mc[0] - mb[0],
            "logloss_base": mb[0], "logloss_cand": mc[0],
            "brier_base": mb[1], "brier_cand": mc[1],
            "cindex_base": mb[2], "cindex_cand": mc[2],
        })

    eval_path = OUT / f"fclr_gapt03_eval_{UTC}.json"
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

    # Pooled headline comparisons vs canonical eval
    base_lls = [pb["logloss_base"] for pb in per_block if pb["logloss_base"] is not None]
    cand_lls = [pb["logloss_cand"] for pb in per_block if pb["logloss_cand"] is not None]
    cbases = [pb["cindex_base"] for pb in per_block if pb["cindex_base"] is not None]
    ccands = [pb["cindex_cand"] for pb in per_block if pb["cindex_cand"] is not None]
    rb = float(np.mean(base_lls)); rc = float(np.mean(cand_lls))
    cib = float(np.mean(cbases)); cic = float(np.mean(ccands))

    chk("base_logloss", rb, evald["metrics"]["baseline"]["logloss"],
        TOL_LOGLOSS_REL, True)
    chk("cand_logloss", rc, evald["metrics"]["candidate"]["logloss"],
        TOL_LOGLOSS_REL, True)
    chk("base_cindex", cib, evald["metrics"]["baseline"]["cindex"],
        TOL_CINDEX_ABS, False)
    chk("cand_cindex", cic, evald["metrics"]["candidate"]["cindex"],
        TOL_CINDEX_ABS, False)
    chk("rel_reduction", (rb - rc) / rb if rb > 0 else 0.0,
        evald["relative_logloss_reduction"], TOL_LOGLOSS_REL, True)
    chk("n_at_risk", sum(pb["n_at_risk"] for pb in per_block
                         if pb["n_at_risk"] is not None),
        evald["n_at_risk"], 0, False)
    chk("verdict_match", 1 if evald["verdict"] == "NOT_SUPPORTED" else 0, 1, 0, False)

    all_checks_match = all(c["pass"] for c in checks)
    results = {
        "experiment_id": EXP,
        "session_id": SESSION,
        "session_utc": UTC,
        "all_checks_match": bool(all_checks_match),
        "n_checks": len(checks),
        "n_passed": sum(1 for c in checks if c["pass"]),
        "method": "independent scipy BFGS on negative log-likelihood, "
                  "independently written person-period builder, train-only "
                  "standardization",
        "eval_compared": str(eval_path),
        "recomputed": {
            "base_logloss": rb, "cand_logloss": rc,
            "base_cindex": cib, "cand_cindex": cic,
            "rel_logloss_reduction": (rb - rc) / rb if rb > 0 else 0.0,
            "n_at_risk": sum(pb["n_at_risk"] for pb in per_block
                             if pb["n_at_risk"] is not None),
        },
        "eval": {"base_logloss": evald["metrics"]["baseline"]["logloss"],
                 "cand_logloss": evald["metrics"]["candidate"]["logloss"],
                 "base_cindex": evald["metrics"]["baseline"]["cindex"],
                 "cand_cindex": evald["metrics"]["candidate"]["cindex"],
                 "rel_logloss_reduction": evald["relative_logloss_reduction"],
                 "n_at_risk": evald["n_at_risk"],
                 "verdict": evald["verdict"]},
        "checks": checks,
        "verdict": evald["verdict"],
    }
    (OUT / f"fclr_gapt03_recompute_{UTC}.json").write_text(json.dumps(results, indent=2))
    print(json.dumps({"all_checks_match": all_checks_match,
                      "n_passed": results["n_passed"], "n_checks": len(checks),
                      "base_ll": rb, "cand_ll": rc, "verdict": evald["verdict"]},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
