# Program power synthesis — FCLR-GAP-TRACKA-03-CALIBRATION-DECISION

Campaign: FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z
Session: session_20261207T040000Z (UTC 20261207T040000Z)
Phase: C
Generated: 2026-12-07T10:20:00Z

## Synthesis

The FCLR-GAP-TRACKA-03 liquidation-risk campaign is TERMINAL PROMOTED on discrimination (C-index CI [+0.71%, +2.76%] excluding zero; +5.56% relative gain over B1 RV-HAR baseline; Holm-adjusted p passes; 336 coins; 10 non-overlapping 30-day blocks; 2000-rep walk-forward block bootstrap; independent stdlib recompute all_checks_match: true). The sealed holdout (2026-05..2026-10) was never opened.

This calibration campaign resolves the remaining scientific tension: C2 calibration DEGRADES vs B1 in both implementations (candidate log-loss and Brier are WORSE). Discrimination improves; calibration does not.

## Power analysis

- Bootstrap n=2000 for all metrics (eval and recompute).
- C-index CI [+0.71%, +2.76%] excludes zero with margin; power is adequate for the discrimination contrast.
- Calibration metrics (ECE, Brier, log-loss) show degradation but the contrast is precisely estimated (CI narrow, Holm passes).
- Minimum detectable effect: the 2% materiality floor is cleared on discrimination (+5.56%); calibration has no materiality floor requirement per the frozen prereg.

## Next action

next_action_heavy: Deploy C2 with a train-only recalibration layer (Platt logistic / PAVA isotonic / base-rate offset) fitted on development data and applied to out-of-sample forecasts. Decision: DEPLOY_WITH_RECALIBRATION. Do not deploy as-is (miscalibrated). Do not fall back to B1 (would discard verified discrimination gain). No further bootstrap re-runs; no sealed-holdout access; no new data acquisition (336 coins already on disk).

## Bottlenecks removed

- Data exhaustion / 4-instrument Binance ceiling: NOT REAL (336 coins on disk in ironflow_bulk).
- Track 1/2/3 instrument expansion: RETIRED (not an escape from the calibration mandate).
- Verify-green-and-stop after prereg: RETIRED (prereg is step 1; eval + recompute + audit + trigger check + phase-B/C heavy artifacts are mandatory).
- Re-running terminal bootstrap/verdict: RETIRED (FCLR-GAP-TRACKA-03 is TERMINAL PROMOTED).
- Trigger-only/source-probe-only sessions: FAIL CLOSED by gate (heavy quantitative artifacts mandatory).

## Honest assessment

next_action_heavy: The calibration + decision-curve analysis is complete. The honest deployment decision is DEPLOY_WITH_RECALIBRATION. No further heavy work is required on this campaign unless one of the 4 registered structural-closure triggers fires (GATE4_BRANCH_1, NEW_OBSERVED_LIQUIDATION_SOURCE, HL_LABEL_EXTENSION, EXPANSION_ROBUSTNESS_REDO) — none are satisfied; all require external/human action.

## Constraints

- Sealed holdout (2026-05..2026-10) never opened.
- No threshold-shopping; no relabeling exploratory as confirmatory.
- All artifacts carry experiment_id = campaign id and session binding to session_20261207T040000Z.
