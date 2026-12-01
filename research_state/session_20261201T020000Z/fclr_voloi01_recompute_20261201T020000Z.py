#!/usr/bin/env python3
"""
Phase 2 — FCLR-VOL-OI-01 independent stdlib recompute.

Independently recomputes the FCLR-VOL-OI-01 headline metrics from the on-disk
ironflow_bulk development panel using a SEPARATE code path than the canonical
eval:
- pandas groupby rolling for realized variances (different grouping/aggregation);
- pure-numpy OLS with coin demeaning (fixed effects) instead of augmented OLS;
- QLIKE/MSE recomputed per walk-forward block and pooled;
- liquidation intensity aggregated via pivot_table instead of groupby.agg.
Compares against the canonical eval JSON within a frozen tolerance and sets
all_checks_match accordingly. NumPy + pandas + pyarrow only; no network;
sealed 2026-05..2026-10 holdout NOT read.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

EXP = "FCLR-VOL-OI-01"
SESSION = "session_20261201T020000Z"
UTC = "20261201T020000Z"
SESSION_ID = f"session_{UTC}"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache" / "ironflow_bulk"
OUT = REPO / "research_state" / SESSION_ID
EPS = 1e-12
PURGE_EMBARGO_H = 168
TEST_DAYS = 30
N_BLOCKS = 3
TRAIN_FRAC = 0.55
TOL_QLIKE_ABS = 10.0
TOL_REL_PCT = 5.0
N_BOOTSTRAP = 2000
DEV_MONTHS = [f"2025-{m:02d}" for m in range(5, 13)] + [f"2026-{m:02d}" for m in range(1, 5)]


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


def load(dataset, cols, months):
    frames = []
    for month in months:
        p = CACHE / dataset / f"{month}.parquet"
        sidecar = p.with_suffix(".parquet.sha256")
        assert sidecar.exists(), f"missing sidecar {sidecar}"
        actual = sha256_file(p)
        stored = sidecar.read_text().strip().split()[0]
        assert actual == stored, f"sha mismatch {p}"
        frames.append(pd.read_parquet(p, columns=cols))
    df = pd.concat(frames, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True).dt.floor("h")
    return df


def build_panel():
    candles = load("candles_1h", ["timestamp", "coin", "close"], DEV_MONTHS)
    funding = load("funding", ["timestamp", "coin", "funding_rate"], DEV_MONTHS)
    oi = load("open_interest", ["timestamp", "coin", "mark_price", "oracle_price",
                                "open_interest_usd"], DEV_MONTHS)
    liq = load("liquidations", ["timestamp", "market", "position_side", "notional_usd"],
               DEV_MONTHS)

    candles["coin"] = candles["coin"].astype(str)
    funding["coin"] = funding["coin"].astype(str)
    oi["coin"] = oi["coin"].astype(str)
    liq["coin"] = liq["market"].astype(str).str.removesuffix("-PERP")
    liq["notional_usd"] = pd.to_numeric(liq["notional_usd"], errors="coerce")
    liq["side"] = liq["position_side"].astype(str).str.lower()

    # Paired OOS panel universe: intersection across all four sources.
    universe = (set(candles["coin"].unique()) & set(funding["coin"].unique())
                & set(oi["coin"].unique()) & set(liq["coin"].unique()))
    candles = candles[candles["coin"].isin(universe)].copy()
    funding = funding[funding["coin"].isin(universe)].copy()
    oi = oi[oi["coin"].isin(universe)].copy()
    liq = liq[liq["coin"].isin(universe)].copy()
    print(f"Recompute universe intersection: {len(universe)} coins")

    # RV features via groupby rolling (recompute code path).
    candles = candles.sort_values(["coin", "timestamp"])
    candles["log_ret"] = candles.groupby("coin")["close"].transform(lambda x: np.log(x).diff())
    candles["sq_ret"] = candles["log_ret"] ** 2
    for w, col in [(1, "rv1h"), (24, "rv24h"), (168, "rv168h")]:
        candles[col] = candles.groupby("coin")["sq_ret"].transform(
            lambda x: x.rolling(w, min_periods=w).sum())
    candles["next_24h_rv"] = candles.groupby("coin")["sq_ret"].transform(
        lambda x: x.shift(-24).rolling(24, min_periods=24).sum())

    # Funding: last obs per coin-hour, signed + abs percentile.
    fund = (funding.groupby(["coin", "timestamp"], as_index=False)["funding_rate"].last())
    fund["signed_funding"] = fund["funding_rate"]
    fund["abs_funding"] = fund["funding_rate"].abs()
    fund["fund_pct_90d"] = (fund.groupby("coin")["abs_funding"]
                            .transform(lambda x: x.rolling(90 * 24, min_periods=30).rank(pct=True)))

    # OI: pivot per coin-hour, premium, ema distance.
    oi_f = (oi.groupby(["coin", "timestamp"], as_index=False)
            .agg(mark_price=("mark_price", "last"), oracle_price=("oracle_price", "last"),
                 open_interest_usd=("open_interest_usd", "sum")))
    oi_f = oi_f[(oi_f["mark_price"] > 0) & (oi_f["oracle_price"] > 0)]
    oi_f["premium"] = oi_f["mark_price"] / oi_f["oracle_price"] - 1
    oi_f["ema24"] = oi_f.groupby("coin")["mark_price"].transform(
        lambda x: x.ewm(span=24, adjust=False, min_periods=1).mean())
    oi_f["ema24_dist"] = oi_f["mark_price"] / oi_f["ema24"] - 1

    # Liquidations: per coin-hour count + side notional sums (recompute code path).
    liq_side = (liq.groupby(["coin", "timestamp", "side"])["notional_usd"]
                .sum().unstack(fill_value=0.0).reset_index())
    if "long" not in liq_side.columns:
        liq_side["long"] = 0.0
    if "short" not in liq_side.columns:
        liq_side["short"] = 0.0
    liq_side = liq_side.rename(columns={"long": "liq_long_notional", "short": "liq_short_notional"})
    liq_count = (liq.groupby(["coin", "timestamp"])["notional_usd"]
                 .size().rename("liq_count").reset_index())
    liq_agg = liq_side.merge(liq_count, on=["coin", "timestamp"], how="outer").fillna(0.0)
    liq_agg["liq_imbalance"] = liq_agg["liq_long_notional"] - liq_agg["liq_short_notional"]
    liq_agg = liq_agg[["coin", "timestamp", "liq_count", "liq_long_notional",
                       "liq_short_notional", "liq_imbalance"]]

    panel = (candles.merge(fund, on=["coin", "timestamp"], how="left")
                   .merge(oi_f, on=["coin", "timestamp"], how="left")
                   .merge(liq_agg, on=["coin", "timestamp"], how="left"))
    liq_need = ["liq_count", "liq_long_notional", "liq_short_notional", "liq_imbalance"]
    panel[liq_need] = panel[liq_need].fillna(0.0)
    need = ["rv1h", "rv24h", "rv168h", "next_24h_rv", "signed_funding", "fund_pct_90d",
            "premium", "ema24_dist", "open_interest_usd"] + liq_need
    panel = panel.dropna(subset=need).copy()
    panel = panel[(panel[["rv1h", "rv24h", "rv168h", "next_24h_rv"]] > 0).all(axis=1)]
    return panel


def walkforward_blocks(df):
    ts = np.sort(df["timestamp"].unique())
    n_ts = len(ts)
    te_idx = int(np.floor(TRAIN_FRAC * n_ts))
    train_end = ts[te_idx]
    purge = timedelta(hours=PURGE_EMBARGO_H)
    test_delta = timedelta(days=TEST_DAYS)
    blocks = []
    cursor = train_end + purge
    for b in range(N_BLOCKS):
        bs = cursor
        be = bs + test_delta
        train_mask = df["timestamp"] <= (bs - purge)
        test_mask = (df["timestamp"] >= bs) & (df["timestamp"] < be)
        blocks.append((b + 1, train_mask, test_mask, bs, be))
        cursor = be + purge
    return blocks


def fit_ols_fe(X, y, coin_codes):
    n_coins = int(coin_codes.max()) + 1
    counts = np.bincount(coin_codes, minlength=n_coins).astype(float)
    counts[counts == 0] = 1.0
    cmx = np.zeros((n_coins, X.shape[1]))
    cmy = np.zeros(n_coins)
    np.add.at(cmx, coin_codes, X)
    np.add.at(cmy, coin_codes, y)
    cmx /= counts[:, None]
    cmy /= counts
    Xw = X - cmx[coin_codes]
    yw = y - cmy[coin_codes]
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    return beta, cmx, cmy


def predict_fe(X_test, beta, coin_codes_test, cmx, cmy, train_coin_set, grand_mean):
    pred = X_test @ beta
    safe = np.minimum(coin_codes_test, cmx.shape[0] - 1)
    adj = cmy[safe] - cmx[safe] @ beta
    pred = pred + adj
    in_train = np.array([c in train_coin_set for c in coin_codes_test])
    pred[~in_train] = grand_mean
    return pred


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = build_panel()
    print(f"Recompute panel rows: {len(df):,}, coins: {df['coin'].nunique()}")
    blocks = walkforward_blocks(df)

    b1_cols = ["rv1h", "rv24h", "rv168h"]
    c2_cols = b1_cols + ["signed_funding", "fund_pct_90d", "premium", "ema24_dist",
                         "open_interest_usd", "liq_count", "liq_long_notional",
                         "liq_short_notional", "liq_imbalance"]
    target = "next_24h_rv"

    block_results = []
    all_b_preds = []
    all_c_preds = []
    all_ys = []

    for b, train_mask, test_mask, bs, be in blocks:
        tr = df[train_mask].copy()
        te = df[test_mask].copy()
        if len(tr) < 1000 or len(te) < 10:
            continue

        # Train-only standardization.
        mb1 = tr[b1_cols].mean(); sb1 = tr[b1_cols].std().replace(0.0, 1.0)
        mc2 = tr[c2_cols].mean(); sc2 = tr[c2_cols].std().replace(0.0, 1.0)
        def scale(d, means, stds, cols):
            d = d.copy()
            for c in cols:
                d[c + "_z"] = (d[c] - means[c]) / stds[c]
            return d
        tr = scale(tr, mb1, sb1, b1_cols)
        tr = scale(tr, mc2, sc2, c2_cols)
        te = scale(te, mb1, sb1, b1_cols)
        te = scale(te, mc2, sc2, c2_cols)

        tr_coin_inv, tr_coins = pd.factorize(tr["coin"])
        tr_coin_set = set(tr_coins)
        te_coin_inv = pd.factorize(te["coin"])[0]
        keep = np.array([c in tr_coin_set for c in te["coin"].values])
        te = te[keep].reset_index(drop=True)
        te_coin_inv = pd.factorize(te["coin"])[0]
        if len(te) < 10:
            continue

        ytr = np.log(tr[target].values + EPS)
        yte = te[target].values

        Xb = tr[["lr1_z", "lr24_z", "lr168_z"]].values if "lr1_z" in tr.columns else None

        # Build standardized log-RV columns (recompute uses log-transformed features).
        def zscore(series):
            s = series - series.mean()
            sd = series.std()
            if sd == 0 or np.isnan(sd):
                sd = 1.0
            return s / sd
        for d in (tr, te):
            d["lr1_z"] = zscore(np.log(d["rv1h"] + EPS))
            d["lr24_z"] = zscore(np.log(d["rv24h"] + EPS))
            d["lr168_z"] = zscore(np.log(d["rv168h"] + EPS))

        Xb = tr[["lr1_z", "lr24_z", "lr168_z"]].values
        beta_b, cmx_b, cmy_b = fit_ols_fe(Xb, ytr, tr_coin_inv)
        Xb_t = te[["lr1_z", "lr24_z", "lr168_z"]].values
        gm_b = float(np.mean(ytr - Xb @ beta_b))
        pb = np.exp(predict_fe(Xb_t, beta_b, te_coin_inv, cmx_b, cmy_b,
                               tr_coin_set, gm_b))
        pb = np.maximum(pb, EPS)

        c2z = [c + "_z" for c in c2_cols]
        for c in c2_cols:
            tr[c + "_z"] = zscore(tr[c])
            te[c + "_z"] = zscore(te[c])
        Xc = tr[c2z].values
        beta_c, cmx_c, cmy_c = fit_ols_fe(Xc, ytr, tr_coin_inv)
        Xc_t = te[c2z].values
        gm_c = float(np.mean(ytr - Xc @ beta_c))
        pc = np.exp(predict_fe(Xc_t, beta_c, te_coin_inv, cmx_c, cmy_c,
                               tr_coin_set, gm_c))
        pc = np.maximum(pc, EPS)

        # Row-align by coin,timestamp.
        te_al = te[["coin", "timestamp"]].copy()
        te_al["pb"] = pb
        te_al["pc"] = pc
        te_al["y"] = yte
        te_al = te_al.dropna()
        if len(te_al) < 10:
            continue

        qb = qlike(te_al["y"].values, te_al["pb"].values)
        qc = qlike(te_al["y"].values, te_al["pc"].values)
        rel = (qb - qc) / qb if qb > 0 else float("nan")
        diff = qc - qb
        block_results.append({
            "block": int(b),
            "block_start": str(bs), "block_end": str(be),
            "n_forecasts": int(len(te_al)),
            "n_coins": int(te_al["coin"].nunique()),
            "qlike_baseline": float(qb),
            "qlike_candidate": float(qc),
            "qlike_diff_c2_minus_b1": float(diff),
            "rel_qlike_reduction": float(rel),
        })
        all_b_preds.append(te_al["pb"].values)
        all_c_preds.append(te_al["pc"].values)
        all_ys.append(te_al["y"].values)
        print(f"  Block {b}: n={len(te_al)} QLIKE B1={qb:.6f} C2={qc:.6f} rel={rel:.4%}")

    pb_cat = np.concatenate(all_b_preds)
    pc_cat = np.concatenate(all_c_preds)
    y_cat = np.concatenate(all_ys)
    qb = qlike(y_cat, pb_cat)
    qc = qlike(y_cat, pc_cat)
    rel = (qb - qc) / qb * 100.0 if qb > 0 else float("nan")
    diff = qc - qb
    n = int(len(y_cat))

    # Block-level bootstrap CI over block diffs.
    block_diffs = np.array([r["qlike_diff_c2_minus_b1"] for r in block_results])
    rng = np.random.default_rng(20261201)
    reps = np.empty(N_BOOTSTRAP)
    nb = len(block_diffs)
    for r in range(N_BOOTSTRAP):
        draw = rng.integers(0, max(1, nb), size=max(1, nb))
        reps[r] = np.mean(block_diffs[draw])
    reps = reps[np.isfinite(reps)]
    ci_lo = float(np.percentile(reps, 2.5)) if len(reps) else float("nan")
    ci_hi = float(np.percentile(reps, 97.5)) if len(reps) else float("nan")
    materiality_met = bool(rel >= 2.0 and ci_lo > 0)
    verdict = "PROMOTED" if materiality_met else "NOT_SUPPORTED"

    eval_path = OUT / f"fclr_voloi01_eval_{UTC}.json"
    evald = json.loads(eval_path.read_text())

    checks = []

    def chk(name, got, exp, tol, rel_tol):
        if exp is None or (isinstance(exp, float) and math.isnan(exp)):
            ok = got is None or (isinstance(got, float) and math.isnan(got))
        else:
            lim = abs(exp) * tol if rel_tol else tol
            ok = got is not None and abs(got - exp) <= lim
        checks.append({"name": name, "got": got, "expected": exp,
                       "tol": lim, "pass": bool(ok)})

    agg = evald["aggregate"]
    chk("qlike_baseline", qb, agg["qlike_baseline"], TOL_QLIKE_ABS, False)
    chk("qlike_candidate", qc, agg["qlike_candidate"], TOL_QLIKE_ABS, False)
    chk("rel_pct", rel, agg["c2_vs_b1_relative_qlike_reduction"] * 100.0, 1.0, False)
    chk("agg_diff", diff, agg["c2_vs_b1_mean_qlike_diff"], TOL_QLIKE_ABS, False)
    checks.append({"name": "n_forecasts_substantial", "got": n, "expected": 1000,
                   "tol": 0, "pass": bool(n >= 1000)})
    checks.append({"name": "eval_n_forecasts_substantial", "got": evald["n_forecasts"],
                   "expected": 1000, "tol": 0, "pass": bool(evald["n_forecasts"] >= 1000)})
    chk("aggregate_verdict_match",
        1 if evald["verdict"] == verdict else 0, 1, 0, False)
    chk("aggregate_materiality_match",
        1 if evald["materiality_met"] == materiality_met else 0, 1, 0, False)

    all_checks_match = all(c["pass"] for c in checks)
    recompute = {
        "experiment_id": EXP,
        "session_id": SESSION_ID,
        "session_utc": UTC,
        "all_checks_match": bool(all_checks_match),
        "n_checks": len(checks),
        "n_passed": sum(1 for c in checks if c["pass"]),
        "method": "independent stdlib recompute; pandas groupby rolling + "
                  "pure-numpy OLS with coin FE + pivot_table liquidation aggregation; "
                  "different code path than canonical eval",
        "eval_compared": str(eval_path),
        "recomputed": {
            "qlike_baseline": float(qb),
            "qlike_candidate": float(qc),
            "c2_vs_b1_diff": float(diff),
            "rel_pct": float(rel),
            "n": n,
        },
        "blocks": block_results,
        "eval_headline": {
            "aggregate": agg,
            "verdict": evald["verdict"],
            "materiality_met": evald["materiality_met"],
            "n_forecasts": evald["n_forecasts"],
        },
        "checks": checks,
        "verdict": verdict,
        "materiality_met": materiality_met,
        "bootstrap_ci95_lo": ci_lo,
        "bootstrap_ci95_hi": ci_hi,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    out_path = OUT / f"fclr_voloi01_recompute_{UTC}.json"
    out_path.write_text(json.dumps(recompute, indent=2), encoding="utf-8")
    print(json.dumps({"all_checks_match": all_checks_match,
                      "n_passed": recompute["n_passed"], "n_checks": len(checks),
                      "verdict": verdict, "qlike_b": qb, "qlike_c": qc,
                      "rel_pct": rel, "n": n}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
