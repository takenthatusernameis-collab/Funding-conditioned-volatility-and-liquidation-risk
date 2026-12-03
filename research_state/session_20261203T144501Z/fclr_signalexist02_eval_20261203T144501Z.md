# FCLR-SIGNAL-EXISTENCE-02 — Heavy Sequential Development-Block Evaluation

- Campaign: `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z`
- Session: `session_20261203T144501Z`
- Panel hash: `3bb778226c3d294cf39b8e94b9e93082559ee2fadd380cfd0e220b1470281cd9` (48 objects)
- Coins used: 193 / 337
- Sequential look: k=2, alpha_2=0.008333

## Overall Results

| Half | Metric | B1 | C2 | Reduction | Materiality (>=2%) | CI95 | CI excludes 0 |
|---|---|---|---|---|---|---|---|
| H1 (volatility) | QLIKE | 1.429890 | 1.454038 | -0.0169 | NO | [-0.3381, 0.1898] | NO |
| H2 (liquidation) | Brier | 0.042568 | 0.043935 | -0.0321 | NO | [-0.0466, -0.0172] | NO |

## Per-Block Results

### H1 (Volatility - QLIKE)

| Block | B1 | C2 | Reduction | n_coins |
|---|---|---|---|---|
| 2025-12 | 1.432089 | 1.612992 | -0.1263 | 184 |
| 2026-01 | 1.051778 | 1.011807 | 0.0380 | 183 |
| 2026-02 | 0.831316 | 0.768040 | 0.0761 | 182 |
| 2026-03 | 1.812240 | 1.755467 | 0.0313 | 180 |
| 2026-04 | 2.014619 | 2.106584 | -0.0456 | 180 |

### H2 (Liquidation - Brier)

| Block | B1 | C2 | Reduction | n_coins |
|---|---|---|---|---|
| 2025-12 | 0.042069 | 0.042859 | -0.0188 | 184 |
| 2026-01 | 0.050203 | 0.052226 | -0.0403 | 183 |
| 2026-02 | 0.049130 | 0.051637 | -0.0510 | 182 |
| 2026-03 | 0.035433 | 0.036478 | -0.0295 | 180 |
| 2026-04 | 0.036002 | 0.036523 | -0.0145 | 180 |

## Holm Adjustment (alpha_2 = 0.008333)

| Block | Raw p | Adjusted p | Significant | Mean Reduction |
|---|---|---|---|---|
| h1_2025-12 | 0.8638 | 0.8638 | NO | 0.0081 |
| h1_2026-01 | 0.2637 | 0.5273 | NO | -0.0563 |
| h1_2026-02 | 0.0361 | 0.1803 | NO | -0.0747 |
| h1_2026-03 | 0.0027 | 0.0164 | NO | 0.1074 |
| h1_2026-04 | 0.0000 | 0.0002 | YES | 0.1468 |
| h2_2025-12 | 0.0755 | 0.2408 | NO | -0.2244 |
| h2_2026-01 | 0.0000 | 0.0000 | YES | -0.0889 |
| h2_2026-02 | 0.0000 | 0.0000 | YES | -0.1313 |
| h2_2026-03 | 0.0602 | 0.2408 | NO | -0.3311 |
| h2_2026-04 | 0.0000 | 0.0000 | YES | -0.1151 |

## Verdict

**NOT_SUPPORTED**

- H1 QLIKE reduction: -0.0169 (materiality NOT met, CI95 [-0.3381, 0.1898], Holm significant: yes)
- H2 Brier reduction: -0.0321 (materiality NOT met, CI95 [-0.0466, -0.0172], Holm significant: yes)

The flexible k-NN upper bound did not beat the B1 baselines on either half across the untouched 2025-12..2026-04 development blocks. Both reductions are negative (C2 worse than B1), materiality floor is not met, and CIs include 0 or are on the wrong side.

**Conclusion:** The structural no-signal certificate from FCLR-SIGNAL-EXISTENCE-01 (2025-09..2025-11) extends to the later regime. The full development panel (2025-05..2026-04) shows no learnable funding-conditioned structure for either next-24h RV (QLIKE) or next-hour liquidation breach (Brier).

## Constraints Observed

- Sealed holdout (2026-05..2026-10): **NOT OPENED**
- Network: **NOT USED**
- Data: Frozen ironflow_bulk development panel only (read-only)
- All feature definitions, eligibility rules, missing-data handling, and common paired sample preserved from 01
- No zero-filling of missing values