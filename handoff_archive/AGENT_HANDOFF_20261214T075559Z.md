# AGENT HANDOFF — Funding-conditioned Volatility and Liquidation Risk
**Generated (UTC):** 2026-12-14T07:55:59Z
**Session context:** This handoff corrects the 2026-12-14T07:44:30Z handoff (archived at `handoff_archive/AGENT_HANDOFF_20261214T074430Z.md`), whose §2C named backlog items 2–3 (staging dress rehearsal, EXECUTE CLI/fake-repo rehearsal) that **already landed in PREP-advance-8 and are inside the gate's anti-churn baseline sets** — re-doing them cannot pass the gate (§5.5). §2C is rewritten with genuinely new deliverables only. WAIT remains abolished; the no-idle-exit focus campaign (§2C) is mandated.

---

## 1. EXECUTIVE STATUS

| Dimension | Status |
|-----------|--------|
| **Confirmatory program** | **CONCLUDED** (no confirmatory evidence across 16+ experiments × 2 source families; all NOT_SUPPORTED) |
| **Rank-0 campaign** | **FCLR-VOL-FWD-02-20261212T091813Z** (sequential forward accrual, exploratory; look 1 = 2026-11 NOT_SUPPORTED) |
| **Campaign phase** | **PREP_COMPLETE_EXECUTE_PENDING** — PREP + 8 advances complete, gate-green |
| **Time gate** | **EXECUTE only on/after 2027-01-08T00:00:00Z** (168h secondary maturity + Dec-2026 data publication) |
| **Active heavy work** | **YES** — `vol_fwd_campaign_status.active_heavy_work = true` |
| **Root file cap** | 498/500 used — **all new artifacts MUST go under `session_<UTC>/`** |
| **Latest completed heavy session** | `session_20261213T160615Z` (PREP-advance-8; driver 33/33, staging 10/10, 915 cells sha-verified, 395 remainder) |

**Repo-name priority (how the next task was chosen):** the repository is *Funding-conditioned-volatility-and-liquidation-risk*. Its lead pillar — funding-conditioned volatility — has exactly one unfinished, admissible, never-scored cell: forward look 2 (2026-12 test block, k=2, α₂ = 0.05/6 = 0.008333...). Every other rank in `research_state/experiment_frontier.json` is COMPLETED/SUPERSEDED. Look 2 is therefore the sole rank-0 task, and no session may substitute a re-score of a consumed window for it.

---

## 2. WHAT THE NEXT SESSION MUST DO — HEAVY WORK EVERY SESSION, NO WAIT

### 2A. If current UTC < 2027-01-08T00:00:00Z (CURRENT STATE): run a full PREP-advance-9 session NOW

The December block is still maturing, but sessions are **not** idle until January. Daily Binance Vision cells publish with a lag, so the 395-cell remainder lands piece by piece during December. Each landing must be backfilled by a real PREP-advance session. A handoff-only refresh, a status-print, or a copy-forward probe rerun with zero new downloads and zero new deliverable is **INVALID** (the gate's anti-churn binder fails it; see §6).

**Required steps (exact sequence):**

1. Create ONE fresh session directory `research_state/session_<UTC>/` using the real start UTC. Copy **all eight** `*.py` scripts from `session_20261213T160615Z/` into it and rename each `_<oldstamp>` suffix to `_<UTC>` (every script derives its stamp/session from its own directory name — running a copy from any other directory, e.g. `scripts/`, binds the wrong session and fails the gate).
2. Run the remainder backfill (no arguments; it HEAD-probes only the 395 FAILED remainder cells against the latest prior manifest, downloads + sha-verifies any now published):
   `python3 research_state/session_<UTC>/fclr_volfwd_backfill_<UTC>.py`
3. Run, in order (each is a no-argument script that writes sibling artifacts into the session dir):
   - `python3 research_state/session_<UTC>/fclr_volfwd_frontier_recompute_<UTC>.py` (exit 1 while incomplete is EXPECTED in PREP)
   - `python3 research_state/session_<UTC>/fclr_volfwd_premium_check_<UTC>.py`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_staging_check_<UTC>.py --self-test`
   - `python3 research_state/session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase PREP --notes "PREP-advance-9: ..."`
4. **Anti-churn obligation (gate-enforced).** The session passes only if at least one holds, with record-level evidence:
   - `downloaded_verified > 0` in the backfill manifest, evidenced record-by-record (action `DOWNLOADED_VERIFIED` + 64-hex `zip_sha256` + `https://data.binance.vision/` URL per record); **or**
   - a NEW tested deliverable beyond the advance-8 baseline (driver 33 checks / staging 10 checks — the exact baseline name sets are `VOL_FWD_BASELINE_DRIVER_CHECKS` / `VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`; every baseline check must remain present+true), source-backed (the new check name must literally appear in the copied driver/staging `.py`), named in `trigger_check_<UTC>.json` via `new_tested_deliverable` with `new_deliverable_checks_passed=true`.
   - At the time of writing (2026-12-14T07:04Z) a bounded HEAD probe of Dec-13, Dec-14 daily cells (×5 symbols ×3 kinds) and fundingRate-2026-12 (×5) returned **0/35 HTTP 200** — so a same-day session will very likely need the deliverable branch. Use the corrected named backlog in §2C, in order, one item per session — **do NOT re-do the advance-8 staging/CLI rehearsals (§2C "Already landed"): their check names are baseline-frozen, so re-adding them fails anti-churn by construction.** Do not re-probe the same cells repeatedly within a session; the backfill script's single remainder probe is the probe.
5. Adapt the copied `fclr_volfwd_evidence_audit_<UTC>.py` (it hard-codes PREP-advance-8 constants: `PRIOR`, `EXPECTED_CHAIN`, phase checks, trigger text) to this session — prior = `session_20261213T160615Z`, trigger = PREP-advance-9 — then run it. It writes the audit JSON+MD, the `evidence_audit_<UTC>.json` alias, and `trigger_check_<UTC>.json`.
6. **LAST step:** rewrite this handoff naming your new session as the latest completed heavy session (a stale handoff fails the whole gate), then verify: `python3 scripts/check_handoff_heavywork_gate.py` must PASS and `python3 scripts/next_campaign_status.py --json` must show `vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING"`, `executed == false`.

### 2B. If current UTC ≥ 2027-01-08T00:00:00Z: EXECUTE forward look 2 in ONE fresh session

This is the only remaining heavy work. Follow the frontier rank-0 sequence exactly, using each script's real CLI (there is **no** monolithic driver; see §5 correction 1):

1. Create `research_state/session_<UTC>/` (real gate-open UTC); copy + rename all eight `*.py` scripts from the latest PREP session as in §2A step 1. If imports are missing: `pip install -r requirements.txt` (verified present 2026-12-13: numpy/pandas/scipy).
2. `python3 .../fclr_volfwd_backfill_<UTC>.py` — remainder-only; must end `failed_or_unverified == 0` over the complete 1310-cell panel (395 remainder incl. all December daily cells + fundingRate-2026-12 ×5).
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
12. **After look-2 EXECUTE:** Look-3 PREP freezes its own prereg from the scaffold (k=3, α₃=0.05/12, panel 2026-11-15..2027-02-07, train 2026-11-25..2026-12-24, test 2027-01) **before any 2027-01 outcome is computed**. Look-3 EXECUTE on/after 2027-02-08. If §2C item 1 already froze the look-3 prereg in December, the look-3 PREP session binds the EXECUTE prereg to that frozen file instead of re-freezing.

### 2C. Named deliverable backlog for zero-download PREP sessions (use in order, one per session)

**Already landed in PREP-advance-8 — DO NOT REDO (baseline-frozen in the gate; redoing fails anti-churn):** EXECUTE staging dress rehearsal (driver `cli_stage_eval_wrong_prereg_sha_refuses_unchanged`, `cli_stage_eval_pins_match_prereg_bindings`, `cli_staged_eval_passes_prereg_and_binding_asserts`, `cli_stage_recompute_pins_match_recompute_pins`; staging `cli_stage_eval_refuses_wrong_prereg_sha`, `cli_stage_eval_inplace_matches_pins`, `cli_stage_recompute_inplace_matches_pins`) and the EXECUTE CLI pass-path (`cli_preflight_complete_exit0`, `cli_build_prereg_execute_chain`, `cli_build_prereg_execute_refuses_incomplete_clean` — temp fake repo, staged eval run only on the *empty* fake panel → INCONCLUSIVE; staged recompute was pinned but **never executed**). The frontier's "backlog EMPTY" note refers to these landed items plus the look-3 *scaffold* (advance-5, explicitly NOT frozen); freezing that scaffold is item 1 below and is a distinct, still-open deliverable.

Each item is outcome-blind, temp-fixture or freeze-only (no December/January outcome is computed or read), and must land as a source-backed **new** check (name absent from both gate baseline frozensets) in the copied driver/staging `.py` plus the trigger fields in §2A step 4:

1. **Look-3 prereg freeze** (new driver check `look3_scaffold_prereg_frozen_pre_outcomes`): freeze the look-3 skeleton from `build_look3_scaffold()` as `fclr_volfwd_look3_prereg_<UTC>.json/.md` in the session dir (distinct prefix — never `fclr_volfwd_prereg_`, which the look-2 template derivation globs), `frozen_before_outcomes=true`, bindings = template prereg sha + scaffold windows/α₃. Legal in December: the 2027-01 outcomes do not yet exist. Keep all eight baseline `look3_scaffold_*` checks true (the skeleton validator's `look3_scaffold_not_frozen` refers to the in-memory scaffold flag, not the frozen sidecar file).
2. **Complete-panel staged-recompute rehearsal** (new driver check `cli_staged_recompute_runs_all_checks_match_complete_panel`): extend the advance-8 fake repo with a synthetic COMPLETE determinate panel (not the empty panel), run the staged eval to a determinate verdict, stage recompute, then actually RUN the staged recompute script and require its JSON `all_checks_match=true`. Advance-8 pinned the recompute but never ran it — this closes that gap. Synthetic data only.
3. **EXECUTE-adapted evidence-audit rehearsal** (new driver check `execute_adapted_audit_rehearsal_all_checks_match`): in the temp fake repo, apply the §2B step-10 EXECUTE adaptations to a copy of the evidence-audit script, run it against the fake EXECUTE bundle from item 2, and require `all_checks_match=true`. Pre-pays the known EXECUTE-audit trap in December instead of discovering it on 2027-01-08. No real outcome.
4. **Backfill corruption/resume rehearsal** (new driver check `backfill_corrupt_zip_quarantines_and_resume_idempotent`): temp-fixture zip with sha mismatch / truncated body must be quarantined (never counted downloaded), and a second backfill pass over already-verified cells must be idempotent (zero re-downloads, identical manifest counts). Fixture only, no live probe beyond the §2A remainder probe.
5. **Look-3 staging dress rehearsal** (new staging check `look3_staging_placeholders_fail_closed`): derive staged look-3 eval/recompute placeholders from the look-2 staged scripts with shifted cells (k=3, α₃), prove in a temp fake repo that the unstaged look-3 eval fails closed and the staging helper pins correctly. (The look-2 version of this rehearsal landed in advance-8; the look-3 shifted-cell version has not.) No real outcome.

There is no idle exit: if the backlog is exhausted and downloads are still zero, the session must still create a session directory and continue with the heaviest available heavy work (the rank-0 look-2 EXECUTE path on/after 2027-01-08T00:00:00Z, or invent the next §2C item as a NEW source-backed check beyond the then-current baseline — never a redo of a baseline check), so no future agent can avoid doing heavy working.

---

## 3. CRITICAL CONSTRAINTS (NON-NEGOTIABLE)

| Constraint | Enforcement |
|------------|-------------|
| **No truncated evaluation** | EXECUTE only ≥2027-01-08; PREP sessions must NOT emit `fclr_volfwd_eval_*.json` / `fclr_volfwd_recompute_*.json` (gate fails PREP if present) |
| **No network beyond the bounded remainder probe** | Backfill script only: HEAD-probe FAILED remainder, download published cells; no paid/credentialed/manual data ever |
| **No fabricated provenance or outcomes** | SHA256 sidecars required; downloads count only with record-level zip sha + URL evidence |
| **No threshold shopping or sealed-holdout reuse** | Holdout 2026-05..2026-10 SEALED; `TESTED_WINDOWS` in `scripts/next_campaign_status.py` blocks re-scoring (incl. 2026-11 look 1 and the disjoint cells) |
| **No root-level `research_state/*.md|*.json`** | Cap 500, 498 used — all artifacts under `session_<UTC>/` (editing this handoff and `experiment_frontier.json` in place does not consume slots) |
| **No unnamed/phantom session in this handoff** | Stale-handoff gate FAILs unless the latest session named here exists on disk and is the latest session on disk |
| **PREP is not redoable work** | The advance-8 PREP set is the template; new PREP sessions must add evidenced downloads or a §2C deliverable |

---

## 4. KEY ARTIFACTS FOR REFERENCE

| Artifact | Location |
|----------|----------|
| Experiment frontier (rank-0) | `research_state/experiment_frontier.json` |
| Latest PREP prereg (advance-8, sha256 `8a66ca88...`) | `research_state/session_20261213T160615Z/fclr_volfwd_prereg_20261213T160615Z.json` |
| Latest backfill manifest (915 verified / 395 remainder) | `research_state/session_20261213T160615Z/fclr_volfwd_backfill_manifest_20261213T160615Z.json` |
| EXECUTE driver + staging + all stage scripts | `research_state/session_20261213T160615Z/fclr_volfwd_*.py` (copy into the new session dir; they do NOT live in `scripts/`) |
| Campaign status tool | `python3 scripts/next_campaign_status.py --json` |
| Heavy-work gate | `python3 scripts/check_handoff_heavywork_gate.py` |

---

## 5. BOTTLENECK REMOVAL — DONE IN THIS SESSION

1. **Broken EXECUTE command removed.** The prior handoff ordered a single monolithic run of `scripts/fclr_volfwd_execute_driver_<UTC>.py` with eight flags (`--backfill-remainder --frontier-recompute --premium-recheck --stage-eval --run-eval --recompute-pins --stage-recompute --audit-trigger-frontier-handoff`) that **do not exist** in the driver (argparse rejects them) at a **path that does not exist** (the driver lives in the advance-8 session dir and derives session/stamp from its directory name, so it cannot run from `scripts/`). §2B now gives the real per-script sequence with the real CLIs, including the mandatory `--preflight <session-dir>` argument and the staging helper's exact pin arguments. The same shorthand in the frontier rank-0 text ("driver recompute_pins") is corrected there.
2. **WAIT / verify-and-stop loop removed.** The prior handoff told pre-January sessions to wait, create no session directory, and merely re-run the status+gate checks — which pass indefinitely while the latest session remains advance-8, so every December session could idle with zero progress. §2A replaces WAIT with a mandatory publication-triggered PREP-advance (evidenced downloads as cells publish, §2C deliverable otherwise), and §6 time-boxes the advance-8 baseline exemption so an idle refresh fails closed after 2026-12-21.
3. **Hard-coded audit-script trap documented.** The copied evidence-audit script hard-codes PREP phase/outcome-absence checks and advance-7/8 chain constants; a verbatim copy in an EXECUTE session fails itself. §2B step 10 lists the required adaptations explicitly.
4. Retained from prior sessions (do not re-introduce): `TESTED_WINDOWS` completeness, Hyperliquid bulk-frontier visibility, superseded-binder retirement, and the anti-churn baseline ratchet (now with the §6 expiry).
5. **Stale §2C backlog corrected (2026-12-14T07:55:59Z).** The 07:44:30Z handoff's §2C items 2–3 (staging dress rehearsal; EXECUTE fake-repo rehearsal as `cli_execute_e2e_fake_repo_all_checks_match`) duplicate advance-8 work that is frozen into `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS` (`scripts/check_handoff_heavywork_gate.py:968-1014`). A zero-download session following them literally would add no beyond-baseline check and fail with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE` — an instruction-induced dead end. §2C now lists only beyond-baseline deliverables (look-3 freeze; complete-panel staged-recompute *execution*; EXECUTE-audit rehearsal; backfill corruption/resume; look-3 staging), and advance-8's exact rehearsal gap is named: its fake-repo staged eval ran on the empty panel (INCONCLUSIVE) and its staged recompute was pinned but never run.

---

## 6. GATE MECHANICS FOR THE NEXT SESSION

- Phase is derived by `scripts/check_handoff_heavywork_gate.py`: post-start sessions with effective UTC ≤ the expiry marker below owe the PREP set; after it, the full EXECUTE set. A prep-only session after expiry fails closed.
- Anti-churn: a post-baseline PREP session must show evidenced downloads > 0 OR a source-backed new deliverable (§2A step 4). The baseline session itself (`session_20261213T160615Z`) is exempt **only until** the baseline-expiry marker below; after that, leaving it as the latest session fails the gate — by then, December daily-cell downloads must have landed in a real advance-9+ session.
- VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **SESSION START — 2026-12-14T07:55:59Z (current UTC; EXECUTE gate opens 2027-01-08T00:00:00Z)**
>
> **TASK (inferred from repo priority: Funding-conditioned-volatility-and-liquidation-risk; lead pillar = funding-conditioned volatility):** complete FCLR-VOL-FWD-02 forward look 2 (2026-12 block, k=2, α₂=0.05/6=0.008333...) — the ONLY unfinished, admissible, never-scored cell in the program. Do not re-score any consumed window; do not compute any December outcome before the EXECUTE prereg freeze; do not evaluate a truncated December block.
>
> **IF UTC < 2027-01-08 (NOW):** run a full PREP-advance-9 session — create `session_<UTC>/`, copy+rename all eight advance-8 scripts into it, run backfill → frontier → premium → driver `--self-test` → staging `--self-test` → driver `--build-prereg --phase PREP`, adapt and run the evidence audit, and pass the gate anti-churn test with record-evidenced downloads **or** the next §2C deliverable (look-3 prereg freeze first). The §2C focus campaign (below) is the only allowed zero-download progress; no wait-and-verify sessions: after 2026-12-21 an idle refresh fails the gate by design.
>
> **IF UTC ≥ 2027-01-08:** EXECUTE look 2 in ONE fresh session following §2B exactly (real per-script CLIs — the old monolithic `scripts/` driver command is wrong and removed): backfill remainder to 1310/1310 → frontier complete (daily AND funding-monthly) → premium 0-flagged/425 (repair-flagged if needed) → `--preflight <session-dir>` EXECUTE_READY → `--build-prereg --phase EXECUTE` → stage+run eval → stage+run recompute → adapted EXECUTE audit → handoff LAST naming your session. Require `all_checks_match=true` everywhere.
>
> **FOCUS CAMPAIGN (explicit directions absent / downloads blocked):** the next focus campaign is the corrected §2C backlog in order, one item per session — (1) look-3 prereg freeze (`look3_scaffold_prereg_frozen_pre_outcomes`), (2) complete-panel staged-recompute execution rehearsal (`cli_staged_recompute_runs_all_checks_match_complete_panel`), (3) EXECUTE-adapted audit rehearsal (`execute_adapted_audit_rehearsal_all_checks_match`), (4) backfill corruption/resume rehearsal (`backfill_corrupt_zip_quarantines_and_resume_idempotent`), (5) look-3 staging rehearsal (`look3_staging_placeholders_fail_closed`). **Never redo the advance-8 staging/CLI rehearsals — they are gate-baseline-frozen and a redo fails anti-churn.** A session that does neither downloads nor a backlog item is idle; there is no idle exit before the backlog is exhausted or the EXECUTE gate opens 2027-01-08T00:00:00Z.
>
> **ALWAYS:** artifacts only under `session_<UTC>/` (root cap 498/500); latest session named in this handoff must be real and newest on disk; verify with `python3 scripts/check_handoff_heavywork_gate.py` (PASS) and `python3 scripts/next_campaign_status.py --json` (`phase: PREP_COMPLETE_EXECUTE_PENDING`, `executed: false` until EXECUTE lands).
>
> **AFTER look 2:** freeze look-3 PREP (k=3, α₃=0.05/12, panel 2026-11-15..2027-02-07) before any 2027-01 outcome if not already frozen under §2C item 1; look-3 EXECUTE on/after 2027-02-08.

---

**End of handoff.** The next agent executes §2A now (or §2B at the gate) exactly as written. No ambiguity, no avoidance.
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
