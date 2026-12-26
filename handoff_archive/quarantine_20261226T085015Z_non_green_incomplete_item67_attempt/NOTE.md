# Quarantine NOTE — 2026-12-26T08:50:15Z

This directory holds the non-green incomplete item 67 / PREP-advance-86 attempt created at 2026-12-26T08:12:00Z (`session_20261226T080000Z`). It is quarantined, not deleted, and must not be resumed, promoted, copied forward, or logged green.

Why it is blocked/inefficient:
- Its audit JSON has `all_checks_match: false` and its backfill manifest shows `all_verified: false` with `downloaded_verified: 14`, `failed_or_unverified: 201`, `skipped_present_verified: 1095` out of `expected_files: 1310` — the full PREP chain was not rebuilt fresh and the backfill was not completed/verified.
- Its driver check JSON shows `all_checks_match: true` only because the two execute-rehearsal flags (`execute_adapted_audit_rehearsal_all_checks_match`, `execute_look2_end_to_end_rehearsal_all_checks_match`) are false and were not gated/excluded from the aggregate; the audit does not independently confirm all_checks_match.
- Its trigger says `prep_verdict=PREP_ADVANCE86_COMPLETE_NO_OUTCOME_COMPUTED` but the gate baseline was NOT ratcheted to 107-21 (`PREP_BASELINE_CHECKS_MISSING`), so it is not a green item 67 landing.
- It is the newest session on disk, so leaving it in `research_state` made the heavywork gate report `HANDOFF_STALE_LATEST_SESSION:session_20261226T080000Z` and `VOL_FWD_CONTENT_INVALID:AUDIT_NOT_MATCHED,DRIVER_CHECK_NOT_MATCHED,AUDIT_ALIAS_NOT_MATCHED,PREP_BASELINE_CHECKS_MISSING`, blocking the green `session_20261226T020000Z` (106-21) as the heavy session.

Remediation for the next agent: do not resume/copy this attempt. The mandatory next task remains item 67 / PREP-advance-86 in a fresh session built from the GREEN `session_20261226T020000Z`, implementing `prep_advance85_chain_link_and_gate_baseline_ratchet` fresh and rebuilding the full PREP chain bound to the new session id. This quarantined attempt must not be used as a template or source.
