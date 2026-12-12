# AGENT HANDOFF — refreshed 2026-12-12T10:20:00Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-12T10:20:00Z — campaign FCLR-VOL-FWD-02-20261212T091813Z**

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Current UTC**: 2026-12-12T10:20:00Z
**Last completed heavy session**: session_20261212T085247Z (FCLR-VOL-FWD-01 forward look 1 on 2026-11)
**Rank-0 campaign**: FCLR-VOL-FWD-02-20261212T091813Z (forward look 2 on 2026-12)
**Program status**: ACTIVE — time-gated, not externally blocked

---

### WHAT IS ACTUALLY EXECUTABLE RIGHT NOW

**NOTHING** — the sole remaining confirmatory campaign (FCLR-VOL-FWD-02 look 2) is **time-gated until 2027-01-08**. The December 2026 block requires:
- Daily kline cells (mark/premium/index) for 2026-12 complete on Binance Vision
- Monthly fundingRate zip for 2026-12 complete on Binance Vision
- 168h secondary targets matured (+7 calendar days after test-end)

No other confirmatory path exists on admissible free data. Both source families are structurally exhausted per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (session_20261129T181533Z): 8+ distinct routes × 2 families all NOT_SUPPORTED.

---

### MANDATORY NEXT ACTION (when gate opens on/after 2027-01-08)

Execute **FCLR-VOL-FWD-02 forward look 2** in **ONE fresh session** with the complete artifact set:

1. **Coverage recompute** for panel 2026-10-15..2027-01-07:
   - Train: 2026-10-25..2026-11-23 (30 days)
   - Embargo: 2026-11-24..2026-11-30 (7 days)
   - Test: 2026-12-01..2026-12-31 (31 days)
2. **Missing-cell backfill** from Binance Vision only (skip-if-present verified; VALUE-check premium cells: median |close| ≤ 0.05 — the Nov-2026 corrupt-premium incident must not recur)
3. **Outcome-blind prereg freeze** (identical corrected estimator/features/verdict rule, α₂ = 0.05/(2×3) = 0.008333) BEFORE computing any December outcome
4. **Heavy evaluation** + **independent recompute** (all_checks_match=true) + **evidence audit** (+alias) + **trigger check** under `fclr_volfwd_` prefix family

**Gate-bound**: `scripts/check_handoff_heavywork_gate.py vol_fwd` binder (time-boxed grandfather `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`; after expiry a session without the full look-2 set recorded last fails closed).

---

### HARD CONSTRAINTS — VIOLATION = GATE FAILURE

| Constraint | Enforcement |
|---|---|
| **NEVER re-score 2026-11** (consumed by look 1) or any `TESTED_WINDOWS` month as a fresh test block | `next_campaign_status.py` `TESTED_WINDOWS` ledger + `check_handoff_heavywork_gate.py` vol_fwd binder |
| **NEVER read/score the sealed holdout 2026-05..2026-10** (inspected once by FCLR-FINAL-HOLDOUT-01) | Program closure synthesis §16; holdout is SEALED |
| **NEVER add root-level `research_state/*.md\|*.json`** (cap 500, currently at/near limit) | `check_handoff_heavywork_gate.py` ROOT_COUNT_CAP=500 |
| **ALL new artifacts MUST go under `session_<UTC>/`** | Gate-enforced by artifact prefix checks |
| **NEVER threshold-shop after outcomes; NEVER relabel exploratory as confirmatory** | Gate-enforced by verdict validation |
| **NEVER re-run any COMPLETED_VALIDATED campaign** (all ranks 1-32 are terminal) | `experiment_frontier.json` status = COMPLETED_VALIDATED |

---

### VERIFICATION COMMANDS (run before claiming progress)

```bash
# 1. Truthful campaign status (reads only, no network, no outcomes)
python3 scripts/next_campaign_status.py --json

# 2. Heavy-work gate (machine-enforced binder)
python3 scripts/check_handoff_heavywork_gate.py --json

# 3. Campaign gate (definition of done for fullhist)
python3 scripts/fclr_campaign_gate.py --arm all
```

**Expected output as of 2026-12-12T10:20:00Z**:
- `next_campaign_status.py`: `vol_fwd_campaign_status.active_heavy_work = true`, `last_verdict = "LOOK_1_NOT_SUPPORTED"`, `phases[1].status = "READY_EXECUTE"` (time-gated)
- `check_handoff_heavywork_gate.py`: PASS (grandfathered pre-start; latest session is the announcing handoff refresh)
- `fclr_campaign_gate.py --arm all`: PASS on Arms A/B (already consumed); Arm F irrelevant (different data domain)

---

### CONTEXT: WHY THIS IS THE ONLY PATH

The repository name has **two halves** — "funding-conditioned volatility" AND "liquidation risk" — but every prior confirmatory campaign tested only ONE half at a time:

- **Half 1 (volatility)**: 16+ experiments across 2 source families → ALL NOT_SUPPORTED
- **Half 2 (liquidation risk)**: Contagion, Track A/B/C, joint stress, tail dependence, signal existence, recalibration, escalation → ALL NOT_SUPPORTED
- **Joint campaigns** (both halves together): Joint stress, joint tail dependence → ALL NOT_SUPPORTED

The **sequential forward-accrual design** (RESEARCH_PROMPT.md §17) is the only honest fresh-evidence path remaining for the lead pillar (funding-conditioned volatility): each look consumes ONE never-scored calendar month under αₖ = 0.05/(k(k+1)), with identical corrected estimator and own outcome-blind prereg per look. Look 1 (2026-11) executed NOT_SUPPORTED; Look 2 (2026-12) is the next accrual.

---

### IF YOU ARE READING THIS BEFORE 2027-01-08

**Do not fabricate work.** The gate is time-gated, not externally blocked. Any session claiming "progress" before the December block matures will fail the `vol_fwd` binder (grandfather expires `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`). The only valid action is to **wait** or **verify the gate stays green** on the announcing refresh.

---

### EVIDENCE ANCHORS (immutable, on-disk)

- `research_state/experiment_frontier.json` rank 0 → FCLR-VOL-FWD-02-20261212T091813Z
- `research_state/fclr_final_structural_closure_20261203T093003.json` → program closure synthesis
- `session_20261212T085247Z/fclr_volfwd_eval_*.json` → look 1 NOT_SUPPORTED (primary C2 vs B1 @24h rel +3.344%, 95% CI [-9.04%, +4.34%], p=0.731 vs α₁=0.025)
- `session_20261212T085247Z/fclr_volfwd_recompute_*.json` → all_checks_match=true (149 checks)
- `session_20261212T085247Z/fclr_volfwd_premium_repair_*.json` → Nov-2026 corrupt-premium incident quarantined + re-downloaded

---

**This handoff is machine-enforced.** The `check_handoff_heavywork_gate.py` vol_fwd binder binds every post-start session to the exact artifact set above. Prose-only, trigger-only, audit-only, prereg-only, verify-and-stop, or arbitrary `recompute_*` sessions **fail closed**.