# Preregistration — FCLR-LIQ-CONTAGION-001 forecast-skill estimand

**Campaign:** FCLR-LIQ-CONTAGION-001-20261201T022133Z
**Session UTC:** 20261201T141300Z
**Session ID:** session_20261201T141300Z
**Frozen before outcomes:** true
**Generated UTC:** 2026-12-01T14:13:00Z

## Estimand

Does cross-coin liquidation-network structure forecast a target coin's boundary-breach / liquidation risk BEYOND its own history?

Primary contrast: **C2** (own-coin history B1 + cross-coin liquidation network features) vs **B1** (own-coin history only: rv24h, rv168h, fundingRate, ema_dist) on out-of-sample prediction of next-hour liquidation occurrence for the target coin. Logistic regression on logit(p), train-only standardization.

This is a **forecast-skill** estimand. It is distinct from the already-completed network-STRUCTURE studies FCLR-LIQ-CONTAGION-001@session_20261121T193000Z and FCLR-LIQ-CONTAGION-002@session_20261121T210000Z (both DONE: edge-set discovery, Bonferroni/BH-FDR/permutation robustness ladder, 2% materiality, bootstrap/tercile/temporal stability). Those structure studies MUST NOT be re-run. The rank-0 task is the distinct forecast-SKILL estimand (out-of-sample C2-vs-B1 predictive comparison), frozen under this new outcome-blind prereg with start UTC 20261201T022133Z.

## Label construct

- Kind: next_hour_any_liquidation_binary
- Target: next_hour_has_liq
- Horizon: 1 hour
- Description: binary indicator = 1 if the target coin has >= 1 observed liquidation event in the next closed hour (t+1), else 0; causal, known only after origin hour t; long/short not separated for the primary (aggregate liquidation risk).

## Universe

- Kind: frozen 15-coin liquidation panel
- Coins: AAVE, ADA, AVAX, BNB, BTC, CRV, DOGE, ETH, LINK, LTC, NEAR, SOL, SUI, UNI, XRP (15 coins)
- N ordered coin pairs: 210 (15 x 15 lead-lag matrix)
- Coverage UTC: 2025-03-22 .. 2026-10-31
- Source panel: research_state/fclr_liq_combined_panel_20261115T181405Z.parquet (sha256 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14)
- 15 funded coins from the build report funded_coins list. Present-day survivors not substituted for the historical universe; no future information in coin selection.

## Features (all known at origin)

Side normalization: legacy side A->long, side B->short; A/B rows retained and normalized, never dropped (185,273 legacy rows).

B1 own-coin features: rv24h, rv168h, fundingRate, ema_dist.

C2 cross-coin network features:
- net_liq_count_other: sum of liq_count over all OTHER coins at origin hour t (exclude target coin)
- net_liq_notional_other: sum of liq_notional_usd over all OTHER coins at origin hour t (exclude target coin)
- net_liq_imbalance_other: aggregate long-short imbalance over all OTHER coins at origin hour t (exclude target coin)

Coin-hour liquidation intensity: per coin per hour: liq_count, liq_notional_usd, liq_long_notional, liq_short_notional, liq_imbalance=(long-short)/(long+short) (0 when no event); 0-filled observed zero for hours with no event.

Network definition: for target coin c at origin hour t, aggregate over all OTHER coins c' != c; causal (data ending no later than t); excludes target coin's own liquidation to avoid mechanical self-prediction.

Normalization: train-only means and standard deviations per block; expanding train-only thresholds; no full-sample quantiles; no future information.

Missing handling: own-coin features left missing if unavailable (no zero/forward fill); cross-coin network features left missing if all other coins lack data.

## Baseline B1

Kind: own_coin_history_logistic
Logistic regression of next_hour_has_liq on trailing own-coin rv24h, rv168h, fundingRate, ema_dist; no cross-coin network features; train-only standardization.

## Candidate C2

Kind: own_coin_history_plus_cross_coin_network
Same logistic regression form as B1, plus cross-coin network features net_liq_count_other, net_liq_notional_other, net_liq_imbalance_other.

## Design

Kind: walk_forward_3_block
Purge/embargo: 168 h (7 calendar days)
Block days: 30
Test blocks: 3 chronological non-overlapping 30-day test blocks with 168h purge/embargo at all split boundaries; expanding train from coverage-derived boundaries.
Non-overlapping: true
Expanding train: true
Feature normalization: train-only parameters per block
No random split: true
No overlapping forward targets across purge: true
Sealed holdout: none (frozen liquidation panel only; reusable per RESEARCH_PROMPT.md section 14)

## Metrics

Primary: Brier score
Secondary: log loss, AUC-ROC
Models: baseline B1, candidate C2
Inference: paired block-bootstrap 95% CI over chronological test blocks (2000 replicates, deterministic seed); Holm FWER across declared family (blocks x feature blocks); temporal stability (leave-one-block-out)
Multiplicity: Holm step-down over declared family (3 test blocks)

## Uncertainty

Block bootstrap: paired block-bootstrap 95% CI for Brier difference (candidate - baseline), resampling complete UTC time blocks jointly across instruments; 2000 replicates; seed 20261201.
Holm family: block_1, block_2, block_3.
Temporal stability: sign and materiality of improvement stable across declared test blocks.

## Verdict rule (symmetric, frozen)

PROMOTED iff: materiality_floor_met AND holm_adjusted_uncertainty_supports_improvement.
NOT_SUPPORTED iff: floor not met OR uncertainty does not support improvement.
INCONCLUSIVE iff: evaluation cannot be completed or fidelity blocker.
Null is valid: a null is a valid, publishable negative result; materiality floor never relaxed after outcomes. No threshold shopping; no floor relaxation after outcomes.

## Materiality floor

Threshold: 0.02
Definition: relative Brier reduction (baseline - candidate) / baseline >= 2% on the out-of-sample test span.
Frozen before outcomes: true
Never relaxed after outcomes: true

## Sign convention

Relative improvement: (baseline - candidate) / baseline
Positive means candidate better: true
Used identically in eval and recompute: true

## Input hash assertions

Source registry sha256: placeholder_updated_after_freeze
Source registry path: research_state/session_20261201T141300Z/fclr_liq_contagion01_source_registry_20261201T141300Z.json
Panel sha256: 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14
Sha256 asserted before every read: true
Caches read-only not mutated: true
No network for heavy evaluation: true

## Status vocabulary

PROMOTED / NOT_SUPPORTED / INCONCLUSIVE (symmetric, frozen)
