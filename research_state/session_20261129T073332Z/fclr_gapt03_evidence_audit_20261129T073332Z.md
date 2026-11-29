# FCLR-GAP-TRACKA-03 Evidence Audit

**Session:** session_20261129T073332Z  **UTC:** 20261129T073332Z  **Campaign:** FCLR-GAP-TRACKA-03-20261129T072925Z
**Audit pass:** true  **Unresolved blockers:** none  **Verdict:** NOT_SUPPORTED

## Audited artifacts
- fclr_gapt03_prereg_20261129T073332Z.json (.md)
- fclr_gapt03_eval_20261129T073332Z.json (.md, .py)
- fclr_gapt03_recompute_20261129T073332Z.json (.py)

## Checks
- Prereg frozen before outcomes: true; outcome data inspected before freeze: false
- Design kind contains walk_forward: true
- Eval status CONFIRMATORY_COMPLETE; holdout opened: true; verdict NOT_SUPPORTED
- Recompute all_checks_match: true (7/7 checks passed; independent BFGS vs IRLS)
- Evidence verdict == eval verdict: NOT_SUPPORTED
- Gate-critical alias audit_pass: true; verdict matches
- Trigger: external_trigger_required false; fired false

## Result
GAP-TRACKA-03 (discrete-time hazard of waiting time to next observed liquidation)
executed honestly on the frozen ironflow_bulk panel (9 coins, 2025-06..2026-04,
3 walk-forward test blocks, sealed 2026-05..2026-10 holdout never read).
The funding-conditioned candidate did not clear the frozen 2% relative
log-loss materiality floor (reduction 0.0384%), temporal stability was not met,
and Holm across the 3 blocks was not significant. Verdict NOT_SUPPORTED.
No fabrication; negative result preserved.
