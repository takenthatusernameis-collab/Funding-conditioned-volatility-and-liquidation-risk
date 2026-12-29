# QUARANTINE NOTE — session_20261229T081000Z

Quarantined: 2026-12-29T08:50:00Z
Reason: incomplete non-green PREP session newer than the genuine green baseline
session_20261229T045000Z/111-21; causing HANDOFF_STALE_LATEST_SESSION and
blocking the heavywork gate. Not green, not latest, not a template, baseline,
or copy-forward source.

## Evidence

- Directory has only 21 files (green baseline has 25).
- Missing `evidence_audit_<stamp>.json` (only the `.py` generator exists,
  no audit output json/md written).
- Missing `trigger_check_<stamp>.json` entirely.
- No `new_tested_deliverable` / `new_deliverable_checks_passed` evidence for
  any advance-91 deliverable; no `prep_advance90_chain_link_and_gate_baseline_ratchet`.
- Not a full coherent chain rebuild; not a landed item-72 session.

## Disposition

Do not resume, promote, use as a template, or copy-forward from this session.
Item 72 / PREP-advance-91 must start fresh from genuine
`session_20261229T045000Z`/111-21. This directory is quarantined under
`handoff_archive/` and the id is rejected by the heavywork gate as a stale
non-green latest session.
