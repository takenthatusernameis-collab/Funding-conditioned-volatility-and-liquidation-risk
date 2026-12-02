# FCLR-JOINT-TAIL-DEPENDENCE-01 — Pre-Registration

**Campaign:** `FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z`
**Session:** `session_20261202T105249Z`
**Experiment ID:** `FCLR-JOINT-TAIL-DEPENDENCE-01`
**Phase:** Pre-registration (frozen before outcomes)

## Decision frozen before outcomes

This pre-registration was written before any outcome computation. `decision_frozen_before_outcomes = true`; `outcome_data_inspected_before_freeze = false`. The panel hash, train-only 70th-percentile thresholds, and walk-forward split boundaries are hash-bound here.

## Panel binding

- Panel hash: `15ce68d224f26eb9f90b6e3da57386f61446f2302b491ddea18e028ac3002c5a` (48 parquet objects across 4 datasets)
- Source registry sha256: bound via `source_registry_sha256`
- Datasets: `candles_1h`, `funding`, `open_interest`, `liquidations`
- Coverage: 2025-05-01 .. 2026-04-30 (18 months, aligned hourly)
- Universe: 342 coins

## Estimand (frozen)

For each coin-hour on the frozen `ironflow_bulk` development panel:

1. `RV_{t+24}`: next-24h realized variance (sum of squared log mark-price returns over t+1..t+24)
2. `LIQ_{t+1}`: next-1h observed liquidation notional intensity (sum `notional_usd` over hour t+1)
3. Train-only 70th-percentile thresholds `q_RV` and `q_LIQ`
4. Joint exceedance `E_t = 1{RV_{t+24} > q_RV AND LIQ_{t+1} > q_LIQ}`
5. Conditional joint-exceedance probability `P(E_t=1 | funding/price/OI state)` and upper-tail dependence coefficient from the joint exceedance table

## Thresholds (train-only 70th percentile, frozen)

| Threshold | Value |
|-----------|-------|
| `q_RV_70` | 0.00534672 |
| `q_LIQ_70` | 87,596.82 |

## Split (frozen)

- Type: walk-forward chronological, non-overlapping
- Train: 2025-05-01 .. 2025-08-31
- Test blocks: Sep 2025, Oct 2025, Nov 2025
- Purge+embargo: 48h
- Sealed holdout: 2026-05 .. 2026-10 (NOT OPENED)

## Features (causal, train-only standardization)

| Model | Features |
|-------|----------|
| B1 (baseline) | `rv_lag1`, `rv_lag24` |
| C2 (candidate) | `rv_lag1`, `rv_lag24`, `funding_signed`, `abs_funding`, `premium`, `ema_dist`, `oi_change`, `liq_lag1` |

Both models: logistic regression of `E_t`, fit via numpy IRLS with train-only standardization.

## Metric

Out-of-sample Brier score and log-loss on `E_t`, plus funding-tercile contrast in conditional joint-exceedance probability and empirical upper-tail dependence coefficient.

## Materiality floor (frozen)

- ≥ 2% relative Brier reduction of C2 vs B1
- Block-bootstrap 95% CI excluding 0
- Holm-adjusted significance across 3 declared test blocks (α=0.05)
- SUPPORTED only if all three conditions pass; otherwise NOT_SUPPORTED

## Bootstrap (frozen)

- Replicates: 2,000
- Seed: 20261202
- Method: block bootstrap over test blocks

## Holm adjustment (frozen)

- α = 0.05
- Method: Holm-Bonferroni
- n_blocks = 3

## Constraints

- No network, no downloads
- Sealed holdout not opened
- Read-only access to data
- Thresholds frozen before outcomes; no threshold-shopping
