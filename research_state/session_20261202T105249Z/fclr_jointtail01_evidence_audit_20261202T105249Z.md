# FCLR-JOINT-TAIL-DEPENDENCE-01 — Evidence Audit

**Campaign:** `FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z`
**Session:** `session_20261202T105249Z`
**Experiment ID:** `FCLR-JOINT-TAIL-DEPENDENCE-01`
**Phase:** Evidence audit
**Audit pass:** `true`
**Unresolved blockers:** none

## Audit scope

All 13 required artifacts under `research_state/session_20261202T105249Z/` were audited for presence, non-emptiness, and cross-artifact consistency.

## Artifacts present and non-empty

| # | Artifact | Present | Non-empty |
|---|----------|---------|-----------|
| 1 | `fclr_jointtail01_source_registry_<UTC>.json` | yes | yes |
| 2 | `fclr_jointtail01_source_registry_<UTC>.md` | yes | yes |
| 3 | `fclr_jointtail01_prereg_<UTC>.json` | yes | yes |
| 4 | `fclr_jointtail01_prereg_<UTC>.md` | yes | yes |
| 5 | `fclr_jointtail01_eval_<UTC>.py` | yes | yes |
| 6 | `fclr_jointtail01_eval_<UTC>.json` | yes | yes |
| 7 | `fclr_jointtail01_eval_<UTC>.md` | yes | yes |
| 8 | `fclr_jointtail01_recompute_<UTC>.py` | yes | yes |
| 9 | `fclr_jointtail01_recompute_<UTC>.json` | yes | yes |
| 10 | `fclr_jointtail01_evidence_audit_<UTC>.json` | yes | yes |
| 11 | `fclr_jointtail01_evidence_audit_<UTC>.md` | yes | yes |
| 12 | `evidence_audit_<UTC>.json` (gate-critical alias) | yes | yes |
| 13 | `trigger_check_<UTC>.json` | yes | yes |

Zero-byte placeholders: none.

## Cross-artifact consistency

- Prereg frozen before outcomes: `true` (`outcome_data_inspected_before_freeze = false`)
- Recompute `all_checks_match`: `true` (19/19 checks passed)
- Recompute n_checks: 19, n_passed: 19
- Eval verdict: `NOT_SUPPORTED`; Recompute verdict: `NOT_SUPPORTED` — match
- Evidence audit verdict: `NOT_SUPPORTED` — matches eval verdict
- Gate-critical alias verdict: `NOT_SUPPORTED` — matches evidence audit verdict
- Sealed holdout not opened: `true`
- No network, no downloads: `true`
- Panel hash: `15ce68d224f26eb9f90b6e3da57386f61446f2302b491ddea18e028ac3002c5a` (48 hash objects)

## Key results

| Criterion | Value | Threshold | Met |
|-----------|-------|-----------|-----|
| Relative Brier reduction (C2 vs B1) | 3.376% | ≥ 2% | yes |
| Bootstrap 95% CI | [0.0315, 0.0388] | excludes 0 | yes |
| Holm-adjusted significance (α=0.05) | all adjusted p ≥ 0.05 | p < 0.05 | no |
| Overall verdict | `NOT_SUPPORTED` | — | — |

## Trigger check

- Trigger check present: `true`
- External trigger required: `false`
- Trigger source: `FROZEN_IRONFLOW_BULK`
- Trigger fired: `false`

## Conclusion

All 13 required artifacts are present, non-empty, and mutually consistent. The recompute independently confirms the canonical eval results (`all_checks_match=true`). The verdict `NOT_SUPPORTED` is a valid publishable null: the funding-conditioned model achieves material relative Brier reduction (>2%) with a bootstrap CI excluding zero, but the effect is not Holm-significant across the three test blocks.
