# Quarantined 2026-12-26T130000Z — non-green copy-forward, not green

Created 2026-12-26T12:50:00Z, quarantined 2026-12-26T13:36:00Z (moved, not deleted).

Evidence:
- `fclr_volfwd_execute_driver_check_20261226T130000Z.json` still binds `session_id=session_20261226T020000Z` with 106 checks (advance-84 baseline), i.e. a copy-forward of the 020000Z chain, not a fresh rebuild for a new PREP item.
- `fclr_volfwd_staging_check_20261226T130000Z.json` also reports `session_id=session_20261226T020000Z` (21/21).
- `trigger_check_20261226T130000Z.json` reports `new_tested_deliverable=prep_advance84_chain_link_and_gate_baseline_ratchet`, `prep_verdict=PREP_ADVANCE81_COMPLETE_NO_OUTCOME_COMPUTED`, i.e. stale advance-81/advance-84 lineage, not a new deliverable.
- It was the newest session on disk, so the heavywork gate failed with `HANDOFF_STALE_LATEST_SESSION:session_20261226T130000Z` (blocker). Quarantining it lets the green `session_20261226T020000Z` (106-21) bind again.

Must not be resumed, promoted, copied forward, or logged green. Its files are preserved as historical non-green evidence only.
