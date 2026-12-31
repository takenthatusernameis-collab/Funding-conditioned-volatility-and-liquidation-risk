# Quarantine Note — session_20261231T043000Z

Quarantined at: 2026-12-31T05:24:21Z
Reason: Non-green item-74 / PREP-advance-93 attempt; it was the newest on-disk
session and blocked the heavywork gate with
`HANDOFF_STALE_LATEST_SESSION:session_20261231T043000Z`. It is NOT a landing,
template, baseline, or copy-forward source; must never be latest or resumed.

Evidence:
- `fclr_volfwd_execute_driver_check_20261231T043000Z.json`: `all_checks_match=false`;
  the false checks are `execute_adapted_audit_rehearsal_all_checks_match=false`
  and `execute_look2_end_to_end_rehearsal_all_checks_match=false` (112 of 114
  checks true, including `prep_advance92_chain_link_and_gate_baseline_ratchet=true`).
- `fclr_volfwd_evidence_audit_20261231T043000Z.json`: `all_checks_match=false`;
  `driver_check_matched=false` and `driver_hardening_checks_present_and_true=false`
  (consequences of the non-green driver JSON). No outcome was computed or read.
- `trigger_check_20261231T043000Z.json`: `trigger_fired=true` but
  `new_deliverable_checks_passed=false`; `prep_verdict` claims
  `PREP_ADVANCE93_COMPLETE_NO_OUTCOME_COMPUTED` (inconsistent with the
  non-green audit/driver, same failure mode as the 025000Z quarantine).
- Session built from the genuine `session_20261230T183000Z`/113-21 template with
  a full chain (backfill manifest, frontier recompute, premium check, PREP prereg
  frozen pre-outcomes, staging check, evidence audit, execute driver, trigger).
  PREP prereg sha256 `2a621cec901ac2c72a697d06457efbc0c00c942ce9f3f8b1112ad4f0e1ca7fea`;
  prior advance-21 prereg sha256 `24a86f5e6c4c2ac70a98250b629140e57271b56219114ee102d887c6aca9e392`.
- The two false execute rehearsals indicate the rehearsal adaptation in this
  attempt is not generation-correct; do not copy-forward or repair in place.
  Start item 74 fresh from `session_20261230T183000Z`/113-21 per the handoff.

Moved to this archive at 2026-12-31T05:24:21Z and added to
`VOL_FWD_QUARANTINED_SESSION_IDS` in `scripts/check_handoff_heavywork_gate.py`.
