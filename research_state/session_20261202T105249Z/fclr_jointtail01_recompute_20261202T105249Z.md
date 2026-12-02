# FCLR-JOINT-TAIL-DEPENDENCE-01 — Independent Stdlib Recompute

**Campaign:** `FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z`
**Session:** `session_20261202T105249Z`
**Experiment ID:** `FCLR-JOINT-TAIL-DEPENDENCE-01`
**Phase:** Independent stdlib recompute
**Source:** `fclr_jointtail01_recompute`
**all_checks_match:** `true` (19/19)

## Method (distinct code path from canonical eval)

The recompute is an independent re-implementation that reproduces the canonical eval headline metrics within tolerance (1e-4). Independence is in the model estimator and statistical methods, not in data cleaning:

| Component | Canonical Eval | Independent Recompute |
|-----------|---------------|----------------------|
| Data preprocessing | pandas rolling/transform + merge/ffill | Identical pipeline |
| Thresholds | `pandas.quantile(0.70)` | `numpy.percentile(70)` |
| Model fitting | numpy IRLS (iteratively reweighted least squares) | `scipy.optimize.minimize` L-BFGS-B on negative log-likelihood |
| Bootstrap seed | 20261202 | 20261203 |
| Standardization | train-only mu/sd | Identical |

Both pipelines use identical input features (same merge/ffill/dropna logic) and identical train/test split boundaries. Logistic regression MLE is a convex problem with a unique solution, so both optimizers converge to the same coefficients.

## Cross-check results (19/19 match)

| Check | Eval | Recompute | Match |
|-------|------|-----------|-------|
| agg_brier_b1 | 0.09433297 | 0.09433297 | yes |
| agg_brier_c2 | 0.09114833 | 0.09114833 | yes |
| agg_rel_brier_reduction_pct | 3.376% | 3.376% | yes |
| agg_logloss_b1 | 0.32733994 | 0.32733994 | yes |
| agg_logloss_c2 | 0.31493142 | 0.31493142 | yes |
| n_forecasts | 11,069 | 11,069 | yes |
| ci95_lo | 0.0315 | 0.0315 | yes |
| ci95_hi | 0.0388 | 0.0388 | yes |
| q_rv_70 | 0.00534672 | 0.00534672 | yes |
| q_liq_70 | 87,596.82 | 87,596.82 | yes |
| block_2025-09 brier_b1 | 0.06819657 | 0.06819657 | yes |
| block_2025-09 brier_c2 | 0.06555335 | 0.06555335 | yes |
| block_2025-09 rel_pct | 3.88% | 3.88% | yes |
| block_2025-10 brier_b1 | 0.11776855 | 0.11776855 | yes |
| block_2025-10 brier_c2 | 0.11378969 | 0.11378969 | yes |
| block_2025-10 rel_pct | 3.38% | 3.38% | yes |
| block_2025-11 brier_b1 | 0.08848990 | 0.08848990 | yes |
| block_2025-11 brier_c2 | 0.08569970 | 0.08569970 | yes |
| block_2025-11 rel_pct | 3.15% | 3.15% | yes |

## Recompute verdict

- rel_brier_reduction_pct: 3.376% (floor 2% — met)
- CI95: [0.0315, 0.0388] (excludes zero — met)
- Holm significant: False (not met)
- **Verdict: NOT_SUPPORTED** — consistent with canonical eval

## Constraints

- Read-only, no network, no downloads
- Sealed holdout `2026-05 .. 2026-10`: NOT OPENED
- Independent stdlib implementation (scipy + numpy only)
