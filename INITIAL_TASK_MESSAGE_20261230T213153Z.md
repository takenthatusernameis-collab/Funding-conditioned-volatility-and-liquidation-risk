# INITIAL TASK MESSAGE — 2026-12-30T21:31:53Z

> **SINGLE DURABLE HANDOFF — AGENT_HANDOFF.md IS THE ONLY SOURCE OF TRUTH.** If this file and AGENT_HANDOFF.md disagree, AGENT_HANDOFF.md wins.

## Repo-name priority (binding)
`Funding-conditioned-volatility-and-liquidation-risk` → Rank 0 = Half 1 funding-conditioned volatility, campaign `FCLR-VOL-FWD-02-20261212T091813Z` (volatility-track only). Half 2 liquidation-risk terminal CLOSED (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10) — do NOT reopen, compute, verify, or touch it. All effort volatility-track only.

## Bottlenecks cleared
`session_20261230T194000Z` non-green item-74 partial quarantined under `handoff_archive/quarantined_session_20261230T194000Z_*` and added to `VOL_FWD_QUARANTINED_SESSION_IDS`. All 27 prior quarantined ids remain archived and gate-rejecting. No peer/parallel session, background process, or other blocked session active. Only remaining bottleneck is the unlanded item 74 itself.

## SINGLE CURRENT TASK_ID
`FCLR-VOL-FWD-02-PREP-ADVANCE-93-ITEM-74-20261230T203422Z` (durable id)

## CURRENT ITEM
74 / PREP-advance-93 — NOT STARTED. New deliverable = exactly one real driver check `prep_advance92_chain_link_and_gate_baseline_ratchet` (non-comment, non-literal assignment in the new driver `.py`), ratcheting `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114 (add 92, remove none). Template must be the genuine `session_20261230T183000Z`/113-21 (NOT `session_20261229T161500Z`/112-21, NOT any quarantined session). Item 73 IS LANDED at `session_20261230T183000Z`/113-21. Item 75 / PREP-advance-94 queued after 74 and is NOT the next task.

## NEXT ACTION (one line)
CREATE a fresh `session_<UTC>/` from template `session_20261230T183000Z` and LAND item 74 / PREP-advance-93 GREEN: `python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261230T183000Z --deliverable-check prep_advance92_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (do NOT pass `--deliverable-kind`); land the real computed check, rebuild the full coherent chain fresh under the new session id, correct the audit `EXPECTED_CHAIN` to the NEW prereg sha via the helper, ratchet 113→114, update/rename tests (`test_vol_fwd_baseline_ratcheted_to_advance93`, `test_prep_adv92_new_check_beyond_ratcheted_baseline_passes`), run heavywork gate + campaign gate + full suite green, and rewrite AGENT_HANDOFF.md LAST. Do not use/resume/promote/copy-forward any quarantined session. Do not touch Half 2 liquidation-risk. A handoff-only refresh is NOT progress and NOT an exit; only the fresh genuine landing (or explicit escalation with evidence and a named blocker) is acceptable. Never exit idle.
