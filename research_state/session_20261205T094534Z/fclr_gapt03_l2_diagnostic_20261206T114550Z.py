#!/usr/bin/env python3
"""
FCLR-GAP-TRACKA-03 L2-alignment diagnostic (bottleneck removal).

Tests the prime-suspect diagnosis lead: L2 regularization difference
(eval l2=1e-6 vs recompute l2=1e-8 + hess ridge 1e-8) as the cause of the
eval-vs-recompute absolute point-estimate discrepancy:

  Eval  : B1 C-index 0.627062, C2 0.661896, diff +0.034834, rel +5.555%  (l2=1e-6)
  Recomp: B1 C-index 0.624626, C2 0.643089, diff +0.018463, rel +2.95%   (l2=1e-8)

IMPORTS the frozen eval module (untouched) and overrides fit_logistic with a
parameterizable correct-sign Newton-Raphson MLE at two L2 values. Runs the
identical panel/folds/standardization as the eval so the ONLY variable is L2.

Does NOT touch the sealed holdout (2026-05..2026-10). Does NOT run the bootstrap.
Does NOT modify any file. Single-command diagnostic.

Usage:
  cd <repo>
  python3 research_state/session_20261205T094534Z/fclr_gapt03_l2_diagnostic_20261206T114550Z.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np

REPO = Path(__file__).resolve().parents[2]
SESSION_UTC = "20261205T094534Z"
EVAL_PY = REPO / "research_state" / f"session_{SESSION_UTC}" / f"fclr_gapt03_eval_{SESSION_UTC}.py"


def load_eval_module():
    spec = importlib.util.spec_from_file_location("ev_diag", str(EVAL_PY))
    ev = importlib.util.module_from_spec(spec)
    sys.modules["ev_diag"] = ev
    spec.loader.exec_module(ev)
    return ev


def fit_logistic_l2(X: np.ndarray, y: np.ndarray, l2: float, max_iter: int = 100) -> np.ndarray:
    """Correct-sign Newton-Raphson logistic MLE with coefficient L2 (intercept unpenalized)."""
    n, k = X.shape
    X_int = np.column_stack([np.ones(n), X])
    beta = np.zeros(k + 1)
    pen = np.eye(k + 1) * l2
    pen[0, 0] = 0.0
    hess_ridge = np.eye(k + 1) * 1e-8
    for _ in range(max_iter):
        z = np.clip(X_int @ beta, -50, 50)
        p = 1.0 / (1.0 + np.exp(-z))
        w = p * (1.0 - p)
        grad = X_int.T @ (y - p) - pen @ beta
        hess = (X_int.T * w) @ X_int + pen + hess_ridge
        step = np.linalg.solve(hess, grad)
        beta_new = beta + step
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new
    return beta


def run_with_l2(ev, panel, folds, feature_cols, l2):
    """Monkeypatch fit_logistic with given L2, run run_folds, restore."""
    orig = ev.fit_logistic
    ev.fit_logistic = lambda X, y: fit_logistic_l2(X, y, l2=l2)
    try:
        res = ev.run_folds(panel, folds, feature_cols)
    finally:
        ev.fit_logistic = orig
    diff_c = res["c2_cindex"] - res["b1_cindex"]
    rel_c = diff_c / res["b1_cindex"] * 100 if res["b1_cindex"] else float("nan")
    return {
        "l2": l2,
        "b1_cindex": res["b1_cindex"],
        "c2_cindex": res["c2_cindex"],
        "diff_cindex": diff_c,
        "rel_cindex_pct": rel_c,
        "b1_logloss": res["b1_logloss"],
        "c2_logloss": res["c2_logloss"],
        "diff_logloss": res["c2_logloss"] - res["b1_logloss"],
        "b1_brier": res["b1_brier"],
        "c2_brier": res["c2_brier"],
        "diff_brier": res["c2_brier"] - res["b1_brier"],
        "n_folds": res["n_folds"],
    }


def main():
    ev = load_eval_module()

    print("[l2-diag] building panel (dev 2025-06..2026-04)...", flush=True)
    panel = ev.build_panel()
    folds = ev.split_walk_forward(panel)
    feature_cols = ["log_rv1h", "log_rv24h", "log_rv168h",
                    "funding_rate", "abs_fund_pct", "premium", "ema_dist"]
    print(f"[l2-diag] panel rows={len(panel)} coins={panel['coin'].nunique()} blocks={len(folds)}", flush=True)

    # Reference headlines
    eval_headline = {
        "b1_cindex": 0.6270624183788814, "c2_cindex": 0.6618959806100868,
        "diff_cindex": 0.03483356223120537, "rel_cindex_pct": 5.555039053569682,
        "b1_logloss": 0.22524610512029428, "c2_logloss": 0.3431300609066612,
        "b1_brier": 0.05620710108366858, "c2_brier": 0.06088945141600003,
    }
    recomp_headline = {
        "b1_cindex": 0.6246260712326535, "c2_cindex": 0.6430887913060869,
        "diff_cindex": 0.018462720073433414, "rel_cindex_pct": 2.949,
    }

    out = {}
    for l2 in (1e-6, 1e-8):
        key = f"l2_{l2:.0e}"  # l2_1e-06 / l2_1e-08
        r = run_with_l2(ev, panel, folds, feature_cols, l2)
        out[key] = r
        print(f"[l2-diag] l2={l2:.0e}: B1 C-index {r['b1_cindex']:.6f} | C2 {r['c2_cindex']:.6f} | "
              f"diff {r['diff_cindex']:+.6f} ({r['rel_cindex_pct']:+.3f}%) | "
              f"ll {r['b1_logloss']:.4f}/{r['c2_logloss']:.4f} | brier {r['b1_brier']:.5f}/{r['c2_brier']:.5f}", flush=True)

    # Reference headlines
    eval_headline = {
        "b1_cindex": 0.6270624183788814, "c2_cindex": 0.6618959806100868,
        "diff_cindex": 0.03483356223120537, "rel_cindex_pct": 5.555039053569682,
        "b1_logloss": 0.22524610512029428, "c2_logloss": 0.3431300609066612,
        "b1_brier": 0.05620710108366858, "c2_brier": 0.06088945141600003,
    }
    recomp_headline = {
        "b1_cindex": 0.6246260712326535, "c2_cindex": 0.6430887913060869,
        "diff_cindex": 0.018462720073433414, "rel_cindex_pct": 2.949,
    }

    l2_1e6 = out["l2_1e-06"]
    l2_1e8 = out["l2_1e-08"]
    gap_eval_recomp = abs(eval_headline["diff_cindex"] - recomp_headline["diff_cindex"])
    gap_l2_1e6_recomp = abs(l2_1e6["diff_cindex"] - recomp_headline["diff_cindex"])
    gap_l2_1e6_eval = abs(l2_1e6["diff_cindex"] - eval_headline["diff_cindex"])

    print("\n=== L2-ALIGNMENT DIAGNOSTIC SUMMARY ===", flush=True)
    print(f"eval headline   diff_cindex {eval_headline['diff_cindex']:+.6f} (rel {eval_headline['rel_cindex_pct']:+.3f}%)  [l2=1e-6]", flush=True)
    print(f"recompute       diff_cindex {recomp_headline['diff_cindex']:+.6f} (rel {recomp_headline['rel_cindex_pct']:+.3f}%)  [l2=1e-8]", flush=True)
    print(f"raw eval-vs-recompute gap: {gap_eval_recomp:+.6f}", flush=True)
    print(f"l2=1e-6 vs recompute gap: {gap_l2_1e6_recomp:+.6f}", flush=True)
    print(f"l2=1e-6 vs eval   gap:    {gap_l2_1e6_eval:+.6f}", flush=True)

    l2_closes_gap = gap_l2_1e6_eval < 0.005  # within 0.5 abs C-index points ~ tolerance
    print(f"L2 alignment (1e-6) reproduces eval within 0.005 C-index: {l2_closes_gap}", flush=True)
    print(f"L2 alignment (1e-6) reproduces recompute within 0.005: {gap_l2_1e6_recomp < 0.005}", flush=True)

    out_path = REPO / "research_state" / f"session_{SESSION_UTC}" / f"fclr_gapt03_l2_diagnostic_20261206T114550Z.json"
    out_path.write_text(json.dumps({
        "session_utc": "20261206T114550Z",
        "campaign_id": "FCLR-GAP-TRACKA-03-20261203T150907Z",
        "purpose": "Test L2 regularization (1e-6 eval vs 1e-8 recompute) as prime suspect for point-estimate discrepancy",
        "eval_headline": eval_headline,
        "recompute_headline": recomp_headline,
        "results": out,
        "raw_eval_vs_recompute_gap": gap_eval_recomp,
        "l2_1e6_vs_recompute_gap": gap_l2_1e6_recomp,
        "l2_1e6_vs_eval_gap": gap_l2_1e6_eval,
        "l2_alignment_reproduces_eval": bool(l2_closes_gap),
        "conclusion": ("L2 is the prime suspect and alignment closes the gap" if l2_closes_gap
                       else "L2 alignment does NOT fully close the gap; pursue dropna/target/C-index/fold leads"),
    }, indent=2))
    print(f"\n[l2-diag] wrote {out_path}", flush=True)


if __name__ == "__main__":
    main()
