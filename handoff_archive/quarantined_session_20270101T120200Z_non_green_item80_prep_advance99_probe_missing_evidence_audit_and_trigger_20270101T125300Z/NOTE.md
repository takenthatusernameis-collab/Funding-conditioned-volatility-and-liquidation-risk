# Quarantine NOTE — 2027-01-01T12:53Z

This directory holds the non-green attempt `session_20270101T120200Z`
(PREP-advance-99 / item 80 probe). It is quarantined, not deleted, and must not
be resumed, promoted, used as a template, or copied forward.

Why it is blocked/inefficient:

- It was the newest directory in `research_state/`, so it made the heavywork
  gate report `HANDOFF_STALE_LATEST_SESSION:session_20270101T120200Z` and
  blocked the genuine green `session_20270101T100500Z`/119-21 item-79 session
  from being named heavy.
- It is not a complete green landing: it has no `fclr_volfwd_evidence_audit_*`
  JSON/MD and no `trigger_check_*.json`, so it never produced a 20/20 audit or a
  fired trigger for a new PREP-advance deliverable.
- Its `fclr_volfwd_execute_driver_check_...json` is non-green
  (`all_checks_match=false`) with false entries including
  `prep_advance92_chain_link_and_gate_baseline_ratchet`, the three CLI
  preflight checks, and the three look-3 execute-driver SHA bindings.
- Its `fclr_volfwd_staging_check_...json` is non-green (`all_checks_match=false`)
  with seven false look-3 execute preflight/staging boundary checks.
- Its PREP prereg is frozen at 2027-01-01T12:09:23Z with
  `prior_prep_advance_97_prereg_sha256 = cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0`
  and no `prior_prep_advance_98_prereg_sha256`; it has no computed
  `prep_advance98_chain_link_and_gate_baseline_ratchet` block and no 119->120
  ratchet.
- Its backfill manifest is a remainder-only probe: 1310 expected, 0 downloaded,
  1205 present-verified, 105 failed/unverified, `all_verified=false`. The
  frontier is incomplete in the unpublished tail and premium is 390/425 checked
  with 0 flagged. This is honest PREP-phase coverage, not a landing.
- It carries no `fclr_volfwd_eval_*` JSON/MD and no
  `fclr_volfwd_recompute_*` JSON/MD for the new deliverable, and no full
  coherent chain under a new session id.

Remediation for the next agent: do not resume or copy this attempt. The mandatory
next task is item 80 / PREP-advance-99 (check
`prep_advance98_chain_link_and_gate_baseline_ratchet`) in a fresh session built
from the GREEN `session_20270101T100500Z`/119-21 template: implement the real
computed 98 block, convert the copied 97 block to HISTORICAL, update the
91-97 exclusions/rehearsal anchor/e2e tuple, add a new PREP prereg, reach a
20/20 audit with `prereg_binds_current_files=true` and 98=P_final, fire a
trigger, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 119->120, update the three
stale campaign-gate tests, run both gates and the full suite, and rewrite
`AGENT_HANDOFF.md` LAST. Do not use this quarantined attempt as a template or
copy-forward source.