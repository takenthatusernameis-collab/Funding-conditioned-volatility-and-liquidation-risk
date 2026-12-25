QUARANTINED INCOMPLETE PREPARE-ONLY SESSION — session_20261225T004400Z

Reason: incomplete prepare-only session directory newer than the green heavy
session `session_20261225T004000Z` (item 52 / PREP-advance-71: driver 92/92,
staging 21/21, evidence audit 20/20 all true, PREP prereg sha
99f01c5ab0b9b1f7acaac6750a62b3abd281e7fcf118da4547c852cabc8f9067) found in
`research_state/` at 2026-12-25T01:32:26Z. It was copied from
`session_20261225T004000Z` (PRIOR = session_20261225T004000Z, EXPECTED_CHAIN
names prior_prep_advance_70/71 with sha 99f01c5ab0b9b1f7acaac6750a62b3abd281e7fcf118da4547c852cabc8f9067) but the heavy work was never
landed: no fclr_volfwd_prereg_20261225T004400Z.json, no
fclr_volfwd_evidence_audit_20261225T004400Z.json/.md, no
fclr_volfwd_staging_check_20261225T004400Z.json/.md, no
fclr_volfwd_execute_driver_check_20261225T004400Z.json/.md, no
trigger_check_20261225T004400Z.json. It holds only the eight stage .py scripts.
Its driver `_advance_keys` map is also stale (ends at advance-60 /
session_20261223T063500Z) and does not carry the advance-71 template binding,
so it is an inconsistent copy, not a valid item-53 base.

Per AGENT_HANDOFF.md (anti-idle / machine enforcement): a session that stops at
prepare/probe/verify is INVALID and must be quarantined with a NOTE.md, not
logged green. This prepare-only stop is invalid as item 53 / PREP-advance-72.

Disposition: moved to handoff_archive (outside research_state/). Must not be
resumed, promoted, copy-forwarded, or logged green; its driver/check JSONs and
trigger do not exist to reuse. The valid template/baseline remains
`session_20261225T004000Z` (item 52 / PREP-advance-71, 92-21). Item 53 /
PREP-advance-72 is MANDATORY and must be landed green in a FRESH
`session_<UTC>/` copied from `session_20261225T004000Z` via
`python3 scripts/prepare_volfwd_session.py --utc <UTC>
--template-session session_20261225T004000Z
--deliverable-check prep_advance71_chain_link_and_gate_baseline_ratchet
--deliverable-description "<one-line description>"`, with a new source-backed
driver check added to `_hardening_names` + `_current_deliverable`, pass-2
self-test at 93/93, staging 21/21, final PREP prereg, evidence audit 20/20,
trigger, and baseline ratchet to 93. This quarantine removes the
HANDOFF_STALE_LATEST_SESSION bottleneck only; it does not complete item 53.

Bottleneck removed this refresh: the stale-session hard failure
(HANDOFF_STALE_LATEST_SESSION:session_20261225T004400Z) in
scripts/check_handoff_heavywork_gate.py, caused by an incomplete newer session
on disk. Moving it outside research_state/ restores the gate to PASS against
the green 004000Z baseline; the next session must land item 53 green.
