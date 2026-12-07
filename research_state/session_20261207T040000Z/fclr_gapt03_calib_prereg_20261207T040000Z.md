# FCLR-GAP-TRACKA-03-CALIBRATION-DECISION pre-registration

Campaign: FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z
Session: session_20261207T040000Z (UTC 20261207T040000Z)
Preregistered: 2026-12-07T04:03:00Z
Status: PROTOCOL_FROZEN

## Freeze statement
This pre-registration is frozen BEFORE any calibration outcome is computed. No threshold-shopping, no relabeling exploratory as confirmatory, no sealed-holdout access. The sealed holdout (2026-05..2026-10) is never opened.

## Estimand
Deployment-readiness calibration + decision-curve analysis of the promoted C2 discrete-time liquidation-hazard signal versus the B1 RV-HAR baseline on the frozen ironflow_bulk dev panel (2025-06..2026-04). Discrimination (C-index) already improves (C-index CI [+0.71%, +2.76%] excluding zero; +2.95% recompute / +5.56% eval relative gain). This campaign resolves whether C2 calibration degradation vs B1 permits deployment as-is, requires a train-only recalibration layer, or mandates fall-back to B1.

## Verified calibration degradation (terminal campaign, session_20261206T185618Z)
- eval: log-loss 0.225 -> 0.343, Brier 0.056 -> 0.061 (C2 worse than B1)
- recompute: log-loss 0.232 -> 0.255, Brier 0.059 -> 0.060 (C2 worse than B1)
Both implementations degrade; discrimination improves in both.

## Design
- kind: walk_forward_block_bootstrap
- purge/embargo: 48 hours at all split boundaries
- test blocks: >=3 non-overlapping 30-day blocks (10 on the dev panel)
- bootstrap: >=2000 deterministic-seed replicates, blocks resampled jointly across instruments
- correction: Holm familywise-error correction across declared metric family
- materiality floor: relative improvement >= 2%

## Recalibrators (train-only)
platt_logistic, pava_isotonic, base_rate_offset. Fitted on development data only; applied to out-of-sample forecasts; no holdout tuning.

## Decision rule
deploy_as_is_if_oos_net_benefit_positive_else_recalibrate_else_fallback_to_b1

## Decision vocabulary
DEPLOY_AS_IS | DEPLOY_WITH_RECALIBRATION | FALL_BACK_TO_B1

## Metrics
- primary: out-of-sample time-dependent C-index
- secondary: discrete-time hazard log-loss, Brier score, expected calibration error (ECE), decision-curve net benefit across the threshold grid
- contrast: paired C2 vs B1 on identical eligible rows and forecast origins

## Constraints
- No sealed-holdout access (2026-05..2026-10).
- No threshold-shopping after outcomes inspected.
- No relabeling exploratory as confirmatory.
- Missing features remain missing; no zero-fill or forward-fill.
- Gate: scripts/check_handoff_heavywork_gate.py::_gap_tracka_03_calib_state fails closed for trigger-only, audit-only, prereg-only, verify-and-stop, or arbitrary recompute_* sessions.
