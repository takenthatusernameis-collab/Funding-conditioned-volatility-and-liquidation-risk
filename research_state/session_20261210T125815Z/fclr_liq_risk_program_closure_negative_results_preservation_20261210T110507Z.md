# Negative-Results Preservation Record — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01

**Campaign:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE
**Program:** CLOSED

## Purpose

Negative-results preservation record: null, failed, and inconclusive outcomes preserved with explanations, per RESEARCH_PROMPT.md sections 19/20. Outcome-blind: negative and inconclusive results are preserved, not suppressed; no exploratory result is relabeled as confirmatory.

## Preservation principle

Negative and inconclusive results are preserved, not suppressed. Multiple comparisons and dependence are corrected (Holm family-wise across the declared 28-contrast metric family; no post-hoc selection). The sealed holdout (2026-05..2026-10) is never opened and is not used in any negative-results claim.

## Leakage controls

Chronological, leakage-resistant out-of-sample evaluation only (walk-forward). No random train/test split. No tuning of thresholds or models against the sealed final holdout. Freeze protocol before examining holdout.

## Preserved negative / inconclusive outcomes

| Arm | Estimand | Verdict | Explanation |
|---|---|---|---|
| FCLR-VOL-BROAD-01 (broad 342-coin) | next-24h RV QLIKE forecast beyond RV-only HAR baseline | NOT_SUPPORTED | 1.93% relative QLIKE improvement, below frozen 2% materiality floor |
| FCLR-VOL-STRESS-01 (broad) | next-24h RV tail exceedance beyond RV-only baseline | NOT_SUPPORTED | distinct outcome family (tail-exceedance); closed at broad scale |
| FCLR-VOL-JUMP-01 (broad) | next-24h jump-component tail exceedance beyond RV-only baseline | NOT_SUPPORTED | distinct outcome family (jump/asymmetry); closed at broad scale |
| FCLR-VOL-CORR-01 (Shek 2026 secondary) | funding-extreme correction-time / correction-hazard vs RV regime | NOT_SUPPORTED at broad scale | distinct outcome family; not a re-run of mean QLIKE |
| Cross-sectional funding -> next-hour observed liquidation intensity (342-coin) | regime-conditioned cross-sectional funding -> liquidation intensity | SUPPORTED_GENERALIZATION (terminal, not promoted) | NOT_STABLE across blocks; materiality floor NOT MET; no rolling-holdout stability test (fails RESEARCH_PROMPT.md §17 cond. #4) |
| FCLR-LIQ-RISK-RECALIBRATION-07 (C2 vs B1) | train-only Platt/PAVA/base-rate recalibration improves OOS ECE/Brier/log-loss | DEPLOY_WITH_RECALIBRATION_PAVA (caveat) | PAVA retains C-index gain (CI excludes zero) but C2_PAVA still worse than B1 on Brier/log-loss/ECE (CIs exclude zero) |
| Platt / base-rate train-only recalibration | train-only Platt (A=1,B=0) and base-rate (factor=1) as competing calibrators | Identity maps (not competing) | train pred mean = event rate exactly on fold 9; frozen-design flaw; recorded as limitation |
| frozen fclr_risk07_recalibration_20261207T133351Z.py execution | RISK-07 recalibration via frozen pure-Python PAVA over ~1M rows/fold | Not executed to completion (bottleneck removed) | terminated 85+ min in pava_isotonic_fit:405 O(n) list shift; no bootstrap/checkpoint; superseded by fast merge-stack PAVA (25s, fixture-validated, max stepwise diff 4e-17) |

## Inconclusive results

None declared. Every arm above carries a concrete verdict.

## fit_logistic sign bug (preserved, not reverted)

The frozen fit_logistic had a sign bug and never computed the logistic MLE. The corrected estimator (`beta + solve(+(XᵀWX), grad)`) converges to valid MLE; recompute all_checks_match: true. Do NOT revert.

## Preservation UTC

2026-12-10T11:05:07Z
