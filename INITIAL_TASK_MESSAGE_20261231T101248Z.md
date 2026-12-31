# INITIAL TASK MESSAGE — 2026-12-31T10:12:48Z (generated mirror)

> **MIRROR — NOT AUTHORITATIVE.** `AGENT_HANDOFF.md` is the single durable handoff and the only source of truth. If this file and `AGENT_HANDOFF.md` disagree, `AGENT_HANDOFF.md` wins.

## Repo-name priority (binding)
`Funding-conditioned-volatility-and-liquidation-risk` → Rank 0 = Half 1 funding-conditioned volatility campaign `FCLR-VOL-FWD-02-20261212T091813Z` (volatility-track only). Half 2 liquidation-risk terminal CLOSED (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10) — do NOT reopen, compute, verify, or touch it. All effort volatility-track only.

## Bottlenecks cleared
All 35 quarantined session ids are archived under `handoff_archive/quarantined_session_*` (or the equivalent prepare-only archive) and absent from `research_state`; none may be resumed, promoted, templated, or copy-forwarded. Most recent removal: `session_20261231T093000Z` (prepare-only/script-only, quarantined 2026-12-31T09:30:00Z). `session_20261231T075500Z` and `session_20261231T064500Z` likewise remain archived. No peer/parallel session, background research process, or other blocked session is active. The heavywork gate PASSes on genuine `session_20261230T183000Z`/113-21 (`heavy_session=session_20261230T183000Z session_ok=True root=499/500 reason=OK`); campaign gate PASS 19/19; `check_current_item_obligation.py` RED by design (`CURRENT_ITEM_UNLANDED:74`). The only remaining bottleneck is the unlanded item 74 itself.

## SINGLE CURRENT TASK_ID
`FCLR-VOL-FWD-02-PREP-ADVANCE-93-ITEM-74-20261230T203422Z` (durable id; item 74 remains unlanded)

## CURRENT ITEM
74 / PREP-advance-93 — NOT STARTED. New deliverable = exactly one real driver check `prep_advance92_chain_link_and_gate_baseline_ratchet` (non-comment, non-literal assignment in the new driver `.py`), computed from the new prereg + audit + gate baseline (not hardcoded), ratcheting `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114 (add 92, remove none). Template must be the genuine `session_20261230T183000Z`/113-21 (NOT any quarantined session). Item 73 IS LANDED at `session_20261230T183000Z`/113-21. Item 75 / PREP-advance-94 is queued immediately after 74 and is NOT the next task.

## NEXT ACTION (one line)
CREATE a fresh `session_<UTC>/` from template `session_20261230T183000Z` and LAND item 74 / PREP-advance-93 GREEN with the full coherent chain, ratchet 113→114, both gates + full suite green, and rewrite `AGENT_HANDOFF.md` LAST. Do NOT use/resume/promote/copy-forward any quarantined session. Do not touch Half 2 liquidation-risk. If blocked, escalate with evidence and a named blocker; never exit idle.

## CAMPAIGN LOCK 74-100+ (binding)
Items 74-100+ are mandatory heavy work, one genuine fresh `session_<UTC>/` each, in order, each adding exactly one `prep_advanceN_chain_link_and_gate_baseline_ratchet` and ratcheting the driver count by one. No refresh-only/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check/idle-exit session between them and none may be used as the final action. The lock does not expire at item 100.

## FORBIDDEN AS PROGRESS/EXIT
refresh-only, verify-only, probe-only, prepare-only, gate-only, re-run, JSON-only fake, copy-forward, generator, comment-only check, constant `True`, quarantined session, idle exit. A handoff-only refresh is NOT an exit. Only (a) a fresh genuine session landing the new check with the full coherent chain, ratchet 113→114, both gates + full suite green, and this handoff rewritten LAST, or (b) explicit escalation with evidence and a named blocker, is acceptable. Never exit idle.

## MACHINE ENFORCEMENT / CURRENT EVIDENCE (2026-12-31T10:12:48Z)
`python3 scripts/check_handoff_heavywork_gate.py` PASS: `heavy_session=session_20261230T183000Z session_ok=True root=499/500 reason=OK`. `python3 scripts/fclr_campaign_gate.py --arm all` PASS 19/19. `python3 scripts/check_current_item_obligation.py` RED by design (`CURRENT_ITEM_UNLANDED:74`, exit 1) because item 74 is still NOT LANDED. Full suite last run 1645 passed / 1 skipped / 72 subtests passed / 0 failures. The 2027-01-08 grandfather expiry is a phase boundary, not a target; do not shorten it.

(End of file)
