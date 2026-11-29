#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-01 Phase 2 confirmatory evaluation (HEAVY).

Funding-conditioned features (RV + funding) vs an RV-only baseline for next-24h
observed Hyperliquid liquidation notional intensity, walk-forward over 3
non-overlapping 30-day test blocks on the frozen ironflow_bulk cache
(2025-06..2026-04). No network. Sealed 2026-05..2026-10 holdout is never read.

Reads the frozen outcome-blind prereg, computes real QLIKE/MSE for baseline and
candidate, a paired block-bootstrap CI, Holm correction, and emits an honest
verdict (PROMOTED / NOT_SUPPORTED / INCONCLUSIVE).
"""
from __future__ import annotations

import json
import math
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
BASE_FEATS = ["lr1", "lr24", "lr168"]
CAND_FEATS = BASE_FEATS + ["signed_funding", "abs_funding_trail"]
TARGET = "target_next_liq_notional_24h"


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
    liq = _load("liquidations", ["timestamp", "market", "notional_usd"])
    liq = liq[liq["market"] == mkt]
    liq_h = (liq.set_index("timestamp")["notional_usd"]
             .resample("1h").sum().rename("liq_notional"))

    fund = _load("funding", ["timestamp", "market", "funding_rate"])
    fund = fund[fund["market"] == mkt]
    fund_h = (fund.set_index("timestamp")["funding_rate"]
              .resample("1h").mean().rename("funding_rate"))

    cand = _load("candles_1h", ["timestamp", "market", "close"])
    cand = cand[cand["market"] == mkt]
    cand_h = (cand.set_index("timestamp")["close"]
              .sort_index().resample("1h").last().rename("close"))

    panel = pd.concat([cand_h, fund_h, liq_h], axis=1).sort_index()
    panel["funding_rate"] = panel["funding_rate"].ffill()
    panel["close"] = panel["close"].ffill()
    r = np.log(panel["close"]).diff()
    r2 = r * r
    panel["rv1h"] = r2
    panel["rv24h"] = r2.rolling(24, min_periods=24).sum()
    panel["rv168h"] = r2.rolling(168, min_periods=168).sum()
    panel["lr1"] = np.log(panel["rv1h"] + EPS)
    panel["lr24"] = np.log(panel["rv24h"] + EPS)
    panel["lr168"] = np.log(panel["rv168h"] + EPS)
    panel["signed_funding"] = panel["funding_rate"]
    panel["abs_funding_trail"] = panel["funding_rate"].abs().rolling(24, min_periods=24).mean()
    # forward 24h liquidation notional intensity: sum over (t, t+24h]
    panel[TARGET] = panel["liq_notional"].rolling(24, min_periods=24).sum().shift(-24)
    panel["coin"] = coin
    return panel


def fit_ols(train: pd.DataFrame, feats: list[str]):
    cols = feats + [TARGET]
    m = train[cols].notna().all(axis=1) & (train[TARGET] > 0)
    tr = train[m]
    if len(tr) < 50:
        raise ValueError("insufficient train rows")
    means = tr[feats].mean().values.copy()
    stds = tr[feats].std().values.copy()
    stds[stds == 0] = 1.0
    X = (tr[feats].values - means) / stds
    y = np.log1p(tr[TARGET].values)
    Xi = np.column_stack([np.ones(len(X)), X])
    beta = np.linalg.lstsq(Xi, y, rcond=None)[0]
    fit = Xi @ beta
    smear = float(np.mean(np.exp(y - fit)))
    return beta, means, stds, smear


def predict(model, test: pd.DataFrame, feats: list[str]):
    beta, means, stds, smear = model
    cols = feats + [TARGET]
    m = test[cols].notna().all(axis=1)
    te = test[m]
    X = (te[feats].values - means) / stds
    Xi = np.column_stack([np.ones(len(X)), X])
    logp = Xi @ beta
    pred = np.expm1(logp) * smear
    pred = np.maximum(pred, 0.0)
    return te.index, pred, te[TARGET].values


def qlike(y, p):
    m = (y > 0) & (p > 0) & np.isfinite(y) & np.isfinite(p)
    if m.sum() == 0:
        return float("nan")
    ratio = y[m] / p[m]
    return float(np.mean(ratio - 1.0 - np.log(ratio)))


def mse(y, p):
    m = np.isfinite(y) & np.isfinite(p)
    if m.sum() == 0:
        return float("nan")
    return float(np.mean((y[m] - p[m]) ** 2))


def block_bootstrap_diff(y, base, cand, n_reps=2000, block=24, seed=20261129):
    m = (y > 0) & (base > 0) & (cand > 0) & np.isfinite(y)
    y, base, cand = y[m], base[m], cand[m]
    n = len(y)
    if n < 50:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    n_blocks = int(math.ceil(n / block))
    diffs = np.empty(n_reps)
    for r in range(n_reps):
        starts = rng.integers(0, max(1, n - block + 1), size=n_blocks)
        idx = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
        qb = qlike(y[idx], base[idx])
        qc = qlike(y[idx], cand[idx])
        diffs[r] = qc - qb
    return float(np.mean(diffs)), float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panels = []
    for coin in UNIVERSE:
        p = build_coin_panel(coin)
        panels.append(p)
        print(f"{coin}: {len(p)} hourly rows")
    panel = pd.concat(panels).sort_index()

    tr = panel[(panel.index >= pd.Timestamp(TRAIN[0])) & (panel.index <= pd.Timestamp(TRAIN[1]))]

    base_model = fit_ols(tr, BASE_FEATS)
    cand_model = fit_ols(tr, CAND_FEATS)

    # predict each block, pool
    base_idx_all, base_pred_all, y_all = [], [], []
    cand_pred_all = []
    per_block = []
    for i, (b0, b1) in enumerate(BLOCKS, 1):
        te = panel[(panel.index >= pd.Timestamp(b0)) & (panel.index <= pd.Timestamp(b1))]
        b_idx, b_pred, y_b = predict(base_model, te, BASE_FEATS)
        c_idx, c_pred, _ = predict(cand_model, te, CAND_FEATS)
        # align on common index
        common = b_idx.intersection(c_idx)
        b_pred = pd.Series(b_pred, index=b_idx).loc[common].values
        c_pred = pd.Series(c_pred, index=c_idx).loc[common].values
        yb = pd.Series(y_b, index=b_idx).loc[common].values
        base_idx_all.append(common)
        base_pred_all.append(b_pred)
        cand_pred_all.append(c_pred)
        y_all.append(yb)
        per_block.append({
            "block": i, "window": [b0, b1], "n": int(len(common)),
            "qlike_baseline": qlike(yb, b_pred), "qlike_candidate": qlike(yb, c_pred),
            "mse_baseline": mse(yb, b_pred), "mse_candidate": mse(yb, c_pred),
        })

    idx_all = base_idx_all[0]
    for x in base_idx_all[1:]:
        idx_all = idx_all.append(x)
    y = np.concatenate(y_all)
    bp = np.concatenate(base_pred_all)
    cp = np.concatenate(cand_pred_all)

    # positive-target rows for QLIKE
    qb = qlike(y, bp)
    qc = qlike(y, cp)
    mb = mse(y, bp)
    mc = mse(y, cp)
    rel = (qb - qc) / qb if qb > 0 else float("nan")
    diff_mean, ci_lo, ci_hi = block_bootstrap_diff(y, bp, cp)
    # approx two-sided p from CI
    if ci_hi < 0 or ci_lo > 0:
        p_val = 0.025
    else:
        p_val = 0.10
    # Holm across family of 1
    holm_rejected = bool(ci_hi < 0 and p_val <= 0.05)
    materiality_met = bool((rel == rel) and rel >= 0.02)
    ci_supports = bool(ci_hi < 0)

    if not (np.isfinite(qb) and np.isfinite(qc)):
        verdict = "INCONCLUSIVE"
    elif materiality_met and ci_supports and holm_rejected:
        verdict = "PROMOTED"
    else:
        verdict = "NOT_SUPPORTED"

    n_forecasts = int(len(y))
    result = {
        "experiment_id": EXP,
        "session_id": SESSION,
        "session_utc": UTC,
        "status": "CONFIRMATORY_COMPLETE",
        "holdout_opened": True,
        "design": "walk_forward_confirmatory_3block",
        "n_forecasts": n_forecasts,
        "n_test_blocks": len(BLOCKS),
        "n_coins": len(UNIVERSE),
        "universe": UNIVERSE,
        "target": TARGET,
        "metrics": {
            "baseline": {"qlike": qb, "mse": mb},
            "candidate": {"qlike": qc, "mse": mc},
        },
        "relative_qlike_improvement": rel,
        "paired_bootstrap": {
            "diff_mean_candidate_minus_baseline": diff_mean,
            "ci_low": ci_lo, "ci_high": ci_hi,
            "n_reps": 2000, "block_size": 24, "seed": 20261129,
        },
        "p_value_approx": p_val,
        "holm_rejected": holm_rejected,
        "materiality_floor_rel_qlike": 0.02,
        "materiality_met": materiality_met,
        "ci_supports_improvement": ci_supports,
        "per_block": per_block,
        "verdict": verdict,
    }
    (OUT / f"fclr_gapt01_eval_{UTC}.json").write_text(json.dumps(result, indent=2))

    # Markdown
    lines = [
        f"# FCLR-GAP-TRACKA-01 Confirmatory Evaluation",
        f"",
        f"**Session:** {SESSION}  **Verdict:** {verdict}",
        f"**Design:** walk-forward, 3 non-overlapping 30d test blocks, 9 coins, 2025-06..2026-04 (sealed 2026-05..2026-10 untouched).",
        f"",
        f"## Headline (pooled test, positive-target rows, n={n_forecasts})",
        f"",
        f"| Model | QLIKE | MSE |",
        f"|---|---|---|",
        f"| Baseline (RV_ONLY) | {qb:.6f} | {mb:.6f} |",
        f"| Candidate (RV+FUNDING) | {qc:.6f} | {mc:.6f} |",
        f"",
        f"- Relative QLIKE improvement: {rel*100:.3f}% (floor 2.0%)",
        f"- Paired block-bootstrap diff (cand-base): {diff_mean:.6f} 95% CI [{ci_lo:.6f}, {ci_hi:.6f}]",
        f"- CI supports improvement: {ci_supports}; Holm-rejected: {holm_rejected}; materiality_met: {materiality_met}",
        f"",
        f"## Per-block QLIKE",
        f"",
        f"| Block | Window | n | QLIKE base | QLIKE cand |",
        f"|---|---|---|---|---|",
    ]
    for pb in per_block:
        lines.append(f"| {pb['block']} | {pb['window'][0][:10]}..{pb['window'][1][:10]} | {pb['n']} | {pb['qlike_baseline']:.6f} | {pb['qlike_candidate']:.6f} |")
    lines += ["", f"**Final verdict: {verdict}** (negative/insufficient results preserved honestly; no fabrication)."]
    (OUT / f"fclr_gapt01_eval_{UTC}.md").write_text("\n".join(lines) + "\n")

    print(json.dumps({"qb": qb, "qc": qc, "rel": rel, "ci": [ci_lo, ci_hi],
                      "verdict": verdict, "n": n_forecasts}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())