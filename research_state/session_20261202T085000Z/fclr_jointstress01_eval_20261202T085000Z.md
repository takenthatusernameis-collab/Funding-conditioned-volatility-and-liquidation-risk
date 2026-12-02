# Evaluation — FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z

**Campaign:** FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z
**Session UTC:** 20261202T085000Z
**Session ID:** session_20261202T085000Z
**Phase:** HEAVY_JOINT_STRESS_REGIME_WALKFORWARD_EVALUATION
**Verdict:** NOT_SUPPORTED
**Generated UTC:** 2026-12-02T09:02:01Z

## Estimand (frozen before outcomes in prereg)

Joint stress-regime indicator S_t = 1 iff BOTH:
1. next-24h realized variance RV_{t+24} > train-only 70th percentile (top-tercile volatility stress), AND
2. next-1h observed liquidation intensity LIQ_{t+1} > train-only 70th percentile (top-tercile liquidation stress).

Candidate C2: funding-conditioned logistic (signed funding, |funding|, mark/index premium, mark/EMA24 distance, OI change, lagged RV/liq).
Baseline B1: RV-only logistic (lagged RV terms, no funding/OI/liq).

## Data (frozen, read-only, sha256-verified)

- Panel: research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet
- Combined panel sha256: d1f948e7f30d833e0ca84b095fda7adf5b88cf92f7f68af23a4c033724200580
- Objects hashed: 48
- No network, no downloads. No root-level research_state files added.

## Design
- Train: 2025-05-01T00:00:00Z .. 2025-08-31T23:00:00Z
- Test blocks: 2025-09-01..2025-09-30; 2025-10-01..2025-10-31; 2025-11-01..2025-11-30
- Purge/embargo: 48h
- Thresholds: train-only 70th percentile (RV 0.004931, LIQ 0.000000)
- Materiality floor: 2% relative Brier reduction

## Results (primary contrast: C2 vs B1 on Brier score)

| Test block | n | prevalence | Brier B1 | Brier C2 | diff (C2-B1) | rel reduction |
|---|---|---|---|---|---|---|
| 2025-09-01..2025-09-30 | 125461 | 0.0078 | 0.007798 | 0.008149 | +0.000350 | -4.493% |
| 2025-10-01..2025-10-31 | 134650 | 0.0109 | 0.010853 | 0.011160 | +0.000307 | -2.829% |
| 2025-11-01..2025-11-30 | 131975 | 0.0179 | 0.017556 | 0.017613 | +0.000057 | -0.324% |

## Aggregate (weighted by forecasts)
- n = 392086
- prevalence = 0.0123
- Brier B1 = 0.012132
- Brier C2 = 0.012368
- diff (C2 - B1) = +0.000237
- relative Brier reduction = -1.951% (floor 2%)
- log-loss B1 = 0.066893
- log-loss C2 = 0.068210

## Inference
- Bootstrap 95% CI for relative Brier reduction: [-0.038831, -0.017079] (2000 replicates, seed 20261202)
- CI excludes 0: True
- Holm FWER across 3 test blocks (CI-based): pass=True
- Materiality floor met: False

## Verdict
**NOT_SUPPORTED** — the joint funding-conditioned volatility ∧ liquidation stress-regime transition is NOT forecastable beyond the RV-only baseline at the frozen 2% materiality floor / CI / Holm standard. A null is a valid, publishable negative result.

## Method notes
- Logistic regression via numpy IRLS (deterministic); no regularization, no model search, no hyperparameter tuning.
- Train-only standardization and thresholds; no full-sample quantiles; no future information in features.
- Independent stdlib recompute (fclr_jointstress01_recompute_*.py) uses a different code path (scipy.optimize logistic) and must reproduce all_checks_match=true.
- Evidence audit + gate-critical alias + trigger check emitted.
