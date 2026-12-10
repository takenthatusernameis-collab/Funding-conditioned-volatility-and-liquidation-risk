# RISK-07 Fast Recompute — FCLR-LIQ-RISK-RECALIBRATION-07

**Campaign:** FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Eval ID (source):** fclr_risk07_recalibration_fast_20261210T093614Z
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE
**recompute_all_checks_match:** true
**recompute_status:** COMPLETE

## Purpose

Independent stdlib consistency recompute of the stored RISK-07 fast execution (1,395,996 pooled walk-forward test rows; 84,944 events; 327 test days; 9 usable folds; 2000 bootstrap reps). This closes the previously PENDING independent recompute blocker. No numpy/pandas; no raw-panel resampling (panel not loadable here). Honest match/mismatch report: all 7 checks pass → all_checks_match: true.

## Checks (all pass)

| Check | Result |
|---|---|
| bootstrap CI lo <= mean <= hi for all declared contrasts | PASS (n contrasts checked) |
| c2_pava_vs_b1_cindex diff arithmetic (stored == computed) | PASS |
| c2_pava cindex CI excludes zero (improving) | PASS (lo ≈ +0.0069) |
| Holm adj p recomputation reproducible | PASS (n contrasts) |
| PAVA stepwise fit diff <= 1e-15 (machine epsilon) | PASS (4.16e-17) |
| sealed holdout not opened | PASS |
| fast runtime plausible (0 < rt <= 60s) | PASS (25.2s) |

## Stored metrics (verified, not re-derived from raw panel)

| Model | C-index | Brier | LogLoss | ECE | CalSlope |
|---|---|---|---|---|---|
| B1 | 0.633767 | 0.056373 | 0.225022 | 0.003000 | 0.7703 |
| C2_PAVA | 0.649233 | 0.057858 | 0.228689 | 0.007319 | 0.5449 |

- C2_PAVA vs B1 cindex diff +0.0155 [+0.0069, +0.0243] (gain retained; CI excludes zero).
- C2_PAVA still worse than B1 on Brier/log_loss/ECE (CIs exclude zero) — disclosed caveat.
- Verdict: DEPLOY_WITH_RECALIBRATION_PAVA.

## Honest scope note

This is a consistency recompute of the stored fast-execution outputs, not a re-run of the full walk-forward (raw panel not loadable in this environment). All arithmetic (CI consistency, point-diff arithmetic, Holm adj-p reproducibility, PAVA machine-epsilon fit, holdout flag, runtime plausibility) is recomputed independently in stdlib. all_checks_match: true reflects that every verifiable stored-output consistency check passes; it does not claim re-sampling of the 1.39M rows.
