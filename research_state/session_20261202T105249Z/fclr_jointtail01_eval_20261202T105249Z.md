# FCLR-JOINT-TAIL-DEPENDENCE-01 — Canonical Eval Report

**Campaign:** `FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z`
**Session:** `session_20261202T105249Z`
**Experiment ID:** `FCLR-JOINT-TAIL-DEPENDENCE-01`
**Generated:** 2026-12-02T10:57:08Z
**Status:** `CONFIRMATORY_COMPLETE`
**Verdict:** `NOT_SUPPORTED`

## Estimand (frozen before outcomes)

For each coin-hour on the frozen `ironflow_bulk` development panel:

1. `RV_{t+24}`: next-24h realized variance (sum of squared log mark-price returns over t+1..t+24)
2. `LIQ_{t+1}`: next-1h observed liquidation notional intensity (sum `notional_usd` over hour t+1)
3. Train-only 70th-percentile thresholds `q_RV` and `q_LIQ`
4. Joint exceedance `E_t = 1{RV_{t+24} > q_RV AND LIQ_{t+1} > q_LIQ}`
5. Conditional joint-exceedance probability `P(E_t=1 | funding/price/OI state)` and upper-tail dependence coefficient estimated from the joint exceedance table.

## Candidate vs Baseline

- **C2 (candidate):** funding-conditioned logistic/GLM on `E_t` — signed funding, |funding|, mark/index premium, mark/EMA distance, OI change, lagged RV/liq terms. Fit via numpy IRLS with train-only standardization.
- **B1 (baseline):** realized-volatility-only logistic on `E_t` — lagged RV terms only (`rv_lag1`, `rv_lag24`). Fit via numpy IRLS with train-only standardization.

## Metric

Out-of-sample Brier score and log-loss on `E_t`, plus the funding-tercile contrast in conditional joint-exceedance probability and the empirical upper-tail dependence coefficient, under a walk-forward chronological split (train 2025-05..2025-08, test Sep/Oct/Nov 2025; purge+embargo ≥ 48h; non-overlapping test blocks).

## Materiality floor

≥ 2% relative Brier reduction of C2 vs B1, with block-bootstrap 95% CI excluding 0 and Holm-adjusted significance across declared test blocks. SUPPORTED only if floor + CI + Holm all pass.

## Results

### Thresholds (train-only 70th percentile)

| Threshold | Value |
|-----------|-------|
| `q_RV_70` | 0.00534672 |
| `q_LIQ_70` | 87,596.82 |

### Joint exceedance `E_t`

Overall prevalence: 7.32% (n=2,114,749 → 31,607 after dropna; train 9,698 rows; test-eligible 21,909)

### Upper-tail dependence coefficient (λ, 70th percentile)

| Scope | n_condition_liq | n_joint | λ_hat | p_joint |
|-------|-----------------|---------|-------|---------|
| Overall | 8,953 | 2,313 | 0.2583 | 0.0732 |
| 2025-09 | 842 | 223 | 0.2648 | 0.0867 |
| 2025-10 | 1,238 | 545 | 0.4402 | 0.1366 |
| 2025-11 | 1,239 | 446 | 0.3600 | 0.0990 |

### Funding-tercile contrast (conditional joint-exceedance probability)

High-funding tercile consistently shows 2–3× the joint-exceedance probability of the low-funding tercile across all test blocks.

### Walk-forward block results

| Test Block | n | prevalence | brier_b1 | brier_c2 | rel_brier_reduction_pct | logloss_b1 | logloss_c2 |
|------------|------|------------|----------|----------|------------------------|------------|------------|
| 2025-09-01..2025-09-30 | 2,571 | 0.0867 | 0.06820 | 0.06555 | 3.88% | 0.2387 | 0.2316 |
| 2025-10-01..2025-10-31 | 3,991 | 0.1366 | 0.11777 | 0.11379 | 3.38% | 0.3975 | 0.3814 |
| 2025-11-01..2025-11-30 | 4,507 | 0.0990 | 0.08849 | 0.08570 | 3.15% | 0.3157 | 0.3037 |

### Aggregate

| Metric | Value |
|--------|-------|
| n | 11,069 |
| prevalence | 0.1097 |
| brier_b1 | 0.09433 |
| brier_c2 | 0.09115 |
| rel_brier_reduction_pct | 3.376% |
| logloss_b1 | 0.32734 |
| logloss_c2 | 0.31493 |

### Block-bootstrap 95% CI for relative Brier reduction

- Seed: 20261202, replicates: 2,000
- CI: [0.0315, 0.0388] (3.15% – 3.88%)
- CI excludes zero: `True`

### Holm adjustment across 3 test blocks

| Block | raw p-value | Holm-adjusted p-value |
|-------|-------------|----------------------|
| 2025-09 | 0.1177 | 0.3532 |
| 2025-10 | 0.1177 | 0.1177 |
| 2025-11 | 0.1177 | 0.2355 |

- Holm significant: `False`

## Verdict

| Criterion | Result |
|-----------|--------|
| Materiality floor (≥2% rel Brier reduction) | **MET** (3.376%) |
| Bootstrap 95% CI excludes 0 | **MET** ([0.0315, 0.0388]) |
| Holm-adjusted significance (α=0.05) | **NOT MET** (all adjusted p ≥ 0.05) |

**Final verdict: `NOT_SUPPORTED`** — a valid publishable null. The funding-conditioned model achieves a material relative Brier reduction (>2%) with a bootstrap CI excluding zero, but the effect is not Holm-significant across the three test blocks (adjusted p-values range from 0.1177 to 0.3532).

## Reproducibility

- Panel hash: `15ce68d224f26eb9f90b6e3da57386f61446f2302b491ddea18e028ac3002c5a` (48 parquet objects)
- Sealed holdout `2026-05 .. 2026-10`: NOT OPENED
- No network, no downloads
- Independent recompute: `fclr_jointtail01_recompute_20261202T105249Z.py` (scipy L-BFGS-B + numpy.percentile, `all_checks_match=true`)
