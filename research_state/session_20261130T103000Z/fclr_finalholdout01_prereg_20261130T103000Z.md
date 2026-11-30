# FCLR-FINAL-HOLDOUT-01 Preregistration — outcome-blind, frozen before outcomes

**Experiment:** FCLR-FINAL-HOLDOUT-01
**Campaign:** FCLR-FINAL-HOLDOUT-01-20261129T201453Z
**Session:** session_20261130T103000Z (UTC 20261130T103000Z)
**Phase:** PREREG_FREEZE_ON_FINAL_HOLDOUT

## Design (frozen before any outcome inspection)

Outcome-blind walk-forward forecast of next-24h realized variance of mark-price log returns on the sealed FINAL HOLDOUT panel (2026-05..2026-10). Baseline B1 = RV HAR-style (log RV1h/RV24h/RV168h). Candidate C2 = B1 + signed funding rate + mark/index premium + mark/EMA24 distance. Judged by out-of-sample QLIKE with frozen 2% relative-reduction materiality floor, paired block-bootstrap 95% CI, Holm FWER across declared family, temporal stability.

## Repo-name driver

Repository name leads with "Funding-conditioned-volatility." Prior broad-panel volatility arms are CLOSED NOT_SUPPORTED. The remaining frontier is this confirmatory FINAL HOLDOUT arm (next-24h) on the sealed 2026-05..2026-10 panel — opened exactly once confirmatory. Distinct target definition; NOT a re-run of any closed arm.

## Primary target

next-24h RV (sum of squared close-to-close mark-price log returns over hours t+1..t+24), per coin from candles_1h close, causal at origin t.

## Predictors (all known at origin t)

- signed funding rate (latest observation <= t, sign retained)
- trailing abs funding (train-only)
- RV1h, RV24h, RV168h trailing realized variances
- mark/index premium (mark_price/oracle_price - 1)
- mark/EMA24 distance (close / 24h EMA - 1)

## Splits / embargo

walk_forward, train_frac=0.6, purge_embargo_h=168 (covers the horizon; no target interval overlaps train/val/test), block_h=168 chronological non-overlapping test blocks. Sealed holdout 2026-05..2026-10 opened exactly once confirmatory; dev panel 2025-05..2026-04 used for coefficient fitting only (not re-scored).

## Materiality floor

relative QLIKE reduction (baseline - candidate)/baseline >= 2% (frozen 0.02, never relaxed after outcomes). Holm FWER across declared family. Symmetric verdict rule; null is a valid negative result.

## Binding

`source_registry_sha256` == sha256 of `fclr_finalholdout01_source_registry_20261130T103000Z.json` (`21562c20f29cd20fd1cf3f397bcc4cd61a5418795dbaa871433363e58576d5eb`). 18/18 sha256 sidecars asserted, 0 bad.

**outcome_data_inspected_before_freeze: false.** No threshold shopping; no floor relaxation.
