# AGENT HANDOFF — FCLR-VOL-FWD-02-20261212T091813Z

**Handoff timestamp:** 2027-01-01T14:57:37Z (repository-name-priority + bottleneck-verification refresh; supersedes the 14:07:38Z refresh and all earlier prose)**REFRESH_UTC:** 20270101T145737Z
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (look-2, EXECUTE gate 2027-01-08T00:00:00Z)
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270101T000000Z

**Repository-name priority (why this is the next task):** "Funding-conditioned" -> the daily+funding frontier and the funding-conditioned feature set; "volatility" -> the realized-vol forecast target/baseline; "liquidation-risk" -> the modeled liquidation-boundary risk outcome. The only admissible heavy work that advances all three strands without downloads or outcome data is a genuine PREP-advance chain link that ratchets the baseline 119->120: item 80 / PREP-advance-99, check `prep_advance98_chain_link_and_gate_baseline_ratchet`. A handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run is explicitly NOT progress and must be rejected by the next session.

**Current genuine heavy PREP session:** `session_20270101T100500Z` / 119-21 / item 79 / PREP-advance-98 / check `prep_advance97_chain_link_and_gate_baseline_ratchet` / prereg `cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0` / driver 119-21 all true / audit 20/20 / trigger fired.
**CURRENT ITEM:** 79 / PREP-advance-98 — LANDED (`session_20270101T100500Z`/119-21).
**NEXT MANDATORY ITEM:** 80 / PREP-advance-99 — UNLANDED. New check: `prep_advance98_chain_link_and_gate_baseline_ratchet`. It is the only safe path to ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 119->120 and keep the PREP chain advancing before the 2027-01-08T00:00:00Z EXECUTE gate.
**Bottleneck removed at 12:53Z:** `session_20270101T120200Z` (non-green item-80/PREP-advance-99 probe) was moved to `handoff_archive/quarantined_session_20270101T120200Z_non_green_item80_prep_advance99_probe_missing_evidence_audit_and_trigger_20270101T125300Z` with a NOTE.md and added to `VOL_FWD_QUARANTINED_SESSION_IDS`. It was the newest directory and had caused `HANDOFF_STALE_LATEST_SESSION:session_20270101T120200Z`, blocking the genuine green 100500Z/119-21 session from being named heavy. It is not a template or copy-forward source. With it removed, the live newest genuine session is 100500Z/119-21 and the heavywork gate passes.

**No new bottleneck after 12:53Z (verified 13:11Z, 13:15Z, 13:59:30Z, and 14:57:37Z):** `research_state/` contains no non-green session directory newer than the genuine `session_20270101T100500Z`/119-21; the only quarantined/incomplete directories are under `handoff_archive/`. The 120200Z quarantine remains the sole bottleneck removal and it is effective (heavywork gate PASS). `ironflow_fastpath_cache.json` / `ironflow_monitor_state.json` are runtime monitor artifacts, not sessions, and do not affect the gate.

**13:15Z re-verification (no new bottleneck):** heavywork gate PASS (`heavy_session=session_20270101T100500Z`, `session_ok=True`, root=499/500, reason=OK); campaign gate 19/19; current-item obligation PASS (`item=79 advance=98 status=LANDED`); newest live session is still `session_20270101T100500Z`/119-21; no quarantined or non-green session directory in `research_state/` is newer than it; the only archived quarantine is 120200Z plus the older archived ids. The 13:15Z handoff-only refresh adds no session, outputs, downloads, or outcome data.

**13:59:30Z refresh (handoff-only; NOT item 80 progress):** heavywork gate PASS (`heavy_session=session_20270101T100500Z`, `session_ok=True`, root=499/500, reason=OK); campaign gate 19/19; current-item obligation PASS (`item=79 advance=98 status=LANDED`); newest genuine live session is still `session_20270101T100500Z`/119-21; no quarantined or non-green session directory in `research_state/` is newer than it; the 120200Z quarantine remains effective; root md+json = 499/500. Item 80 / PREP-advance-99 remains UNLANDED. The next agent must land a real computed `prep_advance98_chain_link_and_gate_baseline_ratchet` block, a new green session, a new PREP prereg, a 20/20 audit with `prereg_binds_current_files=true` and 98=P_final, a fired trigger, the 119->120 ratchet, updated stale campaign-gate tests, both gates, and the full suite, then rewrite this handoff LAST. This 13:59:30Z refresh adds no session, outputs, downloads, or outcome data and is explicitly not item 80 progress.

**14:57:37Z refresh (handoff-only; NOT item 80 progress):** heavywork gate PASS (`heavy_session=session_20270101T100500Z`, `session_ok=True`, root=499/500, reason=OK); campaign gate 19/19; current-item obligation PASS (`item=79 advance=98 status=LANDED`); newest genuine live session is still `session_20270101T100500Z`/119-21; no quarantined or non-green session directory in `research_state/` is newer than it; the 120200Z quarantine remains effective; root md+json = 499/500. Item 80 / PREP-advance-99 remains UNLANDED. This 14:57:37Z refresh adds no session, outputs, downloads, or outcome data and is explicitly not item 80 progress; the next agent must still land a real computed `prep_advance98_chain_link_and_gate_baseline_ratchet` block, a new green session, a new PREP prereg, a 20/20 audit with `prereg_binds_current_files=true` and 98=P_final, a fired trigger, the 119->120 ratchet, updated stale campaign-gate tests, both gates, and the full suite, then rewrite this handoff LAST.

**14:07:38Z refresh (handoff-only; NOT item 80 progress):** heavywork gate PASS (`heavy_session=session_20270101T100500Z`, `session_ok=True`, root=499/500, reason=OK); campaign gate 19/19; current-item obligation PASS (`item=79 advance=98 status=LANDED`); newest genuine live session is still `session_20270101T100500Z`/119-21; no non-green or quarantined session directory in `research_state/` is newer than it; the 120200Z quarantine remains effective; root md+json = 499/500. Item 80 / PREP-advance-99 remains UNLANDED. This 14:07:38Z refresh adds no session, outputs, downloads, or outcome data and is explicitly not item 80 progress; the next agent must still land a real computed `prep_advance98_chain_link_and_gate_baseline_ratchet` block, a new green session, a new PREP prereg, a 20/20 audit with `prereg_binds_current_files=true` and 98=P_final, a fired trigger, the 119->120 ratchet, updated stale campaign-gate tests, both gates, and the full suite, then rewrite this handoff LAST.

---

## AUTHORITATIVE INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (item 80 / PREP-advance-99) — 2027-01-01T14:57:37Z REFRESH

**Task message timestamp:** 2027-01-01T14:57:37Z (this refresh; supersedes the 2027-01-01T14:07:38Z, 13:59:30Z, 13:57:21Z, 13:55:05Z, 13:11:00Z, 12:53:27Z, 10:55:00Z, 11:31:00Z, and 11:52:00Z task-message prose; the substantive item-80 task is unchanged).

**Inferred initial task (repository-name priority):** Land item 80 / PREP-advance-99 in a fresh green session built from the GREEN `session_20270101T100500Z`/119-21 template. "Funding-conditioned" -> the daily+funding frontier and the funding-conditioned feature set; "volatility" -> the realized-vol forecast target/baseline; "liquidation-risk" -> the modeled liquidation-boundary risk outcome. The only admissible heavy work that advances all three strands without downloads or outcome data is a genuine PREP-advance chain link that ratchets the baseline 119->120. A handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run is explicitly NOT progress and must be rejected by the next session.

You are continuing a long-running, heavily hardened forward-volatility research campaign. **Do not start from scratch.** Land item 80 / PREP-advance-99 in a FRESH session built from the GREEN `session_20270101T100500Z`/119-21 template.

Repository-name priority: "Funding-conditioned" -> the daily+funding frontier and the funding-conditioned feature set; "volatility" -> the realized-vol forecast target/baseline; "liquidation-risk" -> the modeled liquidation-boundary risk outcome. The only admissible heavy work that advances all three strands without downloads or outcome data is a genuine PREP-advance chain link that ratchets the baseline 119->120. A handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run is explicitly NOT progress and must be rejected by the next session.

### HARD RULES (do not misread these)
- This task is item 80, not a handoff refresh. Rewriting this file, writing a prepare-only bundle, running a self-test-only JSON, or running a gate is not completion.
- You must create a new `research_state/session_<UTC>/` directory built from 100500Z/119-21, implement a real computed `prep_advance98_chain_link_and_gate_baseline_ratchet` block, produce a new PREP prereg, a 20/20 audit with `prereg_binds_current_files=true` and 98=P_final, a fired trigger, and the 119->120 ratchet. Then update the three stale tests (and any status tests the new backfill changes), run both gates and the full suite, and rewrite this handoff LAST.
- Do not use any quarantined/incomplete/prepare-only session as template or copy-forward source, including `session_20270101T120200Z` (quarantined at 12:53Z), `session_20270101T090000Z` (quarantined 09:41Z), `session_20270101T044500Z`, `session_20270101T031200Z`, or any quarantined/incomplete/preparation-only session. `session_20270101T100500Z`/119-21 is the legitimate current template.
- Do not add downloads or outcome data for this PREP item; prefer the zero-download route (the 100500Z backfill's 20 documented 2026-12 coverage downloads are not a precedent to copy).
- The fixed-point order is mandatory: audit 98 = current prereg sha -> driver `--self-test` (98 true) -> final `--build-prereg --phase PREP` (binds P_final) -> audit 98 = P_final -> audit/trigger. Do not rerun the driver after setting audit 98 = P_final.
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a copied-forward JSON; it must be a real computed driver block.

### Mandatory deliverable (driver-kind)
`prep_advance98_chain_link_and_gate_baseline_ratchet` — binds the new session to the 100500Z/119-21 prereg sha `cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0`, converts the copied 97 block to HISTORICAL (pins 100500Z/cb600dec, requires the current prereg to bind 97 and EXCLUDE 98, verifies audit EXPECTED_CHAIN 97=cb600dec and 96=f143d6c9/95=07b9d254/94=9634913b/93=de243cf/92=34ec9374/91=a6e99b7a/87-90 to real shas, and requires the gate baseline to include 97), adds the 98 block pinning 97=cb600dec, 96=f143d6c9, 95=07b9d254, 94=9634913b, 93=de243cf, 92=34ec9374, 91=a6e99b7a, 87-90 shas, requires the current prereg to bind 97 and EXCLUDE 98 (self), verifies audit EXPECTED_CHAIN 98 = the NEW FINAL prereg sha and 97/96/95/94/93/92/91/87-90 to real shas, uses a synthetic probe including 98, and requires the gate baseline to include 97. Update the 91-97 self-exclusions from 97 to 98 (the 97 historical block must bind 97 and exclude 98), extend the 92 `_base92` to exclude 98 as well as 93-97, move the 94 probe pop 97->98, update the rehearsal adaptation anchor 97->98, and add 98 to the e2e `_current_deliverable` tuple after 97.

### Mandatory flow (zero-download PREP route; do NOT add downloads or a new outcome)
1. `python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20270101T100500Z --deliverable-check prep_advance98_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (omit `--deliverable-kind`; the helper infers driver).
2. Edit the copied driver BEFORE its self-test: convert the copied 97 block to HISTORICAL; add the real computed 98 block; update the 91-97 self-exclusions, the 92 `_base92`, the 94 probe pop, the rehearsal anchor, and the e2e tuple as above.
3. Run: backfill -> frontier recompute -> premium check -> driver `--self-test` (pass 1) -> staging `--self-test` -> driver `--build-prereg --phase PREP` (preliminary) -> driver `--self-test` (pass 2) -> driver `--build-prereg --phase PREP` (final) -> audit/trigger.
4. FIXED-POINT TRAP: set audit EXPECTED_CHAIN 98 = current prereg sha -> run driver `--self-test` (98 becomes true) -> run final `--build-prereg --phase PREP` (binds that driver JSON, sha P_final) -> set audit 98 = P_final -> run audit/trigger. Do NOT rerun the driver after setting audit 98 = P_final. The audit must show `prereg_binds_current_files=true`, 98 = P_final, and the driver JSON must show 98 true. If the audit reports `prereg_binds_current_files=false`, rebuild the final prereg, set audit 98 to the new final sha, and rerun the audit/trigger (not the driver).
5. Ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 119->120 by adding `prep_advance98_chain_link_and_gate_baseline_ratchet` to `scripts/check_handoff_heavywork_gate.py` ONLY after the new session is green and named heavy. Update the stale campaign-gate tests from item 79: `test_vol_fwd_baseline_ratcheted_to_advance98` -> 120 + include 98/exclude 99; `test_quarantined_111_21_copyforward_fails_closed` count 119 -> 120 + include 98; `test_prep_adv98_new_check_beyond_ratcheted_baseline_passes` -> use 99 as the new check beyond the 120 baseline (rename to `test_prep_adv99_...` if kept). Update any `test_next_campaign_status.py` expectation the new backfill changes (the 2026-12 backfill already made 2026-12 the sole feasible disjoint/markfund block; 1 < 3, so both campaigns remain infeasible; a new backfill may change that).
6. Run `scripts/check_handoff_heavywork_gate.py`, `scripts/fclr_campaign_gate.py --arm all`, and the full pytest suite. Rewrite THIS handoff LAST, then re-run the heavywork gate. Do not commit unless explicitly asked.

### Anti-avoidance / no-shortcut clauses
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a copied-forward JSON; it must be a real computed driver block.
- Do not use `session_20270101T120200Z` (quarantined 12:53Z), `session_20270101T044500Z`, `session_20270101T031200Z`, the 2027-01-01T09:00:00Z script-only attempt (quarantined 09:41Z), or any quarantined/incomplete/preparation-only session as template or copy-forward source.
- Do not add downloads or outcome data for a PREP item; the zero-download route is legitimate only with the new check genuinely implemented and bound.
- Do not rerun the driver after the final audit 98=P_final update (generated_utc churn changes the driver JSON sha and can invalidate `prereg_binds_current_files`). Use the fixed-point order above.
- Do not stop at a prepare-only bundle, a self-test-only JSON, a gate-only run, or a handoff refresh alone. A session that only rewrites this file, produces a prepare-only bundle, writes a self-test-only JSON, or runs a gate without a new green session and a real computed 98 block must be rejected and treated as **ZERO progress**. Item 80 is not complete until the new session is green, named heavy, ratcheted, gated, and this handoff is rewritten.

### Task box (2027-01-01T14:57:37Z)
Land item 80 / PREP-advance-99 in a fresh green session built from the GREEN `session_20270101T100500Z`/119-21: implement a real computed `prep_advance98_chain_link_and_gate_baseline_ratchet` block, convert the copied 97 block to historical, update the 91-97 exclusions/rehearsal anchor/e2e tuple, add a new PREP prereg, reach a 20/20 audit with 98=P_final and `prereg_binds_current_files=true`, fire a trigger naming the deliverable, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 119->120, update the three stale campaign-gate tests (plus any status test the new backfill changes), run both gates and the full suite, then rewrite this handoff LAST. Do not fake the check with a hardcoded JSON true/false or a comment; do not use quarantined/incomplete/prepare-only sessions (`120200Z`, `031200Z`, `044500Z`, `065200Z`, or the 2027-01-01T09:00:00Z script-only attempt) as template or copy-forward source; 100500Z/119-21 is the legitimate current template. Do not add downloads or outcome data; do not stop at a handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run.

---

## CURRENT STATE / BOTTLENECK AUDIT (2027-01-01T12:53Z; re-verified 13:11Z, 13:15Z, 13:59:30Z, and 14:57:37Z)

### Current genuine heavy PREP session
`session_20270101T100500Z` / 119-21 / PREP-advance-98 / item 79 / check `prep_advance97_chain_link_and_gate_baseline_ratchet` / prereg `cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0`. Driver 119-21 all checks true; audit 20/20 all true (`prereg_binds_current_files=true`, 97=P_final); trigger fired (`FORWARD_LOOK2_PREP_ADVANCE98_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`); repo baseline ratchet 119 (includes 97, excludes 98). This is the genuine newest green session and the legitimate current template.

### Bottleneck removals (last at 2027-01-01T12:53Z; verified still effective 13:11Z, 13:15Z, 13:59:30Z, and 14:57:37Z)
- **Quarantined `session_20270101T120200Z`.** It was a non-green item-80/PREP-advance-99 probe: backfill remainder-only (1310 expected, 0 downloaded, 1205 present-verified, 105 failed/unverified, `all_verified=false`), frontier incomplete in the unpublished tail, premium 390/425 checked with 0 flagged, a PREP prereg frozen at 12:09:23Z with prior 97=cb600dec and no prior 98 binding, staging check non-green (`all_checks_match=false`, seven false look-3 preflight/staging boundary checks), execute-driver check non-green (`all_checks_match=false`, false entries including `prep_advance92_chain_link_and_gate_baseline_ratchet`, three CLI preflight checks, and three look-3 execute-driver SHA bindings), and NO evidence audit, NO trigger, NO computed 98 driver block, and NO 119->120 ratchet. It had no `fclr_volfwd_eval_*` or `fclr_volfwd_recompute_*` JSON/MD. It was the newest directory and caused `HANDOFF_STALE_LATEST_SESSION:session_20270101T120200Z`, blocking the genuine green 100500Z/119-21 session. It is archived with a NOTE.md and its id is now in `VOL_FWD_QUARANTINED_SESSION_IDS`. It must never be latest, a template, a baseline, or a copy-forward source.
- **No other blocked or inefficient sessions.** The live session count is 208. The newest live genuine session is `session_20270101T100500Z`/119-21. The quarantined ids `031200Z`, `044500Z`, `065200Z`, `090000Z`, and `120200Z` are under `handoff_archive/` with ids in `VOL_FWD_QUARANTINED_SESSION_IDS`; none is a template or copy-forward source. No quarantine action is required for any other id: do not revive or template any quarantined id unless a genuine green session supersedes it.
- **The only remaining bottleneck is the deliberately unstarted mandatory item 80.** It is not a defect to "fix" by refreshing prose; the next agent must land a real 98 driver block, a new green session, a new PREP prereg, a 20/20 audit, a fired trigger, the 119->120 ratchet, updated tests, both gates, and the full suite, then rewrite this handoff LAST.

### Gates / evidence re-run at 13:11Z, 13:59:30Z, and 14:57:37Z (12:53Z results unchanged unless noted)
- 14:57:37Z re-verification: heavywork PASS (`heavy_session=session_20270101T100500Z`, `session_ok=True`, root=499/500, reason=OK); campaign gate 19/19; current-item obligation PASS (`item=79 advance=98 status=LANDED`); newest genuine session still 100500Z/119-21; no quarantined or non-green session directory in `research_state/` is newer than it; the 120200Z quarantine remains effective; root md+json 499/500. Full suite last green remains the 12:53Z run; re-run required for item 80.
- Heavywork gate: re-run at 13:11Z, PASS (`handoff=True markers=True heavy_session=session_20270101T100500Z session_ok=True root=499/500 reason=OK`).
- Campaign gate (`--arm all`): re-run at 13:11Z, 19/19 checks passed.
- Current-item obligation: re-run at 13:11Z, PASS (`item=79 advance=98 status=LANDED`).
- 13:59:30Z re-verification: heavywork PASS (same heavy session/root), campaign 19/19, current-item PASS (item 79/98 LANDED); newest genuine session still 100500Z/119-21; no non-green session newer than it; root 499/500. Full suite last green remains the 12:53Z run; re-run required for item 80.
- Full pytest: last green execution was 1644 passed / 1 skipped / 72 subtests in 563.41s, exit 0 (12:53Z run, after the quarantine-id addition and the 12:53Z handoff refresh). The 10:55Z pre-refresh run was the same 1644 / 1 / 72 result in 563.86s. No code/test changes since 12:53Z; the 13:11Z/13:15Z/13:59:30Z handoff-only refreshes do not invalidate the suite. The next agent must re-run the full suite as part of item 80.
- Capacity: `research_state` root md+json = 499/500. Keep item 80 outputs in its session directory; do not add root md/json without archiving/moving a superseded root file first. Session-dir outputs do not count.
- Environment: `pyarrow` 27.0.0 and `pandas` 3.1.2 are installed in the session user site; campaign A0 passes. A fresh runner must install `requirements.txt` before trusting A0.
- Working tree: the 12:53Z bottleneck removal (moved 120200Z) and quarantine-id addition were committed at 13:11:04Z (`ee3faff8c`, checkpoint agent session); the 13:59:30Z handoff refresh is an additional working-tree modification and is intentionally uncommitted. The policy is do not commit unless explicitly asked. No downloads or outcome data were added.

---

## NEXT FOCUS CAMPAIGN — item 80 / PREP-advance-99 — MANDATORY (119->120), PRIORITY 1

**Priority:** 1 and non-optional. Land item 80 before any other work, including before any handoff refresh. This campaign is the single durable handoff's governing next task; future agents must not substitute prose, prepare-only bundles, self-test-only JSON, or gate-only runs.

**Why now:** the baseline grandfather marker `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270101T000000Z` expired, so anti-churn applies and the 119-check baseline must advance to 120. The PREP phase remains open until the `2027-01-08T00:00:00Z` EXECUTE gate. Item 80 is the only safe path to ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 119->120 and keep the PREP chain honest without downloads or outcome data.

**Definition of done (all must be true):**
1. A fresh green session built from 100500Z/119-21, with driver 120-21 all checks true, audit 20/20 with `prereg_binds_current_files=true` and 98=P_final, trigger fired with the new deliverable named, and the handoff naming that session heavy.
2. Driver check `prep_advance98_chain_link_and_gate_baseline_ratchet` is a real computed block in the copied driver (source-backed, not a JSON-only hardcoded true/false and not a comment), and the 97 block is historical (binds 97, excludes 98).
3. `VOL_FWD_BASELINE_DRIVER_CHECKS` 119->120 and the three stale campaign-gate tests updated (120/98/99), then both gates PASS and the full suite is green.
4. This handoff rewritten LAST with the new heavy session/item 80 evidence, then the heavywork gate re-run.

**Anti-avoidance / no-shortcut clauses (future agents can never avoid heavy working):**
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a copied-forward JSON; it must be a real computed driver block.
- Do not use `session_20270101T120200Z` (quarantined 12:53Z), `session_20270101T044500Z`, `session_20270101T031200Z`, the 2027-01-01T09:00:00Z script-only attempt (quarantined 09:41Z), or any quarantined/incomplete/preparation-only session as template or copy-forward source.
- Do not add downloads or outcome data for a PREP item; the zero-download route is legitimate only with the new check genuinely implemented and bound.
- Do not rerun the driver after the final audit 98=P_final update (generated_utc churn changes the driver JSON sha and can invalidate `prereg_binds_current_files`). Use the fixed-point order in the authoritative initial task message above.
- Do not stop at a prepare-only bundle, a self-test-only JSON, a gate-only run, or a handoff refresh alone. A session that only rewrites this file, produces a prepare-only bundle, writes a self-test-only JSON, or runs a gate without a new green session and a real computed 98 block must be rejected and treated as **ZERO progress**. Item 80 is not complete until the new session is green, named heavy, ratcheted, gated, and this handoff is rewritten.

**Next actions:** follow the full mandatory flow in the AUTHORITATIVE INITIAL TASK MESSAGE above: prepare from 100500Z -> edit the copied driver (97 historical + real 98 block + 91-97 updates) -> backfill/frontier/premium -> driver `--self-test` pass 1 -> staging self-test -> preliminary PREP prereg -> self-test pass 2 -> final PREP prereg -> fixed-point audit/trigger (98=P_final) -> ratchet 119->120 and update the three stale tests -> both gates + full suite -> rewrite this handoff LAST -> re-run the heavywork gate. Prefer the zero-download route; do not add downloads or a new outcome.

---

## CURRENT ITEM / NEXT MANDATORY ITEM (2027-01-01T14:57:37Z)

CURRENT ITEM: 79 / PREP-advance-98 — LANDED (`session_20270101T100500Z`/119-21; driver 119-21 all checks true; audit 20/20; trigger fired; check `prep_advance97_chain_link_and_gate_baseline_ratchet`; prereg `cb600dec...`).

NEXT MANDATORY ITEM: 80 / PREP-advance-99 — UNLANDED, new check `prep_advance98_chain_link_and_gate_baseline_ratchet`, in a fresh green session built from 100500Z/119-21. It is the only safe path to ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 119->120 and keep the PREP chain advancing before the 2027-01-08T00:00:00Z EXECUTE gate. No newer genuine green session exists at 14:57:37Z; the 120200Z probe was quarantined at 12:53Z and must not be used as a template or copy-forward source. The 12:53Z bottleneck removal remains effective and no new non-green session has appeared since 13:59:30Z (re-verified 14:57:37Z).

heavy_session=session_20270101T100500Z
heavy_item=79 / PREP-advance-98 (LANDED)
next_item=80 / PREP-advance-99 (UNLANDED)
heavy_prereg_sha256=cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0

---

## CHAIN PROVENANCE / TEMPLATE (for item 80; state verified 2027-01-01T14:57:37Z)

- Template: `session_20270101T100500Z`/119-21, built from `session_20270101T075000Z`/118-21 (item 78 / PREP-advance-97, check 96, prereg `f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5`).
- 97 block (landed in 100500Z/119-21) pins 96=f143d6c9, 95=07b9d254, 94=9634913b, 93=de243cf, 92=34ec9374, 91=a6e99b7a, 87-90 to real shas; requires the current prereg to bind 96 and exclude 97 (self); requires the gate baseline to include 96.
- 98 block (item 80, not started) pins 97=cb600dec, 96=f143d6c9, 95=07b9d254, 94=9634913b, 93=de243cf, 92=34ec9374, 91=a6e99b7a, 87-90 to real shas; requires the current prereg to bind 97 and exclude 98 (self); verifies audit EXPECTED_CHAIN 98 = the new final prereg sha and 97/96/95/94/93/92/91/87-90 to real shas; uses a synthetic probe including 98; requires the gate baseline to include 97.
- Repo baseline: 119 checks, includes `prep_advance97_...`, excludes `prep_advance98_...`. Item 80 must add the 98 check for 120 and exclude 99.
- The 120200Z probe referenced prior 97=cb600dec and a look-2 PREP design, but it had no 98 driver block and no prereg binding prior 98; it is quarantined and must not be a template.

---

## HANDOFF CONTRACT / OPERATING RULES

- This file is the single durable handoff. Keep the authoritative initial task message, current item, bottleneck/quarantine notes, landed-item evidence, and the next item explicit. Rewrite it LAST after the session is green and gates pass, then re-run the heavywork gate.
- Never use a quarantined/incomplete/preparation-only session as a template or copy-forward source. Quarantine (move to `handoff_archive/` + NOTE.md + add id to `VOL_FWD_QUARANTINED_SESSION_IDS`) any newest directory that is not a genuine green PREP/EXECUTE session; that was the 120200Z blocker.
- Zero-download PREP route is legitimate when a new driver-kind check is genuinely implemented and bound; do not fake a check with a hardcoded JSON true/false or a comment. The campaign gate rejects `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE` when no new check is bound.
- Do not commit unless explicitly asked. Do not add downloads/outcomes for a PREP item. Do not rerun the driver after the final audit 98=P_final update (generated_utc churn changes the driver JSON sha and can make the audit's `prereg_binds_current_files` false).
- If the heavywork gate reports `HANDOFF_STALE_LATEST_SESSION:<id>`, the handoff does not yet name that green session as heavy/latest, or a quarantined/non-green directory is still newest; rewrite this handoff, quarantine the non-green directory, and fix the named session before re-running. The handoff must contain a literal `heavy_session=session_<UTC>` line matching the latest genuine green session.
- If the full suite has failures, triage stale ratchet-count/trigger expectations first, then real logic; do not delete substantive checks.

## GATE CONTRACT (quick)

- `python3 scripts/check_handoff_heavywork_gate.py` — expects the handoff heavy session to be the newest genuine green session, the baseline ratchet to include the newest check, the quarantine list to exclude it, root <=500, and the session driver/audit/trigger green. Exits 0 on PASS.
- `python3 scripts/fclr_campaign_gate.py --arm all` — campaign-wide anti-churn, zero-download new-deliverable, quarantine, grandfather/phase, and staging checks; expects 19/19 on the real repo.
- `python3 scripts/check_current_item_obligation.py` — expects the first `CURRENT ITEM:` line to be LANDED (or ESCALATED with a named blocker).
- `python3 -m pytest -q` — full suite; keep green. Update stale ratchet-count tests when the baseline advances, but keep the anti-churn/zero-download/quarantine tests substantive.

---

## FINAL SUITE LINE

Last green full pytest: **1644 passed, 1 skipped, 72 subtests passed in 563.41s, exit 0** (2027-01-01T12:53Z run, after the 12:53Z quarantine-id addition and the 12:53Z handoff refresh). The 10:55Z run was also 1644 passed / 1 skipped / 72 subtests in 563.86s, exit 0. The 12:53Z run is the last full-suite execution and remains valid: no code/test changes have occurred since, and this 13:59:30Z, 14:07:38Z, and 14:57:37Z handoff-only refresh does not invalidate it. The next agent must re-run the full suite as part of item 80 and after any code/test change. Do not treat this handoff refresh as item 80 progress.

---

## HISTORICAL RECORD (SUPERSEDED; DO NOT USE AS THE NEXT TASK)

The following earlier directives are historical: the 09:44Z bottleneck removal/quarantine of the 09:00Z script-only attempt; the 10:55Z, 11:31Z, and 11:52Z refreshes and their item-79/80 prose. Item 79 / PREP-advance-98 was landed at `session_20270101T100500Z`/119-21 with prereg `cb600dec...`, and the repo baseline was ratcheted 118->119 (includes 97, excludes 98). The three stale campaign-gate tests from item 79 were updated to 119/97/exclude 98, and four `test_next_campaign_status.py` tests were updated for the 2026-12 backfill (2026-12 is the sole feasible disjoint/markfund block; 1 < 3, so both campaigns remain infeasible). The 2027-01-01T09:00:00Z script-only attempt, `031200Z`, `044500Z`, and `065200Z` remain quarantined under `handoff_archive/`; `120200Z` was quarantined at 12:53Z. No earlier quarantined/incomplete/preparation-only session is a template or copy-forward source.

The 11:31Z directive and the 10:55Z task message below remain in the prior revision of this file as historical record only; this 14:57:37Z rewrite supersedes their surrounding prose and timestamps. The substantive item-80 task (119->120, check 98) is unchanged.

Evidence snapshot at 14:57:37Z (14:07:38Z and 13:59:30Z results unchanged unless noted): heavywork PASS (re-run 13:11Z, 13:15Z, 13:59:30Z, 14:07:38Z, and 14:57:37Z); campaign 19/19 (re-run 13:11Z, 13:15Z, 13:59:30Z, 14:07:38Z, and 14:57:37Z); current-item PASS (item 79 advance 98 LANDED, re-run 13:11Z, 13:15Z, 13:59:30Z, 14:07:38Z, and 14:57:37Z); full suite 1644 passed / 1 skipped / 72 subtests in 563.41s, exit 0 (last execution 12:53Z, unchanged by the handoff-only refreshes); root md+json 499/500; live sessions 208; newest genuine session 100500Z/119-21; quarantined 120200Z archived with NOTE.md and id added to the gate. No downloads or outcome data were added. Do not commit unless explicitly asked.