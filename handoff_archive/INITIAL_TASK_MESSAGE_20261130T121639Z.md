# INITIAL TASK MESSAGE — 2026-11-30T12:16:39Z
# Repository: Funding-conditioned-volatility-and-liquidation-risk
# Campaign: FCLR_FULLHISTORY-VOL-LIQ-20261112T201536Z (CLOSED_TERMINAL — FINAL HOLDOUT EXECUTED)

## EXECUTIVE SUMMARY

**The campaign is TERMINALLY CLOSED.** The final holdout (FCLR-FINAL-HOLDOUT-01) has been executed in `session_20261130T103000Z` with verdict **NOT_SUPPORTED**. All 13 required artifacts (source registry, outcome-blind prereg, heavy holdout evaluation triad, independent stdlib recompute, evidence audit, gate-critical evidence_audit_ alias, trigger check) are present and verified. The sealed ironflow_bulk 2026-05..2026-10 holdout has been opened **exactly once** for the frozen FCLR-001 protocol and scored. No executable heavy work remains in any data domain.

---

## CAMPAIGN STATUS (verified by `scripts/next_campaign_status.py` and `scripts/fclr_campaign_gate.py`)

| Data Domain | Feasible 3-Block Design? | Status |
|-------------|--------------------------|--------|
| **Binance 5-symbol** (mark/premium/index + funding) | **NO** | All funding-backed months consumed by sealed cells (FCLR-003, FCLR-011, 2024Q4/2025/2025H2/2025Q1Q2 crosses, 2024-06/2025-06/2025-11/2025-12 disjoint blocks) |
| **Hyperliquid Bulk** (ironflow: candles_1h + funding + OI + liquidations) | **NO** | Only 24-day untouched gap (2025-05-01..2025-05-24); need ≥127 days for 30/30/30 or ≥97 days for forward-reduced 60/7/3×10 |
| **Hyperliquid Extended** (candles+funding+observed-liq events, ≥5 coins) | **NO** | No untouched contiguous region — tested windows cover 2025-05-25 through 2026-10-31 continuously |

**Verdict:** `CAMPAIGN STATUS: no feasible 3-block design in ANY domain`

---

## SEALED VERDICTS — ALL FINAL, DO NOT RE-RUN

| Experiment / Hypothesis | Verdict | Gate Outcome | §17 Met |
|-------------------------|---------|--------------|---------|
| FCLR-011 | PASS (4.94%, CI excludes 0) | forecast_gate_PASS | False |
| FCLR-FWD-VOL-011-CONFIRM | NOT_REPLICATED (C2 worse by 5.55%, CI favors B1) | NOT_REPLICATED | False |
| FCLR-LIQ-010-CONFIRM | NOT_REPLICATED | NOT_REPLICATED | False |
| TRACKA-VOL-FULLHIST | NOT_MET | NOT_MET | False |
| TRACKA-LIQ-XSEC | EXPLORATORY_NULL | EXPLORATORY_NULL | False |
| TRACKA-LIQ-XSEC-FORWARD | EXPLORATORY_NULL | EXPLORATORY_NULL | False |
| TRACKA-VOL-FORWARD | EXPLORATORY_NULL | EXPLORATORY_NULL | False |
| H_tracka_hl_symbol_expansion_liquidation_forecast | SUPPORTED_PASS_PRIMARY_GATE | forecast_gate_PASS | False |
| H_tracka_hl_expansion_robustness | FRAGILE | robustness_gate_FRAGILE | False |
| H1_primary | NOT_SUPPORTED (FCLR-011 PASS does not generalize forward) | — | False |
| **FCLR-FINAL-HOLDOUT-01** | **NOT_SUPPORTED (0.0% rel QLIKE, CI [-0.53%, -0.18%] excludes 0 but below 2% floor)** | **confirmatory_COMPLETE** | **False** |
| All other P1/P2/P3 | NOT_MET / NOT_REPLICATED / EXPLORATORY_NULL / INCONCLUSIVE / FRAGILE | — | **0/71 rows meet §17** |

**Critical:** The final holdout (FCLR-FINAL-HOLDOUT-01) is now **COMPLETE**. It was executed under `session_20261130T103000Z` with all 13 artifacts emitted. The independent stdlib recompute confirmed `all_checks_match: true` (9/9 checks passed). The sealed ironflow_bulk 2026-05..2026-10 holdout has been **exhausted** — it can never be opened again per RESEARCH_PROMPT.md §14/§17.

---

## REOPEN CONDITIONS (from `fclr_final_structural_closure_20261125T161908.json`)

The program is terminally closed. A future session may ONLY act when **one** of these predicates is satisfied. Do NOT attempt to bypass, weaken, or "work around" these.

| Priority | Condition | Required Evidence (machine-checkable) | Gate Protocol |
|----------|-----------|----------------------------------------|---------------|
| **1** | `GATE4_BRANCH_1` | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `{"fabricated": false, "status": "RESOLVED_VERIFIED"}` | RESEARCH_PROMPT.md Gate 4 Branch 1 — **external/legal attestation only**; never agent-set; never bypassed |
| **2** | `NEW_OBSERVED_LIQUIDATION_SOURCE` | `research_state/<source>_admissibility_audit_<UTC>.{md,json}` with fields: `blocks≥3` OR `instruments≥5 AND complete_month≥1`, `observed_labels=true`, `status="ADMISSIBLE"`, `unauthenticated=true`, plus provenance/license/venue_consistent documented | RESEARCH_PROMPT.md §5 source acceptance + §16 admissibility audit **BEFORE** preregistration/outcomes |
| **3** | `HL_LABEL_EXTENSION` | `research_state/hl_label_extension_audit_<UTC>.{md,json}` verifying: `labels_after="2026-10-31"`, `min_depth_days≥100`, `observed_only=true`, `venue="hyperliquid_perpetuals"`, source `ironflow/hyperliquid-liquidations` | RESEARCH_PROMPT.md §5/§16 on verified post-2026-10-31 observed ironflow labels |
| **4** | `EXPANSION_ROBUSTNESS_REDO` | `research_state/expansion_robustness_redo_prereg_<UTC>.json` + `evaluation_summary_*.json` meeting §17 conditions 1–7 on a **newly preregistered design**; forbidden: re-scoring the sealed 19.04% result | RESEARCH_PROMPT.md §17 promotion conditions 1–7 all met (conditional, non-priority) |

**Critical:** All conditions have `do_not_act_until_satisfied: true`. A session that acts before predicate satisfaction is in violation of the terminal closure protocol.

---

## FORBIDDEN ACTIONS (will be rejected by gate/checklist validators)

1. ❌ Re-running any sealed evaluation (FCLR-011, FCLR-003, FCLR-FWD-VOL-011-CONFIRM, all disjoint crosses, all forward cells, **FCLR-FINAL-HOLDOUT-01**)
2. ❌ Proposing 2024-04, 2024-05, 2025-01 as "fresh" test months (they lack funded train history)
3. ❌ Proposing any month inside `TESTED_WINDOWS` or `BULK_TESTED_WINDOWS` as untouched
4. ❌ Declaring "cache exhausted" while ignoring the Hyperliquid domains (this exact failure mode occurred previously)
5. ❌ Bypassing Gate 4 Branch 1 with agent-generated evidence (requires human/legal attestation)
6. ❌ Preregistering/running outcomes on a new liquidation source **before** §5/§16 admissibility audit
7. ❌ Claiming §17 promotion on any existing row (all 71 rows: `§17 promotion met = False`)
8. ❌ Re-opening the sealed ironflow_bulk 2026-05..2026-10 holdout (opened once, scored NOT_SUPPORTED, now exhausted per §14/§17)

---

## MANDATORY NEXT SESSION WORKFLOW

```python
# Step 0: Verify terminal closure (run once, confirm)
python3 scripts/next_campaign_status.py
python3 scripts/fclr_campaign_gate.py --arm all  # should show 19/19 checks passed

# Step 1: Check reopen predicates (run once, confirm all FALSE)
# - GATE4_BRANCH_1: glob research_state/fclr016_v5_terms_evidence_RESOLVED_*.json → must be empty
# - NEW_OBSERVED_LIQUIDATION_SOURCE: glob research_state/*_admissibility_audit_*.json → must have status=ADMISSIBLE with required fields
# - HL_LABEL_EXTENSION: glob research_state/hl_label_extension_audit_*.{md,json} → must verify post-2026-10-31 labels ≥100 days
# - EXPANSION_ROBUSTNESS_REDO: glob research_state/expansion_robustness_redo_prereg_*.json + matching eval → must meet §17 conditions 1-7

# Step 2: IF all predicates FALSE → SESSION ENDS HERE
#         Report: "Campaign CLOSED_TERMINAL. No reopen condition satisfied. No executable work."
#         Do NOT invent work. Do NOT "explore". Do NOT run ablation/replication on sealed data.

# Step 3: IF exactly ONE predicate TRUE → Execute ONLY that reopen path
#         Priority 1: Gate 4 Branch 1 (external) → wait for attestation
#         Priority 2: New source → run §5/§16 audit → if ADMISSIBLE, preregister new design
#         Priority 3: HL label extension → verify → if valid, preregister new forward design
#         Priority 4: Expansion robustness redo → preregister new design → execute → evaluate → check §17

# Step 4: NEVER run multiple reopen paths in parallel. Priority order is strict.
```

---

## KEY FILES FOR VERIFICATION

| Purpose | File / Pattern |
|---------|----------------|
| Campaign status (executable frontier) | `scripts/next_campaign_status.py` |
| Definition-of-done gate | `scripts/fclr_campaign_gate.py --arm all` |
| Terminal closure record | `research_state/fclr_final_structural_closure_20261125T161908.md` |
| Reopen predicates (machine-readable JSON) | `research_state/fclr_final_structural_closure_20261125T161908.json` |
| Experiment frontier (ranked tasks) | `research_state/experiment_frontier.json` |
| Heavy work checklist | `research_state/heavy_work_checklist_004i.md` |
| Final holdout artifacts (13 files) | `research_state/session_20261130T103000Z/fclr_finalholdout01_*` |

---

## TIMESTAMPED CERTIFICATION

**Generated:** 2026-11-30T12:16:39Z
**By:** Kilo agentic session (this handoff)
**Based on:**
- `scripts/next_campaign_status.py` output (this run)
- `scripts/fclr_campaign_gate.py --arm all` (19/19 checks passed)
- `research_state/session_20261130T103000Z/` — FCLR-FINAL-HOLDOUT-01 complete artifact set (13 files)
- `research_state/experiment_frontier.json` (rank-0 FCLR-FINAL-HOLDOUT-01 status: COMPLETED)
- `fclr_final_structural_closure_20261125T161908.md` / `.json`

**Next session must:** Run `next_campaign_status.py` and `fclr_campaign_gate.py --arm all` immediately. If output matches "no feasible 3-block design in ANY domain" and all reopen predicates are false, the session **must terminate** with the certification above. Any deviation is a protocol violation.

---

## FOCUS CAMPAIGN FOR FUTURE AGENTS

**There is no focus campaign.** The repository has reached its honest endpoint:

1. **Binance 5-symbol archive (2021-2026):** All 8 confirmatory volatility arms (FCLR-LIVE-ARCHIVE-01 through -08) completed NOT_SUPPORTED. Track-B liquidation-risk modeling (boundary-breach forecast) completed NOT_SUPPORTED. Zero surviving claims.

2. **Ironflow Hyperliquid bulk (2025-05..2026-04 development panel + 2026-05..2026-10 sealed holdout):** All 8 broad-panel volatility arms (FCLR-VOL-BROAD-01/02, CORR-01, STRESS-01, JUMP-01/02/03/04) completed NOT_SUPPORTED. Program closure synthesis (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01) completed NOT_SUPPORTED across both source families. Final holdout (FCLR-FINAL-HOLDOUT-01) opened once, scored NOT_SUPPORTED.

3. **Frontier exhaustion formally proven:** RESEARCH_PROMPT.md §16 criterion met — 8+ distinct confirmatory routes × 2 independent source families = structural exhaustion. Independent stdlib recompute all_checks_match=true across all terminal cells (n_checks=63 for program closure, n_checks=9 for final holdout).

**Future agents:** Do not search for work. Do not "explore." The only way this repository reopens is through one of the four machine-checkable reopen predicates above. Until then, the correct action is to verify closure and terminate.