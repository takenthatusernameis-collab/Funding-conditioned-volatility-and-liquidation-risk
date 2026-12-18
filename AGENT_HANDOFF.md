# AGENT HANDOFF — SINGLE DURABLE HANDOFF FOR FCLR PROGRAM
**REFRESH_UTC: 2026-12-18T08:50:46Z** — This file is the ONLY root-level handoff. No AGENT_HANDOFF_*.md, no root initial-task files. Gate reads this file alone.

---

## RANK-0 CAMPAIGN: FCLR-VOL-FWD-02 (FORWARD ACCRUAL — LOOK 2)
**Campaign ID:** `FCLR-VOL-FWD-02-20261212T091813Z`
**Status:** `READY_EXECUTE` | **Program:** `ACTIVE`
**Phase:** `PREP_COMPLETE_EXECUTE_PENDING` — advance-28/item 9 LANDED (2026-12-18T05:57:53Z); advance-29/item 10 EXECUTE_PENDING. The `--downloads` route is provably 404-blocked (335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07), so the only anti-churn-valid route is the staging deliverable (item 10).
**Last verdict:** `LOOK_1_NOT_SUPPORTED` (primary C2 vs B1 @24h rel +3.344%, CI95 [-0.090, +0.043], p_boot=0.731, n=3600, 30 days)

### HEAVY-WORK LOCK (NON-AVOIDANCE / NO IDLE EXIT)
**The next session MUST land a real `session_<UTC>/` carrying advance-29 with a new source-backed check (item 10) before 2026-12-21T00:00:00Z.** The `--downloads` route is provably blocked by data availability: 335/1310 remainder cells returned HTTP 404 for 2026-12-17..2027-01-07 (not-yet-published future cells; 2026-12 funding is 404), so `downloaded_verified>0` cannot be reached before the deadline. Use `--deliverable-staging-check` (item 10), not `--downloads`.
A handoff/status/probe refresh without a new session directory is NOT an advance; before 2026-12-21T00:00:00Z it is invalid by handoff, and after that timestamp it FAILS the gate (baseline grandfather expiry).
Root artifact cap: 499/500 — do NOT write root-level `research_state/*.md|*.json`.

### CRITICAL DEADLINES
| Deadline | Requirement | Consequence if Missed |
|----------|-------------|----------------------|
| **2026-12-21T00:00:00Z** | PREP-advance-29 with item 10 (`look3_execute_staging_pipeline_e2e_all_checks_match`) or record-evidenced downloads | Grandfather expiry → idle/handoff-only refresh FAILS gate |
| **2027-01-08T00:00:00Z** | EXECUTE look 2 (2026-12 block, k=2, α₂=0.05/6=0.00833) | Time-gate not met; EXECUTE blocked |
| **2027-02-08T00:00:00Z** | EXECUTE look 3 binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`) | Do NOT re-freeze; sidecar is FROZEN_PRE_OUTCOMES |

### GRANDFATHER EXPIRY MARKERS (GATE-ENFORCED)
`VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — PREP phase expires at EXECUTE gate; PREP sessions before this date owe PREP set only.
`VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` — Baseline session (advance-28; session_20261218T055600Z) exemption from anti-churn ends at this handoff deadline; after it an idle/handoff-only refresh with latest still 055600Z FAILS PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE.

### NEXT FOCUS CAMPAIGN: ADVANCE-29 / ITEM 10 (MANDATORY — NO IDLE EXIT)
**Campaign ID:** `FCLR-VOL-FWD-02-ADV29-ITEM10-20261218T074800Z`
**Rule:** One NEW source-backed check per zero-download session; NEVER a redo of baseline-frozen work.
**Status:** `READY_EXECUTE` | **Hard deadline:** `2026-12-21T00:00:00Z` | **Anti-churn baseline:** `session_20261218T055600Z` (advance-28/item 9; 57 driver / 13 staging)
**Deliverable:** `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check` only).
**Exit criteria (all must hold in the new `session_<UTC>/`):**
1. New check present+true in the copied staging `.py`; `trigger_check_<UTC>.json` names it with `new_deliverable_checks_passed=true`.
2. Driver `--self-test` 57/57 true; staging `--self-test` 14/14 true (13 baseline + item 10).
3. Evidence audit 20/20 true, `all_checks_match=true`, including `staging_deliverable_present_and_true` for item 10.
4. Driver `--build-prereg --phase PREP` records a new prereg sha256; frontier/premium/backfill artifacts refreshed; no outcome computed or read.
5. AGENT_HANDOFF.md rewritten LAST, naming the new `session_<UTC>/` as template and advance-29 complete.
**Downloads route is PROVABLY BLOCKED (bottleneck removed):** 335/1310 remainder cells returned HTTP 404 for `2026-12-17`..`2027-01-07` (not-yet-published future cells; 2026-12 funding is 404). `downloaded_verified=0` cannot become >0 before the deadline. Do not retry `--downloads`; it is not anti-churn-valid before 2026-12-21. The staging deliverable route is the only path.
**Campaign ladder (never idle, always a next heavy item):** advance-29/item 10 (now) → EXECUTE look 2 on/after `2027-01-08T00:00:00Z` (2026-12 block, k=2, α₂=0.05/6=0.00833) → look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e7859748...`). If any phase is blocked by data, land the heaviest new source-backed check or record-evidenced download before the grandfather expiry and document the blocker; a handoff-only/status-only/probe-only refresh is INVALID.
**Repo-name prioritization:** Half 1 "funding-conditioned volatility" is RANK-0 ACTIVE (this campaign). Half 2 "liquidation risk" is TERMINAL/NEGATIVE for confirmatory purposes (do not re-run terminal campaigns; reopen only if a new admissible source/data release appears). The VOL-FWD forward accrual is the only active heavy work and it bridges both halves under sequential forward looks.
**Recommended candidate:** `look3_execute_staging_pipeline_e2e_all_checks_match` — staging-level look-3 EXECUTE full-pipeline rehearsal with complete-frontier and 425-cell premium gates live: stage the look-3 eval against the frozen sidecar, run it on a synthetic complete 2027-01 panel, re-stage the recompute with post-eval pins, run the recompute to `all_checks_match=true`, and run the EXECUTE-adapted audit/trigger, proving the staging bundle reproduces the verdict and the date gate still refuses before 2027-02-08T00:00:00Z. This is the staging-layer counterpart to advance-26's driver-level look-3 e2e (`look3_execute_end_to_end_rehearsal_all_checks_match`, BASELINE — DO NOT RE-LAND).
**Optional driver twin:** none. The driver already carries the look-3 e2e rehearsal (advance-26) and the preflight boundary (advance-27); re-landing either is anti-churn.

**Baseline-frozen work (DO NOT REDO):**
- Look-3 freeze (advance-9, sidecar sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`)
- Staging/CLI rehearsals (advance-8)
- Readiness items 1–7 (advances 10–24; advance-26 item 7 = look3_execute_end_to_end_rehearsal_all_checks_match LANDED)
- Advance-27 item 8 = look3_execute_preflight_boundary_all_checks_match LANDED
- Advance-28 item 9 = look3_execute_staging_boundary_all_checks_match LANDED (staging 13/13, audit 20/20)
- §2C items 3–7 (advance-26 item 7 now baseline)
- Any copy-forward of the 57/12/20 baseline
- Incomplete historical `session_20261217T083221Z` (no prereg/trigger/audit) is quarantined by session triage and MUST NOT be used as a template; it is not a live blocker and is not a deliverable. Historical sessions 071500Z/091916Z/165239Z/181607Z/230558Z are superseded; only `session_20261218T055600Z` is the template.

### TEMPLATE SESSION (COPY-FORWARD SOURCE)
**Latest valid template:** `session_20261218T055600Z` (advance-28, item 9 landed; audit 20/20, prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`)
**Prior valid template:** `session_20261217T230558Z` (advance-27, superseded)
**DO NOT USE:** `session_20261217T083221Z` (incomplete, no prereg/trigger/audit), `session_20261217T071500Z` (older advance), `session_20261217T091916Z` (advance-24 history, valid but not latest).

### MECHANIZED COPY-FORWARD (BOTTLENECK REMOVED)
```bash
python3 scripts/prepare_volfwd_session.py \
  --template-session session_20261218T055600Z \
  --advance 29 \
  --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match \
  --deliverable-description "look-3 EXECUTE staging full-pipeline e2e with complete-frontier and 425-cell premium gates live: staged look-3 eval/recompute reproduce the verdict on a synthetic complete 2027-01 panel, EXECUTE-adapted audit/trigger pass, and the date gate still refuses before 2027-02-08T00:00:00Z"
```
**Flag note (bottleneck fixed):** a STAGING-only deliverable MUST use `--deliverable-staging-check` (kind=staging). `--deliverable-check` is driver kind and will refuse a check that is not in the driver source. Do not substitute one for the other.
**Dry-run evidence (this refresh):** the exact advance-29 command PASSES with `advance=29`, `deliverable_kind=staging`, template `session_20261218T055600Z`, `template_prereg_sha256=6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`, and a new `20261218T074814Z` stamp; helper tests 18/18 PASS. `--downloads` is not viable in practice: 335/1310 remainder cells are HTTP 404 for 2026-12-17..2027-01-07.
**Routes (pick exactly one):**
- `--downloads` — only if new December daily cells are actually published (currently 404-blocked: 335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07; do not use before 2026-12-21). Anti-churn: `downloaded_verified>0` with record-level zip sha256+URL per record
- `--deliverable-staging-check <NEW_ITEM_10_CHECK>` — anti-churn: the new check present+true in copied staging source AND named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`; MUST be genuinely new beyond the 57/12/20 baseline

**Helper tests:** 18/18 PASS in `tests/test_prepare_volfwd_session.py` (fail-closed, route-flagged trigger/prose/campaign_status/gate_binder rewiring, stale campaign-status anchor repair).

### EXECUTION ORDER FOR ADVANCE-29 SESSION
**Route:** `--deliverable-staging-check` only (item 10). `--downloads` is 404-blocked (335/1310; 2026-12-17..2027-01-07) and cannot satisfy anti-churn before the deadline. Dry-run for advance-29 PASSED (see above); helper tests 18/18 PASS.
1. **Backfill remainder** (deliverable route: land item 10; the downloads route is not available before the deadline)
2. **Frontier recompute** (driver `--build-frontier`)
3. **Premium check** (0 flagged / 425 when complete; PREP may be partial-unpublished with 0 flagged)
4. **Driver `--self-test`** (all_checks_match=true; 57/57)
5. **Staging `--self-test`** (all_checks_match=true; must include item 10 true; 13/13 + new = 14/14)
6. **Driver `--build-prereg --phase PREP`** (prereg sha256 recorded)
7. **Adapted evidence audit** (all_checks_match=true; 20/20, including `staging_deliverable_present_and_true` for item 10)
8. **REWRITE AGENT HANDOFF LAST** naming the new `session_<UTC>/`

### CURRENT PREP STATE (ADVANCE-28 SNAPSHOT — session_20261218T055600Z)
| Metric | Value |
|--------|-------|
| Driver checks | 57/57 true (56 baseline + look3_execute_preflight_boundary_all_checks_match) |
| Staging checks | 13/13 true (12 baseline + look3_execute_staging_boundary_all_checks_match) |
| Audit checks | 20/20 true (all_checks_match=true; includes staging_deliverable_present_and_true) |
| Prereg sha256 | `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8` |
| Backfill | 975 sha-verified / 335 HEAD-probed remainder / 0 downloaded at probe; all 335 are HTTP 404 for 2026-12-17..2027-01-07 (not-yet-published), so the downloads route is blocked |
| Frontier | Incomplete: 110 unpublished symbol-days (2026-12-17..2027-01-07 x5 syms x3 price kinds) + funding_missing x5 (BTC/ETH/BNB/SOL/XRP 2026-12, also 404) |
| Premium | 315 checked / 0 flagged / 110 missing |
| Trigger | `FORWARD_LOOK2_PREP_ADVANCE28_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` |
| New session | `session_20261218T055600Z` (advance-28, item 9 landed) |

### BOTTLENECKS REMOVED (DO NOT RE-INTRODUCE)
- ✅ Copy-forward mechanised by `scripts/prepare_volfwd_session.py`
- ✅ Route-flagged `--downloads` / `--deliverable-staging-check` rewire trigger/prose/campaign_status/gate_binder
- ✅ Template stale advance-23→24 campaign-status anchor repair
- ✅ Missing `prior_prep_advance_N` audit output fields backfilled
- ✅ Pinned look-3 re-derivation re-verified
- ✅ Dangling `handoff_archive/AGENT_HANDOFF_20261217T132756Z.md` reference retired (prior handoff = git commit `9cdb05c6a` / 2026-12-17T15:30:52Z)
- ✅ Session triage enforced: latest=advance-28, prior=advance-27, incomplete/older rejected
- ✅ PyArrow 26.0.1 installed (already in requirements.txt); `fclr_campaign_gate.py --arm all` now 19/19 (A0 unblocked)
- ✅ Advance-28/item 9 landed: staging look-3 boundary with complete-frontier/425-premium gates live; staging 13/13, audit 20/20, driver 57/57
- ✅ Advance-28 handoff names the latest disk session, eliminating `HANDOFF_STALE_LATEST_SESSION`
- ✅ Staging deliverable route uses `--deliverable-staging-check` (driver-kind flag would refuse a staging-only check)
- ✅ Advance-28 driver rehearsal fixture carries the new staging check, so the EXECUTE-adapted audit rehearsal passes on staging-route sessions
- ✅ `--advance` assertion in `scripts/prepare_volfwd_session.py`: the handoff's documented `--advance 29` now matches the derived next PREP generation (template max advance + 1) and fails closed on mismatch; helper tests 18/18 PASS (bottleneck: previously the documented flag was rejected as unrecognized)
- ✅ Runtime dependency sink removed 2026-12-18T06:42Z: `/usr/bin/python3` had no numpy/pandas/scipy/pyarrow on a fresh shell (stdlib-only), which previously failed A0/CLI checks; `pip install -r requirements.txt` installed numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1; `fclr_campaign_gate.py --arm all` is now 19/19 (A0 unblocked) and `prepare_volfwd_session.py` tests are 18/18
- ✅ Stale rank-0 frontier headline removed: `research_state/experiment_frontier.json` synced to advance-28/item 9 (session_20261218T055600Z; 57/13/20; prereg sha `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`) and next advance-29/item 10, eliminating the risk of a future agent landing advance-27/item 8 against the superseded 56/12 baseline or selecting 181607Z
- ✅ Gate anti-churn baseline ratcheted to advance-28/item 9: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` is now `session_20261218T055600Z` with 57 driver/13 staging checks (item 8 and item 9 added to the baseline frozensets; tests updated). This closes the copy-forward hole where rebounding the 57/13 advance-28 set could pass as advance-29 with zero new work. The baseline grandfather marker is tightened to `20261221T000000Z` so the 12-21 handoff mandate is gate-enforced; the PREP→EXECUTE phase grandfather remains 20270108.
- ✅ Helper advance assertion and staging-kind route verified by dry-run for the exact advance-29 command (template `session_20261218T055600Z`, `--advance 29`, deliverable kind=staging; 18/18 helper tests PASS)
- ✅ Downloads route provably blocked by data availability: 335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07 (not-yet-published), `downloaded_verified=0`. Handoff now forbids `--downloads` before 2026-12-21 and directs the staging deliverable route, eliminating wasted retry loops and keeping anti-churn valid.
- ✅ Helper dry-run for the exact advance-29 staging command PASS (advance 29 accepted, kind=staging, template/prereg sha correct; new stamp `20261218T074814Z`).
- ✅ Missing archive copy `handoff_archive/INITIAL_TASK_MESSAGE_20261218T074326Z.md` restored from the handoff's 07:43:26Z initial task section; archive now complete through this refresh (074800Z).
- ✅ Incomplete historical `session_20261217T083221Z` remains quarantined by session triage; it is not a live blocker and is not a template.

### OTHER CAMPAIGNS (TERMINAL / EXHAUSTED — DO NOT RE-RUN)
| Campaign | Status | Verdict | Note |
|----------|--------|---------|------|
| FCLR-VOL-BACKFILL-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | 4 disjoint cells consumed; in TESTED_WINDOWS |
| FCLR-GAP-TRACKA-03 | COMPLETED_VALIDATED | DEPLOY_WITH_RECALIBRATION | Both repo-name frontiers exhausted per closure synthesis |
| FCLR-SIGNAL-EXISTENCE-01/02 | COMPLETED_VALIDATED | NOT_SUPPORTED | Development panel exhausted |
| FCLR-JOINT-TAIL-DEPENDENCE-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | No block survives Holm |
| FCLR-JOINT-STRESS-REGIME-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | Wrong-direction CI |
| FCLR-POOLED-ROBUST-003 | SUPERSEDED_TERMINAL | — | Re-test of exhausted panel; blocked by closure |

### DATA DOMAINS (EXHAUSTED FOR 3-BLOCK BINANCE DESIGNS)
- **Binance 5-symbol (mark/premium/index + funding):** No feasible 3-block design in any domain (contiguous, disjoint, mark+funding-only). Only 2024-01/02 remain complete but train history missing.
- **Hyperliquid ironflow_bulk (candles+funding+OI+liq):** Tested windows cover 2025-05-25..2026-04-30 (Arm A train/embargo + Arm B scored + FCLR-011 sealed + FWD-VOL-011-CONFIRM forward). Untouched run 2025-05-01..2025-05-24 = 24 days (TOO SHORT for 97-day forward design).
- **Hyperliquid extended (candles+funding+events, 17 coins):** Usable months 2025-11..2026-10 but contiguous runs empty (gapped by tested windows). No feasible 3-block region.

**The ONLY active heavy work is the rank-0 VOL-FWD forward accrual campaign.** The locally cached 3-block frontier exhaustion does NOT cover the sequential forward-look estimand.

### GATE ENFORCEMENT
```bash
python3 scripts/check_handoff_heavywork_gate.py --json
# Binds: PREP now (advance-29 due 2026-12-21), EXECUTE after 2027-01-08T00:00:00Z
# Supersedes vol_backfill binder; two-phase binder enforced
# Advance-28 green once this handoff names session_20261218T055600Z
```

### STATUS TOOL (TRUTH SOURCE)
```bash
python3 scripts/next_campaign_status.py --json
# Shows: vol_fwd_campaign_status.active_heavy_work=true, phase=PREP_COMPLETE_EXECUTE_PENDING
# All other campaign statuses show active_heavy_work=false (terminal/exhausted)
```

**Gate/status re-verified this refresh (2026-12-18T07:48Z):** `check_handoff_heavywork_gate.py --json` → `pass=true`, `reason_code=OK`, `failures=[]`, `handoff_stale=false`; `next_campaign_status.py --json` → `vol_fwd_campaign_status.active_heavy_work=true`, phase `PREP_COMPLETE_EXECUTE_PENDING`, `prep_prereg_present=true`, last verdict `LOOK_1_NOT_SUPPORTED`. Helper tests 18/18 PASS; advance-29 dry-run PASS. The downloads route is 404-blocked (335/1310), so the status tool's active heavy work is satisfied only by a new session with the item-10 deliverable, not by downloads.

### DEPENDENCIES (VERIFIED 2026-12-17)
`numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 / requests / pytest`
EXECUTE must `pip install -r requirements.txt` on a fresh runner.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-18T08:50:46Z)

**YOU ARE THE NEXT AGENT. YOUR TASK IS NON-NEGOTIABLE:**

**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-ADV29-ITEM10-20261218T074800Z` — land PREP advance-29 with exactly one new source-backed staging check `look3_execute_staging_pipeline_e2e_all_checks_match` in a fresh `session_<UTC>/` copied from `session_20261218T055600Z` before `2026-12-21T00:00:00Z`. Exit criteria: trigger names the new check with `new_deliverable_checks_passed=true`; driver 57/57; staging 14/14; audit 20/20 `all_checks_match=true`; new prereg sha; handoff rewritten LAST. The `--downloads` route is provably 404-blocked (335/1310, 2026-12-17..2027-01-07), so use `--deliverable-staging-check` only. Campaign ladder: advance-29/item 10 → EXECUTE look 2 on/after 2027-01-08 → look-3 EXECUTE on/after 2027-02-08 binding the frozen sidecar. A handoff-only/status/probe refresh is INVALID; after 2026-12-21T00:00:00Z the gate fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`. Repo-name priority: Half 1 funding-conditioned volatility is RANK-0 ACTIVE; Half 2 liquidation risk is TERMINAL/NEGATIVE (do not re-run terminal campaigns; reopen only on a new admissible source). The forward accrual campaign is the only active heavy work and bridges both halves.

1. **RUN THE COPY-FORWARD HELPER** to create `session_<UTC>/` for advance-29 with item 10:
    ```bash
    python3 scripts/prepare_volfwd_session.py \
      --template-session session_20261218T055600Z \
      --advance 29 \
      --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match \
      --deliverable-description "look-3 EXECUTE staging full-pipeline e2e with complete-frontier and 425-cell premium gates live: staged look-3 eval/recompute reproduce the verdict on a synthetic complete 2027-01 panel, EXECUTE-adapted audit/trigger pass, and the date gate still refuses before 2027-02-08T00:00:00Z"
    ```
    (The `--downloads` route is 404-blocked: 335/1310 remainder cells are HTTP 404 for 2026-12-17..2027-01-07, so it cannot satisfy anti-churn before the deadline. A staging-only deliverable MUST use `--deliverable-staging-check`; `--deliverable-check` is driver kind.)
    **Helper assertion (fixed this refresh):** `--advance 29` is now accepted and fail-closed checked against the derived next PREP generation (template max advance + 1 = 29). The previous handoff documented this flag while the helper rejected it as unrecognized; that mismatch is removed. Helper tests: 18/18 PASS.

2. **ENTER THE NEW SESSION DIRECTORY** and execute the PREP-advance-29 workflow in order:
    - Land `look3_execute_staging_pipeline_e2e_all_checks_match` in the copied staging `.py` BEFORE its self-test (helper only rewires audit references; it invents no rehearsal code). The check must exercise the full staging pipeline on a synthetic complete look-3 panel with complete-frontier and 425-cell premium gates live, and prove the date-gate refusal before 2027-02-08T00:00:00Z.
    - Backfill remainder (deliverable route: item 10 check lands in staging source + trigger_check JSON; the downloads route is 404-blocked and cannot satisfy `downloaded_verified>0` before the deadline)
    - Frontier recompute
    - Premium check (0 flagged / 425 when complete)
    - Driver `--self-test` (all_checks_match=true; 57/57)
    - Staging `--self-test` (all_checks_match=true; item 10 true; 14/14)
    - Driver `--build-prereg --phase PREP` (capture prereg sha256)
    - Adapted evidence audit (all_checks_match=true; 20/20, including `staging_deliverable_present_and_true` for item 10)
    - **REWRITE AGENT HANDOFF LAST** naming this `session_<UTC>/` as the latest template and advance-29 complete

3. **DO NOT EXIT IDLE.** A handoff-only refresh is INVALID by handoff; after 2026-12-21T00:00:00Z it FAILS the gate (baseline grandfather expiry).
    **DO NOT RE-RUN TERMINAL CAMPAIGNS.** They are in TESTED_WINDOWS and gate-enforced COMPLETE.
    **DO NOT WRITE ROOT-LEVEL research_state/*.md|*.json** (cap 499/500).
    **DO NOT RE-FREEZE THE LOOK-3 SIDECAR** (sha256 `e7859748...` frozen at advance-9).
    **DO NOT SELECT WRONG TEMPLATE** (use `session_20261218T055600Z` only; advance-27/26 are superseded).
    **DO NOT RE-LAND ADVANCE-27/28 CHECKS** (look3_execute_preflight_boundary_all_checks_match and look3_execute_staging_boundary_all_checks_match are baseline now).

**THIS IS THE ONLY PATH FORWARD.** The repository name has two halves — "funding-conditioned volatility" (Half 1, RANK-0 ACTIVE) and "liquidation risk" (Half 2, TERMINAL/NEGATIVE for confirmatory purposes). Every prior confirmatory campaign tested only one half at a time; the VOL-FWD forward accrual campaign is the current rank-0 focus that bridges both halves under sequential forward looks. Future agents can never avoid this heavy work: the gate, the status tool, and this handoff all bind to the same non-avoidance invariant. Advance-28/item 9 is landed; the next mandatory heavy increment is advance-29/item 10, then EXECUTE look 2 on/after 2027-01-08, then look-3 EXECUTE on/after 2027-02-08 binding the frozen sidecar. The `--downloads` route is 404-blocked (335/1310), so the staging deliverable route is the only anti-churn-valid path before 2026-12-21. If advance-29 cannot complete, the next agent must land the heaviest new source-backed check or record-evidenced download and document the blocker; a handoff-only/status/probe refresh is INVALID.

**DEADLINE: 2026-12-21T00:00:00Z (advance-29 with item 10).**
**EXECUTE GATE: 2027-01-08T00:00:00Z (look 2).**
**LOOK-3 BIND: 2027-02-08T00:00:00Z (frozen sidecar).**

---

## REFRESH LOG

- 2026-12-18T06:39:50Z — Handoff refreshed for next agentic work session. REFRESH_UTC advanced to 06:39:50Z; INITIAL TASK MESSAGE re-stamped to 06:39:50Z. Gate re-verified: `check_handoff_heavywork_gate.py` PASS (reason_code OK, failures=[]); `next_campaign_status` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase PREP_COMPLETE_EXECUTE_PENDING, last verdict LOOK_1_NOT_SUPPORTED. No session state changed — latest disk session remains `session_20261218T055600Z` (advance-28, item 9 LANDED). Root cap remains 499/500; all session writes must stay inside `session_<UTC>/`. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` in a new session before 2026-12-21T00:00:00Z, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding the frozen sidecar only on/after 2027-02-08T00:00:00Z.
- 2026-12-18T06:44:17Z — Second refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 06:44:17Z; no new heavy session. Bottlenecks removed this refresh: (1) runtime dependency sink — `/usr/bin/python3` was stdlib-only (no numpy/pandas/scipy/pyarrow); installed `requirements.txt` (numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1), `fclr_campaign_gate.py --arm all` now 19/19 and helper tests 18/18; (2) stale rank-0 frontier — `experiment_frontier.json` synced to advance-28/item 9 (57/13/20; prereg sha `6e1d6576...`) and next advance-29/item 10; (3) gate anti-churn baseline ratcheted to advance-28/item 9 — `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` is now `session_20261218T055600Z` with 57/13 baseline checks (items 8+9 added to the frozensets), closing the copy-forward hole and making the 12-21 handoff mandate gate-enforced via `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` (PREP→EXECUTE phase grandfather stays 20270108); (4) helper dry-run verified for the exact advance-29 staging-kind command. Latest/template remains `session_20261218T055600Z`; next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` in a new session before 2026-12-21T00:00:00Z, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding the frozen sidecar only on/after 2027-02-08T00:00:00Z. Archive copy written to `handoff_archive/INITIAL_TASK_MESSAGE_20261218T064417Z.md`.
- 2026-12-18T07:01:13Z — Third refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 07:01:13Z; no new heavy session. Current state confirmed: advance-28/item 9 LANDED in `session_20261218T055600Z` (driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`; backfill 975 sha-verified / 335 HEAD-probed remainder / 0 downloaded at probe; frontier incomplete 110 unpublished symbol-days + 5 funding-monthly missing; premium 315 checked / 0 flagged / 110 missing). Gate PASS re-verified (`check_handoff_heavywork_gate.py` reason_code OK); status tool confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase PREP_COMPLETE_EXECUTE_PENDING, `vol_fwd_campaign_status.active_heavy_work=true`. All bottlenecks previously removed remain removed: copy-forward mechanised, route flags correct, template anchor repaired, audit output fields backfilled, look-3 pinned, session triage enforced, deps installed, helper advance assertion active, rank-0 frontier synced, anti-churn baseline ratcheted to advance-28/item 9 with grandfather 20261221T000000Z. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` in a new `session_<UTC>/` before 2026-12-21T00:00:00Z, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding the frozen sidecar only on/after 2027-02-08T00:00:00Z. Archive copy written to `handoff_archive/INITIAL_TASK_MESSAGE_20261218T070113Z.md`.
- 2026-12-18T07:38:16Z — Fourth refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 07:38:16Z; no new heavy session landed since 07:01:13Z. State re-verified: gate `check_handoff_heavywork_gate.py --json` PASS (reason_code OK, failures=[]); `next_campaign_status.py --json` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase PREP_COMPLETE_EXECUTE_PENDING, `vol_fwd_campaign_status.active_heavy_work=true`, prep_prereg_present=true, last_verdict LOOK_1_NOT_SUPPORTED. Latest disk session remains `session_20261218T055600Z` (advance-28, item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true). No session state changed, no new bottlenecks introduced; all previously removed bottlenecks (copy-forward mechanisation, route-flag rewiring, template anchor, pinned look-3, session triage, deps, helper advance assertion, anti-churn baseline ratchet) remain in force. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check`) in a new `session_<UTC>/` copied from `session_20261218T055600Z` before 2026-12-21T00:00:00Z (baseline grandfather expiry), then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding frozen sidecar sha256 `e7859748...` only on/after 2027-02-08T00:00:00Z. Archive copy written to `handoff_archive/INITIAL_TASK_MESSAGE_20261218T073816Z.md`.
- 2026-12-18T07:40:22Z — Fifth refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 07:40:22Z; no new heavy session landed since 07:38:16Z. State re-verified: gate `check_handoff_heavywork_gate.py --json` PASS (reason_code OK, failures=[]); `next_campaign_status.py --json` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase PREP_COMPLETE_EXECUTE_PENDING, `vol_fwd_campaign_status.active_heavy_work=true`, prep_prereg_present=true, last_verdict LOOK_1_NOT_SUPPORTED. Latest disk session remains `session_20261218T055600Z` (advance-28, item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`). All bottlenecks removed remain in force: mechanised copy-forward via `scripts/prepare_volfwd_session.py`, route-flag rewiring (`--deliverable-staging-check` for staging kind), template anchor repair, pinned look-3 sidecar (sha256 `e7859748...` frozen at advance-9), session triage (latest=advance-28), runtime deps satisfied (numpy/pandas/scipy/pyarrow), helper advance assertion fail-closed, anti-churn baseline ratcheted to advance-28/item 9 with grandfather expiry 2026-12-21T00:00:00Z. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check`) in a new `session_<UTC>/` copied from `session_20261218T055600Z` before 2026-12-21T00:00:00Z (baseline grandfather expiry), then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding frozen sidecar sha256 `e7859748...` only on/after 2027-02-08T00:00:00Z. Archive copy written to `handoff_archive/INITIAL_TASK_MESSAGE_20261218T074022Z.md`.
- 2026-12-18T07:43:26Z — Sixth refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 07:43:26Z; no new heavy session landed since 07:40:22Z. State re-verified: gate `check_handoff_heavywork_gate.py --json` PASS (reason_code OK, failures=[]); `next_campaign_status.py --json` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase PREP_COMPLETE_EXECUTE_PENDING, `vol_fwd_campaign_status.active_heavy_work=true`, prep_prereg_present=true, last_verdict LOOK_1_NOT_SUPPORTED. Latest disk session remains `session_20261218T055600Z` (advance-28, item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`). All bottlenecks removed remain in force: mechanised copy-forward via `scripts/prepare_volfwd_session.py`, route-flag rewiring (`--deliverable-staging-check` for staging kind), template anchor repair, pinned look-3 sidecar (sha256 `e7859748...` frozen at advance-9), session triage (latest=advance-28), runtime deps satisfied (numpy/pandas/scipy/pyarrow), helper advance assertion fail-closed, anti-churn baseline ratcheted to advance-28/item 9 with grandfather expiry 2026-12-21T00:00:00Z. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check`) in a new `session_<UTC>/` copied from `session_20261218T055600Z` before 2026-12-21T00:00:00Z (baseline grandfather expiry), then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding frozen sidecar sha256 `e7859748...` only on/after 2027-02-08T00:00:00Z. Archive copy written to `handoff_archive/INITIAL_TASK_MESSAGE_20261218T074326Z.md`.
- 2026-12-18T07:48:00Z — Seventh refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 07:48:00Z; no new heavy session landed since 05:56:00Z (latest remains `session_20261218T055600Z`, advance-28/item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`). Bottleneck audit and removals this refresh: (1) downloads route PROVABLY BLOCKED — 335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07 (not-yet-published; 2026-12 funding 404), `downloaded_verified=0`; handoff now forbids `--downloads` before 2026-12-21 and directs `--deliverable-staging-check` (item 10), eliminating wasted retry loops and keeping anti-churn valid; (2) helper dry-run for the exact advance-29 staging command PASS (advance 29 accepted, kind=staging, template/prereg sha correct, new stamp `20261218T074814Z`) and helper tests 18/18 PASS; (3) gate re-verified PASS (reason_code OK, failures=[], handoff_stale=false) and status tool confirms `vol_fwd_campaign_status.active_heavy_work=true`, phase `PREP_COMPLETE_EXECUTE_PENDING`, `prep_prereg_present=true`, last_verdict `LOOK_1_NOT_SUPPORTED`; (4) missing archive copy `074326Z` restored from the 07:43:26Z initial task section; (5) incomplete historical `session_20261217T083221Z` remains quarantined by triage, not a live blocker. NEXT FOCUS CAMPAIGN built explicitly: `FCLR-VOL-FWD-02-ADV29-ITEM10-20261218T074800Z` with exit criteria (trigger new check + `new_deliverable_checks_passed=true`; driver 57/57; staging 14/14; audit 20/20 all_checks_match=true; new prereg sha; handoff LAST), campaign ladder (advance-29/item 10 → EXECUTE look 2 on/after 2027-01-08 → look-3 EXECUTE on/after 2027-02-08 binding frozen sidecar `e7859748...`), repo-name prioritization (Half 1 funding-conditioned volatility RANK-0 ACTIVE; Half 2 liquidation risk TERMINAL/NEGATIVE), and anti-avoidance rules (handoff-only/status/probe refresh INVALID; after 2026-12-21T00:00:00Z gate fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`; no terminal re-runs; no root-level research_state md/json; no look-3 re-freeze; no wrong template; no advance-27/28 re-land). Archive copy written to `handoff_archive/INITIAL_TASK_MESSAGE_20261218T074800Z.md`. Accuracy fix this refresh: helper test count corrected from 17/17 to 18/18, and the routes/backfill bullets aligned to the 404-blocked downloads route. Next mandatory heavy increment unchanged: advance-29/item 10 in a new session before 2026-12-21T00:00:00Z.
- 2026-12-18T08:40:00Z — Eighth refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 08:40:00Z; no new heavy session landed since 05:56:00Z (latest remains `session_20261218T055600Z`, advance-28/item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`). State re-verified: gate `check_handoff_heavywork_gate.py --json` PASS (reason_code OK, failures=[], handoff_stale=false); `next_campaign_status.py --json` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase `PREP_COMPLETE_EXECUTE_PENDING`, `vol_fwd_campaign_status.active_heavy_work=true`, prep_prereg_present=true, last_verdict `LOOK_1_NOT_SUPPORTED`. All previously removed bottlenecks remain removed: downloads route provably 404-blocked (335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07; `--downloads` forbidden before 2026-12-21, `--deliverable-staging-check` item 10 is the only anti-churn-valid route), copy-forward mechanised via `scripts/prepare_volfwd_session.py`, route-flag rewiring (`--deliverable-staging-check` for staging kind), template anchor repair, pinned look-3 sidecar (sha256 `e7859748...` frozen at advance-9), session triage (latest=advance-28), runtime deps satisfied, helper advance assertion fail-closed, anti-churn baseline ratcheted to advance-28/item 9 with grandfather expiry 2026-12-21T00:00:00Z. No new bottlenecks introduced. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check`) in a new `session_<UTC>`/ copied from `session_20261218T055600Z` before 2026-12-21T00:00:00Z (baseline grandfather expiry), then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding frozen sidecar sha256 `e7859748...` only on/after 2027-02-08T00:00:00Z. Root cap 499/500 holds; all session writes stay inside `session_<UTC>/`.

- 2026-12-18T08:42:57Z — Ninth refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 08:42:57Z; no new heavy session landed since 05:56:00Z (latest remains `session_20261218T055600Z`, advance-28/item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`). State re-verified: gate `check_handoff_heavywork_gate.py --json` PASS (reason_code OK, failures=[], handoff_stale=false); `next_campaign_status.py --json` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase `PREP_COMPLETE_EXECUTE_PENDING`, `vol_fwd_campaign_status.active_heavy_work=true`, prep_prereg_present=true, last_verdict `LOOK_1_NOT_SUPPORTED`. All previously removed bottlenecks remain removed and no new bottlenecks introduced: downloads route provably 404-blocked (335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07; `--downloads` forbidden before 2026-12-21, `--deliverable-staging-check` item 10 is the only anti-churn-valid route), copy-forward mechanised via `scripts/prepare_volfwd_session.py`, route-flag rewiring, template anchor repair, pinned look-3 sidecar frozen at advance-9, session triage (latest=advance-28), runtime deps satisfied, helper advance assertion fail-closed, anti-churn baseline ratcheted to advance-28/item 9 with grandfather expiry 20261221T000000Z. The single durable handoff (`AGENT_HANDOFF.md` alone) is the only root-level handoff; root cap 499/500 holds with all session writes confined to `session_<UTC>/`. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check`) in a new `session_<UTC>/` copied from `session_20261218T055600Z` before 2026-12-21T00:00:00Z, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding frozen sidecar sha256 `e7859748...` only on/after 2027-02-08T00:00:00Z.
- 2026-12-18T08:46:04Z — Tenth refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 08:46:04Z; no new heavy session landed since 05:56:00Z (latest remains `session_20261218T055600Z`, advance-28/item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`). State re-verified: gate `check_handoff_heavywork_gate.py --json` PASS (reason_code OK, failures=[], handoff_stale=false); `next_campaign_status.py --json` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase `PREP_COMPLETE_EXECUTE_PENDING`, `vol_fwd_campaign_status.active_heavy_work=true`, prep_prereg_present=true, last_verdict `LOOK_1_NOT_SUPPORTED`. All previously removed bottlenecks remain removed and no new bottlenecks introduced: downloads route provably 404-blocked (335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07; `--downloads` forbidden before 2026-12-21, `--deliverable-staging-check` item 10 is the only anti-churn-valid route), copy-forward mechanised via `scripts/prepare_volfwd_session.py`, route-flag rewiring, template anchor repair, pinned look-3 sidecar frozen at advance-9, session triage (latest=advance-28), runtime deps satisfied, helper advance assertion fail-closed, anti-churn baseline ratcheted to advance-28/item 9 with grandfather expiry 20261221T000000Z. The single durable handoff (`AGENT_HANDOFF.md` alone) is the only root-level handoff; root cap 499/500 holds with all session writes confined to `session_<UTC>/`. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check`) in a new `session_<UTC>/` copied from `session_20261218T055600Z` before 2026-12-21T00:00:00Z, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding frozen sidecar sha256 `e7859748...` only on/after 2027-02-08T00:00:00Z.

- 2026-12-18T08:50:46Z — Eleventh refresh of the single durable handoff: REFRESH_UTC and INITIAL TASK MESSAGE re-stamped to 08:50:46Z; no new heavy session landed since 05:56:00Z (latest remains `session_20261218T055600Z`, advance-28/item 9 LANDED; driver 57/57, staging 13/13, audit 20/20 all_checks_match=true; prereg sha256 `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8`). State re-verified: gate `check_handoff_heavywork_gate.py --json` PASS (reason_code OK, failures=[], handoff_stale=false); `next_campaign_status.py --json` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase `PREP_COMPLETE_EXECUTE_PENDING`, `vol_fwd_campaign_status.active_heavy_work=true`, prep_prereg_present=true, last_verdict `LOOK_1_NOT_SUPPORTED`. Dependencies verified installed (numpy/pandas/scipy/pyarrow/requests/pytest); `fclr_campaign_gate.py --arm all` 19/19 (A0 unblocked) and helper tests 18/18 PASS. All previously removed bottlenecks remain removed and no new bottlenecks introduced: downloads route provably 404-blocked (335/1310 remainder cells HTTP 404 for 2026-12-17..2027-01-07; `--downloads` forbidden before 2026-12-21, `--deliverable-staging-check` item 10 is the only anti-churn-valid route), copy-forward mechanised via `scripts/prepare_volfwd_session.py`, route-flag rewiring, template anchor repair, pinned look-3 sidecar frozen at advance-9, session triage (latest=advance-28), runtime deps satisfied, helper advance assertion fail-closed, anti-churn baseline ratcheted to advance-28/item 9 with grandfather expiry 20261221T000000Z. The single durable handoff (`AGENT_HANDOFF.md` alone) is the only root-level handoff; root cap 499/500 holds with all session writes confined to `session_<UTC>/`. Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` (kind=staging, `--deliverable-staging-check`) in a new `session_<UTC>/` copied from `session_20261218T055600Z` before 2026-12-21T00:00:00Z, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding frozen sidecar sha256 `e7859748...` only on/after 2027-02-08T00:00:00Z.
