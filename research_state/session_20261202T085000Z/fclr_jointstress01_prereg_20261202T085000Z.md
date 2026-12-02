# Preregistration — FCLR-JOINT-STRESS-REGIME-01

**Campaign:** FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z
**Session UTC:** 20261202T085000Z
**Session ID:** session_20261202T085000Z
**Frozen before outcomes:** true
**Generated UTC:** 2026-12-02T08:50:07Z
**Prereg status:** FROZEN

## Estimand

The repository name has two halves — "funding-conditioned volatility" and
"liquidation risk". Every prior confirmatory campaign tested ONE half at a
time. This campaign closes the gap: a genuinely distinct estimand — a bivariate
regime-transition classifier, not a marginal QLIKE, not a single-variable tail,
not a network, not a cross-section.

**Joint stress-regime indicator S_t = 1 iff BOTH:**

1. next-24h realized variance `RV_{t+24}` exceeds its **train-only** 70th
   percentile (top-tercile volatility stress), AND
2. next-1h observed liquidation intensity `LIQ_{t+1}` exceeds its **train-only**
   70th percentile (top-tercile liquidation stress).

**Candidate model (C2):** a funding-conditioned logistic/GLM using signed
funding, |funding|, mark/index premium, mark/EMA distance, open-interest
change, and lagged RV/liq terms.

**Baseline (B1):** a realized-volatility-only logistic using the same lagged RV
terms WITHOUT funding/OI/liq features.

**Metric:** out-of-sample Brier score and log-loss on `S_t` under a
walk-forward chronological split (train on early months, test on later months;
purge+embargo ≥ 48h; non-overlapping test blocks).

**Materiality floor:** ≥ 2% relative Brier reduction of C2 vs B1, with bootstrap
95% CI excluding 0 and Holm-adjusted significance across the declared test
blocks.

**Verdict:** SUPPORTED only if the floor + CI + Holm all pass; otherwise
NOT_SUPPORTED (a valid, publishable null).

## Data (frozen, read-only, sha256-verified)

- Panel: `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (aligned hourly, ~342 coins; sha256 sidecars present)
- Combined panel sha256: `d1f948e7f30d833e0ca84b095fda7adf5b88cf92f7f68af23a4c033724200580` (48 objects)
- Sealed holdout `2026-05..2026-10` stays SEALED — do not open it for this campaign.
- Source registry: `fclr_jointstress01_source_registry_20261202T085000Z.{json,md}`

## Features (all known at origin t, causal)

B1: `rv_lag1`, `rv_lag24`
C2: B1 + `funding_signed`, `abs_funding`, `premium`, `ema_dist`, `oi_change`, `liq_lag1`

Train-only standardization per block; no full-sample quantiles; no future
information in features; missing features left missing (no zero/forward fill).

## Thresholds (train-only, frozen)

- Type: 70th percentile (top-tercile)
- Computed from the train panel only (2025-05 .. 2025-08)
- RV threshold and LIQ threshold frozen before outcomes

## Split (walk-forward, chronological, frozen before outcomes)

- Train: 2025-05-01T00:00:00Z .. 2025-08-31T23:00:00Z
- Purge/embargo: 48h
- Test blocks (non-overlapping):
  1. 2025-09-01 .. 2025-09-30
  2. 2025-10-01 .. 2025-10-31
  3. 2025-11-01 .. 2025-11-30
- Sealed holdout 2026-05 .. 2026-10: NOT OPENED

## Models

- B1: logistic regression of S_t on lagged RV terms only; numpy IRLS; train-only standardization.
- C2: logistic regression of S_t on lagged RV + signed funding + |funding| +
  mark/index premium + mark/EMA24 distance + OI change + lagged liq intensity;
  numpy IRLS; train-only standardization.
- No regularization, no model-family search, no hyperparameter tuning.

## Metrics & inference

- Primary: out-of-sample Brier score on S_t
- Secondary: log-loss on S_t
- Inference: paired block-bootstrap 95% CI (2000 replicates, deterministic seed
  20261202), resampling complete UTC day-blocks jointly across instruments
- Multiplicity: Holm step-down over declared family (3 test blocks)

## Materiality floor (frozen, never relaxed)

- Threshold: 0.02
- Definition: relative Brier reduction (baseline − candidate) / baseline ≥ 2%
  on the out-of-sample test span

## Verdict rule (symmetric, frozen)

- SUPPORTED iff: materiality_floor_met AND bootstrap 95% CI excludes 0 AND Holm-adjusted significance
- NOT_SUPPORTED iff: floor not met OR CI includes 0 OR Holm not significant
- Null is valid: a NOT_SUPPORTED verdict is a valid, publishable negative result.
- No threshold shopping; no floor relaxation after outcomes.

## Independent recompute (required)

- Different code path from canonical eval: scipy.optimize L-BFGS-B logistic +
  named-agg groupby + numpy percentile thresholds
- Acceptance: `all_checks_match=true` (headline metrics match within tolerance)

## Trigger check (required)

- Non-empty JSON recording that no external reopen trigger fired (inert)

## Prohibitions

- Do NOT re-run any sealed/terminal campaign (all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-LIQ-CONTAGION-001/002, FCLR-FINAL-HOLDOUT-01, FCLR-011, TRACKA-*)
- Do NOT re-open the sealed 2026-05..2026-10 holdout
- Do NOT threshold-shop after outcomes
- Do NOT relabel exploratory as confirmatory
- Do NOT add root-level research_state/*.md|*.json (root cap 500)
