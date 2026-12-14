# AGENT HANDOFF — Funding-conditioned Volatility and Liquidation Risk
**Generated (UTC):** 2026-12-14T09:46:32Z
**Session context:** Handoff-refresh + bottleneck-removal session (no new `session_<UTC>/` dir created — by design: the gate binds the latest on-disk session, so a bare refresh dir would fail it; latest completed heavy session remains PREP-advance-9, `session_20261214T080559Z`). This refresh fixes a stale-instruction bottleneck found by auditing the helper on disk against the 09:01Z handoff: `scripts/prepare_volfwd_session.py` already mechanises the zero-download deliverable rewiring (`--deliverable-check` / `--deliverable-staging-check` + `--deliverable-description`, 10/10 tests), but the prior handoff still called the trigger rewrite "still manual" (§2A step 6a, §5 item 4) — hand-editing it would risk claiming a baseline check as this session's deliverable (anti-churn fail) or desyncing trigger/hardening/prose. The dry-runs below were re-verified live this session. WAIT remains abolished; the no-idle-exit focus campaign (§2C) is mandated. Prior handoff archived at `handoff_archive/AGENT_HANDOFF_20261214T090143Z.md`; the one before at `handoff_archive/AGENT_HANDOFF_20261214T084614Z.md`.

---

## 1. EXECUTIVE STATUS

| Dimension | Status |
|-----------|--------|
| **Confirmatory program** | **CONCLUDED** (no confirmatory evidence across 16+ experiments × 2 source families; all NOT_SUPPORTED) |
| **Rank-0 campaign** | **FCLR-VOL-FWD-02-20261212T091813Z** (sequential forward accrual, exploratory; look 1 = 2026-11 NOT_SUPPORTED) |
| **Campaign phase** | **PREP_COMPLETE_EXECUTE_PENDING** — PREP + 9 advances complete, gate-green |
| **Time gate** | **EXECUTE only on/after 2027-01-08T00:00:00Z** (168h secondary maturity + Dec-2026 data publication) |
| **Active heavy work** | **YES** — `vol_fwd_campaign_status.active_heavy_work = true` |
| **Root file cap** | 498/500 used — **all new artifacts MUST go under `session_<UTC>/`** |
| **Latest completed heavy session** | `session_20261214T080559Z` (PREP-advance-9; backfill 915 skipped + **13 downloaded Dec-13** / 382 remainder, frontier 127 incomplete symbol-days, premium 300 checked / 0 flagged / 125 missing, driver 34/34, staging 10/10, look-3 prereg frozen) |
| **Copy-forward bottleneck** | **REMOVED** — `scripts/prepare_volfwd_session.py` (fail-closed, `--dry-run`; **10/10 tests** in `tests/test_prepare_volfwd_session.py`, incl. deliverable-trigger rewiring for driver + staging kinds) |

**Repo-name priority (how the next task was chosen):** the repository is *Funding-conditioned-volatility-and-liquidation-risk*. Its lead pillar — funding-conditioned volatility — has exactly one unfinished, admissible, never-scored cell: forward look 2 (2026-12 test block, k=2, α₂ = 0.05/6 = 0.008333...). Every other rank in `research_state/experiment_frontier.json` is COMPLETED/SUPERSEDED. Look 2 is therefore the sole rank-0 task, and no session may substitute a re-score of a consumed window for it.

---

## 2. WHAT THE NEXT SESSION MUST DO — HEAVY WORK EVERY SESSION, NO WAIT

### 2A. If current UTC < 2027-01-08T00:00:00Z (CURRENT STATE): run a full PREP-advance-10 session NOW

The December block is still maturing, but sessions are **not** idle until January. Daily Binance Vision cells publish with a lag — Dec-13 landed piecemeal in advance-9 (13/15 cells; SOL/XRP `markPriceKlines-2026-12-13` still 404) — so the 382-cell remainder lands piece by piece during December. Each landing must be backfilled by a real PREP-advance session. A handoff-only refresh, a status-print, or a copy-forward probe rerun with zero new downloads and zero new deliverable is **INVALID** (the gate's anti-churn binder fails it; see §6).

**Required steps (exact sequence):**

1. If imports are missing (advance-9's runner lacked them; 4 driver CLI checks failed until installed): `pip install -r requirements.txt` (verified present after install 2026-12-14: numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1). Driver/staging self-tests assume deps for their fake-repo pass-paths.
2. **Create the new session with the helper (bottleneck removed; do not hand-copy). Two routes — pick by expected evidence BEFORE creating the session:**
   - **Downloads route (default):** dry-run then create plain — `python3 scripts/prepare_volfwd_session.py --dry-run --utc <UTC>` then `python3 scripts/prepare_volfwd_session.py --utc <UTC>`.
   - **Zero-download §2C route (declare up front; helper rewires the audit):** `python3 scripts/prepare_volfwd_session.py --dry-run --utc <UTC> --deliverable-check <NEW_CHECK> --deliverable-description "<honest one-line description of the check you will land>"` (driver kind), or `--deliverable-staging-check <NEW_CHECK>` (staging kind, §2C item 5). Then create it with the same flags (no `--dry-run`). The helper rewires, fail-closed: audit `DRIVER_HARDENING_CHECKS` (driver) or the staging-deliverable check, trigger name + `prep_verdict`, `new_tested_deliverable`, `new_deliverable_checks_passed` bound to the declared check only, the reason narrative (live bf/fr/pc values), and `campaign_status`/`gate_binder` prose. It invents **no** rehearsal code and refuses any check name already in the template (baseline redo) — you must still land that ONE check's implementation in the copied driver/staging `.py` **before** its self-test (step 4).
   - Either route creates `research_state/session_<UTC>/` holding **only the eight renamed `*.py` scripts** (no JSON/MD sidecars, never the frozen look-3 sidecar) and mechanically applies, in the copies: the driver `_advance_keys` entry for advance-9; the audit `PRIOR`/`EXPECTED_CHAIN`/`prior_session_*` advance (template prereg sha `3f7df800b444c496cebdcaffdc8fda79d355df95f566fe8f607a402dc3ac8a00`); backfilled audit output fields for **every** named advance (incl. advance_6/7, missing in the template, and advance_9); and the **pinned look-3 audit block** (advance-9 sidecar by absolute path, re-derived from the advance-8 prereg `session_20261213T160615Z` / sha `8a66ca88...` with advance-9 session/stamp, temp-freeze campaign-equality sub-check dropped). It compile-checks every copied script before writing and **refuses (exit 1, writes nothing)** if any anchor drifts, the pinned sidecar/template shas no longer match disk, or a declared deliverable duplicates a baseline name — on refusal, stop and fix the cause (for a refused deliverable name, pick the next §2C item); never copy/rename/re-freeze the look-3 sidecar under any circumstances. (Helper self-test: `python3 -m pytest -q tests/test_prepare_volfwd_session.py` — 10/10.)
3. Run the remainder backfill (no arguments; it HEAD-probes only the 382 FAILED remainder cells against the latest prior manifest — derivation is dynamic in the copied script, verified — downloads + sha-verifies any now published):
   `python3 research_state/session_<UTC>/fclr_volfwd_backfill_<UTC>.py`
4. Run, in order (each is a no-argument script that writes sibling artifacts into the session dir; the driver advance-key edit is already done by the helper — verify the `prior_prep_advance_9_prereg_sha256` line is present in the copied driver before `--build-prereg`). **On the §2C route, land the declared check implementation in the copied driver/staging `.py` BEFORE its self-test line:**
   - `python3 research_state/session_<UTC>/fclr_volfwd_frontier_recompute_<UTC>.py` (exit 1 while incomplete is EXPECTED in PREP)
   - `python3 research_state/session_<UTC>/fclr_volfwd_premium_check_<UTC>.py`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_staging_check_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase PREP --notes "PREP-advance-10: ..."`
5. **Anti-churn obligation (gate-enforced).** The session passes only if at least one holds, with record-level evidence:
   - `downloaded_verified > 0` in the backfill manifest, evidenced record-by-record (action `DOWNLOADED_VERIFIED` + 64-hex `zip_sha256` + `https://data.binance.vision/` URL per record); **or**
   - a NEW tested deliverable beyond the advance-9 baseline (driver 34 checks / staging 10 checks — the exact baseline name sets are `VOL_FWD_BASELINE_DRIVER_CHECKS` / `VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`; every baseline check must remain present+true), source-backed (the new check name must literally appear in the copied driver/staging `.py`), named in `trigger_check_<UTC>.json` via `new_tested_deliverable` with `new_deliverable_checks_passed=true`.
   - Advance-9 landed Dec-13 cells, so downloads may carry the next session alone — but do not probe repeatedly within a session; the backfill script's single remainder probe is the probe. If downloads are zero, use the corrected named backlog in §2C, in order, one item per session — **do NOT re-do baseline-frozen work (§2C "Already landed"): the look-3 freeze and advance-8 staging/CLI rehearsals fail anti-churn by construction now.**
6. **Remaining audit adaptation (downloads route only — the §2C route's trigger rewiring is helper-done in step 2; verify, do not hand-edit):**
   - Downloads route: update the copied trigger/audit prose to PREP-advance-10 honestly — generation strings in `campaign_status`, `gate_binder`, and `reason`; `new_tested_deliverable` must describe **this session's evidenced downloads** (never claim the baseline look-3 freeze check as this session's deliverable) and `new_deliverable_checks_passed=false` unless a genuine new check was landed. Keep the advance-9 partial-day premium/frontier subset invariant (`checked+missing==425`, `missing<=incomplete`) exactly as copied.
   - §2C route: verify the helper's rewired strings name your declared check (grep the copied audit `.py` for the check name + `PREP_ADVANCE10`); do not hand-edit the trigger block.
   Then run the adapted audit — it writes the audit JSON+MD, the `evidence_audit_<UTC>.json` alias, and `trigger_check_<UTC>.json`.
7. **LAST step:** rewrite this handoff naming your new session as the latest completed heavy session (a stale handoff fails the whole gate), then verify: `python3 scripts/check_handoff_heavywork_gate.py` must PASS and `python3 scripts/next_campaign_status.py --json` must show `vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING"`, `executed == false`.

### 2B. If current UTC ≥ 2027-01-08T00:00:00Z: EXECUTE forward look 2 in ONE fresh session

This is the only remaining heavy work. Follow the frontier rank-0 sequence exactly, using each script's real CLI (there is **no** monolithic driver; see §5 of the prior handoff, retained in `handoff_archive/AGENT_HANDOFF_20261214T090143Z.md`):

1. Create `research_state/session_<UTC>/` (real gate-open UTC) with the helper (`python3 scripts/prepare_volfwd_session.py --utc <UTC>`; template = latest PREP session — the helper's driver `_advance_keys` entry, audit `PRIOR`/`EXPECTED_CHAIN` advance and pinned look-3 block are the correct starting point, then step 10 adapts phase/outcome checks). If imports are missing: `pip install -r requirements.txt`.
2. `python3 .../fclr_volfwd_backfill_<UTC>.py` — remainder-only; must end `failed_or_unverified == 0` over the complete 1310-cell panel.
3. `python3 .../fclr_volfwd_frontier_recompute_<UTC>.py` — require `panel_and_funding_complete=true` (daily AND funding-monthly complete).
4. `python3 .../fclr_volfwd_premium_check_<UTC>.py` — require `n_flagged == 0` over **425** cells. If flagged: `python3 .../fclr_volfwd_execute_driver_<UTC>.py --repair-flagged <premium-json-path>`, then re-run the premium check. Never evaluate over flagged cells.
5. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --self-test` and `python3 .../fclr_volfwd_staging_check_<UTC>.py --self-test` — both `all_checks_match=true`.
6. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --preflight research_state/session_<UTC>` — the session-dir argument is mandatory; require `"EXECUTE_READY": true` (deps + complete frontier + 425-cell 0-flagged premium). `--build-prereg --phase EXECUTE` refuses until this passes.
7. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase EXECUTE --notes "..."` — freezes the identical design BEFORE any December outcome; P = sha256 of the emitted `fclr_volfwd_prereg_<UTC>.json`. `prior_session_*` bindings derive dynamically from the latest prior prereg; the named `prior_prep_advance_<gen>_prereg_sha256` key for that template session is inserted by the step-1 helper — verify it is present before this step, do not hand-edit bindings.
8. Stage eval via the pin helper (never hand-edit pins):
   `python3 .../fclr_volfwd_staging_check_<UTC>.py --stage-eval --session-utc <UTC> --prereg-name fclr_volfwd_prereg_<UTC>.json --prereg-sha256 <P> --manifest-json-sha256 <sha> --frontier-json-sha256 <sha>`
   Then run `python3 .../fclr_volfwd_eval_<UTC>.py`. Record E = sha256(eval JSON), Y = sha256(staged eval `.py`).
9. Stage recompute (only after the eval exists): `--stage-recompute --session-utc <UTC> --prereg-sha256 <P> --manifest-json-sha256 <sha> --manifest-md-sha256 <sha> --frontier-json-sha256 <sha> --eval-py-sha256 <Y> --repair-json-sha256 <premium-JSON sha> --invalid-eval-sha256 <E>`. Then run `python3 .../fclr_volfwd_recompute_<UTC>.py`; require `all_checks_match=true`.
10. Adapt the copied evidence-audit script to EXECUTE (mandatory edits on top of the helper's output: `phase` PREP→EXECUTE; frontier check complete==True instead of incomplete-only-unpublished; premium `n_missing==0`; drop `no_outcome_artifacts_in_prep` in favour of eval+recompute present-and-matched; trigger = `FORWARD_LOOK2_EXECUTE_COMPLETE_EVAL_RECOMPUTE_AUDIT_<UTC>` with the eval verdict; keep the helper's chain/pinned-look3 blocks, re-pointing `EXPECTED_CHAIN`/`prior_session_*` at the EXECUTE prereg bindings) and run it. A verbatim PREP copy fails its own phase/outcome checks in EXECUTE — that is expected; adapting it is part of the work, not a workaround. (§2C item 3 rehearses exactly these adaptations in December.)
11. Verify `all_checks_match=true` in eval-audit, recompute, driver-check and staging-check JSONs; then LAST, rewrite this handoff naming this session and run the gate (must PASS) + status tool (must show look-2 executed).
12. **After look-2 EXECUTE:** look-3 EXECUTE on/after 2027-02-08 binds the **already-frozen** look-3 prereg sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`, spec in §4) — do NOT re-freeze or hand-edit it; the look-3 EXECUTE session stages its eval/recompute against that frozen file (adapting the staging pins for the look-3 campaign id is part of that session's work).

### 2C. Named deliverable backlog for zero-download PREP sessions (use in order, one per session)

**Already landed — DO NOT REDO (baseline-frozen in the gate; redoing fails anti-churn):** PREP-advance-9 look-3 freeze (driver `look3_scaffold_prereg_frozen_pre_outcomes`; sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`, frozen 2026-12-14 pre-outcomes, template-bound to the advance-8 prereg 8a66ca88...; the in-memory scaffold checks `look3_scaffold_*` remain and must stay true — the skeleton validator's `look3_scaffold_not_frozen` refers to the in-memory scaffold flag, not the frozen sidecar); PREP-advance-8 EXECUTE staging dress rehearsal + CLI pass-path (names in the prior handoff archive §2C); PREP-advance-5 look-3 *scaffold* derivation.

Each remaining item is outcome-blind, temp-fixture based (no December/January outcome is computed or read), and must land as a source-backed **new** check (name absent from both gate baseline frozensets) in the copied driver/staging `.py`. Declare it at session creation via the §2A step-2 §2C-route flags (`--deliverable-check` for driver items 2–4, `--deliverable-staging-check` for item 5) so the helper rewires the audit trigger; then land the implementation before the self-test:

1. ~~**Look-3 prereg freeze**~~ — **DONE in PREP-advance-9** (see above). Executing it again changes nothing and fails anti-churn; re-freezing also creates a duplicate frozen look-3 prereg and breaks the pinned audit adaptation (§2A step 2). The helper refuses this name (verified live 2026-12-14: refusal exit 1, writes nothing).
2. **Complete-panel staged-recompute rehearsal** (new driver check `cli_staged_recompute_runs_all_checks_match_complete_panel`): extend the advance-8 fake repo with a synthetic COMPLETE determinate panel (not the empty panel), run the staged eval to a determinate verdict, stage recompute, then actually RUN the staged recompute script and require its JSON `all_checks_match=true`. Advance-8 pinned the recompute but never ran it — this closes that gap. Synthetic data only.
3. **EXECUTE-adapted evidence-audit rehearsal** (new driver check `execute_adapted_audit_rehearsal_all_checks_match`): in the temp fake repo, apply the §2B step-10 EXECUTE adaptations to a copy of the evidence-audit script, run it against the fake EXECUTE bundle from item 2, and require `all_checks_match=true`. Pre-pays the known EXECUTE-audit trap in December instead of discovering it on 2027-01-08. No real outcome.
4. **Backfill corruption/resume rehearsal** (new driver check `backfill_corrupt_zip_quarantines_and_resume_idempotent`): temp-fixture zip with sha mismatch / truncated body must be quarantined (never counted downloaded), and a second backfill pass over already-verified cells must be idempotent (zero re-downloads, identical manifest counts). Fixture only, no live probe beyond the §2A remainder probe.
5. **Look-3 staging dress rehearsal** (new staging check `look3_staging_placeholders_fail_closed`): derive staged look-3 eval/recompute placeholders from the look-2 staged scripts with shifted cells (k=3, α₃), prove in a temp fake repo that the unstaged look-3 eval fails closed and the staging helper pins correctly against the frozen look-3 sidecar. Declare with `--deliverable-staging-check`. No real outcome.

There is no idle exit: if the backlog is exhausted and downloads are still zero, the session must still create a session directory and continue with the heaviest available heavy work (the rank-0 look-2 EXECUTE path on/after 2027-01-08T00:00:00Z, or invent the next §2C item as a NEW source-backed check beyond the then-current baseline — never a redo of a baseline check), so no future agent can avoid doing heavy working.

---

## 3. CRITICAL CONSTRAINTS (NON-NEGOTIABLE)

| Constraint | Enforcement |
|------------|-------------|
| **No truncated evaluation** | EXECUTE only ≥2027-01-08; PREP sessions must NOT emit `fclr_volfwd_eval_*.json` / `fclr_volfwd_recompute_*.json` (gate fails PREP if present) |
| **No network beyond the bounded remainder probe** | Backfill script only: HEAD-probe FAILED remainder, download published cells; no paid/credentialed/manual data ever |
| **No fabricated provenance or outcomes** | SHA256 sidecars required; downloads count only with record-level zip sha + URL evidence |
| **No threshold shopping or sealed-holdout reuse** | Holdout 2026-05..2026-10 SEALED; `TESTED_WINDOWS` in `scripts/next_campaign_status.py` blocks re-scoring (incl. 2026-11 look 1 and the disjoint cells) |
| **Look-3 freeze is immutable and prefix-bound** | Never overwrite `fclr_volfwd_look3_prereg_20261214T080559Z.json`; never write a look-3 freeze under the `fclr_volfwd_prereg_` prefix (look-2 template derivation globs it); never create a second look-3 freeze in a later session dir — later audits bind the advance-9 sidecar via the helper's pinned block (§2A step 2) |
| **Driver chain key and audit chain are a paired edit** | The helper applies both (`_advance_keys` + `EXPECTED_CHAIN`) atomically before any `--build-prereg`; if you hand-edit after a helper refusal, edit both or the chain link drops silently / the audit fails |
| **Copy-forward is helper-only and fail-closed** | `scripts/prepare_volfwd_session.py` refuses on anchor/sha drift and writes nothing; a refusal is a stop-and-fix signal, never a licence to copy JSON sidecars or hand-rename the look-3 freeze |
| **Deliverable trigger binding is helper-owned** | On the §2C route the helper binds `new_tested_deliverable`/`new_deliverable_checks_passed` to the declared NEW check only and refuses baseline names; never hand-edit the copied trigger to claim a baseline check (anti-churn fail by construction) |
| **No root-level `research_state/*.md|*.json`** | Cap 500, 498 used — all artifacts under `session_<UTC>/` (editing this handoff, `experiment_frontier.json`, and the gate/helper/test scripts in place does not consume slots) |
| **No unnamed/phantom session in this handoff** | Stale-handoff gate FAILs unless the latest session named here exists on disk and is the latest session on disk |
| **PREP is not redoable work** | The advance-9 PREP set is the template; new PREP sessions must add evidenced downloads or a §2C deliverable |

---

## 4. KEY ARTIFACTS FOR REFERENCE

| Artifact | Location |
|----------|----------|
| Experiment frontier (rank-0) | `research_state/experiment_frontier.json` |
| Latest PREP prereg (advance-9, sha256 `3f7df800b444c496cebdcaffdc8fda79d355df95f566fe8f607a402dc3ac8a00`) | `research_state/session_20261214T080559Z/fclr_volfwd_prereg_20261214T080559Z.json` |
| **Frozen look-3 prereg** (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, EXECUTE ≥2027-02-08) | `research_state/session_20261214T080559Z/fclr_volfwd_look3_prereg_20261214T080559Z.json` |
| Latest backfill manifest (928 verified / 382 remainder) | `research_state/session_20261214T080559Z/fclr_volfwd_backfill_manifest_20261214T080559Z.json` |
| EXECUTE driver + staging + all stage scripts | `research_state/session_20261214T080559Z/fclr_volfwd_*.py` (copy into the new session dir via the helper; they do NOT live in `scripts/`) |
| **Copy-forward helper + tests** | `scripts/prepare_volfwd_session.py`, `tests/test_prepare_volfwd_session.py` (`python3 -m pytest -q tests/test_prepare_volfwd_session.py` — 10/10) |
| Campaign status tool | `python3 scripts/next_campaign_status.py --json` |
| Heavy-work gate | `python3 scripts/check_handoff_heavywork_gate.py` |

---

## 5. BOTTLENECK REMOVAL — DONE IN THIS REFRESH (2026-12-14T09:46Z), audited against the scripts on disk

1. **Stale "manual trigger rewrite" instruction removed (this refresh).** The 09:01Z handoff (§2A step 6a, §5 item 4) told zero-download sessions to hand-rewrite the audit trigger block + `DRIVER_HARDENING_CHECKS` + campaign-status/gate-binder prose in lock-step with their new check. The helper on disk already mechanises exactly that (`adapt_audit_deliverable`, driver + staging kinds; refusals on baseline/already-present names and on incomplete declarations), and the 09:01Z text was simply written before that extension landed. Following the stale instruction would either desync the paired edits or claim a baseline check (gate anti-churn fail). §2A step 2/6 and §2C now route through the helper flags, and §3 forbids hand-claiming a baseline check. Verified live this session: plain `--dry-run` plan OK (`advance_key=prior_prep_advance_9_prereg_sha256`, template sha `3f7df800...`); §2C `--dry-run` with `--deliverable-check cli_staged_recompute_runs_all_checks_match_complete_panel` OK; baseline redo `--deliverable-check look3_scaffold_prereg_frozen_pre_outcomes` refused exit 1; `tests/test_prepare_volfwd_session.py` 10/10 PASS.
2. **Copy-forward mechanised: `scripts/prepare_volfwd_session.py`.** Every PREP-advance previously required hand-editing the copied driver and audit in lock-step (advance-key insertion, `PRIOR`/`EXPECTED_CHAIN` advance, output-field enumeration, pinned look-3 rewrite) — each omission either silently drops a chain link or fails the session's own audit, and the traps were documented only as prose. The helper does all of it deterministically from the latest on-disk template: `--dry-run` prints the exact plan; a real run creates `session_<UTC>/` with only the eight renamed `*.py`, applies the paired driver+audit edits, backfills missing audit output fields, installs the pinned look-3 block, and compile-checks every script before writing. Fail-closed: any missing anchor, non-unique match, or pinned-sha drift (sidecar `e7859748...`, advance-8 template `8a66ca88...`, both verified against disk on every run) refuses with exit 1 and writes nothing.
3. **Audit output-field omission found and backfilled.** The advance-9 audit output dict jumps `prior_prep_advance_5` → `prior_prep_advance_8` (advance_6/7 top-level fields absent; `EXPECTED_CHAIN` and the prereg bindings are complete, so this never failed a check — it only silently shrank the audit's enumerated provenance). The helper inserts any missing `prior_prep_advance_N` output field on every copy-forward (advance-6/7 restored in advance-10, advance_9 added), so the omission cannot propagate further.
4. **Pinned look-3 re-derivation re-verified live (prior refresh, retained).** Re-running the driver's `freeze_look3_prereg` from the advance-8 prereg with the sidecar's `frozen_utc`, `session_id="session_20261214T080559Z"`, `campaign_stamp="20261214T080559Z"` reproduces the frozen sidecar dict exactly — the helper's pinned block is executable, not just plausible. (Manual fallback if the helper ever refuses: sidecar by absolute path `research_state/session_20261214T080559Z/fclr_volfwd_look3_prereg_20261214T080559Z.json`; re-derive from `session_20261213T160615Z/fclr_volfwd_prereg_20261213T160615Z.json`; require `template_prereg_sha256` == sha256 of that file; drop only the temp-freeze campaign-equality sub-check.)
5. **Retained from PREP-advance-9 / prior refresh (do not re-introduce):** advance-8 chain key in that session's driver copy (advance-9 key now helper-inserted); audit premium subset invariant (`checked+missing==425`, `missing<=incomplete`) replacing the false equality; deps install as §2A step 1; gate baseline at advance-9 (driver 34 / staging 10 incl. `look3_scaffold_prereg_frozen_pre_outcomes`); `freeze_look3_prereg()` + `--freeze-look3-prereg` (distinct look3 prefix, refuses overwrite/invalid); real per-script EXECUTE CLIs (no monolithic `scripts/` driver), `TESTED_WINDOWS` completeness, Hyperliquid bulk-frontier visibility, superseded-binder retirement, baseline-exemption expiry (§6). The one deliberate manual step that remains is landing the §2C check's implementation code in the copied script — that rehearsal code IS the session's heavy work; the helper rewires only its audit references and invents none.

Not done in this refresh, deliberately: no patch to the frozen advance-9 session scripts (completed-session artifacts stay byte-identical; fixes land in later sessions' copies via the helper), no new session directory (would bind the gate to an incomplete session), no network probe (advance-9 probed the remainder on 2026-12-14; the next session's single backfill probe is the probe), no EXECUTE-audit automation (the EXECUTE adaptations depend on the eval verdict — §2C item 3 rehearses them in December instead).

---

## 6. GATE MECHANICS FOR THE NEXT SESSION

- Phase is derived by `scripts/check_handoff_heavywork_gate.py`: post-start sessions with effective UTC ≤ the expiry marker below owe the PREP set; after it, the full EXECUTE set. A prep-only session after expiry fails closed.
- Anti-churn: a post-baseline PREP session must show evidenced downloads > 0 OR a source-backed new deliverable (§2A step 5). The baseline session itself (`session_20261214T080559Z`) is exempt **only until** the baseline-expiry marker below; after that, leaving it as the latest session fails the gate — by then, December daily-cell downloads must have landed in a real advance-10+ session.
- VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **SESSION START — 2026-12-14T09:46:32Z (current UTC; EXECUTE gate opens 2027-01-08T00:00:00Z)**
>
> **TASK (inferred from repo priority: Funding-conditioned-volatility-and-liquidation-risk; lead pillar = funding-conditioned volatility):** complete FCLR-VOL-FWD-02 forward look 2 (2026-12 block, k=2, α₂=0.05/6=0.008333...) — the ONLY unfinished, admissible, never-scored cell in the program. Do not re-score any consumed window; do not compute any December outcome before the EXECUTE prereg freeze; do not evaluate a truncated December block.
>
> **IF UTC < 2027-01-08 (NOW):** run a full PREP-advance-10 session — install deps if missing, then create `session_<UTC>/` with the helper (eight renamed `*.py` only; driver advance-9 chain key, audit `PRIOR`/`EXPECTED_CHAIN`/output fields and pinned look-3 block applied mechanically; never copy/re-freeze the look-3 sidecar). **Downloads route:** `python3 scripts/prepare_volfwd_session.py --dry-run --utc <UTC>` then `python3 scripts/prepare_volfwd_session.py --utc <UTC>`, run backfill → frontier → premium → driver `--self-test` → staging `--self-test` → driver `--build-prereg --phase PREP`, finish the downloads-route audit prose honestly (§2A step 6, never claim a baseline check), run it, and pass anti-churn with record-evidenced downloads. **Zero-download route:** declare the §2C item up front — `python3 scripts/prepare_volfwd_session.py --utc <UTC> --deliverable-check <NEW_CHECK> --deliverable-description "<...>"` (or `--deliverable-staging-check` for item 5) — the helper rewires the audit trigger/hardening/prose and refuses baseline names; then LAND that one check's implementation in the copied driver/staging `.py` before its self-test, run the same sequence, and verify (do not hand-edit) the rewired trigger. No wait-and-verify sessions: after 2026-12-21 an idle refresh fails the gate by design.
>
> **IF UTC ≥ 2027-01-08:** EXECUTE look 2 in ONE fresh session following §2B exactly (helper-created copies; real per-script CLIs — the old monolithic `scripts/` driver command is wrong and removed): backfill remainder to 1310/1310 → frontier complete (daily AND funding-monthly) → premium 0-flagged/425 (repair-flagged if needed) → `--preflight <session-dir>` EXECUTE_READY → `--build-prereg --phase EXECUTE` → stage+run eval → stage+run recompute → adapted EXECUTE audit (helper's pinned look-3 block carried over) → handoff LAST naming your session. Require `all_checks_match=true` everywhere.
>
> **FOCUS CAMPAIGN (explicit directions absent / downloads blocked):** the next focus campaign is the remaining §2C backlog in order, one item per session, declared via the helper flags — (2) complete-panel staged-recompute execution rehearsal (`--deliverable-check cli_staged_recompute_runs_all_checks_match_complete_panel`), (3) EXECUTE-adapted audit rehearsal (`--deliverable-check execute_adapted_audit_rehearsal_all_checks_match`), (4) backfill corruption/resume rehearsal (`--deliverable-check backfill_corrupt_zip_quarantines_and_resume_idempotent`), (5) look-3 staging rehearsal (`--deliverable-staging-check look3_staging_placeholders_fail_closed`). **Never redo baseline-frozen work — the look-3 freeze (advance-9) and staging/CLI rehearsals (advance-8) fail anti-churn on a copy-forward, and the helper refuses their names.** A session that does neither downloads nor a backlog item is idle; there is no idle exit before the backlog is exhausted or the EXECUTE gate opens 2027-01-08T00:00:00Z.
>
> **ALWAYS:** artifacts only under `session_<UTC>/` (root cap 498/500); latest session named in this handoff must be real and newest on disk; verify with `python3 scripts/check_handoff_heavywork_gate.py` (PASS) and `python3 scripts/next_campaign_status.py --json` (`phase: PREP_COMPLETE_EXECUTE_PENDING`, `executed: false` until EXECUTE lands).
>
> **AFTER look 2:** look-3 EXECUTE on/after 2027-02-08 binding the already-frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`) — do not re-freeze.

---

**End of handoff.** The next agent executes §2A now (or §2B at the gate) exactly as written. No ambiguity, no avoidance.
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
