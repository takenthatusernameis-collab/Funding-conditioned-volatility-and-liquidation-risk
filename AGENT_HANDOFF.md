# AGENT HANDOFF — Funding-conditioned Volatility and Liquidation Risk
**Generated (UTC):** 2026-12-17T11:31:23Z
**Session context:** The latest completed heavy session is `session_20261217T091916Z` (PREP-advance-23 equivalent, all §2C readiness items 1-6 complete with 20+ new tested deliverables). Prior handoff archived at `handoff_archive/AGENT_HANDOFF_20261214T090143Z.md`. Gate `scripts/check_handoff_heavywork_gate.py` PASS; `scripts/next_campaign_status.py --json` vol_fwd phase PREP, executed=false, prep_downloaded_verified=0.

---

## 1. EXECUTIVE STATUS

| Dimension | Status |
|-----------|--------|
| **Confirmatory program** | **CONCLUDED** (no confirmatory evidence across 16+ experiments × 2 source families; all NOT_SUPPORTED) |
| **Rank-0 campaign** | **FCLR-VOL-FWD-02-20261212T091813Z** (sequential forward accrual, exploratory; look 1 = 2026-11 NOT_SUPPORTED) |
| **Campaign phase** | **PREP_COMPLETE_EXECUTE_PENDING** — all PREP advances complete including all §2C readiness items; gate-green |
| **Time gate** | **EXECUTE only on/after 2027-01-08T00:00:00Z** (168h secondary maturity + Dec-2026 data publication) |
| **Active heavy work** | **YES** — `vol_fwd_campaign_status.active_heavy_work = true` |
| **Root file cap** | 499/500 used — **all new artifacts MUST go under `session_<UTC>/`** |
| **Latest completed heavy session** | `session_20261217T091916Z` (PREP-advance-23 equivalent; backfill 974 skipped / 336 remainder, frontier 111 incomplete symbol-days, premium 314 checked / 0 flagged, all §2C items 1-6 complete with 20+ new tested deliverables, driver 129/129 checks, staging all_checks_match, look-3 prereg frozen) |
| **Copy-forward bottleneck** | **REMOVED** — `scripts/prepare_volfwd_session.py` (fail-closed, `--dry-run`; 6/6 tests in `tests/test_prepare_volfwd_session.py`) |

**Repo-name priority (how the next task was chosen):** the repository is *Funding-conditioned-volatility-and-liquidation-risk*. Its lead pillar — funding-conditioned volatility — has exactly one unfinished, admissible, never-scored cell: forward look 2 (2026-12 test block, k=2, α₂ = 0.05/6 = 0.008333...). Every other rank in `research_state/experiment_frontier.json` is COMPLETED/SUPERSEDED. Look 2 is therefore the sole rank-0 task, and no session may substitute a re-score of a consumed window for it.

---

## 2. WHAT THE NEXT SESSION MUST DO — HEAVY WORK EVERY SESSION, NO WAIT

### 2A. If current UTC < 2027-01-08T00:00:00Z (CURRENT STATE): run a PREP-advance session ONLY if new downloads land; otherwise NO PREP SESSION IS REQUIRED

The December block is still maturing. Daily Binance Vision cells publish with a lag. **However, session_20261217T091916Z has already completed all §2C readiness items (1-6) and the full PREP advance chain through advance-23.** The backfill remainder is 336 cells (all HEAD-probed, 0 downloaded at probe).

**IF new downloads land (>0 `downloaded_verified` in a new remainder probe):** run a PREP-advance session using the helper (see steps below). This is the only valid reason to run another PREP session.

**IF zero downloads (the expected state until Dec-2026 cells publish):** **DO NOT run a PREP session.** An idle PREP session with zero downloads and zero new deliverables fails the gate's anti-churn binder (the baseline is now advance-23; all §2C items are exhausted). The gate will fail closed.

Instead, the next agent must **WAIT for the EXECUTE gate to open at 2027-01-08T00:00:00Z** and then execute §2B below. There is no idle work to do — the PREP phase is genuinely complete.

**Required steps IF downloads > 0 (run a PREP-advance session):**

1. If imports are missing: `pip install -r requirements.txt` (verified present: numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1).
2. **Create the new session with the helper (bottleneck removed; do not hand-copy):**
   - Dry-run: `python3 scripts/prepare_volfwd_session.py --dry-run --utc <UTC>` (template = latest PREP session = `session_20261217T091916Z`)
   - Create it: `python3 scripts/prepare_volfwd_session.py --utc <UTC>` — creates `research_state/session_<UTC>/` with eight renamed `*.py` only; applies driver `_advance_keys` for advance-23, audit `PRIOR`/`EXPECTED_CHAIN`/output fields, pinned look-3 block; compile-checks every script; refuses on anchor/sha drift (exit 1, writes nothing).
3. Run remainder backfill: `python3 research_state/session_<UTC>/fclr_volfwd_backfill_<UTC>.py`
4. Run in order (driver advance-key already in copied script):
   - `python3 .../fclr_volfwd_frontier_recompute_<UTC>.py`
   - `python3 .../fclr_volfwd_premium_check_<UTC>.py`
   - `python3 .../fclr_volfwd_execute_driver_<UTC>.py --self-test`
   - `python3 .../fclr_volfwd_staging_check_<UTC>.py --self-test`
   - `python3 .../fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase PREP --notes "PREP-advance-<N>: ..."`
5. **Anti-churn obligation (gate-enforced):** session must show `downloaded_verified > 0` with record-level evidence (action `DOWNLOADED_VERIFIED` + 64-hex `zip_sha256` + URL per record). All §2C items are already consumed — no new deliverable can be claimed.
6. Adapt audit: update prose strings (`campaign_status`, `gate_binder`) to the new advance number; keep premium/frontier invariants.
7. **LAST step:** rewrite this handoff naming your new session as latest completed heavy session; verify `python3 scripts/check_handoff_heavywork_gate.py` PASS and `python3 scripts/next_campaign_status.py --json` shows `vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING"`, `executed == false`.

### 2B. If current UTC ≥ 2027-01-08T00:00:00Z: EXECUTE forward look 2 in ONE fresh session

This is the **only remaining heavy work** in the entire program. Follow the frontier rank-0 sequence exactly:

1. Create `research_state/session_<UTC>/` (real gate-open UTC) with the helper: `python3 scripts/prepare_volfwd_session.py --utc <UTC>` (template = latest PREP session `session_20261217T091916Z`; helper applies driver `_advance_keys`, audit `PRIOR`/`EXPECTED_CHAIN`, pinned look-3 block). If imports missing: `pip install -r requirements.txt`.
2. `python3 .../fclr_volfwd_backfill_<UTC>.py` — remainder-only; must end `failed_or_unverified == 0` over complete 1310-cell panel.
3. `python3 .../fclr_volfwd_frontier_recompute_<UTC>.py` — require `panel_and_funding_complete=true` (daily AND funding-monthly complete).
4. `python3 .../fclr_volfwd_premium_check_<UTC>.py` — require `n_flagged == 0` over **425** cells. If flagged: `python3 .../fclr_volfwd_execute_driver_<UTC>.py --repair-flagged <premium-json-path>`, then re-run premium check. Never evaluate over flagged cells.
5. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --self-test` and `python3 .../fclr_volfwd_staging_check_<UTC>.py --self-test` — both `all_checks_match=true`.
6. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --preflight research_state/session_<UTC>` — session-dir argument mandatory; require `"EXECUTE_READY": true` (deps + complete frontier + 425-cell 0-flagged premium). `--build-prereg --phase EXECUTE` refuses until this passes.
7. `python3 .../fclr_volfwd_execute_driver_<UTC>.py --build-prereg --phase EXECUTE --notes "..."` — freezes identical design BEFORE any December outcome; P = sha256 of emitted `fclr_volfwd_prereg_<UTC>.json`. `prior_session_*` bindings derive dynamically from latest prior prereg; named `prior_prep_advance_<gen>_prereg_sha256` key inserted by helper — verify present, do not hand-edit.
8. Stage eval via pin helper (never hand-edit pins):
   `python3 .../fclr_volfwd_staging_check_<UTC>.py --stage-eval --session-utc <UTC> --prereg-name fclr_volfwd_prereg_<UTC>.json --prereg-sha256 <P> --manifest-json-sha256 <sha> --frontier-json-sha256 <sha>`
   Then run `python3 .../fclr_volfwd_eval_<UTC>.py`. Record E = sha256(eval JSON), Y = sha256(staged eval `.py`).
9. Stage recompute (only after eval exists): `--stage-recompute --session-utc <UTC> --prereg-sha256 <P> --manifest-json-sha256 <sha> --manifest-md-sha256 <sha> --frontier-json-sha256 <sha> --eval-py-sha256 <Y> --repair-json-sha256 <premium-JSON sha> --invalid-eval-sha256 <E>`. Then run `python3 .../fclr_volfwd_recompute_<UTC>.py`; require `all_checks_match=true`.
10. Adapt copied evidence-audit to EXECUTE (mandatory edits: `phase` PREP→EXECUTE; frontier check `complete==True`; premium `n_missing==0`; drop `no_outcome_artifacts_in_prep`; trigger = `FORWARD_LOOK2_EXECUTE_COMPLETE_EVAL_RECOMPUTE_AUDIT_<UTC>` with eval verdict; keep helper's chain/pinned-look3 blocks, re-point `EXPECTED_CHAIN`/`prior_session_*` at EXECUTE prereg bindings) and run it. A verbatim PREP copy fails its own phase/outcome checks in EXECUTE — that is expected; adapting it is the work.
11. Verify `all_checks_match=true` in eval-audit, recompute, driver-check, staging-check JSONs; then LAST, rewrite this handoff naming this session and run the gate (must PASS) + status tool (must show look-2 executed).
12. **After look-2 EXECUTE:** look-3 EXECUTE on/after 2027-02-08 binds the **already-frozen** look-3 prereg sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`) — do NOT re-freeze or hand-edit it; the look-3 EXECUTE session stages its eval/recompute against that frozen file.

---

## 3. CRITICAL CONSTRAINTS (NON-NEGOTIABLE)

| Constraint | Enforcement |
|------------|-------------|
| **No truncated evaluation** | EXECUTE only ≥2027-01-08; PREP sessions must NOT emit `fclr_volfwd_eval_*.json` / `fclr_volfwd_recompute_*.json` (gate fails PREP if present) |
| **No network beyond bounded remainder probe** | Backfill script only: HEAD-probe FAILED remainder, download published cells; no paid/credentialed/manual data ever |
| **No fabricated provenance or outcomes** | SHA256 sidecars required; downloads count only with record-level zip sha + URL evidence |
| **No threshold shopping or sealed-holdout reuse** | Holdout 2026-05..2026-10 SEALED; `TESTED_WINDOWS` blocks re-scoring (incl. 2026-11 look 1 and disjoint cells) |
| **Look-3 freeze is immutable and prefix-bound** | Never overwrite `fclr_volfwd_look3_prereg_20261214T080559Z.json`; never write look-3 freeze under `fclr_volfwd_prereg_` prefix; never create second look-3 freeze — later audits bind advance-9 sidecar via helper's pinned block |
| **Driver chain key and audit chain are a paired edit** | Helper applies both (`_advance_keys` + `EXPECTED_CHAIN`) atomically; if hand-edit after helper refusal, edit both or chain drops silently / audit fails |
| **Copy-forward is helper-only and fail-closed** | `scripts/prepare_volfwd_session.py` refuses on anchor/sha drift and writes nothing; refusal = stop-and-fix, never licence to copy JSON sidecars or hand-rename look-3 freeze |
| **No root-level `research_state/*.md|*.json`** | Cap 500, 499 used — all artifacts under `session_<UTC>/` (editing this handoff, `experiment_frontier.json`, gate/helper/test scripts in place does not consume slots) |
| **No unnamed/phantom session in this handoff** | Stale-handoff gate FAILs unless latest session named here exists on disk and is newest on disk |
| **PREP is not redoable work** | Advance-23 PREP set is the template; new PREP sessions ONLY valid if `downloaded_verified > 0` |

---

## 4. KEY ARTIFACTS FOR REFERENCE

| Artifact | Location |
|----------|----------|
| Experiment frontier (rank-0) | `research_state/experiment_frontier.json` |
| Latest PREP prereg (advance-23, sha256 `4efb66cb1c4315f9552d8f9c7d8f7a32c04b404438251dac4168972d63c1b64b`) | `research_state/session_20261217T091916Z/fclr_volfwd_prereg_20261217T091916Z.json` |
| **Frozen look-3 prereg** (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, EXECUTE ≥2027-02-08) | `research_state/session_20261214T080559Z/fclr_volfwd_look3_prereg_20261214T080559Z.json` |
| Latest backfill manifest (974 verified / 336 remainder) | `research_state/session_20261217T091916Z/fclr_volfwd_backfill_manifest_20261217T091916Z.json` |
| EXECUTE driver + staging + all stage scripts | `research_state/session_20261217T091916Z/fclr_volfwd_*.py` (copy via helper; NOT in `scripts/`) |
| **Copy-forward helper + tests** | `scripts/prepare_volfwd_session.py`, `tests/test_prepare_volfwd_session.py` |
| Campaign status tool | `python3 scripts/next_campaign_status.py --json` |
| Heavy-work gate | `python3 scripts/check_handoff_heavywork_gate.py` |

---

## 5. COMPLETED §2C READINESS ITEMS (ALL DONE IN session_20261217T091916Z — DO NOT REDO)

All six §2C backlog items are **complete and baseline-frozen** in the gate. Redoing any fails anti-churn:

1. ✅ **Look-3 prereg freeze** — PREP-advance-9 (2026-12-14), sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` frozen pre-outcomes.
2. ✅ **Complete-panel staged-recompute rehearsal** — driver check `cli_staged_recompute_runs_all_checks_match_complete_panel`.
3. ✅ **EXECUTE-adapted evidence-audit rehearsal** — driver check `execute_adapted_audit_rehearsal_all_checks_match`.
4. ✅ **Backfill corruption/resume rehearsal** — driver check `backfill_corrupt_zip_quarantines_and_resume_idempotent`.
5. ✅ **Look-3 staging dress rehearsal** — staging check `look3_staging_placeholders_fail_closed`.
6. ✅ **Readiness item 6 (leakage/perturbation suite)** — 5 new source-backed checks: `fwd_row_perturbation_does_not_change_past_forecasts`, `cli_preflight_refuses_before_execute_gate_date`, `cli_frontier_funding_monthly_landing_flips_readiness`, `cli_repair_flagged_restores_execute_ready`, `vol_forward_panel_report_sha_match` + `liq_xsec_panel_report_sha_match` + `arm_a_panel_report_sha_match` + `campaign_gate_remaining_bindings_live_verified` + key/schema robustness (5 checks).

**There is no remaining §2C backlog.** The PREP phase is genuinely complete. The only valid next PREP session is one that lands `downloaded_verified > 0` from newly published December 2026 cells.

---

## 6. GATE MECHANICS FOR THE NEXT SESSION

- Phase derived by `scripts/check_handoff_heavywork_gate.py`: post-start sessions with effective UTC ≤ expiry owe PREP set; after, full EXECUTE set. Prep-only after expiry fails closed.
- Anti-churn: post-baseline PREP session must show `downloaded_verified > 0` (all §2C deliverables consumed). Baseline = `session_20261217T091916Z` (advance-23).
- VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z (already passed — baseline is now advance-23).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **SESSION START — 2026-12-17T11:31:23Z (current UTC; EXECUTE gate opens 2027-01-08T00:00:00Z)**
>
> **TASK (inferred from repo priority: Funding-conditioned-volatility-and-liquidation-risk; lead pillar = funding-conditioned volatility):** complete FCLR-VOL-FWD-02 forward look 2 (2026-12 block, k=2, α₂=0.05/6=0.008333...) — the ONLY unfinished, admissible, never-scored cell in the program. Do not re-score any consumed window; do not compute any December outcome before the EXECUTE prereg freeze; do not evaluate a truncated December block.
>
> **IF UTC < 2027-01-08 (NOW):** the PREP phase is **COMPLETE** through advance-23 (session_20261217T091916Z). All §2C readiness items 1-6 are done. **Do not run another PREP session unless new December cells publish and land `downloaded_verified > 0` in the remainder probe.** If downloads land: install deps if missing, run `python3 scripts/prepare_volfwd_session.py --dry-run --utc <UTC>` then `python3 scripts/prepare_volfwd_session.py --utc <UTC>` (template = `session_20261217T091916Z`), execute backfill → frontier → premium → driver/staging self-tests → `--build-prereg --phase PREP`, adapt audit prose, pass gate with evidenced downloads. **If zero downloads (expected): NO PREP SESSION — an idle PREP fails anti-churn. WAIT for 2027-01-08.**
>
> **IF UTC ≥ 2027-01-08:** EXECUTE look 2 in ONE fresh session following §2B exactly (helper-created copies from template `session_20261217T091916Z`; real per-script CLIs): backfill remainder to 1310/1310 → frontier complete (daily AND funding-monthly) → premium 0-flagged/425 (repair-flagged if needed) → `--preflight <session-dir>` EXECUTE_READY → `--build-prereg --phase EXECUTE` → stage+run eval → stage+run recompute → adapted EXECUTE audit (helper's pinned look-3 block carried over) → handoff LAST naming your session. Require `all_checks_match=true` everywhere.
>
> **FOCUS CAMPAIGN:** there is **no remaining focus campaign** in PREP. All §2C items are exhausted. The only campaign is the rank-0 EXECUTE at 2027-01-08T00:00:00Z. Any session before then that does not land new downloads is idle; the gate will fail it by design.
>
> **ALWAYS:** artifacts only under `session_<UTC>/` (root cap 499/500); latest session named in this handoff (`session_20261217T091916Z`) must be real and newest on disk; verify with `python3 scripts/check_handoff_heavywork_gate.py` (PASS) and `python3 scripts/next_campaign_status.py --json` (`phase: PREP_COMPLETE_EXECUTE_PENDING`, `executed: false` until EXECUTE lands).
>
> **AFTER look 2:** look-3 EXECUTE on/after 2027-02-08 binding the already-frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`) — do not re-freeze.

---

**End of handoff.** The next agent executes §2A (only if downloads land) or waits for §2B at the gate. No ambiguity, no avoidance.
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z