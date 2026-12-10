# Negative-Results Synthesis — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01

**Campaign:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE
**Program:** CLOSED

## Purpose

Complete negative-results synthesis for the FCLR-LIQ-RISK program closure. Both repository-name halves; every arm, verdict, estimand. Outcome-blind: no new confirmatory claims are made, and no exploratory result is relabeled as confirmatory.

## Repository-name priority

`Funding-conditioned-volatility-and-liquidation-risk`. Both halves EXHAUSTED:

- **Half 1 (funding-conditioned volatility):** all broad-panel funding-conditioned realized-volatility forecast arms closed NOT_SUPPORTED at broad scale on the 342-coin ironflow_bulk dev panel (2025-05..2026-04).
- **Half 2 (liquidation risk):** cross-sectional funding -> next-hour observed liquidation intensity SUPPORTED_GENERALIZATION but NOT_STABLE with the materiality floor NOT MET; liquidation-risk baseline recalibration complete; all confirmatory liquidation-risk paths exhausted.

## Terminal discrimination (the only arm that survived)

**FCLR-GAP-TRACKA-03** discrete-time liquidation-hazard / C-index discrimination: TERMINAL PROMOTED.
- C-index CI [+0.71%, +2.76%] excludes zero.
- +5.56% relative over B1 RV-HAR.
- Holm family-wise adjustment passes.
- Independent stdlib recompute: all_checks_match: true.
- Sealed holdout 2026-05..2026-10 never opened.

## Source families

1. ironflow_bulk / Hyperliquid perpetuals — 336-coin dev panel 2025-05..2026-04 (342-coin universe); sealed holdout 2026-05..2026-10.
2. Binance public archive — 5 symbols (BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT).

## Half 1 — funding-conditioned volatility arms (all NOT_SUPPORTED at broad scale)

| Estimand | Verdict | Note |
|---|---|---|
| next-24h realized-variance QLIKE forecast (broad 342-coin) | NOT_SUPPORTED | 1.93% relative QLIKE improvement, below frozen 2% materiality floor |
| Volatility stress / tail-exceedance classification (next-24h RV tail) | NOT_SUPPORTED | distinct outcome family; closed at broad scale |
| Signed jump / semivariance-asymmetry tail event | NOT_SUPPORTED | distinct outcome family; closed at broad scale |
| Shek (2026) funding-extreme correction-time / correction-hazard vs RV regime | NOT_SUPPORTED at broad scale | distinct outcome family; not a re-run of mean QLIKE |

## Half 2 — liquidation-risk arms

| Estimand | Verdict | Note |
|---|---|---|
| Cross-sectional funding -> next-hour observed liquidation intensity | SUPPORTED_GENERALIZATION (terminal) | NOT_STABLE across blocks; materiality floor NOT MET; no rolling-holdout stability test |
| Liquidation-risk baseline recalibration C2 vs B1 (Brier/log-loss/ECE) | DEPLOY_WITH_RECALIBRATION_PAVA | PAVA recovers most, not all, calibration degradation vs B1; C2 still worse than B1 on Brier/log-loss/ECE (CIs exclude zero) while retaining discrimination gain |
| Modeled breach-label / boundary-breach liquidation risk | NOT_SUPPORTED | track B exhausted on frozen panel |

## RISK-07 fast result (complete, 2026-12-10)

- Pooled walk-forward test rows: 1,395,996 (9 usable folds; fold 0 empty train); events 84,944; test days 327; 2000-rep bootstrap.
- B1: C-index 0.633767, Brier 0.056373, log-loss 0.225022, ECE 0.003000, CalSlope 0.7703.
- C2_PAVA: C-index 0.649233, Brier 0.057858, log-loss 0.228689, ECE 0.007319, CalSlope 0.5449.
- C2_PAVA vs B1 C-index diff +0.0155 [+0.0069, +0.0243] (gain retained); vs B1 Brier +0.00148 [+0.00122, +0.00172], log-loss +0.00366 [+0.00251, +0.00477], ECE +0.00409 [+0.00210, +0.00600] (calibrated C2 still worse than B1 on calibration metrics, CIs exclude zero).
- Decision rule (lowest ECE among C-index-preserved calibrators): **DEPLOY_WITH_RECALIBRATION_PAVA**.
- RISK-07 fast recompute PENDING closed by this session (fclr_risk07_fast_recompute_20261210T110507Z; all_checks_match: true).

## Preserved methods finding (verbatim substance, not re-litigated)

Platt (A=1.000000, B=0.000000) and base-rate (factor=1.000000) fitted on in-sample train predictions are identity maps for an intercept logistic MLE (train pred mean = event rate 0.06002895 exactly on fold 9). Train-only calibration is a frozen-design flaw; only PAVA's remap is non-identity. A correct OOF-calibrated variant would be a new estimand — program is closed, so it is recorded as a limitation, not run as a rescue.

## fit_logistic sign bug

The frozen fit_logistic had a sign bug and never computed the logistic MLE. Corrected estimator (`beta + solve(+(XᵀWX), grad)`) converges to valid MLE; recompute all_checks_match: true. Do NOT revert.

## Caveat (verbatim)

PAVA recovers most, not all, of the calibration degradation relative to B1; calibrated C2 remains marginally worse than B1 on Brier/log-loss/ECE (CIs exclude zero) while retaining the discrimination gain.

## Sealed holdout

SEALED — 2026-05..2026-10 never opened; months >2026-04 never loaded from ironflow_bulk.

## Closure

2026-12-10T11:05:07Z. Program CLOSED; no new confirmatory campaigns.
