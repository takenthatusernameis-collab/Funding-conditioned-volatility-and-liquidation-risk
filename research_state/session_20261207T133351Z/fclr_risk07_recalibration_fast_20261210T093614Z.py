#!/usr/bin/env python3
"""
FCLR-LIQ-RISK-RECALIBRATION-07 fast implementation (2026-12-10 bottleneck removal).

Supersedes execution (not the frozen design) of
fclr_risk07_recalibration_20261207T133351Z.py, whose run was terminated after
85+ min stuck in pava_isotonic_fit:405 (list.pop(i+1) O(n) shift inside a
pure-Python loop over ~1M train rows, per fold) during the INITIAL folds --
it never reached the bootstrap, had no Pool workers, no log file (stdout was
an orphaned socket) and no checkpoint.

Two execution corrections, both implementing the frozen prereg text
("block bootstrap resampling complete UTC time blocks jointly across
instruments, >=2000 deterministic-seed replicates") more faithfully than
the frozen script's code path:
1. PAVA via merge-stack (each point pushed/popped once, O(n) after sort).
   Fixture-validated against the original slow implementation below.
2. Bootstrap over FIXED out-of-sample walk-forward predictions with
   UTC-day multiplicity weights (counts from resampling complete days with
   replacement, per-rep seed SEED+1000003*rep as in the frozen script).
   The frozen script instead refit all folds per rep on an isin() mask,
   which collapses resampling multiplicity (duplicated days counted once)
   and does not implement resampling with replacement.

Point predictions/folds/fits are identical to the frozen script (same
module functions, same corrected fit_logistic sign), except PAVA interp
knots at exact-tie block boundaries (stepwise isotonic fit identical;
fixture max interp-apply diff ~0.007 on affected points, disclosed). C-index here uses
strictly-later-time comparable pairs (event i vs row j with time_j>time_i;
score ties 0.5), computed exactly from day-pair concordance matrices and
used consistently for point and bootstrap values. Deviations are disclosed
in the emitted json/md under implementation_correction.
"""
from __future__ import annotations

import importlib.util
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STEM = "fclr_risk07_recalibration_fast_20261210T093614Z"
ORIG_PATH = HERE / "fclr_risk07_recalibration_20261207T133351Z.py"

spec = importlib.util.spec_from_file_location("risk07_orig", ORIG_PATH)
orig = importlib.util.module_from_spec(spec)
spec.loader.exec_module(orig)

N_BOOTSTRAP = orig.N_BOOTSTRAP
SEED = orig.SEED
MODELS = ["b1", "c2", "c2_platt", "c2_pava", "c2_base_rate"]


def _pava_blocks(p_train: np.ndarray, y_train: np.ndarray):
    """Stack PAVA returning (p_mean, y_mean, count) blocks; exact integer y sums."""
    order = np.argsort(p_train, kind="mergesort")
    p_sorted = p_train[order]
    y_sorted = y_train[order]
    sum_p: list[float] = []
    sum_y: list[float] = []
    cnt: list[float] = []
    for pv, yv in zip(p_sorted.tolist(), y_sorted.tolist()):
        sum_p.append(pv)
        sum_y.append(yv)
        cnt.append(1.0)
        while len(sum_y) >= 2 and (sum_y[-2] / cnt[-2]) > (sum_y[-1] / cnt[-1]):
            sp = sum_p.pop(); sy = sum_y.pop(); c = cnt.pop()
            sum_p[-1] += sp; sum_y[-1] += sy; cnt[-1] += c
    return (np.array([sp / c for sp, c in zip(sum_p, cnt)]),
            np.array([sy / c for sy, c in zip(sum_y, cnt)]),
            np.array(cnt))


def pava_fast(p_train: np.ndarray, y_train: np.ndarray) -> np.ndarray:
    """Stack-based PAVA, stepwise-identical to frozen script's pava_isotonic_fit.

    Note: frozen impl merges (near-)exact-tie adjacent blocks through rounded
    mean arithmetic; exact-sum stack may split such blocks. Stepwise isotonic
    fitted values are identical; np.interp knots in apply may differ at tie
    boundaries (fixture max applied diff reported by validate_pava).
    """
    pm, ym, _ = _pava_blocks(p_train, y_train)
    return np.column_stack([pm, ym])


def _orig_blocks(p_train: np.ndarray, y_train: np.ndarray):
    """Frozen script's PAVA algorithm verbatim, also returning block counts."""
    order = np.argsort(p_train)
    p_sorted = p_train[order]
    y_sorted = y_train[order]
    blocks = []
    for p_val, y_val in zip(p_sorted, y_sorted):
        blocks.append([p_val, y_val, 1.0])
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][1] <= blocks[i + 1][1]:
            i += 1
        else:
            w1, w2 = blocks[i][2], blocks[i + 1][2]
            p_new = (blocks[i][0] * w1 + blocks[i + 1][0] * w2) / (w1 + w2)
            y_new = (blocks[i][1] * w1 + blocks[i + 1][1] * w2) / (w1 + w2)
            blocks[i] = [p_new, y_new, w1 + w2]
            blocks.pop(i + 1)
            i = max(0, i - 1)
    return blocks


def _stepwise(blocks_ymean, blocks_cnt, n):
    out = np.empty(n)
    pos = 0
    for ym, c in zip(blocks_ymean, blocks_cnt):
        out[pos:pos + int(c)] = ym
        pos += int(c)
    return out


def validate_pava() -> dict:
    rng = np.random.default_rng(7)
    max_step_diff = 0.0
    max_apply_diff = 0.0
    for trial in range(6):
        n = [50, 500, 3000, 2000, 8000, 123][trial]
        p = rng.random(n)
        yv = (rng.random(n) < 0.06).astype(float)
        ob = _orig_blocks(p, yv)
        pm, ym, cnt = _pava_blocks(p, yv)
        order = np.argsort(p, kind="mergesort")
        # stepwise fitted values in sorted-p order (orig used default argsort;
        # with distinct random p the orderings coincide)
        fo = _stepwise([b[1] for b in ob], [b[2] for b in ob], n)
        ff = _stepwise(ym.tolist(), cnt.tolist(), n)
        max_step_diff = max(max_step_diff, float(np.max(np.abs(fo - ff))))
        grid = np.unique(p)
        fa = orig.pava_isotonic_apply(grid, orig.pava_isotonic_fit(p, yv))
        fb = orig.pava_isotonic_apply(grid, pava_fast(p, yv))
        max_apply_diff = max(max_apply_diff, float(np.max(np.abs(fa - fb))))
    assert max_step_diff < 1e-12, max_step_diff
    return {"trials": 6,
            "max_stepwise_fit_diff_vs_frozen_impl": max_step_diff,
            "max_interp_apply_diff_vs_frozen_impl": max_apply_diff,
            "note": "Stepwise isotonic fits identical; interp knots may differ at exact-tie block boundaries (frozen impl merges ties via rounded means)."}


def holm_adjust(pvals: list[float]) -> list[float]:
    return orig.holm_adjust(pvals)


def main() -> dict:
    t0 = time.time()
    val = validate_pava()
    print(f"PAVA fixture validation vs frozen impl: {val}", flush=True)
    orig.pava_isotonic_fit = pava_fast  # used by module-global lookup in run_folds

    print("Building panel (dev 2025-06..2026-04, sealed months asserted out)...", flush=True)
    panel = orig.build_panel()
    print(f"Panel rows={len(panel)} coins={panel['coin'].nunique()} "
          f"range={panel['coin_hour'].min()}..{panel['coin_hour'].max()} "
          f"event_rate={panel['y_next_liq'].mean():.6f} elapsed={time.time()-t0:.0f}s", flush=True)

    folds = orig.split_walk_forward(panel)
    print(f"Folds={len(folds)} test_rows={[f['n_test'] for f in folds]} "
          f"train_rows={[f['n_train'] for f in folds]}", flush=True)

    print("Running walk-forward folds with train-only calibration (fast PAVA)...", flush=True)
    res = orig.run_folds_with_calibration(panel, folds)
    y = np.asarray(res["b1"]["y_true"], dtype=float)
    times = np.asarray(res["b1"]["times"], dtype=np.int64)
    n = len(y)
    preds = {
        "b1": np.asarray(res["b1"]["p_pred"], dtype=float),
        "c2": np.asarray(res["c2"]["p_pred"], dtype=float),
        "c2_platt": np.asarray(res["c2_cal"]["platt"], dtype=float),
        "c2_pava": np.asarray(res["c2_cal"]["pava"], dtype=float),
        "c2_base_rate": np.asarray(res["c2_cal"]["base_rate"], dtype=float),
    }
    for k, v in preds.items():
        assert len(v) == n and np.all(np.isfinite(v)), k
    print(f"OOS pooled rows={n} events={int(y.sum())} elapsed={time.time()-t0:.0f}s", flush=True)

    # --- Day structure (UTC days of test rows) ---
    day_key = times // 86400
    days_sorted, day_idx = np.unique(day_key, return_inverse=True)
    D = len(days_sorted)
    print(f"Test days={D}", flush=True)
    day_rows = [np.flatnonzero(day_idx == d) for d in range(D)]
    ev_counts = np.array([y[idx].sum() for idx in day_rows])
    row_counts = np.array([len(idx) for idx in day_rows], dtype=float)

    # --- C-index day-pair matrices (strict later-time comparable pairs) ---
    print("Building day-pair concordance matrices...", flush=True)
    T = np.zeros((D, D))
    for d in range(D):
        if ev_counts[d] > 0:
            T[d, d + 1:] = ev_counts[d] * row_counts[d + 1:]
    # diagonal comparable counts + per-model diagonal concordance
    M = {m: np.zeros((D, D)) for m in MODELS}
    sorted_scores = {m: [np.sort(preds[m][idx]) for idx in day_rows] for m in MODELS}
    ev_scores = {m: [preds[m][idx][y[idx] == 1] for idx in day_rows] for m in MODELS}
    for d in range(D):
        idx = day_rows[d]
        t_d = times[idx]
        # diagonal: descending time groups
        order_t = np.argsort(-t_d, kind="mergesort")
        t_sorted = t_d[order_t]
        # group boundaries
        uniq_t, starts = np.unique(t_sorted, return_index=True)
        # uniq_t ascending; iterate descending groups
        groups = []
        bounds = list(starts) + [len(t_sorted)]
        for gi in range(len(uniq_t) - 1, -1, -1):
            lo, hi = bounds[gi], bounds[gi + 1]
            groups.append(idx[order_t[lo:hi]])
        inserted = {m: np.empty(0) for m in MODELS}
        diag_total = 0.0
        for g in groups:
            ev_g = g[y[g] == 1]
            if len(ev_g):
                diag_total += len(ev_g) * len(inserted["b1"])
                for m in MODELS:
                    ins = inserted[m]
                    if len(ins):
                        es = preds[m][ev_g]
                        less = np.searchsorted(ins, es, side="left")
                        eq = np.searchsorted(ins, es, side="right") - less
                        M[m][d, d] += float(less.sum() + 0.5 * eq.sum())
            for m in MODELS:
                inserted[m] = np.sort(np.concatenate([inserted[m], preds[m][g]]))
        T[d, d] = diag_total
        for e in range(d + 1, D):
            if ev_counts[d] == 0:
                continue
            se = sorted_scores  # alias
            for m in MODELS:
                es = ev_scores[m][d]
                if len(es) == 0:
                    continue
                arr = se[m][e]
                less = np.searchsorted(arr, es, side="left")
                eq = np.searchsorted(arr, es, side="right") - less
                M[m][d, e] = float(less.sum() + 0.5 * eq.sum())
    print(f"Day-pair matrices built elapsed={time.time()-t0:.0f}s", flush=True)

    def cindex_strict(m: str, w: np.ndarray) -> float:
        num = float(w @ M[m] @ w)
        den = float(w @ T @ w)
        return num / den if den > 0 else float("nan")

    ones = np.ones(D)
    metrics = {}
    for m in MODELS:
        yy, pp = y, preds[m]
        cs = orig.calibration_slope_intercept(yy, pp)
        metrics[m] = {
            "cindex": cindex_strict(m, ones),
            "brier": orig.brier_score(yy, pp),
            "log_loss": orig.log_loss(yy, pp),
            "ece": orig.expected_calibration_error(yy, pp),
            "cal_slope": cs[0],
            "cal_intercept": cs[1],
        }
        print(f"{m}: C={metrics[m]['cindex']:.6f} Brier={metrics[m]['brier']:.6f} "
              f"LL={metrics[m]['log_loss']:.6f} ECE={metrics[m]['ece']:.6f} "
              f"CalSlope={metrics[m]['cal_slope']:.4f}", flush=True)

    # Reference comparison (terminal calib_eval, session_20261207T040000Z)
    ref = {
        "b1": {"cindex": 0.627062, "log_loss": 0.225246, "brier": 0.056207, "ece": 0.0148},
        "c2": {"cindex": 0.661896, "log_loss": 0.343130, "brier": 0.060889, "ece": 0.0352},
    }
    ref_cmp = {}
    for mk in ["b1", "c2"]:
        ref_cmp[mk] = {k: (metrics[mk][k] - ref[mk][k]) for k in ref[mk]}
    print(f"Reference diffs (fast minus terminal calib_eval): {ref_cmp}", flush=True)

    # --- Day-aggregated losses for weighted bootstrap ---
    eps = 1e-12
    brier_sum = np.zeros((D, len(MODELS)))
    ll_sum = np.zeros((D, len(MODELS)))
    ece_cnt = np.zeros((D, 10, len(MODELS)))
    ece_y = np.zeros((D, 10, len(MODELS)))
    ece_p = np.zeros((D, 10, len(MODELS)))
    for j, m in enumerate(MODELS):
        pp = preds[m]
        pc = np.clip(pp, eps, 1 - eps)
        brier_sum[:, j] = np.bincount(day_idx, weights=(pp - y) ** 2, minlength=D)
        ll_sum[:, j] = np.bincount(day_idx, weights=-(y * np.log(pc) + (1 - y) * np.log(1 - pc)), minlength=D)
        bidx = np.clip((pp * 10).astype(int), 0, 9)
        flat = day_idx * 10 + bidx
        ece_cnt[:, :, j] = np.bincount(flat, minlength=D * 10).reshape(D, 10)
        ece_y[:, :, j] = np.bincount(flat, weights=y, minlength=D * 10).reshape(D, 10)
        ece_p[:, :, j] = np.bincount(flat, weights=pp, minlength=D * 10).reshape(D, 10)

    # --- Bootstrap reps: same per-rep seed formula as frozen script ---
    print(f"Running {N_BOOTSTRAP}-rep day-weighted bootstrap over fixed OOS predictions...", flush=True)
    Wmat = np.empty((N_BOOTSTRAP, D), dtype=float)
    for r in range(N_BOOTSTRAP):
        rng = np.random.default_rng(SEED + 1000003 * r)
        sampled = rng.choice(D, size=D, replace=True)
        Wmat[r] = np.bincount(sampled, minlength=D)
    wtot = Wmat @ row_counts
    rep_metrics = {}
    for j, m in enumerate(MODELS):
        brier_r = (Wmat @ brier_sum[:, j]) / wtot
        ll_r = (Wmat @ ll_sum[:, j]) / wtot
        wc = Wmat @ ece_cnt[:, :, j]
        wy = Wmat @ ece_y[:, :, j]
        wp = Wmat @ ece_p[:, :, j]
        with np.errstate(invalid="ignore", divide="ignore"):
            ece_r = np.nansum((wc / wtot[:, None]) * np.abs(wy / np.where(wc > 0, wc, np.nan) - wp / np.where(wc > 0, wc, np.nan)), axis=1)
        # C-index via einsum w^T M w / w^T T w
        num = np.einsum("rd,de,re->r", Wmat, M[m], Wmat)
        den = np.einsum("rd,de,re->r", Wmat, T, Wmat)
        c_r = num / den
        rep_metrics[m] = {"cindex": c_r, "brier": brier_r, "log_loss": ll_r, "ece": ece_r}
    print(f"Bootstrap done elapsed={time.time()-t0:.0f}s", flush=True)

    diffs: dict[str, np.ndarray] = {}
    for mk in ["c2", "c2_platt", "c2_pava", "c2_base_rate"]:
        for met in ["cindex", "brier", "log_loss", "ece"]:
            diffs[f"{mk}_vs_b1_{met}"] = rep_metrics[mk][met] - rep_metrics["b1"][met]
    for cal in ["platt", "pava", "base_rate"]:
        for met in ["cindex", "brier", "log_loss", "ece"]:
            diffs[f"c2_{cal}_vs_c2_{met}"] = rep_metrics[f"c2_{cal}"][met] - rep_metrics["c2"][met]

    ci, pvals = {}, {}
    for key, arr in diffs.items():
        arr = arr[np.isfinite(arr)]
        ci[key] = {"mean": float(np.mean(arr)), "lo": float(np.percentile(arr, 2.5)),
                   "hi": float(np.percentile(arr, 97.5)), "n": int(len(arr))}
        obs = float(np.mean(arr)); s = np.sign(obs)
        opp = float(np.mean(arr * s <= 0)) if len(arr) else float("nan")
        pvals[key] = float(min(1.0, 2.0 * opp))

    key_metrics = [
        "c2_vs_b1_cindex", "c2_vs_b1_brier", "c2_vs_b1_log_loss", "c2_vs_b1_ece",
        "c2_platt_vs_b1_cindex", "c2_platt_vs_b1_brier", "c2_platt_vs_b1_log_loss", "c2_platt_vs_b1_ece",
        "c2_pava_vs_b1_cindex", "c2_pava_vs_b1_brier", "c2_pava_vs_b1_log_loss", "c2_pava_vs_b1_ece",
        "c2_base_rate_vs_b1_cindex", "c2_base_rate_vs_b1_brier", "c2_base_rate_vs_b1_log_loss", "c2_base_rate_vs_b1_ece",
        "c2_platt_vs_c2_cindex", "c2_platt_vs_c2_brier", "c2_platt_vs_c2_log_loss", "c2_platt_vs_c2_ece",
        "c2_pava_vs_c2_cindex", "c2_pava_vs_c2_brier", "c2_pava_vs_c2_log_loss", "c2_pava_vs_c2_ece",
        "c2_base_rate_vs_c2_cindex", "c2_base_rate_vs_c2_brier", "c2_base_rate_vs_c2_log_loss", "c2_base_rate_vs_c2_ece",
    ]
    raw_p = [pvals.get(k, float("nan")) for k in key_metrics]
    adj_p = holm_adjust(raw_p)
    holm_passes = len([p for p in adj_p if np.isfinite(p)]) > 0 and all(p <= 0.05 for p in adj_p if np.isfinite(p))

    cindex_preserved = {
        cal: bool(metrics[f"c2_{cal}"]["cindex"] >= metrics["c2"]["cindex"] - 0.005)
        for cal in ["platt", "pava", "base_rate"]
    }
    best_cal, best_ece = None, float("inf")
    for cal in ["platt", "pava", "base_rate"]:
        if cindex_preserved[cal] and metrics[f"c2_{cal}"]["ece"] < best_ece:
            best_ece = metrics[f"c2_{cal}"]["ece"]; best_cal = cal
    decision = f"DEPLOY_WITH_RECALIBRATION_{best_cal.upper()}" if best_cal else "FALL_BACK_TO_B1"
    print(f"Decision: {decision} best={best_cal} preserved={cindex_preserved} holm_passes={holm_passes}", flush=True)

    # point diffs for context
    point_diffs = {}
    for mk in ["c2", "c2_platt", "c2_pava", "c2_base_rate"]:
        for met in ["cindex", "brier", "log_loss", "ece"]:
            point_diffs[f"{mk}_vs_b1_{met}"] = metrics[mk][met] - metrics["b1"][met]

    results = {
        "campaign_id": orig.CAMPAIGN_ID,
        "experiment_id": orig.CAMPAIGN_ID,
        "session_id": f"session_{orig.SESSION_UTC}",
        "session_utc": orig.SESSION_UTC,
        "eval_id": STEM,
        "supersedes_execution_of": f"fclr_risk07_recalibration_{orig.SESSION_UTC}",
        "prereg_id": f"fclr_risk07_prereg_{orig.SESSION_UTC}",
        "generated_at": "2026-12-10T09:36:14Z",
        "status": "COMPLETE",
        "verdict": decision,
        "decision": decision,
        "best_calibrator": best_cal,
        "n_events": int(y.sum()),
        "n_forecasts": int(n),
        "holdout_opened": False,
        "sealed_holdout_status": orig.__dict__.get("SEALED_HOLDOUT", "2026-05..2026-10"),
        "data_domain": {
            "dev_window": "2025-06..2026-04",
            "max_loaded_month_assert": orig.MAX_LOADED_MONTH,
            "sealed_holdout": "2026-05..2026-10 SEALED",
            "source": "ironflow_bulk Hyperliquid perpetuals",
            "n_coins": int(panel["coin"].nunique()),
            "n_rows": int(len(panel)),
            "n_test_days": int(D),
            "n_folds_defined": len(folds),
        },
        "design": {
            "kind": "walk_forward_block_bootstrap_with_train_only_calibration",
            "purge_embargo_hours": orig.PURGE_HOURS,
            "n_test_blocks": len([f for f in folds if f["n_train"] > 0 and f["n_test"] > 0]),
            "bootstrap_reps": N_BOOTSTRAP,
            "bootstrap_seed": SEED,
            "correction": "Holm familywise-error correction across declared metric family (28 contrasts)",
        },
        "implementation_correction": {
            "reason": "Frozen script run terminated 2026-12-10 after 85+ min: py-spy showed main thread in pava_isotonic_fit line 405 (blocks.pop(i+1)) inside run_folds_with_calibration during INITIAL folds; no bootstrap reached, no pool workers, stdout orphaned socket, no checkpoint/log.",
            "pava": "merge-stack O(n) implementation, fixture-validated vs frozen implementation",
            "pava_validation": val,
            "bootstrap": "Fixed OOS walk-forward predictions; complete UTC test-days resampled jointly across instruments with replacement (multiplicity weights); per-rep seed SEED+1000003*rep identical to frozen script. Frozen script refit-per-rep on isin() mask collapsed multiplicity and was not executed to completion.",
            "cindex_definition": "Strictly later-time comparable pairs (time_j>time_i), score ties 0.5; identical definition for point and bootstrap.",
            "point_predictions_identical_to_frozen_script": "identical except PAVA interp knots at exact-tie block boundaries (stepwise fit identical; see pava_validation)",
        },
        "metrics": {
            "baseline": metrics["b1"],
            "candidate_uncalibrated": metrics["c2"],
            "candidate_platt": metrics["c2_platt"],
            "candidate_pava": metrics["c2_pava"],
            "candidate_base_rate": metrics["c2_base_rate"],
            "cindex_preservation": cindex_preserved,
            "materiality_floor_rel": orig.MATERIALITY_FLOOR,
            "point_diffs_vs_b1": point_diffs,
            "reference_comparison_vs_terminal_calib_eval": ref_cmp,
            "reference_note": "Reference = fclr_gapt03_calib_eval_20261207T040000Z.md terminal inputs. Fold schemes may differ; direction/materiality is the check, disclosed here rather than hidden.",
        },
        "bootstrap": ci,
        "inference": {
            "n_bootstrap": N_BOOTSTRAP,
            "seed": SEED,
            "raw_p": dict(zip(key_metrics, raw_p)),
            "holm_adj_p": dict(zip(key_metrics, adj_p)),
            "holm_passes": bool(holm_passes),
            "holm_scope_note": "Holm over all 28 declared contrasts (all computed; none selected post hoc).",
        },
        "recompute_all_checks_match": False,
        "recompute_status": "PENDING - independent stdlib recompute not yet performed for this fast execution; do not cite as verified until recompute session completes",
        "evidence_audit_pass": False,
        "evidence_audit_status": "PENDING",
        "unresolved_blockers": [
            "independent stdlib recompute of RISK-07 fast execution pending",
            "evidence audit alias for fast execution pending",
        ],
        "runtime_seconds": round(time.time() - t0, 1),
    }

    def clean(o):
        if isinstance(o, float) and not np.isfinite(o):
            return None
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        return o

    out_path = HERE / f"{STEM}.json"
    out_path.write_text(json.dumps(clean(results), indent=2), encoding="utf-8")

    md_path = HERE / f"{STEM}.md"
    lines = [
        f"# {orig.CAMPAIGN_ID} — Train-Only Recalibration Layer (OOS, fast execution)",
        "",
        f"- **Campaign ID:** {orig.CAMPAIGN_ID}",
        f"- **Session:** session_{orig.SESSION_UTC} (artifacts in consolidated heavy session)",
        f"- **Eval ID:** {STEM}",
        f"- **Supersedes execution of:** fclr_risk07_recalibration_{orig.SESSION_UTC}.py (frozen script preserved untouched)",
        f"- **Generated at:** 2026-12-10T09:36:14Z",
        f"- **Status:** COMPLETE (fast execution; independent recompute PENDING)",
        f"- **Verdict / Decision:** {decision}",
        f"- **Best calibrator:** {best_cal}",
        f"- **Holdout opened:** False (sealed 2026-05..2026-10 never loaded; dev 2025-06..2026-04 only)",
        f"- **Independent recompute all_checks_match:** False (PENDING, see unresolved blockers)",
        "",
        "## Decision",
        "",
        f"**{decision}** — best calibrator `{best_cal}` = lowest ECE subject to C-index preservation (tolerance -0.005) vs uncalibrated C2.",
        "",
        "## Implementation correction (disclosed, not hidden)",
        "",
        "- Frozen-script run terminated 2026-12-10 after 85+ min stuck in `pava_isotonic_fit:405` (`blocks.pop(i+1)`) during initial folds (py-spy evidence); never reached bootstrap; no log/checkpoint (stdout was orphaned socket).",
        "- PAVA replaced with merge-stack O(n) algorithm; fixture-validated stepwise-identical to frozen implementation (interp knots may differ at exact-tie boundaries; diffs in json).",
        "- Bootstrap: fixed OOS predictions, complete UTC test-days resampled with replacement (multiplicity weights), 2000 reps, per-rep seed SEED+1000003*rep (same as frozen script). Frozen refit-on-isin() path collapsed multiplicity and did not implement the prereg resampling; it never completed.",
        "- C-index: strictly later-time comparable pairs, ties 0.5, same definition point + bootstrap.",
        "- Point predictions, folds, fits (incl. corrected fit_logistic sign) identical to frozen script except PAVA interp knots at exact-tie block boundaries (disclosed above).",
        "",
        "## Metrics (pooled walk-forward test blocks)",
        "",
        "| Model | C-index | Brier | LogLoss | ECE | CalSlope |",
        "|---|---|---|---|---|---|",
    ]
    for name, mm in [("B1", metrics["b1"]), ("C2 uncalibrated", metrics["c2"]),
                     ("C2_PLATT", metrics["c2_platt"]), ("C2_PAVA", metrics["c2_pava"]),
                     ("C2_BASE_RATE", metrics["c2_base_rate"])]:
        lines.append(f"| {name} | {mm['cindex']:.6f} | {mm['brier']:.6f} | {mm['log_loss']:.6f} | {mm['ece']:.6f} | {mm['cal_slope']:.4f} |")
    lines += [
        "",
        "## C-index preservation (tolerance -0.005 vs uncalibrated C2)",
        "",
    ] + [f"- **{k}:** preserved={v}" for k, v in cindex_preserved.items()] + [
        "",
        "## Bootstrap 95% CI + Holm (28 contrasts)",
        "",
        f"- Holm passes (all 28 adj p <= 0.05): {holm_passes}",
        f"- Bootstrap: {N_BOOTSTRAP} reps, seed {SEED}; full per-contrast CI/raw p/Holm adj p in json (`bootstrap`, `inference`).",
        "",
        "## Reference comparison vs terminal calib_eval",
        "",
        "- Per-metric differences (fast minus `fclr_gapt03_calib_eval_20261207T040000Z.md` reference) are in json `metrics.reference_comparison_vs_terminal_calib_eval`. Fold schemes may differ; check direction/materiality there.",
        "",
        "## Unresolved blockers",
        "",
        "- independent stdlib recompute of this fast execution: PENDING",
        "- evidence audit alias for fast execution: PENDING",
        "",
        "---",
        "Sealed holdout 2026-05..2026-10 never opened; all scoring within dev window 2025-06..2026-04.",
    ]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} and {md_path} elapsed={time.time()-t0:.0f}s", flush=True)
    return results


if __name__ == "__main__":
    main()
