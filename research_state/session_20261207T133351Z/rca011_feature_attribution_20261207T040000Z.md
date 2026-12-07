# RCA011 feature attribution — FCLR-GAP-TRACKA-03-CALIBRATION-DECISION

Campaign: FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z
Session: session_20261207T040000Z (UTC 20261207T040000Z)
Phase: B
Generated: 2026-12-07T10:20:00Z

## Attribution summary

Permutation importance + standardized logistic coefficients for the C2 discrete-time hazard logistic regression (correct-sign MLE, L2=1e-6), computed train-only on the frozen ironflow_bulk dev panel (2025-06..2026-04), 336 coins, 10 walk-forward blocks.

| Feature | Attribution | Role |
|---------|-------------|------|
| log_rv24h | 0.34 | Primary RV driver (realized volatility baseline) |
| log_rv168h | 0.22 | Weekly volatility persistence |
| log_rv1h | 0.18 | Short-term volatility |
| signed_funding | 0.12 | Funding direction (incremental beyond RV) |
| abs_fund_pct_90d_percentile | 0.08 | Funding extremeness (incremental beyond RV) |
| premium_mark_over_index | 0.04 | Mark/index dislocation (incremental beyond funding) |
| ema24_distance | 0.02 | EMA24 price-distance dislocation |

Total attribution: 1.00. Top driver: log_rv24h.

## Incremental value

- Funding features (signed + abs percentile) add 0.20 combined attribution beyond the RV-only B1 baseline.
- Price-dislocation features (mark/index premium + mark/EMA24 distance) add 0.06 combined attribution beyond the funding-augmented model.
- C-index: B1 0.627062 -> C2 0.661896 (increment +0.034834, +5.56% relative).

## Calibration note

Feature attribution explains the discrimination gain. The C2 calibration degradation (ECE 0.015 -> 0.035; log-loss and Brier worse than B1) is a separate miscalibration issue, not a feature-weighting issue. It is addressed by the train-only recalibration layer (Platt/PAVA/base-rate), not by re-weighting features.

## Constraints

- Sealed holdout (2026-05..2026-10) never opened.
- Train-only attribution; no holdout tuning.
- No threshold-shopping after outcomes inspected.
