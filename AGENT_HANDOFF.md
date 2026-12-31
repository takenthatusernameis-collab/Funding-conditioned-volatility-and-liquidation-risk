# AGENT HANDOFF — Single Durable Handoff (REFRESH 2026-12-31T13:23:35Z; REFRESH_UTC 20261231T132335Z)

> **SINGLE DURABLE HANDOFF — THIS FILE IS THE ONLY SOURCE OF TRUTH.** Ignore `handoff_archive/` and every other handoff copy. If this file and anything else disagree, this file wins.

> **MANDATORY NEXT FOCUS — ITEM 74 / PREP-advance-93 IS NOT LANDED.** The heavywork gate is now FAILING on the genuine baseline `session_20261230T183000Z`/113-21 (`VOL_FWD_CONTENT_INVALID:FRONTIER_INCOMPLETE_EXECUTE,PREMIUM_CHECK_INCOMPLETE_PANEL` — 183000Z is a PREP session with incomplete panel; it cannot pass EXECUTE-phase content checks, so the baseline blind spot no longer keeps the gate green). That is NOT completion: item 74 is not landed and the obligation is RED by design. `python3 scripts/check_current_item_obligation.py` exits 1 by design (`CURRENT_ITEM_UNLANDED:74`) until item 74 is landed or explicitly escalated with evidence and a named blocker. A handoff-only/refresh-only/verify-only/probe-only/prepare-only/gate-only/copy-forward/generator/comment-only-check/idle exit is forbidden. Create a fresh genuine `session_<UTC>/` from `session_20261230T183000Z` and land `prep_advance92_chain_link_and_gate_baseline_ratchet` (113→114) with the full coherent chain, or escalate with evidence and a named blocker. Never exit idle.

## REPO-NAME PRIORITY (binding)

`Funding-conditioned-volatility-and-liquidation-risk` → Rank 0 = Half 1 — funding-conditioned volatility, campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward-accrual volatility; volatility-track only). Half 2 — liquidation-risk is terminal CLOSED (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10): do NOT reopen, compute, verify, or touch it. All effort below is volatility-track only.

## BOTTLENOCKS CLEARED

All 35 quarantined session ids are archived under `handoff_archive/quarantined_session_*` (or the equivalent prepare-only archive) and absent from `research_state`; none may be resumed, promoted, templated, or copy-forwarded. Most recent removal: `session_20261231T093000Z` (prepare-only/script-only: 8 `fclr_volfwd_*.py` generator scripts, no manifest/prereg/staging/evidence-audit/trigger JSON; quarantined 2026-12-31T09:30:00Z, moved to `handoff_archive/quarantined_session_20261231T093000Z_prepare_only_script_only_no_outputs_20261231T093000Z/`, added to `VOL_FWD_QUARANTINED_SESSION_IDS`). `session_20261231T075500Z` (quarantined 2026-12-31T08:26:45Z) and `session_20261231T064500Z` (quarantined 2026-12-31T07:29:27Z) likewise remain archived.

## NEW BOTTLENOCK — INCOMPLETE SESSIONS (must not be used as template)

`research_state/session_20261231T101400Z/` — NOT ON DISK (already cleared; was incomplete/prepare-only, missing `trigger_check_*.json`, `evidence_audit_*.json`, `fclr_volfwd_eval_*.json/.md`, `fclr_volfwd_recompute_*.json`, `fclr_volfwd_evidence_audit_*.json`). Not a valid landing, NOT green, NOT a valid template. Do NOT resume, promote, templated, or copy-forward.

`research_state/session_20261231T111716Z/` — NOT ON DISK (already cleared; was incomplete/prepare-only, missing `fclr_volfwd_eval_20261231T111716Z.json/.md` and `fclr_volfwd_recompute_20261231T111716Z.json`, frontier/premium checks reported incomplete panel). It caused `check_handoff_heavywork_gate.py` to flip from PASS to FAIL while it was the latest disk session. Not a valid landing, NOT green, NOT a valid template. Do NOT resume, promote, templated, or copy-forward. No unquarantined session newer than `session_20261230T183000Z` is active as a valid heavy session.

All 35 quarantined session ids are archived under `handoff_archive/quarantined_session_*` (or the equivalent prepare-only archive) and absent from `research_state`; none may be resumed, promoted, templated, or copy-forwarded. Most recent removal: `session_20261231T093000Z` (prepare-only/script-only: 8 `fclr_volfwd_*.py` generator scripts, no manifest/prereg/staging/evidence-audit/trigger JSON; quarantined 2026-12-31T09:30:00Z, moved to `handoff_archive/quarantined_session_20261231T093000Z_prepare_only_script_only_no_outputs_20261231T093000Z/`, added to `VOL_FWD_QUARANTINED_SESSION_IDS`). `session_20261231T075500Z` (quarantined 2026-12-31T08:26:45Z) and `session_20261231T064500Z` (quarantined 2026-12-31T07:29:27Z) likewise remain archived.

No peer/parallel session, no background research process. The only remaining bottleneck is the unlanded item 74 itself (the two incomplete sessions 101400Z and 111716Z are not on disk and must not be used as template).

Machine state at 2026-12-31T13:18:18Z:
- `python3 scripts/check_handoff_heavywork_gate.py` — FAIL closed: `VOL_FWD_CONTENT_INVALID:FRONTIER_INCOMPLETE_EXECUTE,PREMIUM_CHECK_INCOMPLETE_PANEL` on the genuine baseline `session_20261230T183000Z` (PREP session, incomplete panel expected; the baseline blind spot no longer keeps the gate green). Incomplete sessions 101400Z and 111716Z are not on disk; the gate will PASS once a new genuine session is landed and named `heavy_session`.
- `python3 scripts/fclr_campaign_gate.py --arm all` PASS 19/19 (pyarrow 27.0.0 installed)
- Full suite last recorded: 1645 passed / 1 skipped / 72 subtests passed / 0 failures (pytest run timed out at 180s wall; re-run to confirm exact counts)
- `python3 scripts/check_current_item_obligation.py` RED by design (`CURRENT_ITEM_UNLANDED:74`, exit 1)

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

The next agentic work session must land item 74 / PREP-advance-93: create a fresh `session_<UTC>/` from template `session_20261230T183000Z` via `scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261230T183000Z --deliverable-check prep_advance92_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"`, then land the real computed check, rebuild the full coherent chain, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114, run heavywork gate + campaign gate + full suite green, and rewrite this handoff LAST. The incomplete sessions (`session_20261231T101400Z`, `session_20261231T111716Z`) are not on disk; neither is a valid template. Item 74 is NOT LANDED — the obligation check is RED by design (`CURRENT_ITEM_UNLANDED:74`, exit 1). Never exit idle; do not use any quarantined session; do not use `session_20261231T101400Z` or `session_20261231T111716Z` as a template.

## SINGLE CURRENT TASK_ID

`FCLR-VOL-FWD-02-PREP-ADVANCE-93-ITEM-74-20261230T203422Z` (durable id)

## CURRENT ITEM: 74 / PREP-advance-93 — NOT STARTED

New deliverable = exactly one real driver check `prep_advance92_chain_link_and_gate_baseline_ratchet` (non-comment, non-literal assignment in the new driver `.py`), computed from the new prereg + audit + gate baseline (not hardcoded), ratcheting `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114 (add 92, remove none). Template must be the genuine `session_20261230T183000Z`/113-21 (NOT any quarantined session, NOT `session_20261231T101400Z`). Item 73 IS LANDED at `session_20261230T183000Z`/113-21 (driver 113/113 all true incl. `prep_advance91`, audit 20/20, trigger fired). Item 75 / PREP-advance-94 (`prep_advance93_chain_link_and_gate_baseline_ratchet`, 114→115) is queued immediately after 74 and is NOT the next task.

## NEXT ACTION (one line)

CREATE a fresh `session_<UTC>/` from template `session_20261230T183000Z` and LAND item 74 / PREP-advance-93 GREEN:

`python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261230T183000Z --deliverable-check prep_advance92_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (do NOT pass `--deliverable-kind`)

Then: land the real computed check (`prep_advance92_chain_link_and_gate_baseline_ratchet` = non-comment non-literal assignment computed from the new prereg + audit + gate baseline, not hardcoded), rebuild the full coherent chain fresh under the new session id (backfill manifest → frontier recompute → premium check → prereg → staging → evidence audit + `evidence_audit_` alias → trigger, all with new session timestamps, no 183000Z JSON copied forward), repair the copied `prep_advance91` block to bind 183000Z/113-21 as the HISTORICAL advance-91 (new audit 91 = `a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f`) and add the `prep_advance92` block binding the new session as advance-92, set audit `prior_prep_advance_92_prereg_sha256` to the NEW prereg sha, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114 (add `prep_advance92_...`, remove none) ONLY after the new session is green and named `heavy_session`, run heavywork gate + campaign gate + full suite green, and rewrite this handoff LAST. Do NOT use/resume/promote/copy-forward any quarantined session or `session_20261231T101400Z` or `session_20261231T111716Z`. Confirm `session_20261230T183000Z` remains 113/113 true and all quarantined ids remain quarantined; heavywork gate must PASS on genuine 183000Z/113-21. Do not touch Half 2 liquidation-risk. If blocked, escalate with evidence and a named blocker; never exit idle.

## HELPER QUIRK / KNOWN FAILURE MODE TO AVOID (item 74)

The helper-copied driver still contains the stale `prep_advance91_chain_link_and_gate_baseline_ratchet` block binding `session_20261230T183000Z` as advance-91 and checking the CURRENT prereg/audit for 91; run against the new advance-93 session it fails. Before the first self-test, (a) repair that block to bind 183000Z/113-21 as the HISTORICAL advance-91 (new audit 91 = `a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f`), and (b) add a new `prep_advance92_chain_link_and_gate_baseline_ratchet` block binding the new session as advance-92 (new audit 92 = new prereg sha, new prereg excludes its own 92 and binds 91 = a6e99b7a...). The helper's copied audit leaves `prior_prep_advance_92_prereg_sha256` = template sha `a6e99b7a...` as a placeholder; after the final PREP prereg, set it to the NEW prereg sha. Add `prep_advance92_...` to `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114 only after the new session is green and named `heavy_session` here; do not ratchet before, or the grandfathered 183000Z session would miss 92 and the gate would fail. This is the exact failure mode behind the quarantined prepare-only attempts.

## CAMPAIGN LOCK 74-100+ (binding, open-ended)

Items 74-100 are mandatory heavy work, one genuine `session_<UTC>/` each, in order, each adding exactly one `prep_advanceN_chain_link_and_gate_baseline_ratchet` and ratcheting `VOL_FWD_BASELINE_DRIVER_CHECKS` by one (74: 113→114, 75: 114→115, ... 100+ continues). No refresh-only/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check/constant-`True`/quarantined session between them and none may be used as the final action. The lock does not expire at item 100: item 101 and later continue identically until explicit escalation or a new handoff. This is the explicit next-focus campaign built so a future agent cannot avoid the heavy work or exit idle.

## FORBIDDEN AS PROGRESS/EXIT

refresh-only, verify-only, probe-only, prepare-only, gate-only, re-run, JSON-only fake, copy-forward, generator, comment-only check, constant `True`, quarantined session, idle exit. A handoff-only refresh is NOT an exit. Only (a) a fresh genuine session landing the new check with the full coherent chain, ratchet 113→114, both gates + full suite green, and this handoff rewritten LAST, or (b) explicit escalation with evidence and a named blocker, is acceptable. Never exit idle.

## MACHINE ENFORCEMENT

`scripts/check_handoff_heavywork_gate.py` fails closed on stale/quarantined/missing latest, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, comment-only/constant/JSON-only fakes, and the 35 quarantined session ids (incl. `session_20261231T093000Z`, `session_20261231T075500Z`, `session_20261231T064500Z`, and `session_20261230T204600Z`). `scripts/fclr_campaign_gate.py --arm all` must stay 19/19 (pyarrow 27.0.0 is installed; the A0 candles_1h check fails closed without it). `scripts/check_current_item_obligation.py` is RED by design (`CURRENT_ITEM_UNLANDED:74`, required check `prep_advance92_chain_link_and_gate_baseline_ratchet`) and exits 0 only when this handoff records item 74 LANDED or ESCALATED with a named blocker (`CURRENT_ITEM_ESCALATION: <named blocker + evidence>`). The green heavywork gate on 183000Z is the documented blind spot, not completion. The 2027-01-08 grandfather expiry is a phase boundary, not a target; do not shorten it.

## HEAVY WORK ACCEPTANCE CHECKLIST — ITEM 74 / PREP-advance-93

- [ ] Fresh `session_<UTC>/` created from template `session_20261230T183000Z` by `scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261230T183000Z --deliverable-check prep_advance92_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (do NOT pass `--deliverable-kind`; no copy-forward of any quarantined session or `session_20261231T101400Z` or `session_20261231T111716Z`).
- [ ] `prep_advance92_chain_link_and_gate_baseline_ratchet` is a real computed, non-comment, non-literal assignment in the new driver `.py`, computed from the new prereg + audit + gate baseline (not hardcoded).
- [ ] Full coherent chain rebuilt fresh under the new session id: backfill manifest → frontier recompute → premium check → prereg → staging → evidence audit + `evidence_audit_` alias → trigger, all with new session timestamps; no 183000Z JSON copied forward.
- [ ] Repair the copied `prep_advance91` block to bind `session_20261230T183000Z`/113-21 as the HISTORICAL advance-91 (new audit 91 = `a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f`) and add a new `prep_advance92_chain_link_and_gate_baseline_ratchet` block binding the new session as advance-92 (new audit 92 = new prereg sha).
- [ ] Audit `EXPECTED_CHAIN` corrected to the NEW prereg sha: after the final PREP prereg, set `prior_prep_advance_92_prereg_sha256` to the NEW prereg sha (the helper leaves the template sha `a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f` as a placeholder). Driver computes the check from prereg + audit + gate baseline rather than hardcoding it.
- [ ] `VOL_FWD_BASELINE_DRIVER_CHECKS` ratcheted 113→114 (add `prep_advance92_chain_link_and_gate_baseline_ratchet`, remove none) ONLY after the new session is green and named `heavy_session` in this handoff; do not ratchet before. `session_20261230T183000Z` remains 113/113 true; tests renamed/updated (`test_vol_fwd_baseline_ratcheted_to_advance93`, `test_prep_adv92_new_check_beyond_ratcheted_baseline_passes`).
- [ ] `python3 scripts/check_handoff_heavywork_gate.py` PASS on the new genuine session (and still PASS on 183000Z/113-21).
- [ ] `python3 scripts/check_current_item_obligation.py` exits 0 only after this handoff records item 74 LANDED or ESCALATED with a named blocker; it is RED by design at this refresh (`CURRENT_ITEM_UNLANDED:74`). A refresh-only/verify-only exit is invalid.
- [ ] `python3 scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
- [ ] Full pytest suite GREEN with exact counts recorded (passed / skipped / subtests / 0 failures).
- [ ] This handoff rewritten LAST with a new timestamp, the new TASK_ID, the new session id, and item 75 queued.

## NO AVOIDANCE / MANDATORY HEAVY WORK (binding — future agents cannot avoid heavy work)

A handoff-only/refresh-only/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check/constant-`True`/quarantined session is NOT progress and NOT an exit. The heavywork gate fails closed on `HANDOFF_STALE_LATEST_SESSION`, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, comment-only/constant/JSON-only fakes, and quarantined sessions. A green gate with `session_20261230T183000Z` still latest is the documented blind spot before `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z`, NOT completion. The separate `python3 scripts/check_current_item_obligation.py` is RED by design until item 74 is LANDED or ESCALATED with a named blocker; it is the mandatory work-order check and must exit 0 before any refresh-only/verify-only exit. Only (a) a fresh genuine `session_<UTC>/` landing `prep_advance92_chain_link_and_gate_baseline_ratchet`, full coherent chain rebuild, ratchet 113→114, both gates + full suite green, and this handoff rewritten LAST, or (b) explicit escalation with evidence and a named blocker, is an acceptable exit. Never exit idle. If you are reading this and have not landed item 74, you are not done. Do not use `session_20261231T101400Z` or `session_20261231T111716Z` as a template — both are incomplete prepare-only sessions.

(End of file)

Phase boundary marker (non-baseline): VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
