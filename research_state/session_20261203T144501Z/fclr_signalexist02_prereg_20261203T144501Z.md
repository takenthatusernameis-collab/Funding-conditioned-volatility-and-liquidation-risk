# FCLR-SIGNAL-EXISTENCE-02 — Outcome-Blind Prereg

- Campaign: `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z`
- Session: `session_20261203T144501Z`
- Panel hash: `3bb778226c3d294cf39b8e94b9e93082559ee2fadd380cfd0e220b1470281cd9`
- **Frozen before outcomes:** yes (design fixed prior to execution)

## Sequential Look
- Look `k=2` for the signal-existence hypothesis
- Allocated two-sided alpha: **alpha_2 = 0.05 / (2 × 3) = 0.008333...**
- FCLR-SIGNAL-EXISTENCE-01 was look `k=1` on 2025-09..2025-11

## Chronology
- Fit using information available through 2025-11-30
- Score the five untouched monthly blocks: 2025-12, 2026-01, 2026-02, 2026-03, 2026-04
- Walk-forward origins with **48-hour purge+embargo**, no target overlap across folds

## Estimand
Bound the maximum achievable out-of-sample skill of ANY funding-conditioned model across both halves:
- **H1 (volatility)**: target RV_{t+24} = next-24h realized variance. B1 = RV-only HAR. C2 = cross-fitted k-NN (k=10) on funding/price/OI/liq state. Metric = QLIKE.
- **H2 (liquidation)**: target breach_{t+1} = 1{LIQ_{t+1} > train_q70}. B1 = train base-rate. C2 = cross-fitted k-NN classifier (k=10) on same state. Metric = Brier.

## Decision (frozen)
- Materiality floor **>= 2%** relative reduction
- Block-bootstrap 95% CI excluding 0
- Holm across the declared 10 blocks (5 per half)
- Significance must also satisfy alpha_2
- C2 < 2% -> **NOT_SUPPORTED** (structural no-signal across full development panel)
- C2 >= 2% -> **SUPPORTED** (learnable structure in later regime); register follow-on confirmatory ID, do **NOT** open sealed holdout

## Multiplicity
Report raw and Holm-adjusted results for every declared block and disclose every tested cell. Do not promote a secondary horizon or a better-looking block after inspection.
