# INITIAL TASK MESSAGE — 2026-12-30T23:33:04Z (generated mirror)

> **MIRROR — NOT AUTHORITATIVE.** `AGENT_HANDOFF.md` is the single durable handoff and the only source of truth. If this file and `AGENT_HANDOFF.md` disagree, `AGENT_HANDOFF.md` wins.

## Repo-name priority (binding)
`Funding-conditioned-volatility-and-liquidation-risk` → Rank 0 = Half 1 funding-conditioned volatility campaign `FCLR-VOL-FWD-02-20261212T091813Z` (volatility-track only). Half 2 liquidation-risk terminal CLOSED (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10) — do NOT reopen, compute, verify, or touch it. All effort volatility-track only.

## Bottlenecks cleared
`session_20261230T194000Z` non-green item-74 partial quarantined at 2026-12-30T20:21:55Z (missing evidence audit + trigger; caused `HANDOFF_STALE_LATEST_SESSION`). `session_20261230T204600Z` prepare-only/script-only session (8 stage .py files, no manifest/prereg/staging/evidence-audit/trigger JSON) quarantined at 2026-12-30T21:35:00Z and archived under `handoff_archive/quarantined_session_20261230T204600Z_prepare_only_script_only_no_outputs_20261230T213500Z`. All 28 quarantined ids (incl. `194000Z`, `204600Z`) remain archived and gate-rejecting. No peer/parallel session, background process, or other blocked session is active. The only remaining bottleneck is the unlanded item 74 itself.

## SINGLE CURRENT TASK_ID
`FCLR-VOL-FWD-02-PREP-ADVANCE-93-ITEM-74-20261230T203422Z` (durable id)

## CURRENT ITEM
74 / PREP-advance-93 — NOT STARTED. New deliverable = exactly one real driver check `prep_advance92_chain_link_and_gate_baseline_ratchet` (non-comment, non-literal assignment in the new driver `.py`), ratcheting `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114 (add 92, remove none). Template must be the genuine `session_20261230T183000Z`/113-21 (NOT `session_20261229T161500Z`/112-21, NOT any quarantined session). Item 73 IS LANDED at `session_20261230T183000Z`/113-21 (driver 113/113 all true incl. `prep_advance91`, audit 20/20, trigger fired). Item 75 / PREP-advance-94 is queued after 74 and is NOT the next task.

## NEXT ACTION (one line)
CREATE a fresh `session_<UTC>/` from template `session_20261230T183000Z` and LAND item 74 / PREP-advance-93 GREEN: `python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261230T183000Z --deliverable-check prep_advance92_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (do NOT pass `--deliverable-kind`); land the real computed check (`prep_advance92_chain_link_and_gate_baseline_ratchet` = non-comment non-literal assignment computed from the new prereg + audit + gate baseline, not hardcoded), rebuild the full coherent chain fresh under the new session id (backfill manifest → frontier recompute → premium check → prereg → staging → evidence audit + `evidence_audit_` alias → trigger, all with new session timestamps, no 183000Z JSON copied forward), correct the audit `EXPECTED_CHAIN` to the NEW prereg sha via the helper, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 113→114 (add `prep_advance92_...`, remove none), update/rename tests (`test_vol_fwd_baseline_ratcheted_to_advance93`, `test_prep_adv92_new_check_beyond_ratcheted_baseline_passes`), run heavywork gate + campaign gate + full suite green, and rewrite `AGENT_HANDOFF.md` LAST. Do NOT use/resume/promote/copy-forward any quarantined session. Do not touch Half 2 liquidation-risk. If blocked, escalate with evidence and a named blocker; never exit idle.

## CAMPAIGN LOCK 74-100+ (binding)
Items 74-100 are mandatory heavy work, one genuine `session_<UTC>/` each, in order, each adding exactly one `prep_advanceN_chain_link_and_gate_baseline_ratchet` and ratcheting the driver count by one (74: 113→114, 75: 114→115, ... 100+ continues). No refresh-only/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check/idle-exit session between them and none may be used as the final action. The lock does not expire at item 100: item 101 and later continue identically until explicit escalation or a new handoff.

## FORBIDDEN AS PROGRESS/EXIT
refresh-only, verify-only, probe-only, prepare-only, gate-only, re-run, JSON-only fake, copy-forward, generator, comment-only check, constant `True`, quarantined session, idle exit, and any stale "item 73 NOT LANDED" claim. A handoff-only refresh is NOT an exit. Only (a) a fresh genuine session landing the new check with the full coherent chain, ratchet 113→114, both gates + full suite green, and this handoff rewritten LAST, or (b) explicit escalation with evidence and a named blocker, is acceptable. Never exit idle.

## MACHINE ENFORCEMENT / CURRENT EVIDENCE
`python3 scripts/check_handoff_heavywork_gate.py` PASS with `heavy_session=session_20261230T183000Z session_ok=True root=499/500 reason=OK` (root is a file-count cap, not a failure). `python3 scripts/fclr_campaign_gate.py --arm all` PASS 19/19 after installing pyarrow 27.0.0 (A0 candles_1h fails closed without pyarrow). The gate fails closed on stale/quarantined/missing latest, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, comment-only/constant/JSON-only fakes, and the 28 quarantined ids (incl. `194000Z` and `204600Z`). The 2027-01-08 grandfather expiry is a phase boundary, not a target; do not shorten it.
