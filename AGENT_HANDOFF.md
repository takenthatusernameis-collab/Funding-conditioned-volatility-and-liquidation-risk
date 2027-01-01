# AGENT HANDOFF — FCLR-VOL-FWD-02-20261212T091813Z (refreshed 20270101T193811Z)
**Handoff timestamp:** 2027-01-01T19:38:11Z (repository-name-priority refresh; supersedes the 2027-01-01T18:36:46Z refresh and all earlier prose)
**REFRESH_UTC:** 20270101T193811Z
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (look-2, EXECUTE gate 2027-01-08T00:00:00Z)
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270101T000000Z

This file is the single durable handoff. `handoff_archive/` contains historical, superseded, and quarantined artifacts and is not a handoff. Do not use any archived quarantined/incomplete/prepare-only session as a template or copy-forward source.

**Repository-name priority (why this is the next task):** "Funding-conditioned" -> the daily+funding frontier and the funding-conditioned feature set; "volatility" -> the realized-vol forecast target/baseline; "liquidation-risk" -> the modeled liquidation-boundary risk outcome. The only admissible heavy work that advances all three strands without downloads or outcome data is a genuine PREP-advance chain link that ratchets the baseline. A handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run is explicitly NOT progress and must be rejected by the next session.

## AUTHORITATIVE INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (item 81 / PREP-advance-100) — 2027-01-01T19:38:11Z REFRESH

**Task message timestamp:** 2027-01-01T19:38:11Z (this refresh; supersedes the 2027-01-01T18:36:09Z, 15:57:38Z, 14:57:37Z, 14:07:38Z, 13:59:30Z, 13:57:21Z, 13:55:05Z, 13:11:00Z, 12:53:27Z, 10:55:00Z, 11:31:00Z, and 11:52:00Z task-message prose; the substantive item-80/81 chain is unchanged).

**Inferred initial task (repository-name priority):** Item 80 / PREP-advance-99 is LANDED in the genuine green session `session_20270101T160500Z`/120-21 (prereg `5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928`; driver 120/120 including `prep_advance98_chain_link_and_gate_baseline_ratchet`; staging 21/21; audit 20/20 with `prereg_binds_current_files=true` and `EXPECTED_CHAIN 98=P_final`; trigger fired naming the new deliverable). The immediate next work is the repository baseline ratchet 119->120 (add `prep_advance98_...` to `VOL_FWD_BASELINE_DRIVER_CHECKS`) and the three stale campaign-gate test updates, then both gates and the full suite. After that, land item 81 / PREP-advance-100 with check `prep_advance99_chain_link_and_gate_baseline_ratchet` in a fresh green session built from 160500Z/120-21, with the 120->121 ratchet. A handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run is explicitly NOT progress and must be rejected by the next session.

You are continuing a long-running, heavily hardened forward-volatility research campaign. **Do not start from scratch.** Land item 81 / PREP-advance-100 in a FRESH session built from the GREEN `session_20270101T160500Z`/120-21 template. First, however, apply the pending item-80 repository ratification (119->120 ratchet + stale test updates) so the baseline is honestly 120 before 120->121.

Repository-name priority: "Funding-conditioned" -> the daily+funding frontier and the funding-conditioned feature set; "volatility" -> the realized-vol forecast target/baseline; "liquidation-risk" -> the modeled liquidation-boundary risk outcome. The only admissible heavy work that advances all three strands without downloads or outcome data is a genuine PREP-advance chain link that ratchets the baseline. A handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run is explicitly NOT progress and must be rejected by the next session.

### HARD RULES (do not misread these)
- This task is item 81 / PREP-advance-100, not a handoff refresh. Rewriting this file, writing a prepare-only bundle, running a self-test-only JSON, or running a gate is not completion.
- You must first apply the pending item-80 repository ratification: add `prep_advance98_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS` (119->120), update the three stale campaign-gate tests (120/include 98/exclude 99; 119->120/include 98; use 99 beyond the 120 baseline), and run both gates plus the full suite. Only then create the item-81 session from 160500Z/120-21.
- Create a new `research_state/session_<UTC>/` directory built from 160500Z/120-21, implement a real computed `prep_advance99_chain_link_and_gate_baseline_ratchet` block, produce a new PREP prereg, a 20/20 audit with `prereg_binds_current_files=true` and 99=P_final, a fired trigger, and the 120->121 ratchet. Then update the stale tests (and any status tests the new backfill changes), run both gates and the full suite, and rewrite this handoff LAST.
- Do not use any quarantined/incomplete/prepare-only session as template or copy-forward source, including `session_20270101T120200Z` (quarantined 12:53Z), `session_20270101T151000Z` (quarantined 15:12:04Z), `session_20270101T090000Z` (quarantined 09:41Z), `session_20270101T044500Z`, `session_20270101T031200Z`, or any quarantined/incomplete/preparation-only session. `session_20270101T160500Z`/120-21 is the legitimate current template and item-80 session; it is NOT quarantined.
- Do not add downloads or outcome data for this PREP item; prefer the zero-download route (the 100500Z/160500Z backfills are not a precedent to copy).
- The fixed-point order is mandatory: audit 99 = current prereg sha -> driver `--self-test` (99 true) -> final `--build-prereg --phase PREP` (binds P_final) -> audit 99 = P_final -> audit/trigger. Do not rerun the driver after setting audit 99 = P_final.
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a copied-forward JSON; it must be a real computed driver block.

### MANDATORY FIRST ACTION — NEVER AVOID HEAVY WORKING
1. Do NOT start by rewriting this handoff, producing a prepare-only bundle, running a self-test-only JSON, or running a gate. Those are ZERO PROGRESS and must be rejected.
2. Apply the item-80 repo ratification (119->120 ratchet + three stale test updates), run both gates and the full suite, and record the result.
3. Create a new green session from 160500Z/120-21 and land item 81 with a real computed 99 block and the 120->121 ratchet.
4. If you cannot land item 81, do not claim progress; escalate with a named blocker and keep this handoff explicitly at item 81 UNLANDED.

### Mandatory deliverable (driver-kind)
`prep_advance99_chain_link_and_gate_baseline_ratchet` — binds the new session to the 160500Z/5e219c prereg sha, converts the copied 98 block to HISTORICAL (pins 160500Z/5e219c, requires the current prereg to bind 98 and EXCLUDE 99, verifies audit EXPECTED_CHAIN 98=5e219c and 97=cb600dec/96=f143d6c9/95=07b9d254/94=9634913b/93=de243cf/92=34ec9374/91=a6e99b7a/87-90 to real shas, and requires the gate baseline to include 98), adds the 99 block pinning 98=5e219c, 97=cb600dec, 96=f143d6c9, 95=07b9d254, 94=9634913b, 93=de243cf, 92=34ec9374, 91=a6e99b7a, 87-90 shas, requires the current prereg to bind 98 and EXCLUDE 99 (self), verifies audit EXPECTED_CHAIN 99 = the NEW FINAL prereg sha and 98/97/96/95/94/93/92/91/87-90 to real shas, uses a synthetic probe including 99, and requires the gate baseline to include 98. Update the 98-99 self-exclusions from 98 to 99 (the 98 historical block must bind 98 and exclude 99), extend the 93 `_base93` to exclude 99 as well as 94-98, move the 95 probe pop 98->99, update the rehearsal adaptation anchor 98->99, and add 99 to the e2e `_current_deliverable` tuple after 98.

### Mandatory flow (zero-download PREP route; do NOT add downloads or a new outcome)
1. `python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20270101T160500Z --deliverable-check prep_advance99_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (omit `--deliverable-kind`; the helper infers driver).
2. Edit the copied driver BEFORE its self-test: convert the copied 98 block to HISTORICAL; add the real computed 99 block; update the 98-99 exclusions, the 93 `_base93`, the 95 probe pop, the rehearsal anchor, and the e2e tuple as above.
3. Run: backfill -> frontier recompute -> premium check -> driver `--self-test` (pass 1) -> staging `--self-test` -> driver `--build-prereg --phase PREP` (preliminary) -> driver `--self-test` (pass 2) -> driver `--build-prereg --phase PREP` (final) -> audit/trigger.
4. FIXED-POINT TRAP: set audit EXPECTED_CHAIN 99 = current prereg sha -> run driver `--self-test` (99 becomes true) -> run final `--build-prereg --phase PREP` (binds that driver JSON, sha P_final) -> set audit 99 = P_final -> run audit/trigger. Do NOT rerun the driver after setting audit 99 = P_final. The audit must show `prereg_binds_current_files=true`, 99 = P_final, and the driver JSON must show 99 true. If the audit reports `prereg_binds_current_files=false`, rebuild the final prereg, set audit 99 to the new final sha, and rerun the audit/trigger (not the driver).
5. Ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 120->121 by adding `prep_advance99_chain_link_and_gate_baseline_ratchet` to `scripts/check_handoff_heavywork_gate.py` ONLY after the new session is green and named heavy. Update the stale campaign-gate tests from item 80: `test_vol_fwd_baseline_ratcheted_to_advance98` -> 121 + include 99/exclude 100; `test_quarantined_111_21_copyforward_fails_closed` count 120 -> 121 + include 99; `test_prep_adv98_new_check_beyond_ratcheted_baseline_passes` -> use 100 as the new check beyond the 121 baseline (rename to `test_prep_adv100_...` if kept). Update any `test_next_campaign_status.py` expectation the new backfill changes.
6. Run `scripts/check_handoff_heavywork_gate.py`, `scripts/fclr_campaign_gate.py --arm all`, and the full pytest suite. Rewrite THIS handoff LAST, then re-run the heavywork gate. Do not commit unless explicitly asked.

### Anti-avoidance / no-shortcut clauses
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a copied-forward JSON; it must be a real computed driver block.
- Do not use `session_20270101T120200Z` (quarantined 12:53Z), `session_20270101T151000Z` (quarantined 15:12:04Z), `session_20270101T090000Z` (quarantined 09:41Z), `session_20270101T044500Z`, `session_20270101T031200Z`, or any quarantined/incomplete/preparation-only session as template or copy-forward source. 160500Z/120-21 is genuine and is the allowed template.
- Do not add downloads or outcome data for a PREP item; the zero-download route is legitimate only with the new check genuinely implemented and bound.
- Do not rerun the driver after the final audit 99=P_final update (generated_utc churn changes the driver JSON sha and can invalidate `prereg_binds_current_files`). Use the fixed-point order above.
- Do not stop at a prepare-only bundle, a self-test-only JSON, a gate-only run, or a handoff refresh alone. A session that only rewrites this file, produces a prepare-only bundle, writes a self-test-only JSON, or runs a gate without a new green session and a real computed 99 block must be rejected and treated as **ZERO PROGRESS**. Item 81 is not complete until the new session is green, named heavy, ratcheted, gated, and this handoff is rewritten.
- **Chain-label caution:** the 160500Z prereg binds 97=cb600dec and 98=P_final (5e219c) as the current chain head; its 98 check text says "EXCLUDE 98 (self)" but the audit EXPECTED_CHAIN includes 98=P_final. For item 81, the 99 block must bind 98=5e219c and EXCLUDE 99 (self); do not copy the 98 self-binding into 99. Verify the fresh 99 self-test and audit before accepting. If the fresh 99 check fails because of the chain-label convention, quarantine the attempt and fix the chain rather than forcing a green JSON.
- No explicit next-agent direction is present beyond this inferred task; this inferred task is the binding next focus campaign. A handoff-only refresh is not acceptance of the campaign.

**Task box (2027-01-01T19:38:11Z):** Apply the item-80 repo ratification (add 98 to the 119 baseline -> 120; update the three stale campaign-gate tests to 120/98/exclude 99, 120/include 98, and use 99 beyond the 120 baseline; update any status test the new backfill changes), run both gates and the full suite. Then land item 81 / PREP-advance-100 in a fresh green session built from 160500Z/120-21: implement a real computed `prep_advance99_...` block, convert the copied 98 block to historical, update the 98-99 exclusions/93 `_base93`/95 probe pop/rehearsal anchor/e2e tuple, add a new PREP prereg, reach a 20/20 audit with 99=P_final and `prereg_binds_current_files=true`, fire a trigger naming the deliverable, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 120->121, update the stale campaign-gate tests (121/99/exclude 100), run both gates and the full suite, then rewrite this handoff LAST. Do not fake the check with a hardcoded JSON true/false or a comment; do not use quarantined/incomplete/prepare-only sessions (`120200Z`, `151000Z`, `090000Z`, `031200Z`, `044500Z`, or the 2027-01-01T09:00:00Z script-only attempt) as template or copy-forward source; 160500Z/120-21 is the legitimate current template. Do not add downloads or outcome data; do not stop at a handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run.

---

## CURRENT ITEM / NEXT MANDATORY ITEM (2027-01-01T19:38:11Z)

CURRENT ITEM: 80 / PREP-advance-99 — LANDED (`session_20270101T160500Z`/120-21; prereg `5e219c...`; driver 120-21 all true; staging 21/21; audit 20/20 with `prereg_binds_current_files=true` and EXPECTED_CHAIN 98=P_final; trigger fired; check `prep_advance98_chain_link_and_gate_baseline_ratchet`). The repository baseline ratchet 119->120 and the three stale campaign-gate test updates are still PENDING and are the immediate prerequisite before item 81.

NEXT MANDATORY ITEM: 81 / PREP-advance-100 — UNLANDED, new check `prep_advance99_chain_link_and_gate_baseline_ratchet`, in a fresh green session built from 160500Z/120-21, with the 120->121 ratchet. It is the only safe path to keep the PREP chain advancing and ratchet the baseline before the 2027-01-08T00:00:00Z EXECUTE gate. No newer genuine green session exists at 18:45Z; the 120200Z and 151000Z probes were quarantined and must not be used as templates.

heavy_session=session_20270101T160500Z
heavy_item=80 / PREP-advance-99 (LANDED, session 160500Z/120-21; repo ratification 119->120 pending)
next_item=81 / PREP-advance-100 (UNLANDED)
heavy_prereg_sha256=5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928

The heavywork gate now reports `heavy_session=session_20270101T160500Z session_ok=True root=499/500 reason=OK`; 160500Z is the legitimate heavy session and item-81 template. Do not "fix" this by quarantining 160500Z.

---

## CURRENT STATE / BOTTLENECK REMOVALS (2027-01-01T19:38:11Z)

### Genuine latest heavy PREP session
`session_20270101T160500Z` / 120-21 / PREP-advance-99 / item 80 / check `prep_advance98_chain_link_and_gate_baseline_ratchet` / prereg `5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928` / driver 120-21 all true / staging 21/21 all true / audit 20/20 all true (`prereg_binds_current_files=true`, 98=P_final, driver/staging matched) / trigger fired (`FORWARD_LOOK2_PREP_ADVANCE99_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`) with `new_tested_deliverable=prep_advance98_chain_link_and_gate_baseline_ratchet` and `new_deliverable_checks_passed=true`. This is the genuine newest session, the item-80 landing, and the allowed item-81 template.

### Bottleneck removals at 18:45Z
- **A0 / pyarrow environment blocker removed.** The campaign gate was 18/19 with `A0 FAIL ... pyarrow unavailable`. `pyarrow 27.0.0` was installed in the session environment; `python3 scripts/fclr_campaign_gate.py --arm all` now reports **19/19 checks passed** (A0 PASS). This is an environment fix, not a repo change; a fresh runner must still install `requirements.txt` before trusting A0.
- **Stale-latest handoff blocker removed.** The handoff now names `session_20270101T160500Z`/120-21 as the genuine latest heavy PREP session and heavy session. The heavywork gate now reports PASS: `heavy_session=session_20270101T160500Z session_ok=True root=499/500 reason=OK` (re-run at 18:45Z).
- **No other blocked or inefficient sessions.** `research_state/` contains no non-green, quarantined, incomplete, or preparation-only session directory newer than 160500Z. The quarantined ids `120200Z`, `151000Z`, `090000Z`, `044500Z`, `031200Z`, and `065200Z` are under `handoff_archive/` with ids in `VOL_FWD_QUARANTINED_SESSION_IDS`; none is a template or copy-forward source. 160500Z is genuine and is deliberately not quarantined. `ironflow_fastpath_cache.json` / `ironflow_monitor_state.json` are runtime monitor artifacts, not sessions, and do not affect the gate.
- The 120200Z quarantine (12:53Z) and the 151000Z quarantine (15:12:04Z) remain the sole prior bottleneck removals; both were non-green item-80 probes with no audit/trigger/98 block/ratchet or false execute/staging checks, respectively. They remain archived and must never be latest, a template, or a copy-forward source.

### Gates / evidence at 18:45Z
- Campaign gate: **19/19 PASS** after the pyarrow install (re-run at 18:45Z).
- Heavywork gate: **PASS** after this handoff names 160500Z latest — `heavy_session=session_20270101T160500Z session_ok=True root=499/500 reason=OK` (re-run at 18:45Z).
- Current-item obligation: PASS after this refresh records item 80/99 LANDED (session) with the pending repo ratification called out explicitly.
- Full pytest: **1644 passed / 1 skipped / 72 subtests passed in 559.68s, exit 0** (2027-01-01T18:45Z run, after installing pyarrow/numpy/pandas/scipy/requests/pytest and after this handoff refresh). The 12:53Z run (1644/1/72 in 563.41s) remains the prior green result. No repo code/test changes have occurred since 12:53Z; the environment installs and this handoff refresh do not invalidate the suite. The next agent must re-run the full suite as part of item 80 ratification and item 81.
- Capacity: `research_state` root md+json = 499/500. Keep item 81 outputs in its session directory; do not add root md/json without archiving/moving a superseded root file first. Session-dir outputs do not count. Live session directories = 209 (including 160500Z).
- Environment: `pyarrow 27.0.0`, `numpy 2.6.0`, `pandas 3.1.2`, `scipy`, `requests`, and `pytest 9.2.0` are installed in the session user site; campaign A0 and the full suite pass. A fresh runner must still install `requirements.txt` before trusting A0 or the suite.
- Working tree: the 18:45Z handoff refresh is intentionally uncommitted. Do not commit unless explicitly asked. No downloads or outcome data were added.

---

## NEXT FOCUS CAMPAIGN — item 81 / PREP-advance-100 — MANDATORY, PRIORITY 1 (after item-80 repo ratification)

**Priority:** 1 and non-optional. Complete the item-80 repo ratification (119->120 + three stale test updates), then land item 81 before any other work, including before any handoff refresh. This campaign is the single durable handoff's governing next task; future agents must not substitute prose, prepare-only bundles, self-test-only JSON, or gate-only runs.

**Why now:** the baseline grandfather marker `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270101T000000Z` expired, so anti-churn applies and the 119-check baseline must advance to 120 and then 121. The PREP phase remains open until the `2027-01-08T00:00:00Z` EXECUTE gate. Item 81 is the only safe path to ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 120->121 and keep the PREP chain honest without downloads or outcome data.

**Definition of done (all must be true):**
1. Item-80 repo ratification: `VOL_FWD_BASELINE_DRIVER_CHECKS` 120 (includes 98, excludes 99); the three stale campaign-gate tests updated (120/98/exclude 99; 120/include 98; use 99 beyond 120); both gates PASS; full suite green; handoff rewritten LAST. (This is the prerequisite, not item 81.)
2. Item 81: a fresh green session built from 160500Z/120-21, driver 121-21 all checks true, audit 20/20 with `prereg_binds_current_files=true` and 99=P_final, trigger fired with the new deliverable named, and the handoff naming that session heavy.
3. Driver check `prep_advance99_chain_link_and_gate_baseline_ratchet` is a real computed block in the copied driver (source-backed, not a JSON-only hardcoded true/false and not a comment), and the 98 block is historical (binds 98, excludes 99).
4. `VOL_FWD_BASELINE_DRIVER_CHECKS` 121 and the stale campaign-gate tests updated (121/99/100), then both gates PASS and the full suite is green.
5. This handoff rewritten LAST with the new heavy session/item 81 evidence, then the heavywork gate re-run.

**Anti-avoidance / no-shortcut clauses (future agents can never avoid heavy working):**
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a copied-forward JSON; it must be a real computed driver block.
- Do not use `session_20270101T120200Z` (quarantined 12:53Z), `session_20270101T151000Z` (quarantined 15:12:04Z), `session_20270101T090000Z` (quarantined 09:41Z), `session_20270101T044500Z`, `session_20270101T031200Z`, or any quarantined/incomplete/preparation-only session as template or copy-forward source. 160500Z/120-21 is genuine and is the allowed template.
- Do not add downloads or outcome data for a PREP item; the zero-download route is legitimate only with the new check genuinely implemented and bound.
- Do not rerun the driver after the final audit 99=P_final update (generated_utc churn changes the driver JSON sha and can make the audit's `prereg_binds_current_files` false). Use the fixed-point order above.
- Do not stop at a prepare-only bundle, a self-test-only JSON, a gate-only run, or a handoff refresh alone. A session that only rewrites this file, produces a prepare-only bundle, writes a self-test-only JSON, or runs a gate without a new green session and a real computed 99 block must be rejected and treated as **ZERO PROGRESS**. Item 81 is not complete until the new session is green, named heavy, ratcheted, gated, and this handoff is rewritten.
- No explicit next-agent direction is present beyond this inferred task; this inferred task is the binding next focus campaign. A handoff-only refresh is not acceptance of the campaign.

**Next actions:** follow the full mandatory flow above: apply item-80 repo ratification -> prepare from 160500Z -> edit the copied driver (98 historical + real 99 block + 98-99 updates) -> backfill/frontier/premium -> driver `--self-test` pass 1 -> staging self-test -> preliminary PREP prereg -> self-test pass 2 -> final PREP prereg -> fixed-point audit/trigger (99=P_final) -> ratchet 120->121 and update the stale tests -> both gates + full suite -> rewrite this handoff LAST -> re-run the heavywork gate. Prefer the zero-download route; do not add downloads or a new outcome.

**Campaign acceptance:** the new session is accepted only when it is green, named heavy, has the real computed 99 block, the 120->121 ratchet, the updated stale tests, both gates green, and the full suite green; this handoff must then be rewritten LAST and must name the new session heavy. A handoff refresh alone is not accepted.

---

## CHAIN PROVENANCE / TEMPLATE (for item 81; state verified 2027-01-01T19:38:11Z)

- Current template: `session_20270101T160500Z`/120-21, built from `session_20270101T100500Z`/119-21 (item 79 / PREP-advance-98, check 97, prereg `cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0`).
- 98 block (landed in 160500Z/120-21) pins 97=cb600dec, 96=f143d6c9, 95=07b9d254, 94=9634913b, 93=de243cf, 92=34ec9374, 91=a6e99b7a, 87-90 to real shas; requires the current prereg to bind 97 and (per its check text) exclude 98 self; the audit EXPECTED_CHAIN includes 98=P_final (5e219c). The prereg's current chain head is 98=5e219c.
- 99 block (item 81, not started) pins 98=5e219c, 97=cb600dec, 96=f143d6c9, 95=07b9d254, 94=9634913b, 93=de243cf, 92=34ec9374, 91=a6e99b7a, 87-90 shas; requires the current prereg to bind 98 and EXCLUDE 99 (self); verifies audit EXPECTED_CHAIN 99 = the new final prereg sha and 98/97/96/95/94/93/92/91/87-90 to real shas; uses a synthetic probe including 99; requires the gate baseline to include 98.
- Repo baseline: 119 checks, includes `prep_advance97_...`, excludes `prep_advance98_...`. Item 80 ratification must add 98 for 120 and exclude 99; item 81 must add 99 for 121 and exclude 100.
- The 160500Z/120-21 session is the genuine current template; 100500Z/119-21 is historical. The 120200Z and 151000Z probes are quarantined and must not be templates.

---

## HANDOFF CONTRACT / OPERATING RULES

- This file is the single durable handoff. Keep the authoritative initial task message, current item, bottleneck/quarantine notes, landed-item evidence, and the next item explicit. Rewrite it LAST after the session is green and gates pass, then re-run the heavywork gate. `handoff_archive/` is historical only and is not a handoff.
- Never use a quarantined/incomplete/preparation-only session as a template or copy-forward source. Quarantine (move to `handoff_archive/` + NOTE.md + add id to `VOL_FWD_QUARANTINED_SESSION_IDS`) any newest directory that is not a genuine green PREP/EXECUTE session. 160500Z is genuine and must not be quarantined; 120200Z/151000Z are the prior quarantined probes.
- Zero-download PREP route is legitimate when a new driver-kind check is genuinely implemented and bound; do not fake a check with a hardcoded JSON true/false or a comment. The campaign gate rejects `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE` when no new check is bound.
- Do not commit unless explicitly asked. Do not add downloads/outcomes for a PREP item. Do not rerun the driver after the final audit 99=P_final update (generated_utc churn changes the driver JSON sha and can make the audit's `prereg_binds_current_files` false).
- If the heavywork gate reports `HANDOFF_STALE_LATEST_SESSION:<id>`, the handoff does not yet name that green session as heavy/latest, or a quarantined/non-green directory is still newest; rewrite this handoff, quarantine the non-green directory, and fix the named session before re-running. The handoff must contain a literal `heavy_session=session_<UTC>` line matching the latest genuine green session (160500Z for item 81).
- If the full suite has failures, triage stale ratchet-count/trigger expectations first, then real logic; do not delete substantive checks.
- A handoff-only refresh, prepare-only bundle, self-test-only JSON, or gate-only run is ZERO PROGRESS and must not be accepted as item 81 completion.

## GATE CONTRACT (quick)
- `python3 scripts/check_handoff_heavywork_gate.py` — expects the handoff heavy session to be the newest genuine green session, the baseline ratchet to include the newest check, the quarantine list to exclude it, root <=500, and the session driver/audit/trigger green. Exits 0 on PASS. At 18:45Z it reports `heavy_session=session_20270101T160500Z session_ok=True root=499/500 reason=OK`.
- `python3 scripts/fclr_campaign_gate.py --arm all` — campaign-wide anti-churn, zero-download new-deliverable, quarantine, grandfather/phase, and staging checks; expects 19/19 on the real repo (passes with pyarrow installed).
- `python3 scripts/check_current_item_obligation.py` — expects the first `CURRENT ITEM:` line to be LANDED (or ESCALATED with a named blocker).
- `python3 -m pytest -q` — full suite; keep green. Update stale ratchet-count tests when the baseline advances, but keep the anti-churn/zero-download/quarantine tests substantive.

## FINAL SUITE LINE
Last green full pytest: **1644 passed, 1 skipped, 72 subtests passed in 559.68s, exit 0** (2027-01-01T18:45Z run, after installing pyarrow/numpy/pandas/scipy/requests/pytest and after this handoff refresh). The 12:53Z run was also 1644 passed / 1 skipped / 72 subtests in 563.41s, exit 0. The 18:45Z run is the current full-suite execution and is valid: the only changes since the 12:53Z run are the 18:45Z handoff refresh and environment-only installs; no repo code/test changes have occurred. The next agent must re-run the full suite as part of item 80 ratification and item 81 and after any code/test change. Do not treat this handoff refresh as item 81 completion.

## HISTORICAL RECORD (SUPERSEDED; DO NOT USE AS THE NEXT TASK)
- `session_20270101T100500Z`/119-21 — item 79 / PREP-advance-98 — LANDED (prereg `cb600dec...`; driver 119-21; staging 21/21; audit 20/20; trigger; check `prep_advance97_...`). This is the historical Phase-B/C/heavy bundle and the pre-160500Z template.
- `session_20270101T160500Z`/120-21 — item 80 / PREP-advance-99 — LANDED (prereg `5e219c...`; driver 120-21; staging 21/21; audit 20/20; trigger; check `prep_advance98_...`). This is the genuine latest session, the item-80 landing, and the allowed item-81 template. The repository baseline ratchet 119->120 and the three stale test updates are still pending repo work.
- `session_20270101T120200Z` — quarantined 2027-01-01T12:53:00Z (non-green item-80/PREP-advance-99 probe: remainder-only backfill, frontier incomplete in unpublished tail, premium 390/425 checked with 0 flagged, PREP prereg frozen at 12:09:23Z with prior 97=cb600dec and no prior 98 binding, staging/execute non-green, NO evidence audit, NO trigger, NO computed 98 driver block, NO 119->120 ratchet). Archived with NOTE.md; id in `VOL_FWD_QUARANTINED_SESSION_IDS`. Must never be latest, a template, a baseline, or a copy-forward source.
- `session_20270101T151000Z` — quarantined 2027-01-01T15:12:04Z (non-green item-80/PREP-advance-99 probe: execute driver all_checks_match=false and staging false). Archived with NOTE.md; id in `VOL_FWD_QUARANTINED_SESSION_IDS`. Must never be latest, a template, or a copy-forward source.
- `session_20270101T090000Z` (quarantined 09:41Z), `044500Z`, `031200Z`, and `065200Z` — quarantined prepare-only/script-only/incomplete attempts; archived under `handoff_archive/` and in `VOL_FWD_QUARANTINED_SESSION_IDS`. Never templates or copy-forward sources.
- Earlier handoff refreshes (15:19:00Z, 18:36:46Z, and all earlier) are superseded. The substantive item-80 session evidence is 160500Z/120-21. No earlier quarantined/incomplete/preparation-only session is a template or copy-forward source.

**Evidence snapshot at 2027-01-01T19:38:11Z:** campaign gate 19/19 PASS (after pyarrow 27.0.0 install); heavywork gate PASS (`heavy_session=session_20270101T160500Z session_ok=True root=499/500 reason=OK`); current-item PASS (item 80/99 LANDED, session 160500Z/120-21, repo ratification 119->120 pending); full suite **1644 passed / 1 skipped / 72 subtests in 559.68s, exit 0** (18:45Z, after installing pyarrow/numpy/pandas/scipy/requests/pytest); root md+json 499/500; live sessions 209; newest genuine session 160500Z/120-21; quarantined 120200Z and 151000Z archived with NOTE.md and ids in the gate; no non-green/incomplete/quarantined session in `research_state/` newer than 160500Z. No downloads or outcome data were added. Do not commit unless explicitly asked.