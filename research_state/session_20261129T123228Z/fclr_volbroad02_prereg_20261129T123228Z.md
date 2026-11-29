# FCLR-VOL-BROAD-02 Preregistration — outcome-blind, frozen before outcomes

**Experiment:** FCLR-VOL-BROAD-02
**Campaign:** FCLR-VOL-BROAD-02-20261129T123228Z
**Session:** session_20261129T123228Z (UTC 20261129T123228Z)
**Phase:** PREREG_FREEZE_ON_BROAD_UNIVERSE

## Design (frozen before any outcome inspection)
Outcome-blind walk-forward forecast of next-72h and next-168h (7d) realized variance of mark-price log returns on the broad frozen ironflow_bulk panel. Baseline B1 = RV HAR-style (log RV1h/RV24h/RV168h). Candidate C2 = B1 + signed funding rate + mark/index premium + mark/EMA24 distance. Judged by out-of-sample QLIKE with frozen 2% relative-reduction materiality floor, paired block-bootstrap 95% CI, Holm FWER across declared family, temporal stability.

## Repo-name driver
Repository name leads with "Funding-conditioned-volatility." All four primary-horizon volatility arms (FCLR-VOL-BROAD-01/CORR-01/STRESS-01/JUMP-01) are CLOSED NOT_SUPPORTED at broad scale on 1h/24h. The unfinished repo-name frontier is the registered secondary horizons (72h, 7d) at broad 342-coin scale — never tested confirmatory. Distinct target definition; NOT a re-run of any closed arm.

## Primary target
next-72h RV and next-168h RV (sum of squared close-to-close mark-price log returns over hours t+1..t+72 / t+1..t+168), per coin from candles_1h close, causal at origin t.

## Predictors (all known at origin t)
- signed funding rate (latest observation <= t, sign retained)
- trailing abs funding (train-only)
- RV1h, RV24h, RV168h trailing realized variances
- mark/index premium (mark_price/oracle_price - 1)
- mark/EMA24 distance (close / 24h EMA - 1)

## Splits / embargo
walk_forward, train_frac=0.6, purge_embargo_h=168 (covers the 168h horizon; no target interval overlaps train/val/test), block_h=168 chronological non-overlapping test blocks. Sealed holdout 2026-05..2026-10 never read or scored.

## Materiality floor
relative QLIKE reduction (baseline - candidate)/baseline >= 2% (frozen 0.02, never relaxed after outcomes). Holm FWER across declared family. Symmetric verdict rule; null is a valid negative result.

## Binding
`source_registry_sha256` == sha256 of `fclr_volbroad02_source_registry_20261129T123228Z.json` (`7c350333e242e5263da8a6573bcc3d5c5a5db538f65116043769ff9f18aeec7a`). 54/54 sha256 sidecars asserted, 0 bad.

**outcome_data_inspected_before_freeze: false.** No threshold shopping; no floor relaxation.
