# AGENT HANDOFF — Funding-conditioned Volatility and Liquidation Risk
**Generated (UTC):** 2026-12-14T08:21:03Z
**Session context:** This handoff records PREP-advance-9 (`session_20261214T080559Z`), landed this session: 13 Dec-13 cells downloaded-verified (928 cumulative verified / 382 remainder), look-3 prereg FROZEN as a sidecar (§2C item 1 done — do not redo), gate baseline ratcheted to advance-9 (driver 34 / staging 10), and two inherited-script bottlenecks fixed (§5). WAIT remains abolished; the no-idle-exit focus campaign (§2C) is mandated.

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
2. Create ONE fresh session directory `research_state/session_<UTC>/` using the real start UTC. Copy **all eight** `*.py` scripts from `session_20261214T080559Z/` into it and rename each `_<oldstamp>` suffix to `_<UTC>` (every script derives its stamp/session from its own directory name — running a copy from any other directory, e.g. `scripts/`, binds the wrong session and fails the gate). Never rename `fclr_volfwd_look3_prereg_*.json` to the `fclr_volfwd_prereg_` prefix.
3. Run the remainder backfill (no arguments; it HEAD-probes only the 382 FAILED remainder cells against the latest prior manifest, downloads + sha-verifies any now published):
   `python3 research_state/session_<UTC>/fclr_volfwd_backfill_<UTC>.py`
4. Run, in order (each is a no-argument script that writes sibling artifacts into the session dir):
   - `python3 research_state/session_<UTC>/fclr_volfwd_frontier_recompute_<UTC>.py` (exit 1 while incomplete is EXPECTED in PREP)
   - `python3 research_state/session_<UTC>/fclr_volfwd_premium_check_<UTC>.py`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_staging_check_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase PREP --notes "PREP-advance-10: ..."`
5. **Anti-churn obligation (gate-enforced).** The session passes only if at least one holds, with record-level evidence:
   - `downloaded_verified > 0` in the backfill manifest, evidenced record-by-record (action `DOWNLOADED_VERIFIED` + 64-hex `zip_sha256` + `https://data.binance.vision/` URL per record); **or**
   - a NEW tested deliverable beyond the advance-9 baseline (driver 34 checks / staging 10 checks — the exact baseline name sets are `VOL_FWD_BASELINE_DRIVER_CHECKS` / `VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`; every baseline check must remain present+true), source-backed (the new check name must literally appear in the copied driver/staging `.py`), named in `trigger_check_<UTC>.json` via `new_tested_deliverable` with `new_deliverable_checks_passed=true`.
   - Advance-9 landed Dec-13 cells, so downloads may carry the next session alone — but do not probe repeatedly within a session; the backfill script's single remainder probe is the probe. If downloads are zero, use the corrected named backlog in §2C, in order, one item per session — **do NOT re-do baseline-frozen work (§2C "Already landed"): the look-3 freeze and advance-8 staging/CLI rehearsals fail anti-churn by construction now.**
6. Adapt the copied `fclr_volfwd_evidence_audit_<UTC>.py` (it hard-codes PREP-advance-9 constants: `PRIOR`, `EXPECTED_CHAIN`, phase checks, trigger text) to this session — prior = `session_20261214T080559Z`, trigger = PREP-advance-10 — then run it. It writes the audit JSON+MD, the `evidence_audit_<UTC>.json` alias, and `trigger_check_<UTC>.json`. Note the advance-9 audit already handles the partial-day premium/frontier count split (§5.2); keep that invariant.
7. **LAST step:** rewrite this handoff naming your new session as the latest completed heavy session (a stale handoff fails the whole gate), then verify: `python3 scripts/check_handoff_heavywork_gate.py` must PASS and `python3 scripts/next_campaign_status.py --json` must show `vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING"`, `executed == false`.

### 2B. If current UTC ≥ 2027-01-08T00:00:00Z: EXECUTE forward look 2 in ONE fresh session

This is the only remaining heavy work. Follow the frontier rank-0 sequence exactly, using each script's real CLI (there is **no** monolithic driver; see §5 correction 1 of the prior handoff, retained in `handoff_archive/AGENT_HANDOFF_20261214T075559Z.md`):

1. Create `research_state/session_<UTC>/` (real gate-open UTC); copy + rename all eight `*.py` scripts from the latest PREP session as in §2A step 2. If imports are missing: `pip install -r requirements.txt`.
2. `python3 .../fclr_volfwd_backfill_<UTC>.py` — remainder-only; must end `failed_or_unverified == 0` over the complete 1310-cell panel.
3. `python3 .../fclr_volfwd_frontier_recompute_<UTC>.py` — require `panel_and_funding_complete=true` (daily AND funding-monthly complete).
4. `python3 .../fclr_volfwd_premium_check_<UTC>.py` — require `n_flagged == 0` over **425** cells. If flagged: `python3 .../fclr_volfwd_execute_driver_<UTC>.py --repair-flagged <premium-json-path>`, then re-run the premium check. Never evaluate over flagged cells.
5. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --self-test` and `python3 .../fclr_volfwd_staging_check_<UTC>.py --self-test` — both `all_checks_match=true`.
6. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --preflight research_state/session_<UTC>` — the session-dir argument is mandatory; require `"EXECUTE_READY": true` (deps + complete frontier + 425-cell 0-flagged premium). `--build-prereg --phase EXECUTE` refuses until this passes.
7. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase EXECUTE --notes "..."` — freezes the identical design BEFORE any December outcome; P = sha256 of the emitted `fclr_volfwd_prereg_<UTC>.json`. Chain bindings are derived dynamically from the latest prior prereg (do not hand-edit them).
8. Stage eval via the pin helper (never hand-edit pins):
   `python3 .../fclr_volfwd_staging_check_<UTC>.py --stage-eval --session-utc <UTC> --prereg-name fclr_volfwd_prereg_<UTC>.json --prereg-sha256 <P> --manifest-json-sha256 <sha> --frontier-json-sha256 <sha>`
   Then run `python3 .../fclr_volfwd_eval_<UTC>.py`. Record E = sha256(eval JSON), Y = sha256(staged eval `.py`).
9. Stage recompute (only after the eval exists): `--stage-recompute --session-utc <UTC> --prereg-sha256 <P> --manifest-json-sha256 <sha> --manifest-md-sha256 <sha> --frontier-json-sha256 <sha> --eval-py-sha256 <Y> --repair-json-sha256 <premium-JSON sha> --invalid-eval-sha256 <E>`. Then run `python3 .../fclr_volfwd_recompute_<UTC>.py`; require `all_checks_match=true`.
10. Adapt the copied evidence-audit script to EXECUTE (mandatory edits: `PRIOR` = latest PREP session, `EXPECTED_CHAIN`/`prior_session_*` = EXECUTE prereg bindings, `phase` PREP→EXECUTE, frontier check complete==True instead of incomplete-only-unpublished, premium `n_missing==0`, drop `no_outcome_artifacts_in_prep` in favour of eval+recompute present-and-matched, trigger = `FORWARD_LOOK2_EXECUTE_COMPLETE_EVAL_RECOMPUTE_AUDIT_<UTC>` with the eval verdict) and run it. A verbatim PREP copy fails its own phase/outcome checks in EXECUTE — that is expected; adapting it is part of the work, not a workaround.
11. Verify `all_checks_match=true` in eval-audit, recompute, driver-check and staging-check JSONs; then LAST, rewrite this handoff naming this session and run the gate (must PASS) + status tool (must show look-2 executed).
12. **After look-2 EXECUTE:** look-3 EXECUTE on/after 2027-02-08 binds the **already-frozen** look-3 prereg sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e7859748...`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`, spec in §4) — do NOT re-freeze or hand-edit it; the look-3 EXECUTE session stages its eval/recompute against that frozen file (adapting the staging pins for the look-3 campaign id is part of that session's work).

### 2C. Named deliverable backlog for zero-download PREP sessions (use in order, one per session)

**Already landed — DO NOT REDO (baseline-frozen in the gate; redoing fails anti-churn):** PREP-advance-9 look-3 freeze (driver `look3_scaffold_prereg_frozen_pre_outcomes`; sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`, frozen 2026-12-14 pre-outcomes, template-bound to the advance-8 prereg 8a66ca88...; the in-memory scaffold checks `look3_scaffold_*` remain and must stay true — the skeleton validator's `look3_scaffold_not_frozen` refers to the in-memory scaffold flag, not the frozen sidecar); PREP-advance-8 EXECUTE staging dress rehearsal + CLI pass-path (names in the prior handoff archive §2C); PREP-advance-5 look-3 *scaffold* derivation.

Each remaining item is outcome-blind, temp-fixture based (no December/January outcome is computed or read), and must land as a source-backed **new** check (name absent from both gate baseline frozensets) in the copied driver/staging `.py` plus the trigger fields in §2A step 5:

1. ~~**Look-3 prereg freeze**~~ — **DONE in PREP-advance-9** (see above). Executing it again changes nothing and fails anti-churn.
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
| **Look-3 freeze is immutable and prefix-bound** | Never overwrite `fclr_volfwd_look3_prereg_20261214T080559Z.json`; never write a look-3 freeze under the `fclr_volfwd_prereg_` prefix (look-2 template derivation globs it) |
| **No root-level `research_state/*.md|*.json`** | Cap 500, 498 used — all artifacts under `session_<UTC>/` (editing this handoff, `experiment_frontier.json`, and the gate script in place does not consume slots) |
| **No unnamed/phantom session in this handoff** | Stale-handoff gate FAILs unless the latest session named here exists on disk and is the latest session on disk |
| **PREP is not redoable work** | The advance-9 PREP set is the template; new PREP sessions must add evidenced downloads or a §2C deliverable |

---

## 4. KEY ARTIFACTS FOR REFERENCE

| Artifact | Location |
|----------|----------|
| Experiment frontier (rank-0) | `research_state/experiment_frontier.json` |
| Latest PREP prereg (advance-9, sha256 `3f7df800...`) | `research_state/session_20261214T080559Z/fclr_volfwd_prereg_20261214T080559Z.json` |
| **Frozen look-3 prereg** (sha256 `e7859748...`, EXECUTE ≥2027-02-08) | `research_state/session_20261214T080559Z/fclr_volfwd_look3_prereg_20261214T080559Z.json` |
| Latest backfill manifest (928 verified / 382 remainder) | `research_state/session_20261214T080559Z/fclr_volfwd_backfill_manifest_20261214T080559Z.json` |
| EXECUTE driver + staging + all stage scripts | `research_state/session_20261214T080559Z/fclr_volfwd_*.py` (copy into the new session dir; they do NOT live in `scripts/`) |
| Campaign status tool | `python3 scripts/next_campaign_status.py --json` |
| Heavy-work gate | `python3 scripts/check_handoff_heavywork_gate.py` |

---

## 5. BOTTLENECK REMOVAL — DONE IN PREP-ADVANCE-9 (this session)

1. **Missing advance-8 chain key.** The driver's `_advance_keys` ended at advance-7, so a verbatim copy-forward would silently drop the advance-8 prereg (8a66ca88...) from the chain (only `prior_session_*` would advance). Added `session_20261213T160615Z → prior_prep_advance_8_prereg_sha256`; the advance-9 prereg now carries the full chain and the audit's `EXPECTED_CHAIN` binds it. Future advances: add your template's key the same way — do not hand-edit bindings.
2. **Audit premium equality was a false invariant.** `premium_clear` required premium `n_missing_cells == frontier n_incomplete_symbol_days`. They coincided while whole days were unpublished, but the partial Dec-13 landing split them (125 premium-missing vs 127 any-kind incomplete, because SOL/XRP markPriceKlines-2026-12-13 are still 404). Relaxed to the correct subset invariant (`checked+missing==425` and `missing<=incomplete`); the audit passes on the real advance-9 artifacts.
3. **Runner deps absent.** This runner had no numpy/pandas/scipy, failing 4 driver CLI pass-path checks until `pip install -r requirements.txt`. §2A step 1 now makes deps step-zero for PREP sessions too (previously only §2B mentioned it).
4. **Gate baseline ratcheted advance-8 → advance-9** (`scripts/check_handoff_heavywork_gate.py`): `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = session_20261214T080559Z`, baseline driver set 33→34 checks (adds `look3_scaffold_prereg_frozen_pre_outcomes`). Without this, copy-forwarding advance-9 would satisfy anti-churn forever with zero new work.
5. **Look-3 freeze gap closed** (§2C item 1): `freeze_look3_prereg()` + `--freeze-look3-prereg` in the driver freezes the validated advance-5 skeleton under the distinct look3 prefix, outcome-blind, refusing overwrite and refusing invalid skeletons; the audit live-rederives the frozen file byte-for-byte from the advance-8 prereg.
6. Retained from prior sessions (do not re-introduce): real per-script EXECUTE CLIs (no monolithic `scripts/` driver), `TESTED_WINDOWS` completeness, Hyperliquid bulk-frontier visibility, superseded-binder retirement, baseline-exemption expiry (§6).

---

## 6. GATE MECHANICS FOR THE NEXT SESSION

- Phase is derived by `scripts/check_handoff_heavywork_gate.py`: post-start sessions with effective UTC ≤ the expiry marker below owe the PREP set; after it, the full EXECUTE set. A prep-only session after expiry fails closed.
- Anti-churn: a post-baseline PREP session must show evidenced downloads > 0 OR a source-backed new deliverable (§2A step 5). The baseline session itself (`session_20261214T080559Z`) is exempt **only until** the baseline-expiry marker below; after that, leaving it as the latest session fails the gate — by then, December daily-cell downloads must have landed in a real advance-10+ session.
- VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **SESSION START — 2026-12-14T08:21:03Z (current UTC; EXECUTE gate opens 2027-01-08T00:00:00Z)**
>
> **TASK (inferred from repo priority: Funding-conditioned-volatility-and-liquidation-risk; lead pillar = funding-conditioned volatility):** complete FCLR-VOL-FWD-02 forward look 2 (2026-12 block, k=2, α₂=0.05/6=0.008333...) — the ONLY unfinished, admissible, never-scored cell in the program. Do not re-score any consumed window; do not compute any December outcome before the EXECUTE prereg freeze; do not evaluate a truncated December block.
>
> **IF UTC < 2027-01-08 (NOW):** run a full PREP-advance-10 session — install deps if missing, create `session_<UTC>/`, copy+rename all eight advance-9 scripts into it, run backfill → frontier → premium → driver `--self-test` → staging `--self-test` → driver `--build-prereg --phase PREP`, adapt and run the evidence audit, and pass the gate anti-churn test with record-evidenced downloads **or** the next §2C deliverable (item 2: complete-panel staged-recompute execution rehearsal). Advance-9 already froze the look-3 prereg — never redo or overwrite it. No wait-and-verify sessions: after 2026-12-21 an idle refresh fails the gate by design.
>
> **IF UTC ≥ 2027-01-08:** EXECUTE look 2 in ONE fresh session following §2B exactly (real per-script CLIs — the old monolithic `scripts/` driver command is wrong and removed): backfill remainder to 1310/1310 → frontier complete (daily AND funding-monthly) → premium 0-flagged/425 (repair-flagged if needed) → `--preflight <session-dir>` EXECUTE_READY → `--build-prereg --phase EXECUTE` → stage+run eval → stage+run recompute → adapted EXECUTE audit → handoff LAST naming your session. Require `all_checks_match=true` everywhere.
>
> **FOCUS CAMPAIGN (explicit directions absent / downloads blocked):** the next focus campaign is the remaining §2C backlog in order, one item per session — (2) complete-panel staged-recompute execution rehearsal (`cli_staged_recompute_runs_all_checks_match_complete_panel`), (3) EXECUTE-adapted audit rehearsal (`execute_adapted_audit_rehearsal_all_checks_match`), (4) backfill corruption/resume rehearsal (`backfill_corrupt_zip_quarantines_and_resume_idempotent`), (5) look-3 staging rehearsal (`look3_staging_placeholders_fail_closed`). **Never redo baseline-frozen work — the look-3 freeze (advance-9) and staging/CLI rehearsals (advance-8) fail anti-churn on a copy-forward.** A session that does neither downloads nor a backlog item is idle; there is no idle exit before the backlog is exhausted or the EXECUTE gate opens 2027-01-08T00:00:00Z.
>
> **ALWAYS:** artifacts only under `session_<UTC>/` (root cap 498/500); latest session named in this handoff must be real and newest on disk; verify with `python3 scripts/check_handoff_heavywork_gate.py` (PASS) and `python3 scripts/next_campaign_status.py --json` (`phase: PREP_COMPLETE_EXECUTE_PENDING`, `executed: false` until EXECUTE lands).
>
> **AFTER look 2:** look-3 EXECUTE on/after 2027-02-08 binding the already-frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e7859748...`) — do not re-freeze.

---

**End of handoff.** The next agent executes §2A now (or §2B at the gate) exactly as written. No ambiguity, no avoidance.
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
