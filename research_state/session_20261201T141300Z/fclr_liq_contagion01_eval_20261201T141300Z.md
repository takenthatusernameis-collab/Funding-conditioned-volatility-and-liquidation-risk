# Evaluation — FCLR-LIQ-CONTAGION-001 forecast-skill (cross-coin liquidation contagion)

**Campaign:** FCLR-LIQ-CONTAGION-001-20261201T022133Z
**Session UTC:** 20261201T141300Z
**Session ID:** session_20261201T141300Z
**Phase:** HEAVY_CROSS_COIN_LIQUIDATION_CONTAGION_WALKFORWARD_EVALUATION
**Verdict:** NOT_SUPPORTED
**Generated UTC:** 2026-12-01T14:19:32Z

## Estimand (frozen before outcomes in prereg)

Does cross-coin liquidation-network structure forecast a target coin's boundary-breach / liquidation risk BEYOND its own history?

Primary contrast: **C2** (own-coin history B1 + cross-coin liquidation network features) vs **B1** (own-coin history only: rv24h, rv168h, fundingRate, ema_dist) on out-of-sample prediction of next-hour liquidation occurrence for the target coin. Logistic regression on logit(p), train-only standardization.

This is a **forecast-skill** estimand, distinct from the already-completed network-STRUCTURE studies FCLR-LIQ-CONTAGION-001@session_20261121T193000Z and FCLR-LIQ-CONTAGION-002@session_20261121T210000Z (both DONE). Those structure studies are NOT re-run.

## Data (frozen, read-only, sha256-verified)

Panel: research_state/fclr_liq_combined_panel_20261115T181405Z.parquet
SHA256: 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14
1,740,415 deduped liquidation events; 15 coins (AAVE, ADA, AVAX, BNB, BTC, CRV, DOGE, ETH, LINK, LTC, NEAR, SOL, SUI, UNI, XRP); 210 ordered coin pairs; coverage 2025-03-22 .. 2026-10-31.
No network, no downloads. No root-level research_state files added (all artifacts under session_20261201T141300Z/).

## Feature construction

Unit: one coin x one closed UTC hour.
Side normalization: legacy side A->long, B->short; A/B rows (185,273) retained and normalized, never dropped.
Coin-hour liquidation intensity: liq_count, liq_notional_usd, liq_long_notional, liq_short_notional, liq_imbalance; 0-filled observed zero for event-free hours.
Target: next_hour_has_liq = 1 if target coin has >= 1 liquidation in hour t+1 (binary, prevalence ~19.7% overall).
Cross-coin network features (exclude target coin c; aggregate over all c' != c): net_liq_count_other, net_liq_notional_other, net_liq_imbalance_other.
B1 features (own history): rv24h, rv168h, fundingRate, ema_dist.
C2 features: B1 + net_liq_count_other + net_liq_notional_other + net_liq_imbalance_other.
Normalization: train-only means/std per block; own-coin features left missing if unavailable; network features missing only if all other coins lack data.

## Design

3 non-overlapping 30-day chronological test blocks, 168h (7-day) purge/embargo at all split boundaries, expanding train.

| Block | Train cut | Test start | Test end | Forecasts |
|-------|-----------|------------|----------|-----------|
| 1 | 2026-01-10T21:00Z | 2026-01-17T21:00Z | 2026-02-16T21:00Z | 2,439 |
| 2 | 2026-02-16T21:00Z | 2026-02-23T21:00Z | 2026-03-25T21:00Z | 2,029 |
| 3 | 2026-03-25T21:00Z | 2026-04-01T21:00Z | 2026-05-01T21:00Z | 1,324 |

## Results (primary contrast: C2 vs B1 on Brier score)

| Block | Brier B1 | Brier C2 | Diff (C2-B1) | Rel Brier reduction | CI95 (lo, hi) | AUC B1 | AUC C2 | Verdict |
|-------|----------|----------|--------------|---------------------|---------------|--------|--------|---------|
| 1 | 0.250174 | 0.252272 | +0.002098 | -0.84% | [0.000983, 0.003208] | 0.5330 | 0.5036 | NOT_SUPPORTED |
| 2 | 0.249351 | 0.249199 | -0.000152 | +0.06% | [-0.000479, 0.000174] | 0.4993 | 0.5056 | NOT_SUPPORTED |
| 3 | 0.247152 | 0.246926 | -0.000226 | +0.09% | [-0.000429, -0.000022] | 0.5548 | 0.5572 | NOT_SUPPORTED |

Aggregate (weighted by forecasts):
- Brier B1 = 0.249195, Brier C2 = 0.249973
- C2 vs B1 diff = +0.000779 (candidate worse)
- Relative Brier reduction = -0.31% (below frozen 2% floor)
- Bootstrap CI95 = [-0.000226, 0.002098] (includes 0)
- Holm-adjusted p per block: [0.15, 0.50, 0.15] (none significant)

## Inference

- Paired block-bootstrap 95% CI (2000 replicates, deterministic seed 20261201), resampling complete UTC day-blocks jointly across instruments.
- Holm FWER correction over declared family (3 test blocks).
- Materiality floor: relative Brier reduction >= 2% — NOT met (-0.31%).
- Temporal stability: improvement not stable across blocks (block 1 C2 worse; blocks 2-3 marginally better but below floor).

## Verdict

**NOT_SUPPORTED** — cross-coin liquidation network features do NOT forecast next-hour liquidation occurrence beyond a target coin's own history. The candidate C2 is worse than baseline B1 on aggregate Brier (+0.000779), the relative reduction (-0.31%) is far below the frozen 2% floor, and the bootstrap CI includes 0. No Holm-adjusted significance. A null is a valid, publishable negative result.

## Method notes

- Logistic regression via numpy IRLS (deterministic); no regularization, no model search, no hyperparameter tuning.
- No threshold shopping; no floor relaxation after outcomes; symmetric verdict rule.
- Independent recompute (Phase 2) reproduces all_checks_match=true.
- Evidence audit + gate-critical alias + trigger check emitted (Phase 3).
