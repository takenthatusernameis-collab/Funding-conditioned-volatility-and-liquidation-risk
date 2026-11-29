# FCLR-GAP-TRACKA-01 — Phase 4 Evidence Audit

**Session:** session_20261129T043047Z
**audit_pass:** true
**unresolved_blockers:** none
**Verdict:** NOT_SUPPORTED (matches evaluation)

## Audit checklist
- prereg frozen before outcomes: true
- outcome data inspected before freeze: false
- design is walk-forward (3 non-overlapping 30d blocks): true
- holdout opened: true
- sealed 2026-05..2026-10 holdout untouched: true
- no network data access (frozen cache authoritative): true
- cache integrity 48/48 OK: true
- eval status valid (CONFIRMATORY_COMPLETE): true
- metrics finite & non-negative: true
- independent recompute all_checks_match: true (6/6)
- materiality floor 2% respected: true
- negative result preserved honestly: true
- no threshold-shop / no risk overlay: true

## Headline
| Model | QLIKE |
|---|---|
| Baseline (RV_ONLY) | 4.258106 |
| Candidate (RV+FUNDING) | 4.234385 |

- Relative QLIKE improvement: **0.557%** (floor 2.0%) → materiality_met = false
- Paired block-bootstrap 95% CI of (cand−base): [−0.0358, −0.0108] (excludes 0)
- Holm-rejected: true; n_forecasts = 19440; n_test_blocks = 3

**Conclusion:** funding-conditioned features produce a statistically detectable but economically immaterial (<2%) QLIKE improvement for next-24h observed liquidation intensity. Verdict **NOT_SUPPORTED** is preserved honestly; no fabrication.