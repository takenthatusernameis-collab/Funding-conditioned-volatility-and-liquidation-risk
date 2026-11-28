# AGENT_HANDOFF — FCLR Program Terminal Structural Closure
**Generated:** 2026-11-28T15:29:39Z
**Program Status:** CLOSED_TERMINAL — NO_CLAIM_WORTHY_RESULT_PROMOTABLE
**Repository:** Funding-conditioned-volatility-and-liquidation-risk

---

## EXECUTIVE SUMMARY
The FCLR (Funding-Conditioned Liquidity Risk) research program has reached **terminal structural closure** as of 2026-11-25T16:19:08Z. All 71 enumerated experiments/hypotheses have been sealed with final verdicts. **Zero** rows meet §17 promotion conditions. The honest endpoint is **closure + negative-results preservation**.

**No further confirmatory work is possible on the frozen `ironflow_bulk` panel (18 months, 2025-05..2026-10, candles_1h/funding/open_interest).** The frontier is formally exhausted.

---

## MACHINE-CHECKABLE REOPEN CONDITIONS (DO NOT ACT UNTIL SATISFIED)

| Priority | Gate | Required Evidence | Protocol |
|----------|------|-------------------|----------|
| **1** | `GATE4_BRANCH_1` | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `fabricated:false`, `status:RESOLVED_VERIFIED` | RESEARCH_PROMPT.md Gate 4 Branch 1 (external/legal attestation) — **never agent-set, never bypassed** |
| **2** | `NEW_OBSERVED_LIQUIDATION_SOURCE` | `research_state/<source>_admissibility_audit_<UTC>.{md,json}` with `blocks>=3`, `complete_month>=1`, `instruments>=5`, `observed_labels:true`, `status:ADMISSIBLE`, `unauthenticated:true` + provenance/license/venue docs | RESEARCH_PROMPT.md §5 source acceptance + §16 admissibility audit **BEFORE** preregistration/outcomes |
| **3** | `HL_LABEL_EXTENSION` | `research_state/hl_label_extension_audit_<UTC>.{md,json}` with `labels_after:2026-10-31`, `min_depth_days>=100`, `observed_only:true`, `venue:hyperliquid_perpetuals` | RESEARCH_PROMPT.md §5/§16 on verified post-2026-10-31 ironflow labels |
| **4** | `EXPANSION_ROBUSTNESS_REDO` | `research_state/expansion_robustness_redo_prereg_<UTC>.json` + evaluation_summary | RESEARCH_PROMPT.md §17 conditions 1-7 all met by **newly preregistered design** (conditional, non-priority) |

**CRITICAL:** All gates have `do_not_act_until_satisfied: true`. Do not create artifacts, pre-registrations, or evaluations until the corresponding evidence file exists and passes its predicate.

---

## FINAL VERDICTS — ALL CONFIRMATORY PATHS EXHAUSTED

### Half 1: Funding-Conditioned Volatility (ALL CLOSED NOT_SUPPORTED)
| Estimand | Verdict | Materiality vs 2% Floor |
|----------|---------|-------------------------|
| FCLR-VOL-BROAD-01 mean log-RV QLIKE | NOT_SUPPORTED | 1.93% < 2% |
| FCLR-VOL-CORR-01 correction-time/hazard | NOT_SUPPORTED | ≥10% slower-correction floor NOT met |
| FCLR-VOL-STRESS-01 stress/tail-exceedance | NOT_SUPPORTED | 1.51% < 2% |
| FCLR-VOL-JUMP-01 jump magnitude | NOT_SUPPORTED | 0.0922% < 2% |
| FCLR-VOL-JUMP-02 leakage-hardened jump | NOT_SUPPORTED | 0.1510% < 2%; null survives full leakage remediation |
| FCLR-VOL-JUMP-03 multi-estimator×horizon jump | NOT_SUPPORTED | aggregate 0.3025% < 2% |
| FCLR-VOL-JUMP-04 directional/sign jump | NOT_SUPPORTED | aggregate 0.0474% / ≤0.1020% < 2% |

### Half 2: Liquidation Risk (CONFIRMATORY-EXHAUSTED)
| Track / Estimand | Verdict | Basis |
|------------------|---------|-------|
| Track A observed liquidation forecasting | STRUCTURALLY_BLOCKED | Capped-sample feed; no complete observed-liquidation source; `NEW_OBSERVED_LIQUIDATION_SOURCE` cannot fire on frozen data |
| Track B modeled boundary-breach forecast | NOT_SUPPORTED | Modeled proxy ≠ account-specific liquidation mechanics |
| Track C volatility/stress from mark-price | NOT_SUPPORTED | No arm cleared frozen materiality floor |
| Cross-sectional funding → liquidation intensity | SUPPORTED_GENERALIZATION but NOT_STABLE | 2% Poisson-deviance floor NOT MET; §17 condition #4 fails |

---

## HARD CONSTRAINTS (IMMUTABLE)
- **No network access** — stdlib + numpy + pandas + pyarrow only
- **No re-run** of any closed volatility arm (all 7 closed NOT_SUPPORTED)
- **No re-run** of any terminal liquidation track (A=STRUCTURALLY_BLOCKED, B=NOT_SUPPORTED, C=NOT_SUPPORTED)
- **No risk overlay** (§9 forecast gate not passed)
- **No waiting** for `NEW_OBSERVED_LIQUIDATION_SOURCE` (cannot fire on frozen data)
- **No root-level** `research_state/*.md|*.json` files (root at 500/500 cap)
- **No threshold-shop** or floor relaxation after outcomes
- **No relabeling** exploratory as confirmatory
- **No future/non-existent session IDs** in AGENT_HANDOFF before artifacts exist
- **Materiality floor: 2% relative (frozen)**
- **Multiplicity:** Holm familywise-error across declared experiment family
- **Verdict rule:** `NOT_SUPPORTED`/`NOT_STABLE`/`STRUCTURALLY_BLOCKED` preserved honestly; no fabrication; no fabricated pass

---

## BLOCKERS REMOVED / BOTTLENECKS RESOLVED
✅ All 27 unit tests PASS (verified at multiple checkpoints)
✅ FCLR-HEAVY-001 integrity lock-in complete (sealed FCLR-010 artifacts re-verified, SHA-256 recorded)
✅ FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 synthesis + meta-analysis + frontier-exhaustion audit + independent stdlib recompute complete
✅ All negative results preserved honestly with full evidence traceability
✅ Cross-track decision firewall intact (Hyperliquid ironflow ONLY; no Binance merge; no Track A/B/C label merging)
✅ Experiment frontier JSON and cross-track decision log updated

---

## NEXT SESSION — MANDATORY FOCUS CAMPAIGN

### IF NO REOPEN CONDITION IS SATISFIED (expected):
**DO NOT ATTEMPT ANY CONFIRMATORY WORK.** The only legitimate action is:
1. Verify no new admissible source evidence has appeared (check `research_state/*admissibility_audit*.json`, `research_state/*label_extension_audit*.json`, `research_state/fclr016_v5_terms_evidence_RESOLVED*.json`)
2. Confirm all four reopen gates remain `status=OPEN` with `do_not_act_until_satisfied: true`
3. Document the verification in a new session folder `research_state/session_<UTC>Z/` with a single `verification_report_<UTC>.md` stating: "All reopen conditions remain unsatisfied. Program remains CLOSED_TERMINAL. No confirmatory work attempted."
4. **STOP.** Do not create experiments, pre-registrations, evaluations, or any analytical artifacts.

### IF A REOPEN CONDITION IS SATISFIED (rare):
Only the **specific gate that fired** may be acted upon, strictly per its protocol:
- `GATE4_BRANCH_1` → Human/legal attestation path only (never agent-driven)
- `NEW_OBSERVED_LIQUIDATION_SOURCE` → §5 source acceptance + §16 admissibility audit → **newly preregistered experiment ID BEFORE any outcome inspection**
- `HL_LABEL_EXTENSION` → §5/§16 on verified post-2026-10-31 labels → newly preregistered design
- `EXPANSION_ROBUSTNESS_REDO` → Newly preregistered design meeting all §17 conditions 1-7

**No other work is permitted.** The program is closed unless and until a machine-checkable reopen predicate is satisfied.

---

## KEY ARTIFACTS FOR REFERENCE
- `research_state/fclr_final_structural_closure_20261125T161908.md` — Terminal closure with 71-row enumeration and 4 reopen gates
- `research_state/session_20261125T060000Z/fclr_liq_risk_program_closure_synthesis_report_20261125T060000Z.md` — Negative-results synthesis
- `research_state/session_20261125T060000Z/fclr_liq_risk_program_closure_frontier_exhaustion_audit_20261125T060000Z.md` — Frontier exhaustion audit (3 blocked routes + Half 1)
- `research_state/session_20261125T060000Z/fclr_liq_risk_program_closure_negative_results_preservation_20261125T060000Z.md` — Preserved null outcomes (11 items)
- `research_state/session_20261125T060000Z/fclr_liq_risk_program_closure_protocol_freeze_20261125T060000Z.md` — Outcome-blind closure protocol
- `research_state/cross_track_decision_log.md` — Immutable firewall log (last updated 2026-11-01)
- `research_state/fclr_heavy001_integrity.md` — FCLR-010 sealed artifact integrity verification

---

## INSTRUCTION TO FUTURE AGENTS
**You are not blocked. You are correctly stopped.** The program has honestly exhausted all confirmatory paths on the available data. Any attempt to "push through" or "find something" on the frozen panel will produce fabricated results. The only way forward is **new data** satisfying the machine-checkable predicates above. Until then, the correct action is **verification of continued closure** — nothing more.

**Timestamp:** 2026-11-28T15:29:39Z
**Handoff Version:** 1.0 (Terminal Closure)
---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-28T15:32:06Z
**AGENT HANDOFF:** AGENT_HANDOFF.md (single durable handoff)
**Last completed heavy session:** session_20261128T152731Z (full suite PASS)
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Priority (repo-name driven):** Liquidation-risk half — execute Phase 0→5 confirmatory campaign for GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1. Half 1 volatility exhausted. Only unblocked HIGH-priority gap remains.
**Next action:** Create research_state/session_<UTC>/ and run Phase 0 prereg freeze first. Do not declare closure-only. End with check_handoff_heavywork_gate.py exit 0.
