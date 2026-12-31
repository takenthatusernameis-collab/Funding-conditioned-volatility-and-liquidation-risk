# INITIAL TASK MESSAGE — 2026-12-31T13:22:43Z (generated mirror)

> **MIRROR — NOT AUTHORITATIVE.** `AGENT_HANDOFF.md` is the single durable handoff and the only source of truth. If this file and `AGENT_HANDOFF.md` disagree, `AGENT_HANDOFF.md` wins.

## Repo-name priority (binding)
`Funding-conditioned-volatility-and-liquidation-risk` → Rank 0 = Half 1 funding-conditioned volatility campaign `FCLR-VOL-FWD-02-20261212T091813Z` (volatility-track only). Half 2 liquidation-risk terminal CLOSED (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10) — do NOT reopen, compute, verify, or touch it. All effort volatility-track only.

## Bottlenecks cleared
All 35 quarantined session ids archived; none may be resumed/promoted/templated/copy-forwarded. `session_20261231T101400Z` and `session_20261231T111716Z` are NOT ON DISK (already cleared); neither may be used as template. No peer/parallel session or background process active. Only remaining bottleneck = unlanded item 74. Heavywork gate FAILS closed while any incomplete/latest disk session is newer than `session_20261230T183000Z`; the genuine baseline `session_20261230T183000Z`/113-21 remains green. Campaign gate 19/19; obligation check RED by design (`CURRENT_ITEM_UNLANDED:74`).

## SINGLE CURRENT TASK_ID
`FCLR-VOL-FWD-02-PREP-ADVANCE-93-ITEM-74-20261230T203422Z` (durable id; item 74 unlanded)

## CURRENT ITEM
74 / PREP-advance-93 — NOT STARTED. New deliverable = exactly one real driver check `prep_advance92_chain_link_and_gate_baseline_ratchet` (non-comment, non-literal assignment in new driver `.py`), computed from new prereg + audit + gate baseline, ratcheting `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114. Template must be genuine `session_20261230T183000Z`/113-21. Item 73 LANDED at `session_20261230T183000Z`/113-21. Item 75 queued after 74.

## NEXT ACTION (one line)
CREATE fresh `session_<UTC>/` from template `session_20261230T183000Z` and LAND item 74 / PREP-advance-93 GREEN with full coherent chain, ratchet 113→114, both gates + full suite green, rewrite `AGENT_HANDOFF.md` LAST. Do not use/resume/promote/copy-forward any quarantined session or `session_20261231T101400Z` or `session_20261231T111716Z`. Do not touch Half 2. If blocked, escalate with evidence + named blocker; never exit idle.

## CAMPAIGN LOCK 74-100+ (binding)
Items 74-100+ mandatory heavy work, one genuine fresh session each in order, each adding one `prep_advanceN_chain_link_and_gate_baseline_ratchet` and ratcheting driver count by one. No refresh/verify/probe/prepare/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check/idle-exit session between them. Lock does not expire at 100.

## FORBIDDEN AS PROGRESS/EXIT
refresh-only, verify-only, probe-only, prepare-only, gate-only, re-run, JSON-only fake, copy-forward, generator, comment-only check, constant `True`, quarantined session, idle exit. A handoff-only refresh is NOT an exit. Only (a) fresh genuine session landing the new check with full coherent chain, ratchet 113→114, both gates + full suite green, and handoff rewritten LAST, or (b) explicit escalation with evidence + named blocker, is acceptable. Never exit idle.

## MACHINE ENFORCEMENT / CURRENT EVIDENCE (2026-12-31T13:22:43Z)
`check_handoff_heavywork_gate.py` FAIL closed while incomplete/latest disk session newer than `session_20261230T183000Z`; genuine `heavy_session=session_20261230T183000Z session_ok=True root=499/500 reason=OK` green. Incomplete sessions 101400Z/111716Z not on disk. `fclr_campaign_gate.py --arm all` PASS 19/19. `check_current_item_obligation.py` RED by design (`CURRENT_ITEM_UNLANDED:74`, exit 1). Full suite last 1645 passed / 1 skipped / 72 subtests / 0 failures. Grandfather expiry 2027-01-08 is phase boundary, not target.
" filePath="/home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk/INITIAL_TASK_MESSAGE_20261231T131732Z.md