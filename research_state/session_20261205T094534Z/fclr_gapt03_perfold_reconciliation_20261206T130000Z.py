#!/usr/bin/env python3
"""
FCLR-GAP-TRACKA-03 per-fold reconciliation diagnostic.

Purpose: isolate the EXACT component that makes the eval point estimate
(B1 0.627062 / C2 0.661896 / diff +0.034834) diverge from the independent
recompute (B1 0.624626 / C2 0.643089 / diff +0.018463) on the SAME unified
sample (1,671,494 rows / 336 coins / event_rate 0.060675).

It compares, fold by fold:
  * train/test row counts + coin counts (fold-mask equality)
  * per-fold B1 / C2 C-index (which fold diverges, and by how much)
  * per-fold feature means + stds + target mean (feature/target construction)

Run (single-threaded, no bootstrap):
  cd <repo>
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    python3 research_state/session_20261205T094534Z/fclr_gapt03_perfold_reconciliation_20261206T130000Z.py

Writes: research_state/session_20261205T094534Z/fclr_gapt03_perfold_reconciliation_20261206T130000Z.json
Does NOT touch the sealed holdout (2026-05..2026-10); dev panel only.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
SESS = REPO / "research_state" / "session_20261205T094534Z"
EVAL_PY = SESS / "fclr_gapt03_eval_20261205T094534Z.py"
RECOMP_PY = SESS / "fclr_gapt03_recompute_20261205T094534Z.py"
OUT = SESS / "fclr_gapt03_perfold_reconciliation_20261206T130000Z.json"

FEATURE_COLS = ["log_rv1h", "log_rv24h", "log_rv168h",
                "funding_rate", "abs_fund_pct", "premium", "ema_dist"]
B1_FEATS = ["log_rv1h", "log_rv24h", "log_rv168h"]


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def eval_per_fold(ev, panel, folds):
    rows = []
    for f in folds:
        train = panel[f["train_mask"]].copy()
        test = panel[f["test_mask"]].copy()
        if train.empty or test.empty:
            rows.append({"fold": f["fold"], "skip": "empty"})
            continue
        if train["coin"].nunique() < ev.MIN_INSTRUMENTS or test["coin"].nunique() < ev.MIN_INSTRUMENTS:
            rows.append({"fold": f["fold"], "skip": "min_instruments"})
            continue
        means, stds = ev.standardize_train(train, FEATURE_COLS)
        Xtr_b1 = ev.apply_standardize(train, B1_FEATS, means, stds)
        Xte_b1 = ev.apply_standardize(test, B1_FEATS, means, stds)
        Xtr_c2 = ev.apply_standardize(train, FEATURE_COLS, means, stds)
        Xte_c2 = ev.apply_standardize(test, FEATURE_COLS, means, stds)
        ytr = train["y_next_liq"].values.astype(float)
        yte = test["y_next_liq"].values.astype(float)
        beta_b1 = ev.fit_logistic(Xtr_b1, ytr)
        beta_c2 = ev.fit_logistic(Xtr_c2, ytr)
        p_b1 = ev.predict_logistic(Xte_b1, beta_b1)
        p_c2 = ev.predict_logistic(Xte_c2, beta_c2)
        te_times = test["coin_hour"].values.astype("datetime64[s]").astype("int64")
        rows.append({
            "fold": f["fold"],
            "n_train": int(len(train)), "n_test": int(len(test)),
            "n_train_coins": int(train["coin"].nunique()),
            "n_test_coins": int(test["coin"].nunique()),
            "b1_cindex": float(ev.c_index_event(te_times, yte, p_b1)),
            "c2_cindex": float(ev.c_index_event(te_times, yte, p_c2)),
            "b1_logloss": float(ev.log_loss(yte, p_b1)),
            "c2_logloss": float(ev.log_loss(yte, p_c2)),
            "feat_mean": {c: float(train[c].mean()) for c in FEATURE_COLS},
            "feat_std": {c: float(train[c].std()) for c in FEATURE_COLS},
            "y_mean": float(ytr.mean()),
        })
    return rows


def recompute_per_fold(rc, panel, folds):
    rows = []
    for f in folds:
        tr = panel[f["train_mask"]]
        te = panel[f["test_mask"]]
        r = rc.fit_one_fold_np(tr, te, B1_FEATS, FEATURE_COLS)
        if r is None:
            rows.append({"fold": f["fold"], "skip": "invalid"})
            continue
        # feature means/stds on the train rows (numpy path, ddof=1)
        feats = {}
        for c in FEATURE_COLS:
            v = tr[c].astype(float)
            v = v[~np.isnan(v)]
            feats[c] = {"mean": float(np.mean(v)), "std": float(np.std(v, ddof=1))}
        yv = tr["y"].astype(float)
        yv = yv[~np.isnan(yv)]
        rows.append({
            "fold": f["fold"],
            "n_train": int(tr.size), "n_test": int(te.size),
            "n_train_coins": int(len(np.unique(tr["coin_i"]))),
            "n_test_coins": int(len(np.unique(te["coin_i"]))),
            "b1_cindex": float(r["b1_cindex"]),
            "c2_cindex": float(r["c2_cindex"]),
            "b1_logloss": float(r["b1_logloss"]),
            "c2_logloss": float(r["c2_logloss"]),
            "feat_mean": {c: feats[c]["mean"] for c in FEATURE_COLS},
            "feat_std": {c: feats[c]["std"] for c in FEATURE_COLS},
            "y_mean": float(np.mean(yv)),
        })
    return rows


def agg(rows, key):
    v = [r[key] for r in rows if "skip" not in r and not np.isnan(r[key])]
    return float(np.mean(v)) if v else float("nan")


def main():
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    print("[diag] loading eval module...", flush=True)
    ev = load_mod(EVAL_PY, "ev_diag")
    # BUG FIX: override the frozen sign-buggy fit with the correct MLE.
    ev.fit_logistic = _fixed_fit(ev)

    print("[diag] building eval panel...", flush=True)
    ev_panel = ev.build_panel()
    ev_folds = ev.split_walk_forward(ev_panel)
    print(f"[diag] eval panel rows={len(ev_panel)} coins={ev_panel['coin'].nunique()} folds={len(ev_folds)}", flush=True)

    print("[diag] loading recompute module...", flush=True)
    rc = load_mod(RECOMP_PY, "rc_diag")
    print("[diag] building recompute panel...", flush=True)
    data = rc.load_all()
    rc_panel, rc_coins = rc.build_panel(data)
    # UNIFY SAMPLE: same global dropna the recompute main() applies
    keep = ~np.isnan(rc_panel["y"])
    for c in FEATURE_COLS:
        keep &= ~np.isnan(rc_panel[c])
    rc_panel = rc_panel[keep]
    rc_coins = np.unique(rc_panel["coin_i"])
    rc_folds = rc.split_blocks(rc_panel)
    print(f"[diag] recompute panel rows={len(rc_panel)} coins={len(rc_coins)} folds={len(rc_folds)}", flush=True)

    print("[diag] per-fold eval...", flush=True)
    ev_rows = eval_per_fold(ev, ev_panel, ev_folds)
    print("[diag] per-fold recompute...", flush=True)
    rc_rows = recompute_per_fold(rc, rc_panel, rc_folds)

    # align by fold index
    ev_by = {r["fold"]: r for r in ev_rows}
    rc_by = {r["fold"]: r for r in rc_rows}
    comparison = []
    for i in range(max(len(ev_rows), len(rc_rows))):
        e = ev_by.get(i, {})
        r = rc_by.get(i, {})
        comp = {"fold": i}
        for k in ("n_train", "n_test", "n_train_coins", "n_test_coins",
                  "b1_cindex", "c2_cindex", "b1_logloss", "c2_logloss", "y_mean"):
            ev_v = e.get(k)
            rc_v = r.get(k)
            comp[k] = {"eval": ev_v, "recompute": rc_v,
                       "abs_diff": (abs(ev_v - rc_v) if (ev_v is not None and rc_v is not None) else None)}
        # feature mean/std diffs (max abs across features)
        fmean_d, fstd_d = {}, {}
        for c in FEATURE_COLS:
            em = e.get("feat_mean", {}).get(c)
            rm = r.get("feat_mean", {}).get(c)
            es = e.get("feat_std", {}).get(c)
            rs = r.get("feat_std", {}).get(c)
            fmean_d[c] = (abs(em - rm) if (em is not None and rm is not None) else None)
            fstd_d[c] = (abs(es - rs) if (es is not None and rs is not None) else None)
        comp["feat_mean_absdiff"] = fmean_d
        comp["feat_std_absdiff"] = fstd_d
        comparison.append(comp)

    summary = {
        "eval_point": {
            "b1_cindex": agg(ev_rows, "b1_cindex"), "c2_cindex": agg(ev_rows, "c2_cindex"),
            "b1_logloss": agg(ev_rows, "b1_logloss"), "c2_logloss": agg(ev_rows, "c2_logloss"),
        },
        "recompute_point": {
            "b1_cindex": agg(rc_rows, "b1_cindex"), "c2_cindex": agg(rc_rows, "c2_cindex"),
            "b1_logloss": agg(rc_rows, "b1_logloss"), "c2_logloss": agg(rc_rows, "c2_logloss"),
        },
        "eval_headline_json": {"b1_cindex": 0.6270624183788814, "c2_cindex": 0.6618959806100868,
                               "diff_cindex": 0.03483356223120537},
        "recompute_headline_json": {"b1_cindex": 0.6246260712326535, "c2_cindex": 0.6430887913060869,
                                    "diff_cindex": 0.018462720073433414},
        "per_fold": comparison,
        "eval_rows_full": ev_rows,
        "recompute_rows_full": rc_rows,
    }
    summary["eval_point"]["diff_cindex"] = summary["eval_point"]["c2_cindex"] - summary["eval_point"]["b1_cindex"]
    summary["recompute_point"]["diff_cindex"] = summary["recompute_point"]["c2_cindex"] - summary["recompute_point"]["b1_cindex"]

    OUT.write_text(json.dumps(summary, indent=2))
    print(f"\n[diag] wrote {OUT}", flush=True)
    print(f"[diag] eval agg diff_cindex     {summary['eval_point']['diff_cindex']:.6f}", flush=True)
    print(f"[diag] recompute agg diff_cindex {summary['recompute_point']['diff_cindex']:.6f}", flush=True)
    for c in comparison:
        print(f"[diag] fold {c['fold']}: n_train e/r={c['n_train']['eval']}/{c['n_train']['recompute']} "
              f"n_test e/r={c['n_test']['eval']}/{c['n_test']['recompute']} "
              f"b1 e/r={c['b1_cindex']['eval']:.4f}/{c['b1_cindex']['recompute']:.4f} "
              f"c2 e/r={c['c2_cindex']['eval']:.4f}/{c['c2_cindex']['recompute']:.4f}", flush=True)


def _fixed_fit(ev):
    """Correct-sign Newton-Raphson logistic MLE (matches resume runner)."""
    def fit(X, y, max_iter=100, l2=1e-6):
        n, k = X.shape
        X_int = np.column_stack([np.ones(n), X])
        beta = np.zeros(k + 1)
        pen = np.eye(k + 1) * l2
        pen[0, 0] = 0.0
        for _ in range(max_iter):
            z = np.clip(X_int @ beta, -50, 50)
            p = 1.0 / (1.0 + np.exp(-z))
            w = p * (1 - p)
            grad = X_int.T @ (y - p) - pen @ beta
            hess = (X_int.T * w) @ X_int + pen
            hess += np.eye(k + 1) * 1e-8
            step = np.linalg.solve(hess, grad)
            beta_new = beta + step
            if np.max(np.abs(beta_new - beta)) < 1e-8:
                beta = beta_new
                break
            beta = beta_new
        return beta
    return fit


if __name__ == "__main__":
    main()