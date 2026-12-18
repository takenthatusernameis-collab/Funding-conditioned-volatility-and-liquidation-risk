# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261218T064417Z; updated 2026-12-18T06:44:17Z)

## REPOSITORY: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-18T06:44:17Z

**TASK_ID: VOL_FWD_ADVANCE29_ITEM10_DUE_20261221T000000Z**
**REFRESH_UTC: 20261218T064417Z**

### PRIORITIZATION BY REPO NAME (two halves)
- **Half 1 — Funding-conditioned volatility: RANK-0 ACTIVE.** `FCLR-VOL-FWD-02-20261212T091813Z`, forward look 2 (2026-12, k=2, α₂≈0.00833). PREP is complete through **advance-28** (`session_20261218T055600Z`; item 9 `look3_execute_staging_boundary_all_checks_match` LANDED; driver 57/57, staging 13/13, audit 20/20 `all_checks_match=true`; PREP prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`; backfill 975 sha-verified / 335 HEAD-probed remainder / 0 downloaded; frontier 110 unpublished symbol-days + 5 funding-monthly missing; premium 315 checked / 0 flagged / 110 missing). The next heavy action is **PREP-advance-29 with item 10** — ONE new source-backed check beyond the advance-28 57/13 baseline, OR record-evidenced downloads. EXECUTE look 2 is gated `2027-01-08T00:00:00Z`; look-3 EXECUTE is gated `2027-02-08T00:00:00Z` against frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`).
- **Half 2 — Liquidation risk: EXHAUSTED/NEGATIVE for confirmatory purposes.** `FCLR-LIQ-CONTAGION-001` NOT_SUPPORTED; `FCLR-GAP-TRACKA-03` calibration decision `DEPLOY_WITH_RECALIBRATION` (rank 31 completed); `FCLR-LIQ-RISK-PROGRAM-CLOSURE-02` COMPLETE; `FCLR-LIQ-XSEC`/FORWARD `EXPLORATORY_NULL`. Do not reopen liquidation work unless a new admissible source or data release appears; the active repo-name frontier is Half 1.

**THE NEXT HEAVY ACTION IS PREP-ADVANCE-29 WITH ITEM 10.** Before `2026-12-21T00:00:00Z` the next session MUST land advance-29 with a NEW source-backed check BEYOND the advance-28 57/13 baseline (recommended concrete item 10: `look3_execute_staging_pipeline_e2e_all_checks_match`, a STAGING-kind full-pipeline e2e) OR a record-evidenced downloads backfill (`downloaded_verified>0` with per-record zip sha256+URL). After that timestamp an idle/handoff-only/status/probe-only refresh with latest still `session_20261218T055600Z` FAILS the heavy-work gate (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`; baseline grandfather `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z`). The grandfather is a gate delay, NOT authorization to idle: the handoff task is mandatory before it, and a handoff-only refresh before it is invalid by handoff even though the gate grandfather delays the failure.

**SESSION TEMPLATE:** `session_20261218T055600Z` (advance-28, latest/template; PREP prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`; driver 57/57, staging 13/13, audit 20/20 `all_checks_match=true`). **ANTI-CHURN BASELINE IS NOW THIS SESSION (57 driver checks / 13 staging), NOT advance-26/27.**

**RANK-0 CAMPAIGN:** `FCLR-VOL-FWD-02-20261212T091813Z` (look 2, 2026-12, k=2, α₂≈0.00833) — PREP complete; EXECUTE gated `2027-01-08T00:00:00Z`. Look-3 sidecar `FCLR-VOL-FWD-03-20261214T080559Z` frozen (k=3, α₃=0.05/12, EXECUTE gated `2027-02-08T00:00:00Z`).

**NEXT HEAVY ACTION (MANDATORY — NO IDLE EXIT):**
```
PREP-advance-29 NOW (while UTC < 2026-12-21T00:00:00Z):
  1. Create session: scripts/prepare_volfwd_session.py from template session_20261218T055600Z
  2. DECLARE A ROUTE UP FRONT (one of two, not both, not neither):
        --downloads                    # if new Dec-2026 daily/funding cells published on Binance Vision (record-evidenced downloaded_verified>0)
        --deliverable-staging-check <NEW item-10 check>  # zero-download §2C deliverable; MUST be a genuinely new STAGING-kind check BEYOND the advance-28 57/13 baseline
  3. Land the new check in the COPIED staging .py BEFORE --self-test (anti-churn: present+true in the copied staging source and named in trigger_check_<UTC>.json with new_deliverable_checks_passed=true; the new name must NOT be any of the 57/13 baseline names and must NOT be a driver-kind check)
  4. Run, IN ORDER:
        backfill remainder (downloaded_verified>0 or deliverable route)
        frontier recompute (daily + funding)
        premium check (0 flagged / 425 when complete; PREP may be partial-unpublished with 0 flagged)
        driver --self-test (57/57)
        staging --self-test (14/14 incl. item 10)
        driver --build-prereg --phase PREP
        adapted evidence audit (20/20 incl. staging_deliverable_present_and_true for item 10)
  5. Rewrite AGENT_HANDOFF.md LAST, naming the new session_<UTC>/ as template/latest
```

**ITEM 10 (RECOMMENDED CONCRETE CHECK):** `look3_execute_staging_pipeline_e2e_all_checks_match` — a staging-level look-3 EXECUTE full-pipeline rehearsal with the complete-frontier and 425-cell premium gates live: stage the look-3 eval against the frozen sidecar, run it on a synthetic complete 2027-01 panel, re-stage the recompute with post-eval pins, run the recompute to `all_checks_match=true`, and run the EXECUTE-adapted audit/trigger, proving the staging bundle reproduces the verdict and the date gate still refuses before `2027-02-08T00:00:00Z`. This is the staging-layer counterpart to advance-26's driver-level look-3 e2e (`look3_execute_end_to_end_rehearsal_all_checks_match`, BASELINE — DO NOT RE-LAND) and advance-28's staging boundary (`look3_execute_staging_boundary_all_checks_match`, BASELINE — DO NOT RE-LAND).

**ADVANCE-29 ACCEPTANCE EVIDENCE (what the next session must leave behind):**
- Fresh `session_<UTC>/` with the 8 stage scripts + backfill/frontier/premium/driver/staging/audit/trigger artifacts, no zero-byte placeholders, all JSON content-bound to the new session + campaign.
- `trigger_check_<UTC>.json`: session/campaign/trigger_fired true; `new_tested_deliverable` = item-10 name (or downloads route); `new_deliverable_checks_passed` true; `prep_verdict=PREP_ADVANCE29_COMPLETE_NO_OUTCOME_COMPUTED`; `next_required_action=EXECUTE forward look 2 on/after 2027-01-08`.
- Driver check 57/57 (or 57 + new), staging 14/14 if the new staging check is declared, evidence audit `all_checks_match=true`, PREP prereg frozen with sha, backfill manifest counts consistent, frontier complete only if the route is downloads, premium 0 flagged (425 when complete; partial-unpublished 0 flagged allowed in PREP).
- `AGENT_HANDOFF.md` rewritten LAST, naming the new `session_<UTC>/` as template/latest and the new baseline ratchet if item 10 is accepted.

**FORBIDDEN (gate FAIL):**
- Idle/handoff-only/status/probe-only rerun after `2026-12-21T00:00:00Z` with latest still `055600Z` — INVALID (baseline grandfather expiry). A handoff-only/status/probe-only refresh BEFORE that timestamp is also invalid by handoff; never present it as a completed advance.
- Reusing advance-28's 57-driver/13-staging check set as the advance-29 deliverable (anti-churn baseline is now 055600Z/57/13; a rebound copy-forward fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).
- Re-scoring consumed windows (2024-01/02 train-infeasible traps; 2026-11 look 1 consumed; 2026-12 look 2 consumed as PREP history).
- Re-freezing or hand-editing the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`).
- Writing root-level `research_state/*.md|*.json` (cap 499/500).
- Leaving a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL).
- Selecting `083221Z` (incomplete), `071500Z`/181607Z/230558Z (older advances), or `055600Z` as a non-template when a newer on-disk session exists — only the latest/template is selectable.

**GRANDFATHER EXPIRY (TWO MARKERS — DO NOT CONFUSE):**
- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — PREP→EXECUTE phase boundary for the forward-look binder (look-2 EXECUTE `2027-01-08`; look-3 sidecar EXECUTE `2027-02-08`). Before this, a PREP-advance session owes the PREP set (no eval/recompute outcomes); after it, the full EXECUTE set is owed. The 2026-12-21 date is NOT this marker.
- `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` — anti-churn baseline exemption for `session_20261218T055600Z` ends. Before it, the baseline session is exempt from the downloads/new-deliverable test; after it, an idle/handoff-only refresh with latest still 055600Z FAILS `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`.

**NEXT FOCUS CAMPAIGN (MANDATORY — ADVANCE-29 / ITEM 10, AFTER ITEM 9 LANDED):**
- **Campaign:** `FCLR-VOL-FWD-02-20261212T091813Z` advance-29 (PREP), one new source-backed check or evidenced downloads. The repo name mandates this because Half 1 (funding-conditioned volatility) is the only active half; Half 2 (liquidation risk) is closed/negative. This is the next focus, not a redo of item 9.
- **Deliverable:** `look3_execute_staging_pipeline_e2e_all_checks_match` (recommended concrete item 10, staging kind) or a downloads route. It must be genuinely new beyond the 57/13 baseline, source-backed, present+true in the copied staging `.py` before `--self-test`, and named in the trigger JSON with `new_deliverable_checks_passed=true`. Never a copy-forward of advance-28's 57/13 checks and never a rerun of item 9.
- **Why it cannot be avoided:** the anti-churn baseline is ratcheted to `session_20261218T055600Z` (57/13); after `2026-12-21T00:00:00Z` an idle/handoff-only refresh fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`. Before that timestamp the handoff still makes advance-29 mandatory; a refresh-only session is not an advance and must not be presented as completing the deadline.
- **Sequence after advance-29:** EXECUTE look 2 in ONE fresh session on/after `2027-01-08T00:00:00Z` (backfill to 1310/1310, frontier complete daily+funding, premium 0/425, `--preflight EXECUTE_READY`, `--build-prereg --phase EXECUTE`, stage+run eval, stage+run recompute, adapted EXECUTE audit, handoff LAST; require `all_checks_match=true`). Then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding the frozen sidecar (sha256 `e7859748...`); do not re-freeze. Do not re-score any consumed window.

**GATE ENFORCEMENT:**
- `scripts/check_handoff_heavywork_gate.py` — vol_fwd two-phase binder; ANTI-CHURN BASELINE NOW `session_20261218T055600Z` with 57 driver checks ratcheted in (advance-28) / 13 staging; PREP→EXECUTE boundary `20270108T000000Z`; baseline grandfather `20261221T000000Z`. Current result: PASS (`heavy_session=session_20261218T055600Z`, reason_code OK, failures=[]).
- `scripts/next_campaign_status.py` (vol_fwd_campaign_status) — RANK-0 `FCLR-VOL-FWD-02` PREP complete / EXECUTE pending 2027-01-08; look-3 sidecar frozen.
- `scripts/fclr_campaign_gate.py --arm all` (Arm A+B+F definition of done) — current result **19/19 PASS** after runtime dependencies installed 2026-12-18T06:42Z (A0 unblocked).

**KEY SCRIPTS:**
- `scripts/prepare_volfwd_session.py` — fail-closed copy-forward helper (18/18 tests); `--downloads` / `--deliverable-check` (driver kind) / `--deliverable-staging-check` (staging kind) + description; refuses a check name already present in the template; `--advance` fail-closed against derived generation; `--dry-run`.
- `scripts/fclr_volfwd_execute_driver_<session>.py` — driver with CLI checks incl. `look3_execute_end_to_end_rehearsal_all_checks_match` (advance-26, now baseline) and the new item-10 check when landed.
- `scripts/fclr_volfwd_staging_check_<session>.py` — staging dress rehearsal incl. look-3 placeholders/2027-02-08 boundary.
- `scripts/check_handoff_heavywork_gate.py` — the machine-enforced single-durable-handoff/heavy-work gate (read-only, no outcome reads).
- `scripts/fclr_campaign_gate.py --arm all` — Arm A+B+F definition of done; 19/19.

**BOTTLENECKS REMOVED / TRIAGE (do not re-introduce):**
- Runtime dependency sink removed 2026-12-18T06:42Z: `/usr/bin/python3` had no numpy/pandas/scipy/pyarrow; installed `requirements.txt`; `--arm all` 19/19, helper 18/18. A fresh runner must still `pip install -r requirements.txt`.
- Stale rank-0 frontier removed: `experiment_frontier.json` synced to advance-28/item 9 (055600Z; 57/13/20; prereg sha `6e1d6576...`) and next advance-29/item 10.
- Gate anti-churn baseline ratcheted to advance-28/item 9: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` is now `session_20261218T055600Z` with 57/13 baseline checks (items 8+9 added to the frozensets; tests 63/63 PASS). This closes the copy-forward hole where rebounding the 57/13 advance-28 set could pass as advance-29 with zero new work. Baseline grandfather marker `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` makes the 12-21 mandate gate-enforced; PREP→EXECUTE phase grandfather remains 20270108.
- Copy-forward mechanised by `prepare_volfwd_session.py`; route flags `--downloads` / `--deliverable-check` / `--deliverable-staging-check` rewire trigger/prose/campaign_status/gate_binder.
- Template stale anchor auto-repaired; missing prior_prep_advance_N audit output fields backfilled; pinned look-3 re-derivation re-verified.
- Session triage codified: `055600Z` latest/template (advance-28); `230558Z` advance-27 prior/superseded; `181607Z` advance-26 older; `083221Z` incomplete; `071500Z` older advance. Only the latest/template is selectable. A handoff-only/status/probe refresh without a new `session_<UTC>/` carrying a new deliverable or evidenced downloads is NOT an advance.
- Advance-28 item 9 landed: staging look-3 boundary with complete-frontier/425-premium gates live; staging 13/13, audit 20/20, driver 57/57.
- Advance-28 handoff names the latest disk session, eliminating `HANDOFF_STALE_LATEST_SESSION`.
- Staging deliverable route uses `--deliverable-staging-check` (driver-kind flag would refuse a staging-only check).
- Advance-28 driver rehearsal fixture carries the new staging check, so the EXECUTE-adapted audit rehearsal passes on staging-route sessions.
- Advance-29 dry-run verified: `--advance 29` accepted, template 055600Z, deliverable kind=staging; helper 18/18.

**SESSION TRIAGE:**
- `session_20261218T055600Z` — advance-28, latest/template, valid (item 9 LANDED).
- `session_20261217T230558Z` — advance-27, prior template, superseded as latest.
- `session_20261217T181607Z` — advance-26, older advance, superseded.
- `session_20261217T091916Z` — advance-24 history.
- `session_20261217T083221Z` — incomplete (no prereg/trigger/audit), superseded; do not select.
- `session_20261217T071500Z` — older advance, superseded; do not select.
- Rule: only the latest/template is selectable; any newer on-disk session must be recorded and checked in the handoff, or the gate fails `HANDOFF_STALE_LATEST_SESSION`.

**DEPENDENCIES:** `numpy 2.5.5`, `pandas 3.1.2`, `scipy 1.18.1`, `pyarrow 26.0.1` (installed 2026-12-18T06:42Z; already in requirements.txt), `requests`, `pytest`. EXECUTE must still `pip install -r requirements.txt` on a fresh runner.

**SINGLE DURABLE HANDOFF / ARCHIVE:** `AGENT_HANDOFF.md` at repo root is the sole active durable handoff; the gate reads this file alone. This refresh has an archival copy at `handoff_archive/INITIAL_TASK_MESSAGE_20261218T064417Z.md`. No other root `AGENT_HANDOFF_*.md` or root initial-task file is authoritative; old files under `handoff_archive/` are history (some marked `.superseded`/`.obsolete`).

**REFRESH LOG (TIMESTAMPED):**
- 2026-12-18T06:39:50Z — Handoff refreshed; advance-28/item 9 landed and named as template; advance-29/item 10 mandatory before 2026-12-21T00:00:00Z; gate PASS.
- 2026-12-18T06:44:17Z — this refresh: runtime dependency sink removed (stdlib-only `/usr/bin/python3` → installed numpy/pandas/scipy/pyarrow; `--arm all` 19/19; helper 18/18); stale rank-0 frontier synced to advance-28/item 9 and next advance-29/item 10; gate anti-churn baseline ratcheted to advance-28/item 9 (`VOL_FWD_ANTI_CHURN_BASELINE_SESSION` = `session_20261218T055600Z`, 57/13 baseline checks, items 8+9 in frozensets) closing the copy-forward hole and making the 12-21 mandate gate-enforced via `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` (phase grandfather stays 20270108); helper dry-run verified for the exact advance-29 staging-kind command; no new heavy session; latest/template remains `session_20261218T055600Z`; archive copy written.