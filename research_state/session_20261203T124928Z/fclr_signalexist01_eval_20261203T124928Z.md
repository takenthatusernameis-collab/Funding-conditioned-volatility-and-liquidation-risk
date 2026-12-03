# FCLR-SIGNAL-EXISTENCE-01 — Evaluation

- Campaign: `FCLR-SIGNAL-EXISTENCE-01-20261203T093835Z`
- Session: `session_20261203T124928Z`
- Panel hash: `3bb778226c3d294cf39b8e94b9e93082559ee2fadd380cfd0e220b1470281cd9`
- Coins used: 174 / 337; records: 502
- k = 10; bootstrap reps = 1000; materiality floor = 2%

## Pooled out-of-sample results (C2 flexible upper bound vs B1 baseline)

| half | metric | B1 | C2 (upper bound) | relative reduction | 95% CI | materiality>=2% & CI>0 |
|---|---|---|---|---|---|---|
| H1 volatility | QLIKE | 0.646960 | 0.706203 | -9.16% | [-15.91%, -3.49%] | False |
| H2 liquidation | Brier | 0.056503 | 0.057731 | -2.17% | [-3.27%, -1.21%] | False |

## Per-block reductions

| block | B1 | C2 | reduction | n_coins |
|---|---|---|---|---|
| h1_2025-09 | 0.977380 | 1.069338 | -9.41% | 170 |
| h1_2025-10 | 0.555346 | 0.554627 | 0.13% | 166 |
| h1_2025-11 | 0.402571 | 0.490849 | -21.93% | 166 |
| h2_2025-09 | 0.046435 | 0.047828 | -3.00% | 170 |
| h2_2025-10 | 0.056866 | 0.057894 | -1.81% | 166 |
| h2_2025-11 | 0.066490 | 0.067758 | -1.91% | 166 |

## Multiplicity (Holm across 6 blocks)
- any_significant = True

## Verdict: **NOT_SUPPORTED**

The flexible non-parametric upper bound does NOT beat the linear baseline on either half (both reductions are negative, CIs exclude 0 on the wrong side). The repeated NOT_SUPPORTED nulls of the linear funding-conditioned estimators are therefore a **data** fact (structural no-signal), not a model-specification artifact. A flexible learner cannot extract learnable funding->risk structure that the linear models missed.
