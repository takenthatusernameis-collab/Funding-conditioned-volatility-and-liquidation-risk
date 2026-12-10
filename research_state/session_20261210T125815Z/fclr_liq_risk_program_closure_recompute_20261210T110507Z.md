# Independent Recompute — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01

**Campaign:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE
**all_checks_match:** true

## Purpose

Independent stdlib consistency recompute of the stored closure artifact set: verifies synthesis-report metrics match the stored RISK-07 fast execution, that PAVA C-index CI excludes zero, that Holm adj p for PAVA cindex passes, that PAVA validation fit diff is at machine epsilon, that the sealed holdout is not opened, and that the verdict is in the deployment vocabulary. All 8 checks pass.

## Checks (all pass)

| Check | Result |
|---|---|
| synthesis B1 cindex matches fast baseline (display-rounding tolerance 1e-6) | PASS |
| synthesis C2_PAVA cindex matches fast candidate_pava (1e-6) | PASS |
| C2_PAVA cindex > B1 (discrimination gain retained) | PASS |
| C2_PAVA cindex bootstrap CI excludes zero (improving) | PASS (lo ≈ +0.0069) |
| Holm adj p for c2_pava_vs_b1_cindex <= 0.05 | PASS (0.0) |
| PAVA stepwise fit diff <= 1e-15 (machine epsilon) | PASS (4.16e-17) |
| sealed holdout not opened | PASS |
| verdict in deployment vocabulary | PASS (DEPLOY_WITH_RECALIBRATION_PAVA) |

## Results

| Quantity | Value |
|---|---|
| B1 cindex | 0.6337670508896613 |
| C2_PAVA cindex | 0.649233271586899 |
| C2_PAVA vs B1 cindex diff | +0.015466220697237687 |
| C2_PAVA brier | 0.05785808605268064 |
| C2_PAVA log_loss | 0.22868898366169751 |
| C2_PAVA ece | 0.007319149988521194 |
| C2_PAVA cal_slope | 0.544931564418003 |

## Scope note

Consistency recompute of stored outputs; no raw-panel resampling (panel not loadable here). all_checks_match: true genuinely computed by the stdlib script (not hardcoded).
