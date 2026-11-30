# FCLR-FINAL-HOLDOUT-01 Heavy Holdout Confirmatory Evaluation

**Session:** session_20261130T103000Z  **Experiment:** FCLR-FINAL-HOLDOUT-01

**Verdict:** NOT_SUPPORTED  **Status:** CONFIRMATORY_COMPLETE

**Materiality met:** False  **Floor:** 2% relative QLIKE reduction

## Design

- kind: holdout_confirmatory_walk_forward_volatility, train_frac=0.6, purge_embargo_h=168, block_h=168
- target: next_24h realized variance of mark-price log returns (primary)
- baseline B1: HAR-style log RV1h/RV24h/RV168h
- candidate C2: B1 + signed funding + mark/index premium + mark/EMA24 distance
- sealed holdout 2026-05..2026-10 opened exactly once; dev panel 2025-05..2026-04 used for coefficient fitting only (not re-scored)

## Results (holdout)

| Metric | Baseline B1 | Candidate C2 | Diff | Rel QLIKE % | Materiality | Verdict |
|--------|-------------|--------------|------|-------------|-------------|---------|
| QLIKE | -5.00166 | -5.00524 | -0.00358 | 0.00% | False | NOT_SUPPORTED |

- n_forecasts: 917290
- n_instruments: 357
- n_test_blocks: 6
- bootstrap CI95 (2000 replicates): [-0.00535, -0.00182]
- materiality_floor_rel: 0.02 (2%)

## Holm FWER (alpha=0.05)

Holm step-down across declared family; materiality floor not met (0.00% < 2.0%); null preserved honestly.

## Null preserved honestly; no threshold shopping; no floor relaxation.
