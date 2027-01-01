# Quarantine NOTE — 2027-01-01T09:41Z

This directory holds the non-green `session_20270101T090000Z` attempt. It is
quarantined, not deleted, and must not be resumed, promoted, used as a template,
or copied forward.

Why it is blocked/inefficient:
- It is script-only: it contains 8 generator `.py` files (backfill, eval,
  evidence audit, execute driver, frontier recompute, premium check, recompute,
  staging check) but NO backfill manifest, NO PREP/EXECUTE prereg, NO staging
  JSON, NO evidence audit JSON, NO trigger JSON, and NO other outputs. It never
  ran to a complete chain and never produced a deliverable.
- It contains an EXECUTE driver utility written before the 2027-01-08T00:00:00Z
  EXECUTE gate. A PREP-phase attempt must not run or prepare the EXECUTE look
  before that gate; the only admissible PREP work is a genuine PREP-advance
  chain link.
- It was the newest session on disk (08:46-08:49Z), so leaving it live made the
  heavywork gate report `HANDOFF_STALE_LATEST_SESSION:session_20270101T090000Z`
  and blocked the genuine green `session_20270101T075000Z`/118-21 item-78
  session from being named heavy.
- It has no `prep_advance97_chain_link_and_gate_baseline_ratchet` deliverable
  and no coherent full PREP chain under a new session id.

Remediation for the next agent: do not resume or copy this attempt. The
mandatory next task remains item 79 / PREP-advance-98 in a FRESH session built
from the green `session_20270101T075000Z`/118-21, implementing
`prep_advance97_chain_link_and_gate_baseline_ratchet` fresh, rebuilding the
full PREP chain bound to the new session id, ratcheting
`VOL_FWD_BASELINE_DRIVER_CHECKS` 118->119, passing both gates + the full suite,
and rewriting AGENT_HANDOFF.md LAST. This quarantined attempt must not be used
as a template or source.