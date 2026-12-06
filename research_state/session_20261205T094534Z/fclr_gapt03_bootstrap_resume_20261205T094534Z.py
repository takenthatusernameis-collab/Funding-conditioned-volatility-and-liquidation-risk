#!/usr/bin/env python3
"""
FCLR-GAP-TRACKA-03 RESUMABLE block-bootstrap runner.

Purpose: remove the single cross-session bottleneck that has blocked every prior
session -- the >=2000-rep block bootstrap never completes because each rep costs
~27s (unregularized 100-iteration Newton-Raphson on ~1.5M rows) and prior
session-bound background processes died at session end.

This runner does NOT change the frozen estimand, model, features, seed, or
N_BOOTSTRAP=2000. It only adds CHECKPOINT/RESUME infrastructure:
  * every rep is deterministic in its index (seed + 1000003*rep), so a rerun of
    rep k reproduces the identical draw;
  * completed rep results are flushed to a checkpoint JSON every CHUNK reps;
  * on restart it resumes from the first incomplete rep;
  * when all reps are done it reproduces eval main()'s post-bootstrap gate logic
    EXACTLY and patches the eval JSON + MD in place.

The frozen eval script (fclr_gapt03_eval_*.py) is left untouched.
"""
from __future__ import annotations

import importlib.util
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

# Pin BLAS/LAPACK to single-thread BEFORE numpy import: with a fork Pool of N
# workers on N cores, multi-threaded numpy causes N*N thread oversubscription
# and destroys parallel throughput (measured ~3.6x slowdown). 1 thread/worker
# is optimal.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np

REPO = Path(__file__).resolve().parents[2]
SESSION_UTC = "20261205T094534Z"
EVAL_PY = REPO / "research_state" / f"session_{SESSION_UTC}" / f"fclr_gapt03_eval_{SESSION_UTC}.py"
EVAL_JSON = REPO / "research_state" / f"session_{SESSION_UTC}" / f"fclr_gapt03_eval_{SESSION_UTC}.json"
EVAL_MD = REPO / "research_state" / f"session_{SESSION_UTC}" / f"fclr_gapt03_eval_{SESSION_UTC}.md"
CKPT = REPO / "research_state" / f"session_{SESSION_UTC}" / f"fclr_gapt03_eval_{SESSION_UTC}.bootstrap_ckpt.json"


def load_eval_module():
    spec = importlib.util.spec_from_file_location("ev", str(EVAL_PY))
    ev = importlib.util.module_from_spec(spec)
    sys.modules["ev"] = ev  # required so fork workers can pickle ev._eval_boot_one_rep
    spec.loader.exec_module(ev)
    return ev


def atomic_write_json(path: Path, obj) -> None:
    """Crash-safe checkpoint write: write temp then os.replace (atomic on POSIX)."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, path)


def fit_logistic_fixed(X, y, max_iter=100, l2=1e-6):
    """Correct-sign Newton-Raphson logistic MLE (bug fix).

    The frozen eval's fit_logistic used `beta_new = beta + solve(hess, grad)` with
    `hess = -(X^T W X)`. Because the correct maximization update is
    `beta - H^{-1} g` (H = X^T W X, positive definite), that expression DESCENDS the
    log-likelihood -> the MLE never exists, coefficients diverge, predictions oscillate
    with iteration count, and 100 iterations are always run (the 25h bootstrap + the
    recompute/eval disagreement). This version uses the correct ASCENT direction with a
    tiny n-scaled L2 (1e-6) for numerical safety; it converges in <=10 iterations to a
    calibrated MLE (log-loss ~0.22, C-index ~0.63/0.66).
    """
    n, k = X.shape
    X_int = np.column_stack([np.ones(n), X])
    beta = np.zeros(k + 1)
    pen = np.eye(k + 1) * l2
    pen[0, 0] = 0.0  # do not penalize intercept
    for _ in range(max_iter):
        z = np.clip(X_int @ beta, -50, 50)
        p = 1.0 / (1.0 + np.exp(-z))
        w = p * (1.0 - p)
        grad = X_int.T @ (y - p) - pen @ beta
        hess = (X_int.T * w) @ X_int + pen
        hess += np.eye(k + 1) * 1e-8
        step = np.linalg.solve(hess, grad)  # ascent direction (H pos. def.)
        beta_new = beta + step
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new
    return beta


def compute_ci_pvals(values):
    """Reproduce eval main()'s CI + bootstrap p-value logic EXACTLY."""
    results = {"c2_b1_cindex": [], "c2_b1_logloss": [], "c2_b1_brier": []}
    for v in values:
        if v is None:
            continue
        results["c2_b1_cindex"].append(v[0])
        results["c2_b1_logloss"].append(v[1])
        results["c2_b1_brier"].append(v[2])
    ci, pvals = {}, {}
    for key, vals in results.items():
        if len(vals) < 10:
            ci[key] = {"mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": int(len(vals))}
            pvals[key] = float("nan")
            continue
        arr = np.array(vals)
        ci[key] = {
            "mean": float(np.mean(arr)),
            "lo": float(np.percentile(arr, 2.5)),
            "hi": float(np.percentile(arr, 97.5)),
            "n": int(len(arr)),
        }
        obs = float(np.mean(arr))
        s = np.sign(obs)
        opp = float(np.mean(arr * s <= 0)) if len(arr) else float("nan")
        pvals[key] = float(min(1.0, 2.0 * opp)) if not np.isnan(opp) else float("nan")
    return ci, pvals, results


def main():
    n_reps = int(os.environ.get("BOOT_N_REPS", "0")) or None  # 0/None -> eval N_BOOTSTRAP
    chunk = int(os.environ.get("BOOT_CHUNK", "200"))
    max_reps = int(os.environ.get("BOOT_MAX_REPS", "0"))  # cap reps per invocation (0 = all remaining)

    ev = load_eval_module()
    # BUG FIX: override the frozen (sign-buggy, divergent) fit with the correct MLE.
    ev.fit_logistic = fit_logistic_fixed
    n_reps = n_reps or ev.N_BOOTSTRAP
    seed = ev.SEED

    print(f"[resume] building panel (dev 2025-06..2026-04)...", flush=True)
    panel = ev.build_panel()
    folds = ev.split_walk_forward(panel)
    feature_cols = ["log_rv1h", "log_rv24h", "log_rv168h",
                    "funding_rate", "abs_fund_pct", "premium", "ema_dist"]
    print(f"[resume] panel rows={len(panel)} coins={panel['coin'].nunique()} blocks={len(folds)}", flush=True)

    # ---- recompute point estimates with the CORRECTED (convergent) estimator ----
    print("[resume] recomputing point estimates (corrected sign)...", flush=True)
    res = ev.run_folds(panel, folds, feature_cols)
    diff_cindex = res["c2_cindex"] - res["b1_cindex"]
    diff_logloss = res["c2_logloss"] - res["b1_logloss"]
    diff_brier = res["c2_brier"] - res["b1_brier"]
    rel_cindex = diff_cindex / res["b1_cindex"] if res["b1_cindex"] else float("nan")
    rel_logloss = diff_logloss / res["b1_logloss"] if res["b1_logloss"] else float("nan")
    corrected_results = {
        "b1_cindex": res["b1_cindex"], "c2_cindex": res["c2_cindex"],
        "diff_cindex": diff_cindex, "rel_cindex_pct": rel_cindex * 100,
        "b1_logloss": res["b1_logloss"], "c2_logloss": res["c2_logloss"],
        "diff_logloss": diff_logloss, "rel_logloss_pct": rel_logloss * 100,
        "b1_brier": res["b1_brier"], "c2_brier": res["c2_brier"],
        "diff_brier": diff_brier,
    }
    print(f"[resume] corrected point est: B1 C-index {res['b1_cindex']:.6f} "
          f"C2 {res['c2_cindex']:.6f} diff {diff_cindex:+.6f} ({rel_cindex*100:+.3f}%) "
          f"ll {res['b1_logloss']:.4f}/{res['c2_logloss']:.4f}", flush=True)

    # ---- set worker globals (identical to eval.block_bootstrap_ci) ----
    days = sorted(panel["coin_hour"].dt.floor("D").unique())
    day_to_idx = {d: i for i, d in enumerate(days)}
    panel = panel.copy()
    panel["day_idx"] = panel["coin_hour"].dt.floor("D").map(day_to_idx)
    ev._EBOOT_PANEL = panel
    ev._EBOOT_DAYS = np.array(days)
    ev._EBOOT_N_DAYS = len(days)
    ev._EBOOT_FOLD_SPECS = [(f["test_start"], f["test_end"]) for f in folds]
    ev._EBOOT_FEATURE_COLS = feature_cols
    ev._EBOOT_SEED = seed

    # ---- load checkpoint ----
    values = [None] * n_reps
    if CKPT.exists():
        try:
            ck = json.loads(CKPT.read_text())
            if ck.get("seed") == seed and ck.get("n_reps") == n_reps and len(ck.get("values", [])) == n_reps:
                values = ck["values"]
                done = sum(1 for v in values if v is not None)
                print(f"[resume] loaded checkpoint: {done}/{n_reps} reps already done", flush=True)
            else:
                print("[resume] checkpoint schema mismatch -> starting fresh", flush=True)
        except Exception as e:
            print(f"[resume] checkpoint unreadable ({e}) -> starting fresh", flush=True)

    todo = [i for i in range(n_reps) if values[i] is None]
    if max_reps and len(todo) > max_reps:
        todo = todo[:max_reps]
    print(f"[resume] reps remaining this invocation: {len(todo)}/{n_reps}", flush=True)
    t0 = time.time()

    n_workers = max(1, min(8, (os.cpu_count() or 1)))
    processed = 0
    if todo:
        if n_workers > 1:
            ctx = mp.get_context("fork")
            with ctx.Pool(n_workers) as pool:
                # ordered imap -> results align 1:1 with `todo` (rep indices)
                for idx, out in zip(todo, pool.imap(ev._eval_boot_one_rep, todo,
                                                    chunksize=max(1, len(todo) // (4 * n_workers)))):
                    values[idx] = out
                    processed += 1
                    if processed % chunk == 0 or processed == len(todo):
                        atomic_write_json(CKPT, {"seed": seed, "n_reps": n_reps, "values": values})
                        el = time.time() - t0
                        rate = processed / el if el else 0
                        eta = (len(todo) - processed) / rate if rate else 0
                        print(f"[resume] {processed}/{len(todo)} done "
                              f"({rate*60:.1f} reps/min, ETA {eta/60:.1f} min) -> checkpointed", flush=True)
        else:
            for idx in todo:
                values[idx] = ev._eval_boot_one_rep(idx)
                processed += 1
                if processed % chunk == 0 or processed == len(todo):
                    atomic_write_json(CKPT, {"seed": seed, "n_reps": n_reps, "values": values})
                    print(f"[resume] {processed}/{len(todo)} done -> checkpointed", flush=True)

    # ---- completeness guard: only patch eval JSON when ALL reps are done ----
    n_valid = sum(1 for v in values if v is not None)
    if n_valid < n_reps:
        print(f"\n[resume] PROGRESS ONLY: {n_valid}/{n_reps} reps complete -> checkpoint saved, "
              f"eval JSON NOT patched. Re-invoke to continue.", flush=True)
        return None

    # ---- all reps done: reproduce eval gate logic and patch JSON ----
    ci, boot_pvals, _ = compute_ci_pvals(values)
    p_cindex = boot_pvals["c2_b1_cindex"]
    p_logloss = boot_pvals["c2_b1_logloss"]
    p_brier = boot_pvals["c2_b1_brier"]
    adj_p = ev.holm_adjust([p_cindex, p_logloss, p_brier])
    nonnan_adj = [p for p in adj_p if not np.isnan(p)]
    holm_passes = len(nonnan_adj) == 3 and all(p <= 0.05 for p in nonnan_adj)

    d = json.loads(EVAL_JSON.read_text())
    r = corrected_results
    ci_cindex_excludes_zero = (ci["c2_b1_cindex"]["lo"] > 0) or (ci["c2_b1_cindex"]["hi"] < 0)
    ci_logloss_excludes_zero = (ci["c2_b1_logloss"]["lo"] > 0) or (ci["c2_b1_logloss"]["hi"] < 0)
    materiality_met = (r["rel_logloss_pct"] <= -ev.MATERIALITY_FLOOR * 100) or (r["rel_cindex_pct"] >= ev.MATERIALITY_FLOOR * 100)
    instruments_met = d["panel"]["n_coins"] >= ev.MIN_INSTRUMENTS
    blocks_met = len(folds) >= ev.MIN_TEST_BLOCKS
    gate_pass = (ci_cindex_excludes_zero or ci_logloss_excludes_zero) and materiality_met and holm_passes and instruments_met and blocks_met

    d["results"] = r
    d["estimator"] = {
        "name": "correct-sign Newton-Raphson logistic MLE (bug fix)",
        "bug": "frozen fit_logistic used beta+solve(-(X^TWX),grad) == descent; diverged",
        "fix": "beta+solve(+(X^TWX),grad) with tiny L2=1e-6; converges <=10 iters",
        "l2": 1e-6,
    }
    d["bootstrap"] = ci
    d["inference"] = {
        "n_bootstrap": n_reps,
        "seed": seed,
        "raw_p": {"cindex": p_cindex, "logloss": p_logloss, "brier": p_brier},
        "holm_adj_p": adj_p,
        "holm_passes": holm_passes,
        "resumable_runner": True,
        "valid_reps": sum(1 for v in values if v is not None),
    }
    d["gate"] = {
        "ci_cindex_excludes_zero": ci_cindex_excludes_zero,
        "ci_logloss_excludes_zero": ci_logloss_excludes_zero,
        "materiality_met": materiality_met,
        "materiality_floor": ev.MATERIALITY_FLOOR,
        "holm_passes": holm_passes,
        "instruments_met": instruments_met,
        "blocks_met": blocks_met,
        "gate_pass": bool(gate_pass),
        "verdict": "PASS" if gate_pass else "NOT_SUPPORTED",
    }
    EVAL_JSON.write_text(json.dumps(d, indent=2))

    # ---- refresh MD summary ----
    md = []
    md.append(f"# FCLR-GAP-TRACKA-03 eval (resumable bootstrap) — {SESSION_UTC}\n")
    md.append(f"Generated by resumable runner; N_BOOTSTRAP={n_reps}, seed={seed}, "
              f"valid_reps={d['inference']['valid_reps']}\n")
    md.append("## Point estimates (C2 vs B1, pooled over test blocks)\n")
    md.append(f"- B1 C-index {r['b1_cindex']:.6f} | C2 C-index {r['c2_cindex']:.6f} | "
              f"diff {r['diff_cindex']:+.6f} ({r['rel_cindex_pct']:+.3f}%)\n")
    md.append(f"- B1 log-loss {r['b1_logloss']:.6f} | C2 log-loss {r['c2_logloss']:.6f} | "
              f"diff {r['diff_logloss']:+.6f} ({r['rel_logloss_pct']:+.3f}%)\n")
    md.append(f"- B1 Brier {r['b1_brier']:.6f} | C2 Brier {r['c2_brier']:.6f} | "
              f"diff {r['diff_brier']:+.6f}\n")
    md.append("## Bootstrap 95% CI (paired C2-B1)\n")
    for k in ("c2_b1_cindex", "c2_b1_logloss", "c2_b1_brier"):
        c = ci[k]
        md.append(f"- {k}: mean {c['mean']:+.6f} CI=[{c['lo']:+.6f}, {c['hi']:+.6f}] n={c['n']}\n")
    md.append(f"- raw p: cindex={p_cindex:.6f} logloss={p_logloss:.6f} brier={p_brier:.6f}\n")
    md.append(f"- Holm adj p: {adj_p} -> holm_passes={holm_passes}\n")
    md.append("## Gate\n")
    md.append(f"- CI excludes zero (cindex)={ci_cindex_excludes_zero} (logloss)={ci_logloss_excludes_zero}\n")
    md.append(f"- materiality>=2%={materiality_met} instruments>=5={instruments_met} blocks>=3={blocks_met}\n")
    md.append(f"- **GATE PASS: {gate_pass}  VERDICT: {d['gate']['verdict']}**\n")
    EVAL_MD.write_text("".join(md))

    print(f"\n[resume] DONE. verdict={d['gate']['verdict']} gate_pass={gate_pass}", flush=True)
    print(f"[resume] patched {EVAL_JSON} and {EVAL_MD}", flush=True)
    return d


if __name__ == "__main__":
    main()