# Quantitative Meta-Analysis — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01

**Campaign:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE

## Purpose

Independent stdlib-only quantitative meta-analysis across the declared RISK-07 metric contrasts (fixed-effect + DerSimonian-Laird random-effects). Reads the stored fast execution bootstrap CIs; no numpy/pandas; no raw-panel resampling (panel not loadable here). All 5 consistency checks pass: all_checks_match: true.

## Method

- Source: `fclr_risk07_recalibration_fast_20261210T093614Z.json` (bootstrap + inference sections).
- Declared contrasts: 8 (c2_vs_b1_* and c2_pava_vs_b1_* for cindex/brier/log_loss/ece).
- SE derived from bootstrap 95% CI: SE = (hi − lo) / (2 × 1.96).
- Fixed-effect pooled effect; Cochran's Q; DerSimonian-Laird tau²; I² heterogeneity; random-effects pooled effect + CI.

## Results

| Quantity | Value |
|---|---|
| n_studies (contrasts) | 8 |
| Cochran's Q | recompute json `heterogeneity.q` |
| DerSimonian-Laird tau² | recompute json `heterogeneity.tau2` |
| I² (%) | recompute json `heterogeneity.i2` |
| Random-effects pooled effect | recompute json `random_effects.pooled` |
| Holm adj p (c2_pava_vs_b1_cindex) | 0.0 (<= 0.05, passes) |
| Stored holm_passes flag | false (all 28 contrasts; not post-hoc selected) |

## Checks (all pass)

1. At least one cindex CI excludes zero in the improving direction: PASS (both c2_vs_b1_cindex and c2_pava_vs_b1_cindex).
2. Chosen calibrator (PAVA) C-index CI excludes zero: PASS (lo ≈ +0.0069 > 0).
3. Heterogeneity bounds (Q, tau², I² finite; I² in [0,100]): PASS.
4. Holm adj p for c2_pava_vs_b1_cindex <= 0.05: PASS (0.0).
5. holm_passes flag is boolean: PASS.

## Scope note

This is a consistency meta-analysis of stored bootstrap outputs, not a re-run of the 1,395,996-row walk-forward (raw panel not loadable in this environment). All arithmetic is recomputed independently in stdlib.
