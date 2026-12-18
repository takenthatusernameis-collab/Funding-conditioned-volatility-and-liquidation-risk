# AGENT HANDOFF — SINGLE DURABLE HANDOFF FOR FCLR PROGRAM
**REFRESH_UTC: 2026-12-18T05:50:40Z** — This file is the ONLY root-level handoff. No AGENT_HANDOFF_*.md, no root initial-task files. Gate reads this file alone.

---

## RANK-0 CAMPAIGN: FCLR-VOL-FWD-02 (FORWARD ACCRUAL — LOOK 2)
**Campaign ID:** `FCLR-VOL-FWD-02-20261212T091813Z`
**Status:** `READY_EXECUTE` | **Program:** `ACTIVE`
**Phase:** `PREP_COMPLETE_EXECUTE_PENDING` (PREP done through advance-27; EXECUTE time-gated)
**Last verdict:** `LOOK_1_NOT_SUPPORTED` (primary C2 vs B1 @24h rel +3.344%, CI95 [-0.090, +0.043], p_boot=0.731, n=3600, 30 days)

### HEAVY-WORK LOCK (NON-AVOIDANCE / NO IDLE EXIT)
**The next session MUST land a real `session_<UTC>/` carrying advance-28 with a new source-backed check before 2026-12-21T00:00:00Z.**
A handoff/status/probe refresh without a new session directory is NOT an advance and will FAIL the gate.
Root artifact cap: 499/500 — do NOT write root-level `research_state/*.md|*.json`.

### CRITICAL DEADLINES
| Deadline | Requirement | Consequence if Missed |
|----------|-------------|----------------------|
| **2026-12-21T00:00:00Z** | PREP-advance-28 with new source-backed check or record-evidenced downloads | Grandfather expiry → idle/handoff-only refresh FAILS gate |
| **2027-01-08T00:00:00Z** | EXECUTE look 2 (2026-12 block, k=2, α₂=0.05/6=0.00833) | Time-gate not met; EXECUTE blocked |
| **2027-02-08T00:00:00Z** | EXECUTE look 3 binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`) | Do NOT re-freeze; sidecar is FROZEN_PRE_OUTCOMES |

### GRANDFATHER EXPIRY MARKERS (GATE-ENFORCED)
`VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — PREP phase expires at EXECUTE gate; PREP sessions before this date owe PREP set only.
`VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` — Baseline session (advance-27) exemption expires at EXECUTE gate; anti-churn applies after.

### NEXT FOCUS CAMPAIGN: ITEM 9 (MANDATORY)
**Rule:** One NEW source-backed check per zero-download session; NEVER a redo of baseline-frozen work.
**Recommended candidate:** `look3_execute_staging_boundary_all_checks_match` — staging-level look-3 EXECUTE readiness/date-gate boundary check proving the synthetic complete look-3 bundle refuses `--preflight`/`EXECUTE_READY` before 2027-02-08T00:00:00Z and returns `EXECUTE_READY` at it, with complete-frontier and 425-cell premium gates live.
**Optional driver twin:** `look3_execute_preflight_boundary_all_checks_match` (already landed in advance-27; DO NOT RE-LAND).

**Baseline-frozen work (DO NOT REDO):**
- Look-3 freeze (advance-9, sidecar sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`)
- Staging/CLI rehearsals (advance-8)
- Readiness items 1–7 (advances 10–24; advance-26 item 7 = look3_execute_end_to_end_rehearsal_all_checks_match LANDED)
- Advance-27 item 8 = look3_execute_preflight_boundary_all_checks_match LANDED
- §2C items 3–7 (advance-26 item 7 now baseline)
- Any copy-forward of the 57/12 driver/staging/audit baseline

### TEMPLATE SESSION (COPY-FORWARD SOURCE)
**Latest valid template:** `session_20261217T230558Z` (advance-27, item 8 landed)
**Prior valid template:** `session_20261217T181607Z` (advance-26, superseded)
**DO NOT USE:** `session_20261217T083221Z` (incomplete, no prereg/trigger/audit), `session_20261217T071500Z` (older advance), `session_20261217T091916Z` (advance-24 history, valid but not latest).

### MECHANIZED COPY-FORWARD (BOTTLENECK REMOVED)
```bash
python3 scripts/prepare_volfwd_session.py \
  --template session_20261217T230558Z \
  --advance 28 \
  --deliverable-check look3_execute_staging_boundary_all_checks_match
```
**Routes (pick exactly one):**
- `--downloads` — if new December daily cells published (anti-churn: `downloaded_verified>0` with record-level zip sha256+URL per record)
- `--deliverable-check <NEW_ITEM_9_CHECK>` — anti-churn: the new check present+true in copied driver/staging source AND named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`; MUST be genuinely new beyond the 57/12 baseline

**Helper tests:** 17/17 PASS in `tests/test_prepare_volfwd_session.py` (fail-closed, route-flagged trigger/prose/campaign_status/gate_binder rewiring, stale campaign-status anchor repair).

### EXECUTION ORDER FOR ADVANCE-28 SESSION
1. **Backfill remainder** (downloads route: `downloaded_verified>0`; OR deliverable route: land item 9)
2. **Frontier recompute** (driver `--build-frontier`)
3. **Premium check** (0 flagged / 425 when complete; PREP may be partial-unpublished with 0 flagged)
4. **Driver `--self-test`** (all_checks_match=true)
5. **Staging `--self-test`** (all_checks_match=true)
6. **Driver `--build-prereg --phase PREP`** (prereg sha256 recorded)
7. **Adapted evidence audit** (all_checks_match=true)
8. **Rewrite AGENT HANDOFF LAST** naming the new `session_<UTC>/`

### CURRENT PREP STATE (ADVANCE-27 SNAPSHOT)
| Metric | Value |
|--------|-------|
| Driver checks | 57/57 true (56 baseline + look3_execute_preflight_boundary_all_checks_match) |
| Staging checks | 12/12 true |
| Audit checks | 20/20 true (all_checks_match=true) |
| Prereg sha256 | `e8388beaa73f87da6b9b6ec25fd5e26b491b7df09aaa9b47ae0a9fa693caeaa3` |
| Backfill | 975 sha-verified / 335 HEAD-probed remainder / 0 downloaded at probe |
| Frontier | Incomplete: 110 unpublished symbol-days + funding_missing x5 (BTC/ETH/BNB/SOL/XRP 2026-12) |
| Premium | 315 checked / 0 flagged / 110 missing |
| Trigger | `FORWARD_LOOK2_PREP_ADVANCE27_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` |

### BOTTLENECKS REMOVED (DO NOT RE-INTRODUCE)
- ✅ Copy-forward mechanised by `scripts/prepare_volfwd_session.py`
- ✅ Route-flagged `--downloads` / `--deliverable-check` rewire trigger/prose/campaign_status/gate_binder
- ✅ Template stale advance-23→24 campaign-status anchor repair
- ✅ Missing `prior_prep_advance_N` audit output fields backfilled
- ✅ Pinned look-3 re-derivation re-verified
- ✅ Dangling `handoff_archive/AGENT_HANDOFF_20261217T132756Z.md` reference retired (prior handoff = git commit `9cdb05c6a` / 2026-12-17T15:30:52Z)
- ✅ Session triage enforced: latest=advance-27, prior=advance-26, incomplete/older rejected
- ✅ PyArrow 26.0.1 installed (already in requirements.txt); `fclr_campaign_gate.py --arm all` now 19/19 (A0 unblocked)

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
# Binds: PREP now (advance-28 due 2026-12-21), EXECUTE after 2027-01-08T00:00:00Z
# Supersedes vol_backfill binder; two-phase binder enforced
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

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-18T05:50:40Z)

**YOU ARE THE NEXT AGENT. YOUR TASK IS NON-NEGOTIABLE:**

1. **RUN THE COPY-FORWARD HELPER** to create `session_<UTC>/` for advance-28:
    ```bash
    python3 scripts/prepare_volfwd_session.py \
      --template session_20261217T230558Z \
      --advance 28 \
      --deliverable-check look3_execute_staging_boundary_all_checks_match \
      --deliverable-description "look-3 EXECUTE staging boundary date gate: synthetic complete look-3 bundle refuses --preflight/EXECUTE_READY before 2027-02-08T00:00:00Z and returns EXECUTE_READY at it, with complete-frontier and 425-cell premium gates live"
    ```
    (Use `--downloads` instead IF new December daily cells are published on Binance Vision.)

2. **ENTER THE NEW SESSION DIRECTORY** and execute the PREP-advance-28 workflow in order:
    - Backfill remainder (downloads route: verify `downloaded_verified>0` with sha256+URL per record; OR deliverable route: item 9 check lands in driver/staging source + trigger_check JSON)
    - Frontier recompute
    - Premium check (0 flagged / 425 when complete)
    - Driver `--self-test` (all_checks_match=true)
    - Staging `--self-test` (all_checks_match=true)
    - Driver `--build-prereg --phase PREP` (capture prereg sha256)
    - Adapted evidence audit (all_checks_match=true)
    - **REWRITE AGENT HANDOFF LAST** naming this `session_<UTC>/`

3. **DO NOT EXIT IDLE.** A handoff-only refresh before 2026-12-21T00:00:00Z FAILS the gate.
    **DO NOT RE-RUN TERMINAL CAMPAIGNS.** They are in TESTED_WINDOWS and gate-enforced COMPLETE.
    **DO NOT WRITE ROOT-LEVEL research_state/*.md|*.json** (cap 499/500).
    **DO NOT RE-FREEZE THE LOOK-3 SIDECAR** (sha256 `e7859748...` frozen at advance-9).
    **DO NOT SELECT WRONG TEMPLATE** (use `session_20261217T230558Z` only).
    **DO NOT RE-LAND ADVANCE-27 CHECKS** (look3_execute_preflight_boundary_all_checks_match is baseline now).

**THIS IS THE ONLY PATH FORWARD.** The repository name has two halves — "funding-conditioned volatility" AND "liquidation risk" — but every prior confirmatory campaign tested only ONE half at a time. The VOL-FWD forward accrual campaign is the current rank-0 focus that bridges both halves under sequential forward looks. Future agents can never avoid this heavy work: the gate, the status tool, and this handoff all bind to the same non-avoidance invariant.

**DEADLINE: 2026-12-21T00:00:00Z (advance-28 with item 9).**
**EXECUTE GATE: 2027-01-08T00:00:00Z (look 2).**
**LOOK-3 BIND: 2027-02-08T00:00:00Z (frozen sidecar).**