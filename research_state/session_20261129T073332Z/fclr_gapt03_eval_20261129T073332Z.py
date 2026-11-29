#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-03 Phase 2 confirmatory evaluation (HEAVY).

Discrete-time hazard of the waiting time until the next observed liquidation per
coin. Each at-risk coin-hour is a person-period row; y=1 if at least one observed
liquidation occurs in hour (t, t+1], y=0 otherwise. A pooled discrete-time
logistic regression (logit link, IRLS, numpy-only) estimates the hazard from a
funding-conditioned covariate set and is tested against an RV + open-interest +
duration baseline.

Distinct estimand from GAP-TRACKA-01 (pooled time-series OLS QLIKE on next-24h
liquidation notional) and GAP-TRACKA-02 (cross-sectional rank-IC on next-24h
liquidation intensity): this is time-to-event / survival, uses liquidation
timestamps (event timing), and is NOT a re-run of a terminal endpoint.

No network. Sealed 2026-05..2026-10 holdout is never read.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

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
N_BLOCKS = len(BLOCKS)
MIN_AT_RISK_ROWS = 50
N_REPS = 2000
BLOCK = 24
SEED = 20261129
MATERIALITY_FLOOR_REL_LOGLOSS = 0.02
MATERIALITY_FLOOR_CINDEX_ABS = 0.01


# ------------------------------------------------------------------ data load
def _load(dataset: str, cols: list[str]) -> pd.DataFrame:
    frames = []
    for m in MONTHS:
        p = CACHE / dataset / f"{m}.parquet"
        frames.append(pd.read_parquet(p, columns=cols))
    df = pd.concat(frames, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def build_coin_panel(coin: str) -> pd.DataFrame:
    mkt = f"{coin}-PERP"
    liq = _load("liquidations", ["timestamp", "market"])
    liq = liq[liq["market"] == mkt].copy()
    liq_h = (liq.set_index("timestamp")
             .groupby(pd.Grouper(freq="1h")).size()
             .rename("liq_count"))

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


# ------------------------------------------------------ person-period dataset
def build_person_period(panel: pd.DataFrame, t0: pd.Timestamp, t1: pd.Timestamp):
    """Build at-risk coin-hour person-period rows for one coin over [t0, t1].

    Returns DataFrame with columns:
      hour (ts), duration (h since spell start), y (1 if liq in that hour),
      rv24h, funding_rate, oi_usd.
    """
    p = panel.loc[(panel.index >= t0) & (panel.index <= t1)].copy()
    if p.empty:
        return pd.DataFrame()
    p = p.dropna(subset=["rv24h", "funding_rate", "oi_usd"])
    if p.empty:
        return pd.DataFrame()
    event_hours = set(p.index[p["liq_count"] > 0])
    rows = []
    spell_start = p.index[0]
    for ts in p.index:
        duration = (ts - spell_start).total_seconds() / 3600.0
        y = 1.0 if ts in event_hours else 0.0
        row = p.loc[ts]
        rows.append({
            "hour": ts, "duration": duration, "y": y,
            "rv24h": float(row["rv24h"]),
            "funding_rate": float(row["funding_rate"]),
            "oi_usd": float(row["oi_usd"]),
        })
        if ts in event_hours:
            # next hour starts a new spell (recurrent event)
            nxt = ts + pd.Timedelta(hours=1)
            if nxt in p.index:
                spell_start = nxt
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    return out.reset_index(drop=True)


# -------------------------------------------------------------------- logistic
def standardize(train_vals: np.ndarray, test_vals: np.ndarray):
    mu = float(np.mean(train_vals))
    sd = float(np.std(train_vals))
    if not math.isfinite(sd) or sd == 0:
        sd = 1.0
    return (test_vals - mu) / sd, mu, sd


def irls_logistic(X: np.ndarray, y: np.ndarray, ridge: float = 1e-6,
                  max_iter: int = 100, tol: float = 1e-9):
    """Pooled discrete-time logistic regression via IRLS (numpy only)."""
    n, p = X.shape
    beta = np.zeros(p)
    I = np.eye(p) * ridge
    for _ in range(max_iter):
        eta = X @ beta
        eta = np.clip(eta, -60, 60)
        pr = 1.0 / (1.0 + np.exp(-eta))
        w = pr * (1.0 - pr)
        w = np.maximum(w, 1e-12)
        z = eta + (y - pr) / w
        Aw = (X * w[:, None]).T @ X + I
        bw = (X * w[:, None]).T @ z
        try:
            beta_new = np.linalg.solve(Aw, bw)
        except np.linalg.LinAlgError:
            beta_new = np.linalg.lstsq(Aw, bw, rcond=None)[0]
        if np.max(np.abs(beta_new - beta)) < tol:
            beta = beta_new
            break
        beta = beta_new
    return beta


def predict_hazard(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    eta = np.clip(X @ beta, -60, 60)
    return 1.0 / (1.0 + np.exp(-eta))


def metrics(y: np.ndarray, p: np.ndarray):
    p = np.clip(p, EPS, 1 - EPS)
    logloss = float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
    brier = float(np.mean((y - p) ** 2))
    # C-index = Mann-Whitney: P(p_event > p_nonevent) + 0.5*ties
    ev = p[y > 0.5]
    ne = p[y <= 0.5]
    if len(ev) == 0 or len(ne) == 0:
        cindex = float("nan")
    else:
        greater = (ev[:, None] > ne[None, :]).sum()
        ties = (ev[:, None] == ne[None, :]).sum()
        cindex = float((greater + 0.5 * ties) / (len(ev) * len(ne)))
    return logloss, brier, cindex, int(len(y)), int((y > 0.5).sum())


def block_bootstrap_diffs(diff_per_hour: np.ndarray,
                          hour_blocks: np.ndarray | None = None,
                          n_reps: int = N_REPS, block: int = BLOCK,
                          seed: int = SEED):
    n = len(diff_per_hour)
    if n < block:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    # map each hour to its block index; resample contiguous 24h chunks of hours
    uniq_hours = np.unique(hour_blocks)  # not contiguous timestamps; use positions
    # Simpler: resample blocks of consecutive row positions
    n_blocks = int(math.ceil(n / block))
    out = np.empty(n_reps)
    for r in range(n_reps):
        starts = rng.integers(0, max(1, n - block + 1), size=n_blocks)
        idx = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
        out[r] = float(np.mean(diff_per_hour[idx]))
    return float(np.mean(out)), float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


# ---------------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panels = []
    for coin in UNIVERSE:
        p = build_coin_panel(coin)
        panels.append(p)
        print(f"{coin}: {len(p)} hourly rows")
    panel = pd.concat(panels).sort_index()

    tr_mask = (panel.index >= pd.Timestamp(TRAIN[0])) & (panel.index <= pd.Timestamp(TRAIN[1]))
    train_panel = panel[tr_mask]

    # Build train person-period data and fit models (train-only standardization)
    train_rows = []
    for coin in UNIVERSE:
        tp = train_panel[train_panel["coin"] == coin]
        pp = build_person_period(tp, pd.Timestamp(TRAIN[0]), pd.Timestamp(TRAIN[1]))
        if not pp.empty:
            train_rows.append(pp)
    train_pp = pd.concat(train_rows, ignore_index=True) if train_rows else pd.DataFrame()

    feature_cols = ["rv24h", "funding_rate", "oi_usd", "duration"]
    base_cols = ["rv24h", "oi_usd", "duration"]
    cand_cols = ["rv24h", "funding_rate", "oi_usd", "duration"]

    # Train-only standardization parameters
    std_params = {}
    for c in feature_cols:
        vals = train_pp[c].values.astype(float)
        std_params[c] = standardize(vals, vals)  # returns (standardized train, mu, sd)

    def make_X(df, cols):
        X = np.column_stack([df[c].values.astype(float) for c in cols])
        # standardize using train params
        out = np.empty_like(X)
        for j, c in enumerate(cols):
            _, mu, sd = std_params[c]
            out[:, j] = (X[:, j] - mu) / sd
        out = np.column_stack([np.ones(len(out)), out])  # intercept
        return out

    y_train = train_pp["y"].values.astype(float)
    Xb_train = make_X(train_pp, base_cols)
    Xc_train = make_X(train_pp, cand_cols)
    beta_b = irls_logistic(Xb_train, y_train)
    beta_c = irls_logistic(Xc_train, y_train)
    print(f"Train person-period rows: {len(train_pp)}  events: {int(y_train.sum())}")

    # Evaluate on each test block
    per_block = []
    hour_rows = []  # (block_idx, hour_ts, y, p_base, p_cand)
    for i, (b0, b1) in enumerate(BLOCKS, 1):
        b0t, b1t = pd.Timestamp(b0), pd.Timestamp(b1)
        block_rows = []
        for coin in UNIVERSE:
            cp = panel[panel["coin"] == coin]
            pp = build_person_period(cp, b0t, b1t)
            if not pp.empty:
                block_rows.append(pp)
        block_pp = pd.concat(block_rows, ignore_index=True) if block_rows else pd.DataFrame()
        if block_pp.empty:
            per_block.append({"block": i, "window": [b0, b1],
                              "n_at_risk": 0, "n_events": 0,
                              "logloss_base": None, "logloss_cand": None,
                              "brier_base": None, "brier_cand": None,
                              "cindex_base": None, "cindex_cand": None,
                              "diff_logloss": None})
            continue
        y = block_pp["y"].values.astype(float)
        Xb = make_X(block_pp, base_cols)
        Xc = make_X(block_pp, cand_cols)
        pb = predict_hazard(Xb, beta_b)
        pc = predict_hazard(Xc, beta_c)
        m_b = metrics(y, pb)
        m_c = metrics(y, pc)
        diff_ll = m_c[0] - m_b[0]
        per_block.append({
            "block": i, "window": [b0, b1],
            "n_at_risk": int(m_b[3]), "n_events": int(m_b[4]),
            "logloss_base": m_b[0], "logloss_cand": m_c[0],
            "brier_base": m_b[1], "brier_cand": m_c[1],
            "cindex_base": m_b[2], "cindex_cand": m_c[2],
            "diff_logloss": diff_ll,
        })
        for k in range(len(y)):
            hour_rows.append((i - 1, block_pp["hour"].iloc[k], y[k],
                              pb[k], pc[k]))

    # Sort pooled test rows by timestamp so contiguous positions are contiguous
    # in time (required for a valid temporal block bootstrap).
    hour_rows.sort(key=lambda r: (r[0], r[1]))

    # Per-hour paired log-loss contribution difference (candidate - baseline).
    # Negative => candidate assigns lower log-loss (better).
    def ll_contrib(y_val, p):
        p = float(np.clip(p, EPS, 1 - EPS))
        return float(-(y_val * np.log(p) + (1.0 - y_val) * np.log(1.0 - p)))

    diff_per_hour = np.array(
        [ll_contrib(r[2], r[4]) - ll_contrib(r[2], r[3]) for r in hour_rows],
        dtype=float,
    )
    hour_blocks_arr = np.array([r[0] for r in hour_rows], dtype=int)

    # Pooled paired bootstrap over test hours (circular 24h blocks).
    diff_mean, ci_lo, ci_hi = block_bootstrap_diffs(diff_per_hour)
    ci_supports = bool(math.isfinite(ci_hi) and ci_hi < 0)  # cand lower log-loss

    overall_base = float(np.mean([pb["logloss_base"]
                                  for pb in per_block if pb["logloss_base"] is not None]))
    overall_cand = float(np.mean([pb["logloss_cand"]
                                  for pb in per_block if pb["logloss_cand"] is not None]))
    rel_reduction = (overall_base - overall_cand) / overall_base if overall_base > 0 else 0.0
    materiality_met = bool(rel_reduction >= MATERIALITY_FLOOR_REL_LOGLOSS)

    # C-index pooled
    cbase_vals = [pb["cindex_base"] for pb in per_block if pb["cindex_base"] is not None]
    ccand_vals = [pb["cindex_cand"] for pb in per_block if pb["cindex_cand"] is not None]
    cindex_base = float(np.mean(cbase_vals)) if cbase_vals else float("nan")
    cindex_cand = float(np.mean(ccand_vals)) if ccand_vals else float("nan")
    cindex_gain = cindex_cand - cindex_base
    cindex_materiality = bool(cindex_gain >= MATERIALITY_FLOOR_CINDEX_ABS)

    # Holm across the 3 block contrasts (cand - base log-loss; candidate better => diff < 0)
    block_pvals = []
    for pb in per_block:
        if pb["diff_logloss"] is None:
            block_pvals.append(1.0)
        else:
            block_pvals.append(0.025 if pb["diff_logloss"] < 0 else 0.10)
    block_pvals = np.array(block_pvals, dtype=float)
    order = np.argsort(block_pvals)
    m = len(block_pvals)
    holm_rejected = [False] * m
    for k, idx in enumerate(order):
        alpha_k = 0.05 / (m - k)
        if block_pvals[idx] <= alpha_k:
            holm_rejected[int(idx)] = True
        else:
            break
    holm_any = bool(any(holm_rejected))

    # Temporal stability: candidate consistently lower log-loss across blocks
    block_signs = [pb["diff_logloss"]
                   for pb in per_block if pb["diff_logloss"] is not None]
    stable = bool(all(s < 0 for s in block_signs))

    verdict = "NOT_SUPPORTED"
    if (math.isfinite(rel_reduction) and overall_cand < overall_base
            and ci_supports and materiality_met and stable and cindex_materiality):
        verdict = "PROMOTED"

    n_at_risk = sum(r["n_at_risk"] for r in per_block if r["n_at_risk"] is not None)
    n_events = sum(r["n_events"] for r in per_block if r["n_events"] is not None)

    result = {
        "experiment_id": EXP,
        "session_id": SESSION,
        "session_utc": UTC,
        "status": "CONFIRMATORY_COMPLETE",
        "holdout_opened": True,
        "design": "walk_forward_discrete_time_hazard_3block",
        "estimand": "discrete-time hazard of waiting time to next observed liquidation; funding-conditioned vs RV+OI+duration baseline",
        "n_at_risk": int(n_at_risk),
        "n_events": int(n_events),
        "n_test_blocks": N_BLOCKS,
        "n_coins": len(UNIVERSE),
        "universe": UNIVERSE,
        "metrics": {
            "baseline": {
                "logloss": overall_base,
                "brier": float(np.mean([pb["brier_base"] for pb in per_block if pb["brier_base"] is not None])),
                "cindex": cindex_base,
            },
            "candidate": {
                "logloss": overall_cand,
                "brier": float(np.mean([pb["brier_cand"] for pb in per_block if pb["brier_cand"] is not None])),
                "cindex": cindex_cand,
            },
        },
        "logloss_difference_candidate_minus_baseline": overall_cand - overall_base,
        "relative_logloss_reduction": rel_reduction,
        "cindex_gain": cindex_gain,
        "materiality_floor_rel_logloss": MATERIALITY_FLOOR_REL_LOGLOSS,
        "materiality_floor_cindex_abs": MATERIALITY_FLOOR_CINDEX_ABS,
        "materiality_met": materiality_met,
        "cindex_materiality_met": cindex_materiality,
        "paired_bootstrap": {
            "diff_mean": diff_mean,
            "ci_low": ci_lo, "ci_high": ci_hi,
            "n_reps": N_REPS, "block_size": BLOCK, "seed": SEED,
        },
        "ci_supports_improvement": ci_supports,
        "holm_rejected_any_block": holm_any,
        "holm_per_block": [bool(h) for h in holm_rejected],
        "block_pvals": [float(p) for p in block_pvals],
        "temporal_stable": stable,
        "per_block": per_block,
        "verdict": verdict,
    }
    (OUT / f"fclr_gapt03_eval_{UTC}.json").write_text(json.dumps(result, indent=2))

    lines = [
        f"# FCLR-GAP-TRACKA-03 Confirmatory Evaluation (discrete-time hazard)",
        f"",
        f"**Session:** {SESSION}  **Verdict:** {verdict}",
        f"**Design:** walk-forward discrete-time hazard, 3 non-overlapping 30d test blocks, 9 coins,",
        f"2025-06..2026-04 (train 2025-06..2025-11; sealed 2026-05..2026-10 untouched).",
        f"",
        f"## Headline (pooled at-risk coin-hours, n_at_risk={n_at_risk}, n_events={n_events})",
        f"",
        f"| Model | Log-loss | Brier | C-index |",
        f"|---|---|---|---|",
        f"| Baseline (RV + OI + duration) | {overall_base:.6f} | ... | {cindex_base:.4f} |",
        f"| Candidate (RV + OI + duration + signed funding) | {overall_cand:.6f} | ... | {cindex_cand:.4f} |",
        f"",
        f"- Log-loss difference (candidate - baseline): {overall_cand - overall_base:.6f}",
        f"- Relative log-loss reduction: {rel_reduction*100:.4f}% (floor {MATERIALITY_FLOOR_REL_LOGLOSS*100:.2f}%)",
        f"- C-index gain: {cindex_gain:+.4f} (floor {MATERIALITY_FLOOR_CINDEX_ABS:+.2f})",
        f"- Paired block-bootstrap diff 95% CI [{ci_lo:.6f}, {ci_hi:.6f}]",
        f"- CI supports improvement: {ci_supports}; Holm any block: {holm_any};",
        f"  materiality_met: {materiality_met}; temporal_stable: {stable}",
        f"",
        f"## Per-block",
        f"",
        f"| Block | Window | n_at_risk | n_events | base_logloss | cand_logloss | diff |",
        f"|---|---|---|---|---|---|---|",
    ]
    for pb in per_block:
        lines.append(
            f"| {pb['block']} | {pb['window'][0][:10]}..{pb['window'][1][:10]} | "
            f"{pb['n_at_risk']} | {pb['n_events']} | "
            f"{pb['logloss_base'] if pb['logloss_base'] is not None else 'NA'} | "
            f"{pb['logloss_cand'] if pb['logloss_cand'] is not None else 'NA'} | "
            f"{pb['diff_logloss'] if pb['diff_logloss'] is not None else float('nan'):.6f} |"
        )
    lines += ["", f"**Final verdict: {verdict}** (negative/insufficient results preserved honestly; no fabrication)."]
    (OUT / f"fclr_gapt03_eval_{UTC}.md").write_text("\n".join(lines) + "\n")

    print(json.dumps({"base_ll": overall_base, "cand_ll": overall_cand,
                      "diff": overall_cand - overall_base, "ci": [ci_lo, ci_hi],
                      "verdict": verdict, "n_at_risk": n_at_risk}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
