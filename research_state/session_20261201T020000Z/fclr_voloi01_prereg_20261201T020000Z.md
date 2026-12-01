# FCLR-VOL-OI-01 Preregistration — outcome-blind, frozen before outcomes

**Experiment:** FCLR-VOL-OI-01
**Campaign:** FCLR-VOL-OI-01-20261130T131500Z
**Session:** session_20261201T020000Z (UTC 20261201T020000Z)
**Phase:** PREREG_FREEZE_ON_BROAD_OI_LIQ_UNIVERSE

## Design (frozen before any outcome inspection)
Outcome-blind walk-forward forecast of next-24h realized variance (QLIKE) on the broad frozen ironflow_bulk DEVELOPMENT panel (2025-05..2026-04). Baseline B1 = RV HAR-style (log RV1h/RV24h/RV168h). Candidate C2 = B1 + signed funding rate + open_interest_usd + observed-liquidation intensity (count, notional_usd, long/short imbalance per coin-hour). Judged by out-of-sample QLIKE with frozen 2% relative-reduction materiality floor, paired block-bootstrap 95% CI (2000 replicates), Holm FWER across declared family, temporal stability.

## Repo-name driver
Repository name leads with "Funding-conditioned-volatility." Every broad-panel funding-conditioned volatility arm conditioned ONLY on funding + price (FCLR-VOL-BROAD-01/02, CORR-01, STRESS-01, JUMP-01..04) is CLOSED NOT_SUPPORTED at broad scale. Open interest + observed-liquidation intensity are the only repo-name features never put through the broad-panel confirmatory gate. FCLR-VOL-OI-01 is the last untested repo-name cell; NOT a re-run of any closed arm.

## Primary target
next-24h RV (sum of squared close-to-close mark-price log returns over hours t+1..t+24), per coin from candles_1h close, causal at origin t.

## Predictors (all known at origin t)
- signed funding rate (latest observation <= t, sign retained)
- open_interest_usd (aligned to origin hour t)
- liquidation count per coin-hour (0-filled when no event)
- liquidation notional_usd per coin-hour (0-filled when no event)
- liquidation long/short imbalance per coin-hour (0 when no event)
- RV1h, RV24h, RV168h trailing realized variances

## Splits / embargo
walk_forward, train_frac=0.6, purge_embargo_h=168 (covers the 24h horizon; no target interval overlaps train/val/test), block=30 days chronological non-overlapping test blocks. Sealed holdout 2026-05..2026-10 never read or scored.

## Materiality floor
relative QLIKE reduction (baseline - candidate)/baseline >= 2% (frozen 0.02, never relaxed after outcomes). Holm FWER across declared family. Symmetric verdict rule; null is a valid negative result.

## Binding
`source_registry_sha256` == sha256 of `fclr_voloi01_source_registry_20261201T020000Z.json` (`0b4ce194416a8c921f7dc8a6d06dfdd370a47a986942aff842371e613b783c4d`). 48/48 sha256 sidecars asserted, 0 bad.

**outcome_data_inspected_before_freeze: false.** No threshold shopping; no floor relaxation.

**Generated:** 2026-12-01T02:00:00Z
