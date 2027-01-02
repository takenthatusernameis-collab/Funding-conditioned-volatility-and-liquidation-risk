# Quarantine NOTE — session_20270102T004500Z (item 82 / PREP-advance-101 attempt)

Quarantined 2027-01-02T00:43:00Z: non-green, newest-in-research_state attempt at item 82 / PREP-advance-101.

Evidence at quarantine:
- It had a preliminary PREP prereg (sha 827b8593e8d248d12678d9d25f329cf79a5657a2191d2c70f146387e3ccf0286) and a 21/21 staging check, but no evidence-audit JSON/MD and no trigger JSON/MD.
- Its execute-driver self-test (`fclr_volfwd_execute_driver_check_20270102T004500Z.json`, 2027-01-02T00:39:35Z) had `all_checks_match=false` with four false checks:
  - `prep_advance100_chain_link_and_gate_baseline_ratchet: false`
  - `prep_advance99_chain_link_and_gate_baseline_ratchet: false`
  - `execute_adapted_audit_rehearsal_all_checks_match: false`
  - `execute_look2_end_to_end_rehearsal_all_checks_match: false`
- The copied driver contained only a placeholder `checks["prep_advance100_chain_link_and_gate_baseline_ratchet"] = _chain_ok`; it was not a real computed 100 block and the 121->122 baseline ratchet was not applied.
- It was the newest directory in `research_state/`, so it caused `HANDOFF_STALE_LATEST_SESSION:session_20270102T004500Z` and blocked the genuine green `session_20270101T234210Z`/121-21 item-81 session from being named heavy.

This is not a landing, not a template, not a baseline, and not a copy-forward source. It must never be latest, a template, a baseline, or a copy-forward source. The legitimate template remains `session_20270101T234210Z`/121-21.