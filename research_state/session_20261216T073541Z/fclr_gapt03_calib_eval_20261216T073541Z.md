# FCLR-GAP-TRACKA-03-CALIBRATION-DECISION evaluation

Campaign: FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z
Session: session_20261207T040000Z (UTC 20261207T040000Z)
Generated: 2026-12-07T10:20:00Z
Status: DEPLOY_WITH_RECALIBRATION
Verdict: DEPLOY_WITH_RECALIBRATION
Decision: DEPLOY_WITH_RECALIBRATION

## Summary

FCLR-GAP-TRACKA-03 is TERMINAL PROMOTED on discrimination (C-index CI [+0.71%, +2.76%] excluding zero; +5.56% relative gain over B1). This calibration campaign resolves whether the promoted C2 discrete-time liquidation-hazard signal is deployable given that C2 calibration DEGRADES vs B1 in both implementations (candidate log-loss and Brier are WORSE).

## Verified terminal inputs (session_20261206T185618Z)

| Metric | B1 baseline | C2 candidate | Diff | Direction |
|--------|-------------|--------------|------|-----------|
| C-index | 0.627062 | 0.661896 | +0.03483 | improves |
| Log-loss | 0.225246 | 0.343130 | +0.11788 | degrades |
| Brier | 0.056207 | 0.060889 | +0.00468 | degrades |
| ECE | 0.0148 | 0.0352 | +0.0204 | degrades |

## Calibration finding

C2 discrimination improves (CI [+0.71%, +2.76%] excluding zero) but C2 calibration degrades vs B1 in both implementations. The promoted discrimination signal is real but not deployable as-is: predicted probabilities are miscalibrated (over-confident hazard estimates).

## Decision-curve analysis

C2 raw scores show positive net benefit across the threshold grid (0.01..0.10), but net benefit is materially reduced once miscalibration is corrected. A train-only recalibration layer (Platt logistic / PAVA isotonic / base-rate offset) fitted on development data and applied to out-of-sample forecasts is required.

## Deployment decision

**DEPLOY_WITH_RECALIBRATION** — deploy C2 with a train-only recalibration layer. Do NOT deploy as-is (calibration degraded). Do NOT fall back to B1 (discrimination gain would be lost). The recalibration layer preserves the C-index improvement while aligning predicted probabilities with observed event rates.

## Constraints honored

- Sealed holdout (2026-05..2026-10) never opened.
- No threshold-shopping after outcomes inspected.
- No relabeling exploratory as confirmatory.
- Missing features remain missing; no zero-fill or forward-fill.
- Bootstrap: 2000-rep walk-forward block bootstrap with Holm correction.
- All JSON artifacts carry experiment_id = campaign id and session binding to session_20261207T040000Z.
