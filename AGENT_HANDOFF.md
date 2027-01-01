# AGENT HANDOFF — FCLR-VOL-FWD-02-20261212T091813Z

**Handoff timestamp:** 2027-01-01T06:47:00Z
**REFRESH_UTC:** 20270101T064700Z
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (look-2, EXECUTE gate 2027-01-08T00:00:00Z)
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270101T000000Z
**Current heavy PREP session:** `session_20270101T045000Z` / 117-21 / PREP-advance-96 / item 77 / driver all_checks_match=true, audit 20/20, trigger fired, deliverable `prep_advance95_chain_link_and_gate_baseline_ratchet`
**Prior heavy session:** `session_20270101T040308Z` / 116-21 / PREP-advance-95 / item 76 (historical baseline 94, prereg sha `9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e`)
**Next mandatory work:** item 78 / PREP-advance-97, new check `prep_advance96_chain_link_and_gate_baseline_ratchet` — NOT STARTED and BLOCKING.

**Task box (2027-01-01T06:47Z):** Land item 78 in a fresh green session built from 045000Z/117-21: implement a real computed 96 driver block, convert the copied 95 block to historical, update the 90-95 exclusions/rehearsal anchor/e2e tuple, add a new PREP prereg, reach a 20/20 audit with 96=P_final and `prereg_binds_current_files=true`, fire a trigger naming the deliverable, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 117->118, update the three stale tests, run both gates and the full suite, then rewrite this handoff LAST. Do not fake the check with a hardcoded JSON true/false or a comment; do not use quarantined/incomplete/prepare-only sessions; do not add downloads or outcome data; do not stop at a handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run.

CURRENT ITEM: 77 / PREP-advance-96 — LANDED (session_20270101T045000Z/117-21; driver 117-21 all true; audit 20/20; trigger fired; check prep_advance95_chain_link_and_gate_baseline_ratchet). Next item 78 / PREP-advance-97 is UNLANDED and is the mandatory next task.

heavy_session=session_20270101T045000Z
heavy_item=77 / PREP-advance-96
heavy_prereg_sha256=07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa

**START HERE — 2027-01-01T06:47Z refresh:**
- Current genuine heavy session: `session_20270101T045000Z`/117-21 (item 77 / PREP-advance-96, check 95, prereg `07b9d254...`, audit 20/20, trigger fired). Gates re-run at 2027-01-01T06:47Z: heavywork PASS, campaign 19/19, current-item obligation PASS (`item=77 advance=96 status=LANDED`); full suite 1644 passed / 1 skipped / 72 subtests (397.61s, exit 0, last run 06:42Z; this refresh is prose-only).
- Mandatory next work: item 78 / PREP-advance-97 with new check `prep_advance96_chain_link_and_gate_baseline_ratchet`, in a FRESH session built from 045000Z/117-21. It is NOT STARTED and is BLOCKING: the baseline grandfather expired 2027-01-01T00:00:00Z and `VOL_FWD_BASELINE_DRIVER_CHECKS` must ratchet 117->118 only after a new green session is named heavy.
- A handoff refresh, a prepare-only bundle, a self-test-only JSON, or a gate-only run is NOT progress. The session must land a real new driver-kind check, a new green session, a new PREP prereg, a 20/20 audit, a fired trigger, the 117->118 ratchet, updated stale tests, both gates, and a full-suite run. See the authoritative INITIAL TASK MESSAGE below.
- No sessions are blocked or inefficient: `session_20270101T031200Z` and `session_20270101T044500Z` are quarantined and archived under `handoff_archive/`; the only newest genuine session is 045000Z. `pyarrow` is installed (27.0.0) and A0 passes. Capacity note: `research_state` root md+json is 499/500 — keep new root outputs minimal or archive/move a superseded root file first; session-dir outputs do not count.
- This 06:47Z refresh does not perform item 78. It replaces the 06:44Z refresh, re-verifies that no new session or environment blocker exists, and records that item 78 is the next mandatory heavy task. A handoff refresh, prepare-only bundle, self-test-only JSON, or gate-only run alone is NOT progress.

---

## NEXT FOCUS CAMPAIGN — item 78 / PREP-advance-97 (MANDATORY, BLOCKING)

**Priority:** 1 — the next agent must land this before any other work.
**Why now:** the baseline grandfather marker `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270101T000000Z` has expired (current UTC 2027-01-01T06:47Z), so anti-churn applies to the baseline and the 117-check baseline must advance. The PREP phase remains open until the 2027-01-08T00:00:00Z EXECUTE gate. Item 78 is the only safe path to ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 117->118 and keep the PREP chain advancing without downloads or outcome data.

**Priority rationale (repository name):** the repository is a funding-conditioned volatility and liquidation-risk study. The look-2 EXECUTE forward test — the first out-of-sample test that can answer whether funding/realized-vol/price features improve volatility or modeled-liquidation-risk forecasts — is gated behind the 2027-01-08 EXECUTE gate and a complete daily+funding frontier. Until then, the only admissible heavy work is a genuine PREP-advance chain link; a prose refresh, a prepare-only bundle, or a gate-only run would let the next agent avoid the science. Item 78 is therefore the highest-priority admissible task: it ratchets the baseline, keeps the PREP chain honest, and preserves the path to the EXECUTE forward test without fabricating outcomes.

Repository-name mapping: "Funding-conditioned" -> the funding-conditioned feature set and the daily+funding frontier; "volatility" -> the realized-vol forecast target and baseline; "liquidation-risk" -> the modeled liquidation-boundary risk outcome. The PREP-advance chain is the admissible work that keeps those three strands ready for look 2; it must not be replaced by a narrative refresh.

**Definition of done (all must be true):**
1. A fresh green session built from 045000Z/117-21, with driver 118-21 all checks true, audit 20/20 with `prereg_binds_current_files=true` and 96=P_final, trigger fired with the new deliverable named, and the handoff naming that session heavy.
2. Driver check `prep_advance96_chain_link_and_gate_baseline_ratchet` is a real computed block in the copied driver (source-backed, not a JSON-only hardcoded true/false and not a comment), and the 95 block is historical (binds 95, excludes 96).
3. `VOL_FWD_BASELINE_DRIVER_CHECKS` 117->118 and the three stale campaign-gate tests updated (118/96/97), then both gates PASS and the full suite is green.
4. This handoff rewritten LAST with the new heavy session/item 78 evidence, then the heavywork gate re-run.

**Anti-avoidance / no-shortcut clauses:**
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a copied-forward JSON; it must be a real computed driver block.
- Do not use `session_20270101T044500Z` (prepare-only, quarantined), `session_20270101T031200Z` (prepare-only, quarantined), or any quarantined/incomplete/preparation-only session as template or copy-forward source.
- Do not add downloads or outcome data for a PREP item; the zero-download route is legitimate only with the new check genuinely implemented and bound.
- Do not rerun the driver after the final audit 96=P_final update (generated_utc churn changes the driver JSON sha and can invalidate `prereg_binds_current_files`). Use the fixed-point order in the initial task message below.
- Do not stop at a prepare-only bundle, a self-test-only JSON, a gate-only run, or a handoff refresh alone; item 78 is not complete until the new session is green, named heavy, ratcheted, gated, and the handoff is rewritten.

**Next actions:** see the INITIAL TASK MESSAGE below (authoritative, item 78).

**Evidence snapshot (2027-01-01T06:47Z, after item 77 and this refresh):**
- Heavywork gate: PASS (`heavy_session=session_20270101T045000Z`, `session_ok=True`, `root=499/500`), re-run at 06:47Z.
- Campaign gate (`--arm all`): 19/19 checks passed (re-run 06:47Z).
- Current-item obligation: PASS (`item=77 advance=96 status=LANDED`).
- Full pytest: 1644 passed, 1 skipped, 72 subtests passed in 397.61s, exit 0 (re-run 2027-01-01T06:42Z on the current tree, including the renamed ratchet tests and the 117/95 constant). This was the last code/test-affecting run; the handoff refresh is prose-only, but re-run after any further script/test edit.
- Working tree: this 06:47Z handoff refresh is modified but intentionally uncommitted; no other tracked changes (the fastpath cache was committed in HEAD `683a80680` at 2027-01-01T06:45:33Z, which includes the 06:44Z handoff). `research_state/session_20270101T044500Z/` was moved to `handoff_archive/quarantined_session_20270101T044500Z_..._20270101T054000Z/` (deletions + untracked archive) earlier; `session_20270101T031200Z` is likewise archived. No commit made for this refresh (policy: do not commit unless explicitly asked).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (item 78)

**Task message timestamp:** 2027-01-01T06:47:00Z

You are continuing a long-running, heavily hardened forward-volatility research
campaign. **Do not start from scratch.** Land item 78 / PREP-advance-97 in a
FRESH session built from the GREEN `session_20270101T045000Z`/117-21 template.

**HARD RULES (do not misread these):**
- This task is item 78, not a handoff refresh. Rewriting this file, writing a
  prepare-only bundle, running a self-test-only JSON, or running a gate is not
  completion.
- You must create a new `research_state/session_<UTC>/` directory built from
  045000Z/117-21, implement a real computed `prep_advance96_chain_link_and_gate_baseline_ratchet`
  block, produce a new PREP prereg, a 20/20 audit with
  `prereg_binds_current_files=true` and 96=P_final, a fired trigger, and the
  117->118 ratchet. Then update the three stale tests, run both gates and the
  full suite, and rewrite this handoff LAST.
- Do not use any quarantined/incomplete/prepare-only session as template or
  copy-forward source. Do not add downloads or outcome data for this PREP item.
- The fixed-point order is mandatory: audit 96 = current prereg sha -> driver
  `--self-test` (96 true) -> final `--build-prereg --phase PREP` (binds
  P_final) -> audit 96 = P_final -> audit/trigger. Do not rerun the driver after
  setting audit 96 = P_final.

Mandatory deliverable (driver-kind): `prep_advance96_chain_link_and_gate_baseline_ratchet`
— binds the new session to the 045000Z/117-21 prereg sha
`07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa`, converts
the copied 95 block to a historical 045000Z/117-21 binding, adds the 96 block,
updates the 90/91/92/93/94/95 self-exclusions from 95 to 96, updates the rehearsal
adaptation anchor 95->96 and adds 96 to the e2e `_current_deliverable` tuple,
and ratchets `VOL_FWD_BASELINE_DRIVER_CHECKS` 117->118 only after the new
session is green and named heavy.

Mandatory flow (zero-download PREP route; do NOT add downloads or a new outcome):
1. `python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20270101T045000Z --deliverable-check prep_advance96_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"`
   (omit `--deliverable-kind`; the helper infers driver. Do not use any
   quarantined/incomplete session as template.)
2. Edit the copied driver BEFORE its self-test:
   - Convert the copied `prep_advance95_...` block to HISTORICAL: pin
     `session_20270101T045000Z` and prereg sha `07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa`, require the
     current prereg to bind 95 = `07b9d254...` and EXCLUDE 96 (not 95), verify
     audit EXPECTED_CHAIN 95 = `07b9d254...` and 94=`9634913b...`,
     93=`de243cf...`, 92=`34ec9374...`, 91=`a6e99b7a...`, 87/88/89/90 to
     their real shas, and gate baseline includes 95.
   - Add a real computed `prep_advance96_...` block binding the NEW session,
     pinning 95=`07b9d254...`, 94=`9634913b...`, 93=`de243cf...`,
     92=`34ec9374...`, 91=`a6e99b7a...`, 87/88/89/90 shas; require current
     prereg bind 95=`07b9d254...` and EXCLUDE 96 (self); verify audit
     EXPECTED_CHAIN 96 = the NEW FINAL prereg sha and 95/94/93/92/91/87-90
     to real shas; synthetic probe including 96; gate baseline includes 95.
   - Update the copied 90/91/92/93/94/95 blocks' self-exclusion from 95 to 96
     (the 95 historical block must bind 95 and exclude 96).
   - Update the rehearsal `_adaptations` anchor from 95 to 96; add 96 to the e2e
     `_current_deliverable` tuple after 95.
3. Run: backfill -> frontier recompute -> premium check -> driver `--self-test`
   (pass 1) -> staging `--self-test` -> driver `--build-prereg --phase PREP`
   (preliminary) -> driver `--self-test` (pass 2) -> driver `--build-prereg
   --phase PREP` (final) -> audit/trigger.
4. FIXED-POINT TRAP (do not loop forever): the prereg binds the driver check
   JSON sha, and the driver JSON has a fresh `generated_utc` on every
   `--self-test`, so rebuilding after every self-test never converges. Correct
   final order: set audit EXPECTED_CHAIN 96 = current prereg sha -> run driver
   `--self-test` (96 becomes true) -> run final `--build-prereg --phase PREP`
   (binds that driver JSON, sha P_final) -> set audit 96 = P_final -> run
   audit/trigger. Do NOT rerun the driver after setting audit 96 = P_final.
   The audit must show `prereg_binds_current_files=true`, 96 = P_final, and the
   driver JSON must show 96 true. If the audit reports
   `prereg_binds_current_files=false`, rebuild the final prereg, set audit 96
   to the new final sha, and rerun the audit/trigger (not the driver).
5. Ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 117->118 by adding
   `prep_advance96_chain_link_and_gate_baseline_ratchet` to
   `scripts/check_handoff_heavywork_gate.py` ONLY after the new session is green
   and named heavy. Update the stale campaign-gate tests from item 77:
   `test_vol_fwd_baseline_ratcheted_to_advance96` -> 118 + include 96/exclude 97;
   `test_quarantined_111_21_copyforward_fails_closed` count 117 -> 118 + include 96;
   `test_prep_adv96_new_check_beyond_ratcheted_baseline_passes` -> use 97 as the
   new check beyond the 118 baseline.
6. Run `scripts/check_handoff_heavywork_gate.py`, `scripts/fclr_campaign_gate.py
   --arm all`, and the full pytest suite. Rewrite THIS handoff LAST, then re-run
   the heavywork gate. Do not commit unless explicitly asked.

**Anti-avoidance / no-shortcut clauses:**
- Do not fake the new check with a hardcoded JSON `true/false`, a comment, or a
  copied-forward JSON; it must be a real computed driver block.
- Do not use `session_20270101T044500Z` or `session_20270101T031200Z` or any
  quarantined/incomplete/preparation-only session as template or copy-forward
  source.
- Do not add downloads or outcome data for a PREP item; the zero-download route
  is legitimate only with the new check genuinely implemented and bound.
- Do not rerun the driver after the final audit 96=P_final update (generated_utc
  churn changes the driver JSON sha and can invalidate
  `prereg_binds_current_files`). Use the fixed-point order above.
- Do not stop at a prepare-only bundle, a self-test-only JSON, a gate-only run,
  or a handoff refresh alone; item 78 is not complete until the new session is
  green, named heavy, ratcheted, gated, and the handoff is rewritten.

---

## AUTHORITATIVE REFERENCES

- `AGENT_HANDOFF.md` (this file; single durable handoff)
- `scripts/check_handoff_heavywork_gate.py` (heavy session, baseline sets, quarantine list)
- `scripts/fclr_campaign_gate.py` (campaign-wide anti-churn / zero-download gate)
- `scripts/prepare_volfwd_session.py` (session preparer; rewrites audit/driver wiring, adds the new advance key, placeholder = template prereg sha)
- `research_state/session_20270101T045000Z/` (current heavy; prereg 07b9d254..., driver 117-21, audit 20/20, trigger fired)
- `research_state/session_20270101T040308Z/` (prior heavy 116-21; prereg 9634913b...)
- `handoff_archive/` (quarantined/incomplete attempts; never templates)

## BOTTLENECK REMOVALS / QUARANTINE (through 2027-01-01T06:47Z)

- 2027-01-01T04:52Z — item 77 landed at `session_20270101T045000Z`/117-21 with a real computed `prep_advance95_...` check, a zero-download remainder-only backfill (1185 sha-verified present, 125 failed/unverified remainder, 0 downloaded), a frontier that is incomplete only in the unpublished 2026-12-31..2027-01-07 tail (40 symbol-days; funding missing for 5 symbols in 2026-12), a 385/425 premium check with 0 flagged, a frozen PREP prereg sha `07b9d254...`, audit 20/20, and a fired trigger. This was the genuine heavy session; the stale handoff had not named it, which caused `HANDOFF_STALE_LATEST_SESSION:session_20270101T045000Z`.
- 2027-01-01T05:40Z — `session_20270101T044500Z` was a prepare-only / script-only attempt (8 generator `.py` files, no manifest/prereg/staging/evidence-audit/trigger JSON, no evidence and no trigger). It was superseded by 045000Z and is QUARANTINED to `handoff_archive/quarantined_session_20270101T044500Z_prepare_only_script_only_no_outputs_quarantined_20270101T054000Z` with a NOTE.md, and its id was added to `VOL_FWD_QUARANTINED_SESSION_IDS` in the heavywork gate. Do not resume, template, or copy-forward it.
- 2027-01-01T04:35Z — `pyarrow` was missing in the session environment, so the campaign gate reported `A0 FAIL ... pyarrow unavailable`. Installed `pyarrow==27.0.0` plus the remaining `requirements.txt` packages; the campaign gate now passes 19/19. `requirements.txt` already lists pyarrow; a fresh runner must install requirements before trusting A0. This was an environment bottleneck, not a repo defect.
- 2027-01-01T04:36Z — `session_20270101T031200Z` (prepare-only / incomplete, no evidence audit and no trigger) remains quarantined and archived. Do not resume, template, or copy-forward it. Its id is in `VOL_FWD_QUARANTINED_SESSION_IDS`.
- No other session is blocked: `session_20270101T045000Z`/117-21 is the genuine heavy session; `session_20270101T040308Z`/116-21, `session_20270101T021500Z`/115-21, and the older 002000Z/114-21, 183000Z/113-21, 161500Z/112-21 and 045000Z/111-21 are genuine historical/previous items. The 031200Z and 044500Z quarantines were the only newest-directory blockers and they are removed.
- After those removals and the item 77 ratchet (116->117, adding 95), the heavywork gate passes on 045000Z/117-21 once this handoff names it heavy and the final rewrite is done.
- 2027-01-01T06:38-06:47Z — re-verified no other blockers: no non-green or prepare-only session directory exists in `research_state/` newer than 045000Z; `session_20270101T031200Z` and `session_20270101T044500Z` are absent from the live root and present only under `handoff_archive/`; both ids remain in `VOL_FWD_QUARANTINED_SESSION_IDS`; `pyarrow` is installed 27.0.0 (campaign A0 PASS); heavywork, campaign, and current-item gates all PASS; full suite is green. The only remaining bottleneck is the unstarted mandatory item 78, which this refreshed handoff now forces.
- Capacity note: `research_state` root md+json = 499/500. Item 78 should write session-dir artifacts; if it must add root md/json, archive/move a superseded root file first so the count stays <=500.

## ITEM 76 — PREP-advance-95 / `prep_advance94_...` — LANDED (2027-01-01T04:13Z)

- Fresh session: `session_20270101T040308Z`, built from
  `session_20270101T021500Z`/115-21 (template prereg sha
  `de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06`).
- New check: `prep_advance94_chain_link_and_gate_baseline_ratchet` (driver kind),
  implemented as a real computed block in the copied driver. The copied 93 block
  was converted to historical (pins 021500Z/de243cf, current prereg binds 93
  and excludes 94, audit 93 = de243cf, gate baseline includes 93); the
  90/91/92 blocks' self-exclusions were updated 93->94; the rehearsal anchor
  93->94 and e2e tuple +94.
- Driver: 116 checks, `all_checks_match=true`, 94=true.
- Final PREP prereg: `fclr_volfwd_prereg_20270101T040308Z.json`,
  sha `9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e`
  (phase PREP, status FROZEN_PRE_OUTCOMES, binds 93=de243cf and excludes 94).
- Audit: 20/20 true, `prereg_binds_current_files=true`,
  prior_prep_advance_94 = 9634913b... = prereg sha.
- Trigger: fired, new deliverable
  `prep_advance94_chain_link_and_gate_baseline_ratchet`.
- Ratchet: `VOL_FWD_BASELINE_DRIVER_CHECKS` 115->116 (added 94 after 93).
  Stale campaign-gate tests were updated to the 116/94 ratchet.
- Full suite final: 1644 passed, 1 skipped, 72 subtests passed.
  Heavywork gate PASS (heavy_session=040308Z, session_ok=True, root=499/500);
  campaign gate 19/19.

## ITEM 77 — PREP-advance-96 / `prep_advance95_...` — LANDED (2027-01-01T04:52Z)

- Fresh session: `session_20270101T045000Z`, built from
  `session_20270101T040308Z`/116-21 (template prereg sha
  `9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e`).
- New check: `prep_advance95_chain_link_and_gate_baseline_ratchet` (driver kind),
  implemented as a real computed block in the copied driver. The copied 94 block
  was converted to historical (pins 040308Z/9634913b, current prereg binds 94
  and excludes 95, audit 94 = 9634913b, gate baseline includes 94); the
  90/91/92/93 blocks' self-exclusions were updated 94->95; the rehearsal anchor
  94->95 and e2e tuple +95. The new 95 block pins 94=9634913b, 93=de243cf,
  92=34ec9374, 91=a6e99b7a, 87/88/89/90 to their real shas, requires the
  current prereg to bind 94 and exclude 95 (self), verifies audit EXPECTED_CHAIN
  95 = 07b9d254... and 94/93/92/91/87-90 to real shas, and includes a synthetic
  probe with 95.
- Driver: 117 checks, `all_checks_match=true`, 95=true (generated 2027-01-01T04:52:26Z).
- Final PREP prereg: `fclr_volfwd_prereg_20270101T045000Z.json`,
  sha `07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa`
  (phase PREP, status FROZEN_PRE_OUTCOMES, binds 94=9634913b and excludes 95).
- Audit: 20/20 true, `prereg_binds_current_files=true`,
  prior_prep_advance_95 = 07b9d254... = prereg sha.
- Trigger: fired, `prep_verdict=PREP_ADVANCE96_COMPLETE_NO_OUTCOME_COMPUTED`,
  new deliverable `prep_advance95_chain_link_and_gate_baseline_ratchet`.
- Zero-download route: backfill manifest 1310 expected = 1185 present-verified
  + 125 failed/unverified remainder + 0 downloaded; frontier incomplete only in
  the unpublished 2026-12-31..2027-01-07 tail (40 symbol-days) with 5 missing
  2026-12 funding symbols; premium 385/425 checked, 0 flagged.
- Ratchet: `VOL_FWD_BASELINE_DRIVER_CHECKS` 116->117 (added 95 after 94).
  Stale campaign-gate tests were updated to the 117/95 ratchet
  (`test_vol_fwd_baseline_ratcheted_to_advance96`, the quarantined-copy-forward
  test count 117 + 95, and `test_prep_adv96_new_check_beyond_ratcheted_baseline_passes`
  using 96 as the next check beyond 117).
- Note: the 045000Z driver JSON was not re-run after the 116->117 constant
  ratchet (a rerun would change `generated_utc`/the driver JSON sha and
  invalidate its prereg/audit binding). The 95 check remains valid because it
  requires 94 in the baseline; the item 78 96 check requires 95 in the baseline.
- Full suite: 1644 passed, 1 skipped, 72 subtests passed in 389.85s on the
  refreshed tree (exit 0), including the renamed ratchet tests and the 117/95
  constant. Heavywork gate PASS after naming 045000Z heavy
  (heavy_session=session_20270101T045000Z, session_ok=True, root=499/500);
  campaign gate 19/19; current-item obligation PASS (item 77 / PREP-advance-96
  LANDED).

## NEXT ITEM 78 — PREP-advance-97 / `prep_advance96_...` — NOT STARTED (as of the 2027-01-01T06:47Z refresh)

See the INITIAL TASK MESSAGE above (and the NEXT FOCUS CAMPAIGN block at the
top). This 06:47Z handoff refresh (and the 06:44Z refresh before it) is NOT item 78 progress. Explicit next
actions: fresh session from 045000Z/117-21, implement the 96 block + 95-historical
conversion + 90-95 exclusion/anchor/e2e updates, run the fixed-point sequence,
ratchet 117->118 (mandatory because the baseline grandfather expired
2027-01-01T00:00:00Z), update the three stale tests to 118/96/97, run both gates
+ full suite, rewrite this handoff LAST.

After item 78, the PREP chain can continue with item 79 / PREP-advance-98
(check 97) and later PREP advances until the 2027-01-08T00:00:00Z EXECUTE gate;
the first EXECUTE forward look 2 is then run in ONE fresh session on/after the
gate via `fclr_volfwd_execute_driver` (deps preflight -> backfill remainder ->
frontier daily+funding complete -> premium 0-flagged over 425
(--repair-flagged if flagged, then re-check) -> driver --build-prereg EXECUTE
-> stage eval -> run eval -> driver recompute_pins -> stage+run recompute
all_checks_match=true -> audit+trigger+frontier+handoff). Do not treat the EXECUTE
gate as reachable before 2027-01-08T00:00:00Z.

## HANDOFF CONTRACT / OPERATING RULES

- This file is the single durable handoff. Keep the initial task message,
  authoritative references, bottleneck/quarantine notes, landed-item evidence,
  and the next item explicit. Rewrite it LAST after the session is green and
  gates pass, then re-run the heavywork gate.
- Never use a quarantined/incomplete/preparation-only session as a template or
  copy-forward source. Quarantine (move to `handoff_archive/` + NOTE.md + add
  id to `VOL_FWD_QUARANTINED_SESSION_IDS`) any newest directory that is not a
  genuine green PREP/EXECUTE session; that was the 031200Z and 044500Z blocker.
- Zero-download PREP route is legitimate when a new driver-kind check is genuinely
  implemented and bound; do not fake a check with a hardcoded JSON true/false or
  a comment. The campaign gate rejects `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`
  when no new check is bound.
- Do not commit unless explicitly asked. Do not add downloads/outcomes for a PREP
  item. Do not rerun the driver after the final audit 96/95 update (generated_utc
  churn changes the driver JSON sha and can make the audit's
  `prereg_binds_current_files` false).
- If the heavywork gate reports `HANDOFF_STALE_LATEST_SESSION:<id>`, the handoff
  does not yet name that green session as heavy/latest; rewrite this handoff (or
  fix the named session) before re-running. The handoff must contain a literal
  `heavy_session=session_<UTC>` line matching the latest genuine green session.
- If the full suite has failures, triage stale ratchet-count/trigger expectations
  first, then real logic; do not delete substantive checks.

## GATE CONTRACT (quick)

- `python3 scripts/check_handoff_heavywork_gate.py` — expects the handoff heavy
  session to be the newest genuine green session, the baseline ratchet to include
  the newest check, quarantine list to exclude it, root <=500, and the session
  driver/audit/trigger green. Exits 0 on PASS.
- `python3 scripts/fclr_campaign_gate.py --arm all` — campaign-wide anti-churn,
  zero-download new-deliverable, quarantine, grandfather/phase, and staging
  checks; expects 19/19 on the real repo.
- `python3 scripts/check_current_item_obligation.py` — expects the first
  `CURRENT ITEM:` line to be LANDED (or ESCALATED with a named blocker).
- `python3 -m pytest -q` — full suite; keep green. Update stale ratchet-count
  tests when the baseline advances, but keep the anti-churn/zero-download/
  quarantine tests substantive.

---

## FINAL SUITE LINE

Full pytest on the refreshed tree (after the 117/95 ratchet and handoff refresh):
1644 passed, 1 skipped, 72 subtests passed in 397.61s, exit 0
(2027-01-01T06:42Z re-run; the earlier 389.85s/05:46Z run was equivalent).
The renamed `test_vol_fwd_baseline_ratcheted_to_advance96`,
the quarantined-copy-forward count 117 + 95, and
`test_prep_adv96_new_check_beyond_ratcheted_baseline_passes` (using 96 beyond
the 117 baseline) all passed. This line is the final suite record before the
next agent treats the handoff as final.
The 2027-01-01T06:47Z handoff refresh is prose-only; no code, test, or script
changed after the 06:42Z suite run, so this line remains the final full-suite
record. The next agent must not treat this refresh as item 78 progress.