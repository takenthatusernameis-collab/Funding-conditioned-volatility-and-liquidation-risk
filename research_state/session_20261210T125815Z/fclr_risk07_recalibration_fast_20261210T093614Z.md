# FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z — Train-Only Recalibration Layer (OOS, fast execution)

- **Campaign ID:** FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z
- **Session:** session_20261207T133351Z (artifacts in consolidated heavy session)
- **Eval ID:** fclr_risk07_recalibration_fast_20261210T093614Z
- **Supersedes execution of:** fclr_risk07_recalibration_20261207T133351Z.py (frozen script preserved untouched)
- **Generated at:** 2026-12-10T09:36:14Z
- **Status:** COMPLETE (fast execution; independent recompute PENDING)
- **Verdict / Decision:** DEPLOY_WITH_RECALIBRATION_PAVA
- **Best calibrator:** pava
- **Holdout opened:** False (sealed 2026-05..2026-10 never loaded; dev 2025-06..2026-04 only)
- **Independent recompute all_checks_match:** False (PENDING, see unresolved blockers)

## Decision

**DEPLOY_WITH_RECALIBRATION_PAVA** — best calibrator `pava` = lowest ECE subject to C-index preservation (tolerance -0.005) vs uncalibrated C2.

## Implementation correction (disclosed, not hidden)

- Frozen-script run terminated 2026-12-10 after 85+ min stuck in `pava_isotonic_fit:405` (`blocks.pop(i+1)`) during initial folds (py-spy evidence); never reached bootstrap; no log/checkpoint (stdout was orphaned socket).
- PAVA replaced with merge-stack O(n) algorithm; fixture-validated stepwise-identical to frozen implementation (interp knots may differ at exact-tie boundaries; diffs in json).
- Bootstrap: fixed OOS predictions, complete UTC test-days resampled with replacement (multiplicity weights), 2000 reps, per-rep seed SEED+1000003*rep (same as frozen script). Frozen refit-on-isin() path collapsed multiplicity and did not implement the prereg resampling; it never completed.
- C-index: strictly later-time comparable pairs, ties 0.5, same definition point + bootstrap.
- Point predictions, folds, fits (incl. corrected fit_logistic sign) identical to frozen script except PAVA interp knots at exact-tie block boundaries (disclosed above).

## Metrics (pooled walk-forward test blocks)

| Model | C-index | Brier | LogLoss | ECE | CalSlope |
|---|---|---|---|---|---|
| B1 | 0.633767 | 0.056373 | 0.225022 | 0.003000 | 0.7703 |
| C2 uncalibrated | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |
| C2_PLATT | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |
| C2_PAVA | 0.649233 | 0.057858 | 0.228689 | 0.007319 | 0.5449 |
| C2_BASE_RATE | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |

## C-index preservation (tolerance -0.005 vs uncalibrated C2)

- **platt:** preserved=True
- **pava:** preserved=True
- **base_rate:** preserved=True

## Bootstrap 95% CI + Holm (28 contrasts)

- Holm passes (all 28 adj p <= 0.05): False
- Bootstrap: 2000 reps, seed 20261207133351; full per-contrast CI/raw p/Holm adj p in json (`bootstrap`, `inference`).

## Reference comparison vs terminal calib_eval

- Per-metric differences (fast minus `fclr_gapt03_calib_eval_20261207T040000Z.md` reference) are in json `metrics.reference_comparison_vs_terminal_calib_eval`. Fold schemes may differ; check direction/materiality there.

## Unresolved blockers

- independent stdlib recompute of this fast execution: PENDING
- evidence audit alias for fast execution: PENDING

---
Sealed holdout 2026-05..2026-10 never opened; all scoring within dev window 2025-06..2026-04.
