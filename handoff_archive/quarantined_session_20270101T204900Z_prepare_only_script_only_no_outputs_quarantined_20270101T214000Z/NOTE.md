# Quarantine NOTE — session_20270101T204900Z

Quarantined at 2027-01-01T21:40:00Z by the agent maintaining AGENT_HANDOFF.md.

Reason: prepare-only / script-only probe with zero outputs, not a landing.

Evidence:
- The directory contains only 8 `.py` session scripts
  (`fclr_volfwd_backfill_...`, `_eval_`, `_evidence_audit_`,
  `_execute_driver_`, `_frontier_recompute_`, `_premium_check_`,
  `_recompute_`, `_staging_check_`).
- It contains zero `.json` artifacts: no PREP prereg, no evidence audit,
  no driver check JSON, no trigger check, no premium/frontier/recompute
  outputs.
- It was the newest directory and caused
  `HANDOFF_STALE_LATEST_SESSION:session_20270101T204900Z`, blocking the
  genuine green 160500Z/120-21 item-80 session from being named heavy.
- It is therefore not a genuine item-81 landing, not a template, not a
  baseline, and not a copy-forward source. It must never be resumed,
  promoted, used as a template, or copy-forwarded.

Archive: this directory. Added to `VOL_FWD_QUARANTINED_SESSION_IDS` in
`scripts/check_handoff_heavywork_gate.py`. The genuine latest heavy session
remains `session_20270101T160500Z`/120-21 (item 80 / PREP-advance-99,
prereg `5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928`).
The next genuine session must be built fresh from 160500Z/120-21, not from
this probe.
