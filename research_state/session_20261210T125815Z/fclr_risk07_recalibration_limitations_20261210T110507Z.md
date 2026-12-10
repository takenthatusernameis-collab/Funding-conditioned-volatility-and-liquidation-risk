# RISK-07 Recalibration Limitations — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01

**Campaign:** FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE

## Purpose

Records the methodological limitations of the RISK-07 train-only recalibration layer (Platt / PAVA / base-rate) so they are preserved and not re-litigated. Program is CLOSED; no OOF-calibration rescue campaign will be run.

## Limitations

### 1. Train-only calibration is a frozen-design flaw
Platt (A = 1.000000, B = 0.000000) and base-rate (factor = 1.000000) fitted on in-sample train predictions are identity maps for an intercept logistic MLE (train pred mean = event rate 0.06002895 exactly on fold 9). Only PAVA's remap is non-identity. Train-only thresholds/scalers leak no holdout information but cannot correct OOS miscalibration that arises from train/test distribution shift. Recorded as limitation, not re-run (program closed).

### 2. PAVA recovers most, not all, calibration degradation vs B1
Calibrated C2 (PAVA) remains marginally worse than B1 on Brier/log-loss/ECE (bootstrap CIs exclude zero) while retaining the discrimination gain (C-index +0.0155, CI excludes zero). Decision: DEPLOY_WITH_RECALIBRATION_PAVA with this recalibration caveat.

### 3. No OOF-calibration rescue (program closed)
A correct out-of-fold calibrated variant would be a new estimand; program closure precludes running it as a rescue. Recorded here as a limitation.

### 4. Frozen script structural bottleneck (superseded, not re-run)
`fclr_risk07_recalibration_20261207T133351Z.py` never completed (terminated 85+ min in `pava_isotonic_fit:405`, `blocks.pop(i+1)` O(n) list shift over ~1M train rows per fold; no bootstrap reached; no checkpoint/log; stdout orphaned socket). Superseded by the fast merge-stack PAVA execution (25.2 s; fixture-validated vs frozen implementation, max stepwise fit diff 4.16e-17). Frozen script preserved as design record; never re-run.

### 5. PAVA interpolation knot differences at exact-tie block boundaries
Stepwise isotonic fits are identical to the frozen implementation; interpolation knots may differ at exact-tie block boundaries (frozen impl merges ties via rounded means). Max interp apply diff 0.0067 (disclosed in fast execution json). Point predictions identical otherwise.

### 6. fit_logistic sign bug (corrected, not reverted)
The frozen `fit_logistic` had a sign bug and never computed the logistic MLE. Corrected estimator (`beta + solve(+(XᵀWX), grad)`) converges to valid MLE; recompute all_checks_match: true. Do NOT revert.

### 7. Holm over all 28 declared contrasts
`holm_passes: false` overall because some contrasts (e.g., c2_pava_vs_c2_ece adj p ≈ 0.198) exceed 0.05. No contrast selected post hoc; all computed. Chosen calibrator c2_pava_vs_b1_cindex adj p = 0.0 (passes).

### 8. Sealed holdout never opened
2026-05..2026-10 sealed; months >2026-04 never loaded from ironflow_bulk. All scoring within dev window 2025-06..2026-04.
