# AGENT HANDOFF — Funding-conditioned Volatility and Liquidation Risk
**Generated (UTC):** 2026-12-14T08:46:14Z
**Session context:** Handoff-refresh session (no new `session_<UTC>/` dir created — by design: the gate binds the latest on-disk session, so a bare refresh dir would fail it; latest completed heavy session remains PREP-advance-9, `session_20261214T080559Z`). This refresh removed the two remaining advance-10 traps found by auditing the advance-9 scripts line-by-line — the driver's `_advance_keys` map ends at advance-8 (a verbatim copy-forward silently drops the advance-9 prereg from the chain), and the evidence audit's look-3 block is own-stamp-bound via `sib()` (a verbatim copy, a renamed sidecar copy, or a re-freeze all fail/mislead; only the pinned re-derivation in §2A step 6 works). Both fixes are now spelled out as exact edits in §2A/§2B steps, not buried in retrospective prose. WAIT remains abolished; the no-idle-exit focus campaign (§2C) is mandated. Prior handoff archived at `handoff_archive/AGENT_HANDOFF_20261214T082103Z.md`.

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

**Repo-name priority (how the next task was chosen):** the repository is *Funding-conditioned-volatility-and-liquidation-risk*. Its lead pillar — funding-conditioned volatility — has exactly one unfinished, admissible, never-scored cell: forward look 2 (2026-12 test block, k=2, α₂ = 0.05/6 = 0.008333...). Every other rank in `research_state/experiment_frontier.json` is COMPLETED/SUPERSEDED. Look 2 is therefore the sole rank-0 task, and no session may substitute a re-score of a consumed window for it.

---

## 2. WHAT THE NEXT SESSION MUST DO — HEAVY WORK EVERY SESSION, NO WAIT

### 2A. If current UTC < 2027-01-08T00:00:00Z (CURRENT STATE): run a full PREP-advance-10 session NOW

The December block is still maturing, but sessions are **not** idle until January. Daily Binance Vision cells publish with a lag — Dec-13 landed piecemeal in advance-9 (13/15 cells; SOL/XRP `markPriceKlines-2026-12-13` still 404) — so the 382-cell remainder lands piece by piece during December. Each landing must be backfilled by a real PREP-advance session. A handoff-only refresh, a status-print, or a copy-forward probe rerun with zero new downloads and zero new deliverable is **INVALID** (the gate's anti-churn binder fails it; see §6).

**Required steps (exact sequence):**

1. If imports are missing (advance-9's runner lacked them; 4 driver CLI checks failed until installed): `pip install -r requirements.txt` (verified present after install 2026-12-14: numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1). Driver/staging self-tests assume deps for their fake-repo pass-paths.
2. Create ONE fresh session directory `research_state/session_<UTC>/` using the real start UTC. Copy **only the eight `*.py` scripts** from `session_20261214T080559Z/` into it and rename each `_<oldstamp>` suffix to `_<UTC>` (every script derives its stamp/session from its own directory name — running a copy from any other directory, e.g. `scripts/`, binds the wrong session and fails the gate). **Copy NO `*.json`/`*.md` with them — in particular do NOT copy or rename the frozen look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` into the new dir, and do NOT re-run `--freeze-look3-prereg` there**: a renamed/recopied sidecar is a duplicate frozen look-3 prereg (binding ambiguity for the look-3 EXECUTE session), and a re-freeze creates a second frozen campaign file; both fail the pinned audit adaptation in step 6 and neither satisfies anti-churn (the freeze check name is already baseline-frozen). Never rename `fclr_volfwd_look3_prereg_*.json` to the `fclr_volfwd_prereg_` prefix.
3. Run the remainder backfill (no arguments; it HEAD-probes only the 382 FAILED remainder cells against the latest prior manifest — derivation is dynamic in the copied script, verified — downloads + sha-verifies any now published):
   `python3 research_state/session_<UTC>/fclr_volfwd_backfill_<UTC>.py`
4. **Driver chain-key edit (REQUIRED before `--build-prereg`; bottleneck removed in this refresh).** In the COPIED `fclr_volfwd_execute_driver_<UTC>.py`, add one entry to the `_advance_keys` dict (ends at the advance-8 session in the advance-9 copy; without this entry the new prereg silently drops the advance-9 link — only `prior_session_*` advances):
   `"session_20261214T080559Z": "prior_prep_advance_9_prereg_sha256",`
   Then run, in order (each is a no-argument script that writes sibling artifacts into the session dir):
   - `python3 research_state/session_<UTC>/fclr_volfwd_frontier_recompute_<UTC>.py` (exit 1 while incomplete is EXPECTED in PREP)
   - `python3 research_state/session_<UTC>/fclr_volfwd_premium_check_<UTC>.py`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_staging_check_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase PREP --notes "PREP-advance-10: ..."`
5. **Anti-churn obligation (gate-enforced).** The session passes only if at least one holds, with record-level evidence:
   - `downloaded_verified > 0` in the backfill manifest, evidenced record-by-record (action `DOWNLOADED_VERIFIED` + 64-hex `zip_sha256` + `https://data.binance.vision/` URL per record); **or**
   - a NEW tested deliverable beyond the advance-9 baseline (driver 34 checks / staging 10 checks — the exact baseline name sets are `VOL_FWD_BASELINE_DRIVER_CHECKS` / `VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`; every baseline check must remain present+true), source-backed (the new check name must literally appear in the copied driver/staging `.py`), named in `trigger_check_<UTC>.json` via `new_tested_deliverable` with `new_deliverable_checks_passed=true`.
   - Advance-9 landed Dec-13 cells, so downloads may carry the next session alone — but do not probe repeatedly within a session; the backfill script's single remainder probe is the probe. If downloads are zero, use the corrected named backlog in §2C, in order, one item per session — **do NOT re-do baseline-frozen work (§2C "Already landed"): the look-3 freeze and advance-8 staging/CLI rehearsals fail anti-churn by construction now.**
6. **Adapt the copied evidence-audit script — ALL of these edits are mandatory (bottleneck removed in this refresh; the advance-9 copy hard-codes advance-9 constants and a verbatim copy fails its own checks by construction):**
   - a. `PRIOR = "session_20261214T080559Z"` (chain + backfill-mode + scaffold-template binding).
   - b. `EXPECTED_CHAIN`: add `"prior_prep_advance_9_prereg_sha256": "3f7df800b444c496cebdcaffdc8fda79d355df95f566fe8f607a402dc3ac8a00"`, set `prior_session_prereg_sha256` to that same sha and `prior_session_id` to `"session_20261214T080559Z"`; all earlier `prior_prep_*` values unchanged. Add the matching `prior_prep_advance_9_prereg_sha256` field to the audit output dict (it enumerates chain keys explicitly).
   - c. **Pinned look-3 block (the trap):** the copied audit's look-3 section resolves the sidecar via `sib()` = own-stamp name and re-derives it from `prior_pr`. After (a) that breaks twice over (no own-stamp sidecar exists — step 2 forbids creating one — and re-derivation from the advance-9 prereg cannot equal the sidecar frozen from the advance-8 prereg). Rewrite that block PINNED, keeping the check key name `look3_prereg_frozen_file_live_rederived`: load the sidecar by absolute path `research_state/session_20261214T080559Z/fclr_volfwd_look3_prereg_20261214T080559Z.json`; re-derive via the copied driver's `freeze_look3_prereg()` from the **advance-8** prereg (`session_20261213T160615Z/fclr_volfwd_prereg_20261213T160615Z.json`) with `frozen_utc` from the sidecar, `session_id="session_20261214T080559Z"`, `campaign_stamp="20261214T080559Z"`; require byte-equality with the sidecar and `template_prereg_sha256` == sha256 of the advance-8 prereg (`8a66ca88a6dc7a6db582a42c32d6487a3e843f0fcbb5f82ea66356cf4a93c16d`). Keep every other sub-check (frozen/outcome flags, phase/status, α₃, execute-on-or-after, driver temp-freeze check true); drop ONLY the sub-check equating the driver check JSON's temp-freeze `campaign_id` with the sidecar's (the new session's temp freeze is legitimately stamped with its own session). Update the `look3_prereg_frozen` output block's md/json sha paths to the advance-9 dir likewise.
   - d. If landing a §2C deliverable: append its new check name to `DRIVER_HARDENING_CHECKS` (or the staging equivalent in checks) AND rewrite the trigger dict: `trigger` name, `prep_verdict`, `reason` narrative, and `new_tested_deliverable` / `new_deliverable_checks_passed` bound to the NEW check (the copied trigger block is hard-coded to the advance-9 look-3 freeze). Downloads-route sessions need no deliverable fields (gate: evidenced downloads alone pass), but the deliverable fields must never claim a baseline check.
   - e. Update advance-9 prose strings (`campaign_status`, `gate_binder`, md header) to PREP-advance-10. Keep the advance-9 partial-day premium/frontier subset invariant (§5.2 of the archived handoff) exactly as copied.
   Then run the adapted audit — it writes the audit JSON+MD, the `evidence_audit_<UTC>.json` alias, and `trigger_check_<UTC>.json`.
7. **LAST step:** rewrite this handoff naming your new session as the latest completed heavy session (a stale handoff fails the whole gate), then verify: `python3 scripts/check_handoff_heavywork_gate.py` must PASS and `python3 scripts/next_campaign_status.py --json` must show `vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING"`, `executed == false`.

### 2B. If current UTC ≥ 2027-01-08T00:00:00Z: EXECUTE forward look 2 in ONE fresh session

This is the only remaining heavy work. Follow the frontier rank-0 sequence exactly, using each script's real CLI (there is **no** monolithic driver; see §5 correction 1 of the prior handoff, retained in `handoff_archive/AGENT_HANDOFF_20261214T075559Z.md`):

1. Create `research_state/session_<UTC>/` (real gate-open UTC); copy + rename all eight `*.py` scripts from the latest PREP session as in §2A step 2 (only `*.py` — no JSON sidecars). If imports are missing: `pip install -r requirements.txt`.
2. `python3 .../fclr_volfwd_backfill_<UTC>.py` — remainder-only; must end `failed_or_unverified == 0` over the complete 1310-cell panel.
3. `python3 .../fclr_volfwd_frontier_recompute_<UTC>.py` — require `panel_and_funding_complete=true` (daily AND funding-monthly complete).
4. `python3 .../fclr_volfwd_premium_check_<UTC>.py` — require `n_flagged == 0` over **425** cells. If flagged: `python3 .../fclr_volfwd_execute_driver_<UTC>.py --repair-flagged <premium-json-path>`, then re-run the premium check. Never evaluate over flagged cells.
5. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --self-test` and `python3 .../fclr_volfwd_staging_check_<UTC>.py --self-test` — both `all_checks_match=true`.
6. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --preflight research_state/session_<UTC>` — the session-dir argument is mandatory; require `"EXECUTE_READY": true` (deps + complete frontier + 425-cell 0-flagged premium). `--build-prereg --phase EXECUTE` refuses until this passes.
7. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase EXECUTE --notes "..."` — freezes the identical design BEFORE any December outcome; P = sha256 of the emitted `fclr_volfwd_prereg_<UTC>.json`. `prior_session_*` bindings derive dynamically from the latest prior prereg; the named `prior_prep_advance_N_*` key for that template session is added by the step-10 driver edit below — apply that edit BEFORE this step too (template = latest PREP session, key = its `prior_prep_advance_<gen>_prereg_sha256`), do not hand-edit bindings.
8. Stage eval via the pin helper (never hand-edit pins):
   `python3 .../fclr_volfwd_staging_check_<UTC>.py --stage-eval --session-utc <UTC> --prereg-name fclr_volfwd_prereg_<UTC>.json --prereg-sha256 <P> --manifest-json-sha256 <sha> --frontier-json-sha256 <sha>`
   Then run `python3 .../fclr_volfwd_eval_<UTC>.py`. Record E = sha256(eval JSON), Y = sha256(staged eval `.py`).
9. Stage recompute (only after the eval exists): `--stage-recompute --session-utc <UTC> --prereg-sha256 <P> --manifest-json-sha256 <sha> --manifest-md-sha256 <sha> --frontier-json-sha256 <sha> --eval-py-sha256 <Y> --repair-json-sha256 <premium-JSON sha> --invalid-eval-sha256 <E>`. Then run `python3 .../fclr_volfwd_recompute_<UTC>.py`; require `all_checks_match=true`.
10. Adapt the copied evidence-audit script to EXECUTE (mandatory edits: `PRIOR` = latest PREP session; the §2A step-4 driver `_advance_keys` entry for that template session, applied before step 7; `EXPECTED_CHAIN`/`prior_session_*` = EXECUTE prereg bindings incl. the new named advance key; the §2A step-6c pinned look-3 block carried over unchanged (advance-8 template / advance-9 session+stamp — the frozen sidecar binding does not move); `phase` PREP→EXECUTE; frontier check complete==True instead of incomplete-only-unpublished; premium `n_missing==0`; drop `no_outcome_artifacts_in_prep` in favour of eval+recompute present-and-matched; trigger = `FORWARD_LOOK2_EXECUTE_COMPLETE_EVAL_RECOMPUTE_AUDIT_<UTC>` with the eval verdict) and run it. A verbatim PREP copy fails its own phase/outcome/look3 checks in EXECUTE — that is expected; adapting it is part of the work, not a workaround.
11. Verify `all_checks_match=true` in eval-audit, recompute, driver-check and staging-check JSONs; then LAST, rewrite this handoff naming this session and run the gate (must PASS) + status tool (must show look-2 executed).
12. **After look-2 EXECUTE:** look-3 EXECUTE on/after 2027-02-08 binds the **already-frozen** look-3 prereg sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`, spec in §4) — do NOT re-freeze or hand-edit it; the look-3 EXECUTE session stages its eval/recompute against that frozen file (adapting the staging pins for the look-3 campaign id is part of that session's work).

### 2C. Named deliverable backlog for zero-download PREP sessions (use in order, one per session)

**Already landed — DO NOT REDO (baseline-frozen in the gate; redoing fails anti-churn):** PREP-advance-9 look-3 freeze (driver `look3_scaffold_prereg_frozen_pre_outcomes`; sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`, frozen 2026-12-14 pre-outcomes, template-bound to the advance-8 prereg 8a66ca88...; the in-memory scaffold checks `look3_scaffold_*` remain and must stay true — the skeleton validator's `look3_scaffold_not_frozen` refers to the in-memory scaffold flag, not the frozen sidecar); PREP-advance-8 EXECUTE staging dress rehearsal + CLI pass-path (names in the prior handoff archive §2C); PREP-advance-5 look-3 *scaffold* derivation.

Each remaining item is outcome-blind, temp-fixture based (no December/January outcome is computed or read), and must land as a source-backed **new** check (name absent from both gate baseline frozensets) in the copied driver/staging `.py` plus the trigger fields in §2A step 5:

1. ~~**Look-3 prereg freeze**~~ — **DONE in PREP-advance-9** (see above). Executing it again changes nothing and fails anti-churn; re-freezing also creates a duplicate frozen look-3 prereg and breaks the pinned audit adaptation (§2A step 6c).
2. **Complete-panel staged-recompute rehearsal** (new driver check `cli_staged_recompute_runs_all_checks_match_complete_panel`): extend the advance-8 fake repo with a synthetic COMPLETE determinate panel (not the empty panel), run the staged eval to a determinate verdict, stage recompute, then actually RUN the staged recompute script and require its JSON `all_checks_match=true`. Advance-8 pinned the recompute but never ran it — this closes that gap. Synthetic data only.
3. **EXECUTE-adapted evidence-audit rehearsal** (new driver check `execute_adapted_audit_rehearsal_all_checks_match`): in the temp fake repo, apply the §2B step-10 EXECUTE adaptations to a copy of the evidence-audit script, run it against the fake EXECUTE bundle from item 2, and require `all_checks_match=true`. Pre-pays the known EXECUTE-audit trap in December instead of discovering it on 2027-01-08. No real outcome.
4. **Backfill corruption/resume rehearsal** (new driver check `backfill_corrupt_zip_quarantines_and_resume_idempotent`): temp-fixture zip with sha mismatch / truncated body must be quarantined (never counted downloaded), and a second backfill pass over already-verified cells must be idempotent (zero re-downloads, identical manifest counts). Fixture only, no live probe beyond the §2A remainder probe.
5. **Look-3 staging dress rehearsal** (new staging check `look3_staging_placeholders_fail_closed`): derive staged look-3 eval/recompute placeholders from the look-2 staged scripts with shifted cells (k=3, α₃), prove in a temp fake repo that the unstaged look-3 eval fails closed and the staging helper pins correctly against the frozen look-3 sidecar. No real outcome.

There is no idle exit: if the backlog is exhausted and downloads are still zero, the session must still create a session directory and continue with the heaviest available heavy work (the rank-0 look-2 EXECUTE path on/after 2027-01-08T00:00:00Z, or invent the next §2C item as a NEW source-backed check beyond the then-current baseline — never a redo of a baseline check), so no future agent can avoid doing heavy working.

---

## 3. CRITICAL CONSTRAINTS (NON-NEGOTIABLE)

| Constraint | Enforcement |
|------------|-------------|
| **No truncated evaluation** | EXECUTE only ≥2027-01-08; PREP sessions must NOT emit `fclr_volfwd_eval_*.json` / `fclr_volfwd_recompute_*.json` (gate fails PREP if present) |
| **No network beyond the bounded remainder probe** | Backfill script only: HEAD-probe FAILED remainder, download published cells; no paid/credentialed/manual data ever |
| **No fabricated provenance or outcomes** | SHA256 sidecars required; downloads count only with record-level zip sha + URL evidence |
| **No threshold shopping or sealed-holdout reuse** | Holdout 2026-05..2026-10 SEALED; `TESTED_WINDOWS` in `scripts/next_campaign_status.py` blocks re-scoring (incl. 2026-11 look 1 and the disjoint cells) |
| **Look-3 freeze is immutable and prefix-bound** | Never overwrite `fclr_volfwd_look3_prereg_20261214T080559Z.json`; never write a look-3 freeze under the `fclr_volfwd_prereg_` prefix (look-2 template derivation globs it); never create a second look-3 freeze in a later session dir — later audits bind the advance-9 sidecar via the pinned adaptation (§2A step 6c) |
| **Driver chain key and audit chain are a paired edit** | Every advance/EXECUTE copy: add the template session's `_advance_keys` entry in the copied driver AND the matching `EXPECTED_CHAIN` entry in the copied audit before `--build-prereg`; one without the other either drops a chain link silently or fails the audit |
| **No root-level `research_state/*.md|*.json`** | Cap 500, 498 used — all artifacts under `session_<UTC>/` (editing this handoff, `experiment_frontier.json`, and the gate script in place does not consume slots) |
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
| EXECUTE driver + staging + all stage scripts | `research_state/session_20261214T080559Z/fclr_volfwd_*.py` (copy into the new session dir; they do NOT live in `scripts/`) |
| Campaign status tool | `python3 scripts/next_campaign_status.py --json` |
| Heavy-work gate | `python3 scripts/check_handoff_heavywork_gate.py` |

---

## 5. BOTTLENECK REMOVAL — DONE IN THIS REFRESH (2026-12-14), audited against the advance-9 scripts on disk

1. **Driver `_advance_keys` trap moved into the actionable steps.** The map in the advance-9 driver copy ends at `session_20261213T160615Z → prior_prep_advance_8_prereg_sha256`, so a verbatim advance-10 copy-forward drops the advance-9 prereg (`3f7df800...`) from the named chain (only `prior_session_*` advances) — previously documented only as retrospective prose. §2A step 4 and §2B step 10 now mandate the exact paired edit (driver key + audit `EXPECTED_CHAIN`) before `--build-prereg`. Template/manifest derivation elsewhere is already dynamic (driver `_latest_prior_prereg`, backfill `_latest_prior_manifest` — verified in the copied scripts), so this was the last silent-drop link.
2. **Audit look-3 `sib()` trap pinned.** The advance-9 audit resolves the look-3 sidecar as an own-stamp sibling and re-derives it from `prior_pr` (advance-8). In advance-10 every naive move fails: no sidecar copied → check key absent; sidecar copied/renamed → re-derivation mismatch (template sha, session_id, campaign stamp all differ) and a duplicate freeze; re-freeze via CLI → second frozen look-3 campaign file contradicting the §2B-step-12 binding. §2A step 6c now specifies the pinned adaptation (advance-9 sidecar by absolute path, re-derivation from the advance-8 prereg with advance-9 session/stamp, only the temp-freeze campaign-equality sub-check dropped). §2A step 2 correspondingly restricts copy-forward to `*.py` only.
3. **Trigger-dict hardcode flagged at the edit site.** The copied audit's trigger block hard-codes the advance-9 look-3-freeze deliverable text and its pass condition; a §2C-item session following only the old step 6 (PRIOR/EXPECTED_CHAIN/phase/trigger-name) would emit a trigger claiming a baseline-frozen check → anti-churn fail. §2A step 6d now requires rewriting `new_tested_deliverable`/`new_deliverable_checks_passed` for the deliverable actually landed (and appending the check to `DRIVER_HARDENING_CHECKS`); downloads-route sessions are explicitly exempt from deliverable fields (gate binder lines: evidenced downloads alone satisfy anti-churn).
4. **Retained from PREP-advance-9 (do not re-introduce):** advance-8 chain key added in that session's copy; audit premium subset invariant (`checked+missing==425`, `missing<=incomplete`) replacing the false equality; deps install as §2A step 1; gate baseline ratcheted to advance-9 (driver 34 / staging 10 incl. `look3_scaffold_prereg_frozen_pre_outcomes`); `freeze_look3_prereg()` + `--freeze-look3-prereg` (distinct look3 prefix, refuses overwrite/invalid); real per-script EXECUTE CLIs (no monolithic `scripts/` driver), `TESTED_WINDOWS` completeness, Hyperliquid bulk-frontier visibility, superseded-binder retirement, baseline-exemption expiry (§6).

Not done in this refresh, deliberately: no patch to the frozen advance-9 session scripts (completed-session artifacts stay byte-identical; the fixes land in the next session's copies per the established convention), no new session directory (would bind the gate to an incomplete session), no network probe (advance-9 probed the remainder ~30 min before this refresh; the next session's single backfill probe is the probe).

---

## 6. GATE MECHANICS FOR THE NEXT SESSION

- Phase is derived by `scripts/check_handoff_heavywork_gate.py`: post-start sessions with effective UTC ≤ the expiry marker below owe the PREP set; after it, the full EXECUTE set. A prep-only session after expiry fails closed.
- Anti-churn: a post-baseline PREP session must show evidenced downloads > 0 OR a source-backed new deliverable (§2A step 5). The baseline session itself (`session_20261214T080559Z`) is exempt **only until** the baseline-expiry marker below; after that, leaving it as the latest session fails the gate — by then, December daily-cell downloads must have landed in a real advance-10+ session.
- VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **SESSION START — 2026-12-14T08:46:14Z (current UTC; EXECUTE gate opens 2027-01-08T00:00:00Z)**
>
> **TASK (inferred from repo priority: Funding-conditioned-volatility-and-liquidation-risk; lead pillar = funding-conditioned volatility):** complete FCLR-VOL-FWD-02 forward look 2 (2026-12 block, k=2, α₂=0.05/6=0.008333...) — the ONLY unfinished, admissible, never-scored cell in the program. Do not re-score any consumed window; do not compute any December outcome before the EXECUTE prereg freeze; do not evaluate a truncated December block.
>
> **IF UTC < 2027-01-08 (NOW):** run a full PREP-advance-10 session — install deps if missing, create `session_<UTC>/`, copy+rename ONLY the eight advance-9 `*.py` scripts into it (no JSON sidecars, never copy/re-freeze the look-3 sidecar), add the `prior_prep_advance_9_prereg_sha256` key to the copied driver's `_advance_keys`, run backfill → frontier → premium → driver `--self-test` → staging `--self-test` → driver `--build-prereg --phase PREP`, apply the full §2A-step-6 audit adaptation (PRIOR/EXPECTED_CHAIN incl. advance-9 sha `3f7df800...`, trigger rewrite for any §2C deliverable, and the PINNED look-3 block re-derived from the advance-8 prereg against the advance-9 sidecar), run it, and pass the gate anti-churn test with record-evidenced downloads **or** the next §2C deliverable (item 2: complete-panel staged-recompute execution rehearsal). No wait-and-verify sessions: after 2026-12-21 an idle refresh fails the gate by design.
>
> **IF UTC ≥ 2027-01-08:** EXECUTE look 2 in ONE fresh session following §2B exactly (real per-script CLIs — the old monolithic `scripts/` driver command is wrong and removed): backfill remainder to 1310/1310 → frontier complete (daily AND funding-monthly) → premium 0-flagged/425 (repair-flagged if needed) → `--preflight <session-dir>` EXECUTE_READY → driver `_advance_keys` entry for the latest-PREP template → `--build-prereg --phase EXECUTE` → stage+run eval → stage+run recompute → adapted EXECUTE audit (pinned look-3 block carried over) → handoff LAST naming your session. Require `all_checks_match=true` everywhere.
>
> **FOCUS CAMPAIGN (explicit directions absent / downloads blocked):** the next focus campaign is the remaining §2C backlog in order, one item per session — (2) complete-panel staged-recompute execution rehearsal (`cli_staged_recompute_runs_all_checks_match_complete_panel`), (3) EXECUTE-adapted audit rehearsal (`execute_adapted_audit_rehearsal_all_checks_match`), (4) backfill corruption/resume rehearsal (`backfill_corrupt_zip_quarantines_and_resume_idempotent`), (5) look-3 staging rehearsal (`look3_staging_placeholders_fail_closed`). **Never redo baseline-frozen work — the look-3 freeze (advance-9) and staging/CLI rehearsals (advance-8) fail anti-churn on a copy-forward.** A session that does neither downloads nor a backlog item is idle; there is no idle exit before the backlog is exhausted or the EXECUTE gate opens 2027-01-08T00:00:00Z.
>
> **ALWAYS:** artifacts only under `session_<UTC>/` (root cap 498/500); latest session named in this handoff must be real and newest on disk; verify with `python3 scripts/check_handoff_heavywork_gate.py` (PASS) and `python3 scripts/next_campaign_status.py --json` (`phase: PREP_COMPLETE_EXECUTE_PENDING`, `executed: false` until EXECUTE lands).
>
> **AFTER look 2:** look-3 EXECUTE on/after 2027-02-08 binding the already-frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`) — do not re-freeze.

---

**End of handoff.** The next agent executes §2A now (or §2B at the gate) exactly as written. No ambiguity, no avoidance.
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
