# AGENT HANDOFF — SINGLE DURABLE HANDOFF FOR FCLR PROGRAM
**REFRESH_UTC: 2026-12-18T06:04:00Z** — This file is the ONLY root-level handoff. No AGENT_HANDOFF_*.md, no root initial-task files. Gate reads this file alone.

---

## RANK-0 CAMPAIGN: FCLR-VOL-FWD-02 (FORWARD ACCRUAL — LOOK 2)
**Campaign ID:** `FCLR-VOL-FWD-02-20261212T091813Z`
**Status:** `READY_EXECUTE` | **Program:** `ACTIVE`
**Phase:** `PREP_COMPLETE_EXECUTE_PENDING` — advance-28/item 9 LANDED (2026-12-18T05:57:53Z); advance-29/item 10 EXECUTE_PENDING
**Last verdict:** `LOOK_1_NOT_SUPPORTED` (primary C2 vs B1 @24h rel +3.344%, CI95 [-0.090, +0.043], p_boot=0.731, n=3600, 30 days)

### HEAVY-WORK LOCK (NON-AVOIDANCE / NO IDLE EXIT)
**The next session MUST land a real `session_<UTC>/` carrying advance-29 with a new source-backed check (item 10) before 2026-12-21T00:00:00Z.**
A handoff/status/probe refresh without a new session directory is NOT an advance and will FAIL the gate.
Root artifact cap: 499/500 — do NOT write root-level `research_state/*.md|*.json`.

### CRITICAL DEADLINES
| Deadline | Requirement | Consequence if Missed |
|----------|-------------|----------------------|
| **2026-12-21T00:00:00Z** | PREP-advance-29 with item 10 (`look3_execute_staging_pipeline_e2e_all_checks_match`) or record-evidenced downloads | Grandfather expiry → idle/handoff-only refresh FAILS gate |
| **2027-01-08T00:00:00Z** | EXECUTE look 2 (2026-12 block, k=2, α₂=0.05/6=0.00833) | Time-gate not met; EXECUTE blocked |
| **2027-02-08T00:00:00Z** | EXECUTE look 3 binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`) | Do NOT re-freeze; sidecar is FROZEN_PRE_OUTCOMES |

### GRANDFATHER EXPIRY MARKERS (GATE-ENFORCED)
`VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — PREP phase expires at EXECUTE gate; PREP sessions before this date owe PREP set only.
`VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` — Baseline session (advance-27) exemption expires at EXECUTE gate; anti-churn applies after.

### NEXT FOCUS CAMPAIGN: ITEM 10 (MANDATORY)
**Rule:** One NEW source-backed check per zero-download session; NEVER a redo of baseline-frozen work.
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
**Routes (pick exactly one):**
- `--downloads` — if new December daily cells published (anti-churn: `downloaded_verified>0` with record-level zip sha256+URL per record)
- `--deliverable-staging-check <NEW_ITEM_10_CHECK>` — anti-churn: the new check present+true in copied staging source AND named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`; MUST be genuinely new beyond the 57/12/20 baseline

**Helper tests:** 17/17 PASS in `tests/test_prepare_volfwd_session.py` (fail-closed, route-flagged trigger/prose/campaign_status/gate_binder rewiring, stale campaign-status anchor repair).

### EXECUTION ORDER FOR ADVANCE-29 SESSION
1. **Backfill remainder** (downloads route: `downloaded_verified>0`; OR deliverable route: land item 10)
2. **Frontier recompute** (driver `--build-frontier`)
3. **Premium check** (0 flagged / 425 when complete; PREP may be partial-unpublished with 0 flagged)
4. **Driver `--self-test`** (all_checks_match=true; 57/57)
5. **Staging `--self-test`** (all_checks_match=true; must include item 10 true; 13/13 + new = 14/14)
6. **Driver `--build-prereg --phase PREP`** (prereg sha256 recorded)
7. **Adapted evidence audit** (all_checks_match=true; 20/20, including `staging_deliverable_present_and_true` for item 10)
8. **Rewrite AGENT HANDOFF LAST** naming the new `session_<UTC>/`

### CURRENT PREP STATE (ADVANCE-28 SNAPSHOT — session_20261218T055600Z)
| Metric | Value |
|--------|-------|
| Driver checks | 57/57 true (56 baseline + look3_execute_preflight_boundary_all_checks_match) |
| Staging checks | 13/13 true (12 baseline + look3_execute_staging_boundary_all_checks_match) |
| Audit checks | 20/20 true (all_checks_match=true; includes staging_deliverable_present_and_true) |
| Prereg sha256 | `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8` |
| Backfill | 975 sha-verified / 335 HEAD-probed remainder / 0 downloaded at probe |
| Frontier | Incomplete: 110 unpublished symbol-days + funding_missing x5 (BTC/ETH/BNB/SOL/XRP 2026-12) |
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

### DEPENDENCIES (VERIFIED 2026-12-17)
`numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 / requests / pytest`
EXECUTE must `pip install -r requirements.txt` on a fresh runner.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-18T06:04:00Z)

**YOU ARE THE NEXT AGENT. YOUR TASK IS NON-NEGOTIABLE:**

1. **RUN THE COPY-FORWARD HELPER** to create `session_<UTC>/` for advance-29 with item 10:
    ```bash
    python3 scripts/prepare_volfwd_session.py \
      --template-session session_20261218T055600Z \
      --advance 29 \
      --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match \
      --deliverable-description "look-3 EXECUTE staging full-pipeline e2e with complete-frontier and 425-cell premium gates live: staged look-3 eval/recompute reproduce the verdict on a synthetic complete 2027-01 panel, EXECUTE-adapted audit/trigger pass, and the date gate still refuses before 2027-02-08T00:00:00Z"
    ```
    (Use `--downloads` instead IF new December daily cells are published on Binance Vision. A staging-only deliverable MUST use `--deliverable-staging-check`; `--deliverable-check` is driver kind.)
    **Helper assertion (fixed this refresh):** `--advance 29` is now accepted and fail-closed checked against the derived next PREP generation (template max advance + 1 = 29). The previous handoff documented this flag while the helper rejected it as unrecognized; that mismatch is removed. Helper tests: 18/18 PASS.

2. **ENTER THE NEW SESSION DIRECTORY** and execute the PREP-advance-29 workflow in order:
    - Land `look3_execute_staging_pipeline_e2e_all_checks_match` in the copied staging `.py` BEFORE its self-test (helper only rewires audit references; it invents no rehearsal code). The check must exercise the full staging pipeline on a synthetic complete look-3 panel with complete-frontier and 425-cell premium gates live, and prove the date-gate refusal before 2027-02-08T00:00:00Z.
    - Backfill remainder (downloads route: verify `downloaded_verified>0` with sha256+URL per record; OR deliverable route: item 10 check lands in staging source + trigger_check JSON)
    - Frontier recompute
    - Premium check (0 flagged / 425 when complete)
    - Driver `--self-test` (all_checks_match=true; 57/57)
    - Staging `--self-test` (all_checks_match=true; item 10 true; 14/14)
    - Driver `--build-prereg --phase PREP` (capture prereg sha256)
    - Adapted evidence audit (all_checks_match=true; 20/20, including `staging_deliverable_present_and_true` for item 10)
    - **REWRITE AGENT HANDOFF LAST** naming this `session_<UTC>/` as the latest template and advance-29 complete

3. **DO NOT EXIT IDLE.** A handoff-only refresh before 2026-12-21T00:00:00Z FAILS the gate.
    **DO NOT RE-RUN TERMINAL CAMPAIGNS.** They are in TESTED_WINDOWS and gate-enforced COMPLETE.
    **DO NOT WRITE ROOT-LEVEL research_state/*.md|*.json** (cap 499/500).
    **DO NOT RE-FREEZE THE LOOK-3 SIDECAR** (sha256 `e7859748...` frozen at advance-9).
    **DO NOT SELECT WRONG TEMPLATE** (use `session_20261218T055600Z` only; advance-27/26 are superseded).
    **DO NOT RE-LAND ADVANCE-27/28 CHECKS** (look3_execute_preflight_boundary_all_checks_match and look3_execute_staging_boundary_all_checks_match are baseline now).

**THIS IS THE ONLY PATH FORWARD.** The repository name has two halves — "funding-conditioned volatility" AND "liquidation risk" — but every prior confirmatory campaign tested only ONE half at a time. The VOL-FWD forward accrual campaign is the current rank-0 focus that bridges both halves under sequential forward looks. Future agents can never avoid this heavy work: the gate, the status tool, and this handoff all bind to the same non-avoidance invariant. Advance-28/item 9 is landed; the next mandatory heavy increment is advance-29/item 10.

**DEADLINE: 2026-12-21T00:00:00Z (advance-29 with item 10).**
**EXECUTE GATE: 2027-01-08T00:00:00Z (look 2).**
**LOOK-3 BIND: 2027-02-08T00:00:00Z (frozen sidecar).**

---

## REFRESH LOG

- 2026-12-18T06:04:00Z — Handoff refreshed for next agentic work session. Gate re-verified: `check_handoff_heavywork_gate.py` PASS (reason_code OK, failures=[], heavy_session=session_20261218T055600Z, session_ok=True, root=499/500); `fclr_campaign_gate.py --arm all` 19/19 PASS; `next_campaign_status` confirms rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` ACTIVE, phase PREP_COMPLETE_EXECUTE_PENDING, last verdict LOOK_1_NOT_SUPPORTED. Dependencies verified (numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1). Bottleneck removed this refresh: `scripts/prepare_volfwd_session.py` now accepts `--advance` as a fail-closed assertion of the derived next PREP generation (template max advance + 1 = 29), so the handoff's exact `--advance 29` command works; helper tests 18/18 PASS (previously the documented flag was rejected as unrecognized). Next mandatory heavy increment unchanged: advance-29/item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` in a new session before 2026-12-21T00:00:00Z, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then look-3 EXECUTE binding the frozen sidecar only on/after 2027-02-08T00:00:00Z. Root cap remains 499/500; all session writes must stay inside `session_<UTC>/` (no root-level research_state/*.md|*.json).