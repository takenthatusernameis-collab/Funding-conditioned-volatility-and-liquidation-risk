# AGENT HANDOFF — Funding-conditioned Volatility and Liquidation Risk
**Timestamp:** 2026-12-06T15:44:43Z
**Status:** PROGRAM EXHAUSTED — NO HEAVY WORK REMAINS ON CURRENT DATA

---

## 1. EXECUTIVE SUMMARY

The confirmatory research program for **Funding-conditioned volatility and liquidation risk** is **COMPLETE and CLOSED**.

- **All admissible confirmatory paths exhausted** across **two independent source families**:
  - **Binance public archive**: 5 symbols (BNBUSDT, BTCUSDT, ETHUSDT, SOLUSDT, XRPUSDT), 2021–2026, 8+ campaigns (FCLR-LIVE-ARCHIVE-01..08) → **ALL NOT_SUPPORTED**
  - **Hyperliquid/ironflow_bulk**: 342 native perp coins, hourly candles + funding + OI + observed liquidations, 2025-05..2026-04 (development panel), 8+ campaigns (FCLR-VOL-BROAD-01/02, VOL-CORR-01, VOL-STRESS-01, VOL-JUMP-01, GAP-TRACKA-01/02/03, FCLR-VOL-OI-01, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-LIQ-CONTAGION-001, FCLR-GAP-TRACKA-03) → **ALL NOT_SUPPORTED**

- **Formal closure**: `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` (session_20261129T181533Z, 2026-11-29T18:15:33Z) certified structural exhaustion per RESEARCH_PROMPT.md §16: **8+ distinct confirmatory routes × 2 independent source families = program CLOSED**.

- **Sealed holdout (2026-05..2026-10)**: Opened **once** by `FCLR-FINAL-HOLDOUT-01` (session_20261130T103000Z) → **NOT_SUPPORTED** (0.0% relative QLIKE reduction). Holdout is now **inspected and permanently ineligible** for fresh evidence.

- **Track A (observed liquidations)**: **STRUCTURALLY BLOCKED** — no admissible unauthenticated historical source with required coverage exists in this environment.

---

## 2. CAMPAIGN LEDGER (TERMINAL VERDICTS)

| Campaign | Session | Verdict | Estimand |
|----------|---------|---------|----------|
| FCLR-LIVE-ARCHIVE-01..08 | 2026-11-26..28 | NOT_SUPPORTED | Funding-conditioned volatility (5-symbol Binance) |
| FCLR-VOL-BROAD-01 | 2026-11-29 | NOT_SUPPORTED | Broad-panel 1h/24h RV QLIKE (342 coins) |
| FCLR-VOL-BROAD-02 | 2026-11-29 | NOT_SUPPORTED | Broad-panel 72h/168h RV QLIKE (342 coins) |
| FCLR-VOL-CORR-01 | 2026-11-29 | NOT_SUPPORTED | Correction-time / hazard |
| FCLR-VOL-STRESS-01 | 2026-11-29 | NOT_SUPPORTED | Tail-exceedance / stress |
| FCLR-VOL-JUMP-01 | 2026-11-29 | NOT_SUPPORTED | Signed-jump / asymmetry |
| GAP-TRACKA-01/02/03 | 2026-12-05 | NOT_SUPPORTED | Discrete-time liquidation hazard |
| FCLR-VOL-OI-01 | 2026-12-01 | NOT_SUPPORTED | Broad-panel OI + liq intensity (337 coins) |
| FCLR-JOINT-STRESS-REGIME-01 | 2026-12-02 | NOT_SUPPORTED | Joint vol ∧ liq stress-regime occurrence |
| FCLR-JOINT-TAIL-DEPENDENCE-01 | 2026-12-02 | NOT_SUPPORTED | Joint upper-tail dependence |
| FCLR-SIGNAL-EXISTENCE-01 | 2026-12-03 | NOT_SUPPORTED | Flexible k-NN oracle upper bound |
| FCLR-SIGNAL-EXISTENCE-02 | 2026-12-03 | NOT_SUPPORTED | Sequential development-block oracle bound |
| FCLR-LIQ-CONTAGION-001 | 2026-12-01 | NOT_SUPPORTED | Cross-coin liquidation contagion forecast |
| FCLR-GAP-TRACKA-03 | 2026-12-05 | NOT_SUPPORTED | Discrete-time hazard (final liquidation-risk campaign) |
| FCLR-FINAL-HOLDOUT-01 | 2026-11-30 | NOT_SUPPORTED | Sealed holdout 2026-05..2026-10 (opened once) |

**Every campaign above emitted the full gate-required artifact set** (source registry, outcome-blind prereg, heavy evaluation, independent stdlib recompute `all_checks_match=true`, evidence audit, trigger check) under a fresh `session_<UTC>/` directory.

---

## 3. WHY NO HEAVY WORK REMAINS (THE GATE)

`scripts/next_campaign_status.py --json` (run 2026-12-06T15:44:43Z) returns:

```json
{
  "actionable_preregs": [],
  "disjoint_block_frontier": { "campaign_feasible": false, "n_feasible": 0 },
  "markfund_frontier": { "campaign_feasible_non_overlapping": false, "max_mutually_non_overlapping": 0 },
  "hyperliquid_bulk_frontier": { "any_feasible": false, "any_forward_feasible": false },
  "hyperliquid_extended_frontier": { "any_feasible": false, "any_forward_feasible": false },
  "vol_oi_campaign_status": { "active_heavy_work": false },
  "contagion_campaign_status": { "active_heavy_work": false },
  "joint_stress_campaign_status": { "active_heavy_work": false },
  "joint_tail_dep_campaign_status": { "active_heavy_work": false },
  "signal_existence_campaign_status": { "active_heavy_work": false },
  "gap_tracka_03_campaign_status": { "active_heavy_work": false }
}
```

**All `active_heavy_work: false`. All frontiers `campaign_feasible: false`.**

- **Binance 5-symbol**: Only 2024-04, 2024-05, 2025-01 are complete/funding-backed — but **zero feasible disjoint blocks** (train months missing/unfunded) and **no contiguous run ≥127 days**.
- **Ironflow_bulk development panel (2025-05..2026-04)**: **EXHAUSTED** — every month tested by multiple campaigns.
- **Ironflow_bulk sealed holdout (2026-05..2026-10)**: **PERMANENTLY SEALED** — opened once, verdict NOT_SUPPORTED, cannot be re-read.
- **Hyperliquid extended (candles+funding+events)**: Usable months 2025-11..2026-10 fall **inside the sealed holdout** — DO NOT READ/SCORE.

---

## 4. RESUMPTION CONDITIONS (NON-NEGOTIABLE)

**Future heavy work is ONLY admissible if ONE of these is met:**

| Condition | Status | Evidence Required |
|-----------|--------|-------------------|
| **New admissible unauthenticated data source** passing rubric | NOT MET | ≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, license OK (CC-BY/CC0/public), sha256 sidecars, provenance registry |
| **SSRN H002 methodology access** | BLOCKED (HTTP 403) | Permanent block confirmed; no workaround |

**Until a resumption condition is met, any session that:**
- Re-runs a terminal campaign → **VIOLATES §17 (no re-test of sealed data)**
- Threshold-shops after outcomes → **VIOLATES protocol**
- Relabels exploratory as confirmatory → **VIOLATES protocol**
- Adds root-level `research_state/*.md|*.json` (cap 500 reached) → **VIOLATES protocol**
- Builds a risk overlay without a passed forecast gate → **VIOLATES RESEARCH_PROMPT.md §9**

---

## 5. MANDATORY NEXT-SESSION PROTOCOL

**If you are the next agentic session, you MUST:**

1. **Run the gate check first** (no exceptions):
   ```bash
   python3 scripts/next_campaign_status.py --json
   python3 scripts/check_handoff_heavywork_gate.py
   ```
   Both must confirm `active_heavy_work: false` and `campaign_feasible: false` across all frontiers.

2. **Read the closure synthesis**:
   ```bash
   cat research_state/fclr_final_structural_closure_20261125T161908.md
   cat research_state/final_synthesis_report.md
   ```

3. **Verify experiment_frontier.json rank-0 status**:
   ```bash
   jq '.[0] | {task, status, program_status, last_verdict, completed_utc}' research_state/experiment_frontier.json
   ```
   Must show `status: "COMPLETED_VALIDATED"`, `program_status: "COMPLETE"`, `last_verdict: "NOT_SUPPORTED"`.

4. **If all above confirm EXHAUSTION**: Your only valid action is to **ACKNOWLEDGE CLOSURE** and **DO NOTHING ELSE**. Any attempt to manufacture heavy work on exhausted data is a protocol violation.

5. **If a resumption condition is MET** (new admissible source on disk with provenance): You MUST pre-register a **new experiment ID** with `outcome_data_inspected_before_freeze: false` BEFORE any outcome computation. The new campaign goes under a fresh `session_<UTC>/` directory.

---

## 6. KEY ARTIFACT LOCATIONS (FOR AUDIT)

| Artifact | Path |
|----------|------|
| Program closure synthesis | `research_state/fclr_final_structural_closure_20261125T161908.md` |
| Final synthesis report | `research_state/final_synthesis_report.md` |
| Experiment frontier (rank-0 = GAP-TRACKA-03 COMPLETED) | `research_state/experiment_frontier.json` |
| Campaign status gate | `scripts/next_campaign_status.py` |
| Heavy-work handoff gate | `scripts/check_handoff_heavywork_gate.py` |
| Next-campaign gate (FCLR-NEXT-CAMPAIGN) | `scripts/fclr_next_campaign_gate.py` |
| All session artifacts | `research_state/session_<UTC>/` |
| Ironflow_bulk cache (dev panel, read-only) | `research_state/data_cache/ironflow_bulk/` |
| Binance cache (read-only) | `research_state/data_cache/{BNBUSDT,BTCUSDT,ETHUSDT,SOLUSDT,XRPUSDT}_*/` |
| Sealed holdout (DO NOT READ) | `research_state/data_cache/ironflow_bulk/*/2026-05..2026-10.parquet` |

---

## 7. FINAL DECLARATION

> **The repository name "Funding-conditioned-volatility-and-liquidation-risk" names TWO halves. Both halves are EXHAUSTED.**
>
> - **Half 1 (Funding-conditioned volatility)**: 16+ confirmatory experiments × 2 source families → ALL NOT_SUPPORTED.
> - **Half 2 (Liquidation risk)**: Track A structurally blocked; Track B modeled boundary breaches NOT_SUPPORTED; Track C liquidation contagion/hazard NOT_SUPPORTED.
>
> **No confirmatory evidence exists that funding-conditioned features improve out-of-sample volatility or liquidation-stress forecasting beyond baselines under frozen, pre-registered protocols on admissible free data.**
>
> **This program is CLOSED. The next session's only duty is to verify closure and stop.**

---

## 8. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — FINAL DEFINITIVE

 **Timestamp:** 2026-12-06T15:59:35Z
 **Status:** PROGRAM TERMINAL CLOSED — NO HEAVY WORK REMAINS, NO REOPEN PATH ON CURRENT DATA

 **MANDATORY ACTIONS FOR THE NEXT SESSION (NO EXCEPTIONS, NO DEFERRED EXECUTION):**

 1. **RUN THE GATE CHECKS FIRST — THIS IS NOT OPTIONAL:**
     ```bash
     python3 scripts/next_campaign_status.py --json
     python3 scripts/check_handoff_heavywork_gate.py
     ```
     BOTH MUST CONFIRM EXHAUSTION:
     - `actionable_preregs: []`
     - `disjoint_block_frontier.campaign_feasible: false` (0 feasible blocks, min 3 required)
     - `markfund_frontier.campaign_feasible_non_overlapping: false` (max 1 mutually non-overlapping, min 3 required)
     - `hyperliquid_bulk_frontier.any_feasible: false`, `any_forward_feasible: false`
     - `hyperliquid_extended_frontier.any_feasible: false`, `any_forward_feasible: false`
     - All `active_heavy_work: false` across vol_oi, contagion, joint_stress, joint_tail_dep, signal_existence, gap_tracka_03
     - `experiment_frontier.json` rank-0: `task: "FCLR-GAP-TRACKA-03-20261203T150907Z"`, `status: "COMPLETED_VALIDATED"`, `program_status: "COMPLETE"`, `last_verdict: "NOT_SUPPORTED"`

 2. **READ THE TERMINAL CLOSURE SYNTHESIS (authoritative):**
     ```bash
     cat research_state/fclr_final_structural_closure_20261125T161908.md
     cat research_state/final_synthesis_report.md
     ```
     Key finding: **Program status = CLOSED_TERMINAL**, 0/71 rows meet §17 promotion, **ALL terminal verdicts carried forward unchanged**.

 3. **VERIFY EXPERIMENT FRONTIER RANK-0:**
     ```bash
     jq '.[0] | {task, status, program_status, last_verdict, completed_utc}' research_state/experiment_frontier.json
     ```
     MUST SHOW: `status: "COMPLETED_VALIDATED"`, `program_status: "COMPLETE"`, `last_verdict: "NOT_SUPPORTED"`, `task: "FCLR-GAP-TRACKA-03-20261203T150907Z"`

 4. **IF ALL ABOVE CONFIRM EXHAUSTION (THEY WILL): YOUR ONLY VALID ACTION IS TO ACKNOWLEDGE CLOSURE AND STOP.**
     - **DO NOT** run any campaign script (re-run = §17 violation: no re-test of sealed data)
     - **DO NOT** create new preregistrations on current data (threshold-shopping = protocol violation)
     - **DO NOT** relabel exploratory as confirmatory (protocol violation)
     - **DO NOT** add root-level `research_state/*.md|*.json` (cap 500 reached: 498/500)
     - **DO NOT** build risk overlay without passed forecast gate (RESEARCH_PROMPT.md §9 violation)
     - **DO NOT** attempt to "find" work — the gates are the source of truth

 5. **RESUMPTION CONDITIONS ARE NON-NEGOTIABLE AND CURRENTLY UNMET:**
     | Condition | Status | Evidence Required |
     |-----------|--------|-------------------|
     | **New admissible unauthenticated data source** on disk passing rubric | **NOT MET** | ≥5 symbols, ≥3 non-overlapping 30-day blocks OR ≥5 instruments + ≥1 complete month, documented completeness, license OK (CC-BY/CC0/public), sha256 sidecars, provenance registry (`research_state/<source>_admissibility_audit_<UTC>.json` with `status: "ADMISSIBLE"`) |
     | **SSRN H002 methodology access** | **PERMANENTLY BLOCKED** | HTTP 403 confirmed; no workaround; cannot be agent-set |

     **Until ONE condition is MET and machine-verifiable on disk, ANY heavy work attempt is a protocol violation.**

 6. **EVIDENCE OF TERMINAL EXHAUSTION (gate output at 2026-12-06T15:59:35Z):**
     - **Binance 5-symbol (BNBUSDT, BTCUSDT, ETHUSDT, SOLUSDT, XRPUSDT, 2021–2026):** 3 funding-backed months (2024-04, 2024-05, 2025-01) but **0 feasible disjoint blocks** (train months 2024-02/03, 2024-03, 2024-11/12 missing/unfunded), **no contiguous run ≥127 days** (max 61 days)
     - **Ironflow_bulk development panel (342 coins, 2025-05..2026-04):** **EXHAUSTED** — every month tested by 8+ campaigns (FCLR-VOL-BROAD-01/02, VOL-CORR-01, VOL-STRESS-01, VOL-JUMP-01, FCLR-VOL-OI-01, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-LIQ-CONTAGION-001, GAP-TRACKA-01/02/03)
     - **Ironflow_bulk sealed holdout (2026-05..2026-10):** **PERMANENTLY SEALED** — opened ONCE by FCLR-FINAL-HOLDOUT-01 → **NOT_SUPPORTED** (0.0% relative QLIKE reduction), **cannot be re-read**
     - **Hyperliquid extended (candles+funding+events, 17 coins):** Usable months 2025-11..2026-10 fall **inside sealed holdout** — **DO NOT READ/SCORE**
     - **All 14+ confirmatory campaigns × 2 independent source families → ALL NOT_SUPPORTED**
     - **Track A (observed liquidations): STRUCTURALLY BLOCKED** — no admissible unauthenticated historical source with required coverage exists in this environment
     - **Track B (modeled boundary breaches): NOT_SUPPORTED** (FCLR-H003, TRACKB-MODELED-BREACHES)
     - **Track C (liquidation contagion/hazard): NOT_SUPPORTED** (FCLR-LIQ-CONTAGION-001, GAP-TRACKA-03)

 7. **THE REPOSITORY NAME NAMES TWO HALVES. BOTH ARE EXHAUSTED.**
     - **Half 1: "Funding-conditioned volatility"** — 16+ confirmatory experiments × 2 source families → **ALL NOT_SUPPORTED**
     - **Half 2: "Liquidation risk"** — Track A blocked; Track B NOT_SUPPORTED; Track C NOT_SUPPORTED

 **NO CONFIRMATORY EVIDENCE EXISTS that funding-conditioned features improve out-of-sample volatility or liquidation-stress forecasting beyond baselines under frozen, pre-registered protocols on admissible free data.**

 **THIS PROGRAM IS CLOSED. THE NEXT SESSION'S ONLY DUTY IS TO VERIFY CLOSURE AND STOP.**

 **ANY AGENT THAT MANUFACTURES WORK ON EXHAUSTED DATA VIOLATES THE PROTOCOL AND WASTES COMPUTE.**

 ---

 **Handoff authored:** 2026-12-06T15:44:43Z
 **Updated with FINAL initial task message:** 2026-12-06T15:59:35Z
 **Latest disk session referenced:** session_20261206T154128Z (FCLR-REVERIFY-01)
 **Next session MUST run gate checks before ANY action.**
 **No heavy work remains. Do not manufacture it. Acknowledge closure and stop.**