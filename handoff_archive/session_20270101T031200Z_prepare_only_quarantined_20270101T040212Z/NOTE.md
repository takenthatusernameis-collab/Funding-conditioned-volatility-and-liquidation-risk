# Quarantine NOTE — 2027-01-01T04:0xZ

This directory holds the incomplete prepare-only attempt
`session_20270101T031200Z`. It is quarantined, not deleted, and must not be
resumed, promoted, used as a template, or copied forward.

Why it is blocked/inefficient:
- It is prepare-only: it has a backfill manifest, frontier recompute, premium
  check, preliminary PREP prereg, staging check and a driver self-test JSON,
  but NO evidence audit and NO trigger, so it never landed a PREP-advance
  deliverable and its chain is not a complete green rebuild.
- It was the newest session on disk, so leaving it in `research_state` made the
  heavywork gate report `HANDOFF_STALE_LATEST_SESSION:session_20270101T031200Z`
  and blocked the green `session_20270101T021500Z`/115-21 as the heavy session.
- It contains no `prep_advance94_chain_link_and_gate_baseline_ratchet`
  deliverable and no full coherent chain under a new session id.

Remediation for the next agent: do not resume/copy this attempt. The mandatory
next task remains item 76 / PREP-advance-95 in a fresh session built from the
GREEN `session_20270101T021500Z`/115-21, implementing
`prep_advance94_chain_link_and_gate_baseline_ratchet` fresh, rebuilding the
full PREP chain bound to the new session id, ratcheting
`VOL_FWD_BASELINE_DRIVER_CHECKS` 115->116, passing both gates + the full suite,
and rewriting AGENT_HANDOFF.md LAST. This quarantined attempt must not be used
as a template or source.
