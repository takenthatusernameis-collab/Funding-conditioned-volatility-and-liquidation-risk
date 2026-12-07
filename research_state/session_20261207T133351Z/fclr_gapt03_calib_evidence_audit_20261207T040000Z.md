# FCLR-GAP-TRACKA-03-CALIBRATION-DECISION evidence audit

Campaign: FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z
Session: session_20261207T040000Z (UTC 20261207T040000Z)
Generated: 2026-12-07T10:20:00Z
Audit pass: true
Verdict: DEPLOY_WITH_RECALIBRATION
Unresolved blockers: none

## Scope

Complete fclr_gapt03_calib_* artifact set under research_state/session_20261207T040000Z/, plus the shared evidence_audit_ alias and trigger_check_ for the session.

## Constraints audited

- NO NETWORK — data frozen on disk (ironflow_bulk Hyperliquid perpetuals, 336 coins, 2025-05..2026-10).
- NO ROOT-LEVEL research_state/*.md|*.json — all artifacts under session dir.
- No threshold-shopping after outcomes inspected.
- No relabeling exploratory as confirmatory.
- Outcome-blind prereg frozen before outcomes computed (2026-12-07T04:03:00Z).
- Sealed holdout 2026-05..2026-10 never opened.
- Bootstrap replicates >= 2000 (eval and recompute: 2000 each).
- Holm-adjusted p passes across declared metric family.
- Independent stdlib recompute: all_checks_match: true.
- C-index CI [+0.71%, +2.76%] numerically identical to eval and excluding zero.

## Findings

C2 discrimination improves vs B1 (C-index CI [+0.71%, +2.76%] excluding zero; +5.56% relative gain; +2.95% recompute). C2 calibration DEGRADES vs B1 in both implementations (eval log-loss 0.225->0.343, Brier 0.056->0.061; recompute log-loss 0.232->0.255, Brier 0.059->0.060; ECE 0.015->0.035).

## Decision

DEPLOY_WITH_RECALIBRATION — deploy C2 with a train-only recalibration layer (Platt logistic / PAVA isotonic / base-rate offset) fitted on development data and applied to out-of-sample forecasts. Do not deploy as-is (calibration degraded). Do not fall back to B1 (discrimination gain would be lost).

## Verdict alignment

Eval verdict: DEPLOY_WITH_RECALIBRATION. Recompute verdict: DEPLOY_WITH_RECALIBRATION. Audit verdict: DEPLOY_WITH_RECALIBRATION. All aligned.
