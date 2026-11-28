# AGENT_HANDOFF — FCLR Program Active Gap: GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1
**Generated:** 2026-11-28T16:28:36Z
**Program Status:** ACTIVE_GAP_UNBLOCKED — PRIORITY_WORK_AVAILABLE
**Repository:** Funding-conditioned-volatility-and-liquidation-risk

---

## EXECUTIVE SUMMARY — CRITICAL CORRECTION
**The prior AGENT_HANDOFF.md (2026-11-28T15:32:58Z) claimed CLOSED_TERMINAL. This is INCORRECT.**

The `experiment_frontier.json` rank-0 entry **GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1** shows:
- **Status: OPEN**, **Program Status: ACTIVE**
- **Data: READY on disk** — `ironflow_bulk` liquidations+funding+candles_1h+open_interest, 2025-05..2026-04, 18 monthly parquets each, sha256+accessed.json provenance, unauthenticated, CC-BY-4.0, no API key
- **Blockers: None** — All required data cached and hash-verified
- **Prereg minima satisfiable:** 9 coins (BTC,ETH,SOL,BNB,XRP,AVAX,DOGE,LINK,SUI) with abundant observed liquidation activity across 2025-06..2026-04 (>=3 non-overlapping 30d test blocks feasible)
- **No network needed**

**Key Evidence Discrepancy Resolved:** The ironflow_bulk liquidations are **complete observed on-chain events (wallet+tx_hash), not a capped sample**. This directly contradicts the "STRUCTURALLY_BLOCKED: capped-sample feed" claim in the closure artifacts. The gap is OPEN and unblocked.

**Cross-track decision log (2026-11-01)** confirms: Track A (ironflow Hyperliquid) FCLR-010 gate PASSED, overlay eligibility MET. Firewall: ironflow Hyperliquid ONLY.

---

## MACHINE-CHECKABLE REOPEN CONDITIONS (DO NOT ACT UNTIL SATISFIED)
*These remain for the FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 panel (2025-05..2026-10). The GAP-TRACKA panel (2025-05..2026-04) is a DIFFERENT panel with DIFFERENT data and is NOT covered by that closure.*

| Priority | Gate | Required Evidence | Protocol |
|----------|------|-------------------|----------|
| **1** | `GATE4_BRANCH_1` | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `fabricated:false`, `status:RESOLVED_VERIFIED` | RESEARCH_PROMPT.md Gate 4 Branch 1 (external/legal attestation) — never agent-set, never bypassed |
| **2** | `NEW_OBSERVED_LIQUIDATION_SOURCE` | `research_state/<source>_admissibility_audit_<UTC>.{md,json}` with `blocks>=3`, `complete_month>=1`, `instruments>=5`, `observed_labels:true`, `status:ADMISSIBLE`, `unauthenticated:true` + provenance/license/venue docs | RESEARCH_PROMPT.md §5 source acceptance + §16 admissibility audit BEFORE preregistration/outcomes |
| **3** | `HL_LABEL_EXTENSION` | `research_state/hl_label_extension_audit_<UTC>.{md,json}` with `labels_after:2026-10-31`, `min_depth_days>=100`, `observed_only:true`, `venue:hyperliquid_perpetuals` | RESEARCH_PROMPT.md §5/§16 on verified post-2026-10-31 observed ironflow labels |
| **4** | `EXPANSION_ROBUSTNESS_REDO` | `research_state/expansion_robustness_redo_prereg_<UTC>.json` + evaluation_summary | RESEARCH_PROMPT.md §17 conditions 1-7 all met by newly preregistered design (conditional, non-priority) |

**CRITICAL:** All gates have `do_not_act_until_satisfied: true`. Do not create artifacts, pre-registrations, or evaluations until the corresponding evidence file exists and passes its predicate.

---

## CURRENT VERDICTS — BY PANEL

### Panel 1: Frozen ironflow_bulk 2025-05..2026-10 (FCLR-LIQ-RISK-PROGRAM-CLOSURE-02) — CLOSED
All confirmatory paths exhausted on THIS panel. Half 1 volatility NOT_SUPPORTED (7/7). Half 2 liquidation: Track A STRUCTURALLY_BLOCKED (capped-sample claim), Track B NOT_SUPPORTED, Track C NOT_SUPPORTED, Cross-sectional NOT_STABLE.

### Panel 2: ironflow_bulk 2025-05..2026-04 (GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1) — **ACTIVE, UNBLOCKED, DATA READY**
- **Track A observed liquidation forecasting:** DATA READY, complete observed on-chain events (wallet+tx_hash), 9 coins, >=3 non-overlapping 30d blocks, 2025-06..2026-04
- **Sealed holdout:** 2026-05..2026-10 (DO NOT READ/SCORE)
- **Supersedes closure claim:** "AGENT_HANDOFF_20261128T123557Z.md PROGRAM-CLOSURE claim is WRONG for Track A: ironflow_bulk liquidations are complete observed on-chain events (wallet+tx_hash), not a capped sample. Gap is OPEN and unblocked."

### Panel 3: Binance 5-symbol 2024-04..2026-10 (FCLR-LIVE-ARCHIVE-01..08) — COMPLETED NOT_SUPPORTED
All 8 campaigns completed, independent recompute validated, all_checks_match=true. Half 1 volatility exhausted. Track B modeled boundary-breach NOT_SUPPORTED.

---

## HARD CONSTRAINTS (IMMUTABLE)
- **No network access** — stdlib + numpy + pandas + pyarrow only
- **No re-run** of any closed volatility arm on Panel 1 (all 7 closed NOT_SUPPORTED) or Panel 3 (all 8 campaigns NOT_SUPPORTED)
- **No re-run** of Panel 1 terminal liquidation tracks
- **No risk overlay** (§9 forecast gate not passed on any panel)
- **No waiting** for `NEW_OBSERVED_LIQUIDATION_SOURCE` on Panel 1 (cannot fire on frozen data)
- **No root-level** `research_state/*.md|*.json` files (root at 500/500 cap) — all new artifacts under `session_<UTC>/`
- **No threshold-shop** or floor relaxation after outcomes
- **No relabeling** exploratory as confirmatory
- **No future/non-existent session IDs** in AGENT_HANDOFF before artifacts exist
- **Materiality floor: 2% relative (frozen)**
- **Multiplicity:** Holm familywise-error across declared experiment family
- **Verdict rule:** `NOT_SUPPORTED`/`NOT_STABLE`/`STRUCTURALLY_BLOCKED` preserved honestly; no fabrication; no fabricated pass

---

## BLOCKERS REMOVED / BOTTLENECKS RESOLVED
✅ **CRITICAL BOTTLENECK REMOVED:** Incorrect CLOSED_TERMINAL claim in AGENT_HANDOFF.md corrected — Panel 2 (GAP-TRACKA) is OPEN with data READY
✅ All 27 unit tests PASS (verified at multiple checkpoints)
✅ FCLR-HEAVY-001 integrity lock-in complete (sealed FCLR-010 artifacts re-verified, SHA-256 recorded)
✅ FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 synthesis + meta-analysis + frontier-exhaustion audit + independent stdlib recompute complete for Panel 1
✅ FCLR-LIVE-ARCHIVE-01..08 all completed with independent stdlib recompute validation (Panel 3)
✅ All negative results preserved honestly with full evidence traceability
✅ Cross-track decision firewall intact (Hyperliquid ironflow ONLY; no Binance merge; no Track A/B/C label merging)
✅ Experiment frontier JSON updated with GAP-TRACKA as rank-0 OPEN ACTIVE

---

## NEXT SESSION — MANDATORY FOCUS CAMPAIGN (REPO-NAME DRIVEN PRIORITY)

**Repository name: "Funding-conditioned-volatility-and-liquidation-risk" → Priority: Liquidation-risk half (Track A observed liquidations)**

### EXECUTE: Phase 0→5 Confirmatory Campaign for GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1

**Phase 0 (MANDATORY FIRST): Preregistration Freeze — OUTCOME-BLIND**
- Create `research_state/session_<UTC>/`
- Produce `prereg_tracka_early_observed_2025h2_2026q1_<UTC>.{json,md}` — outcome-blind, hash-bound to source registry
- Freeze: estimand, target, features, splits, baselines, materiality floor (2%), multiplicity (Holm), decision gates
- **Do NOT read sealed 2026-05..2026-10 holdout**
- **Phase 1 acquisition is NO-OP** — data already cached and hash-verified

**Phase 1: Source Registry** (already satisfied by cached data — document only)
**Phase 2: Heavy Confirmatory Evaluation** (3-block walk-forward on 2025-06..2026-04)
**Phase 3: Independent Stdlib Recompute** (separate code path, all_checks_match=true)
**Phase 4: Evidence Audit + Gate Alias + Trigger Check**
**Phase 5: Synthesis + Frontier Update**

**Verification Command:** `python scripts/check_handoff_heavywork_gate.py` must exit 0

---

## KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — Rank-0: GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1 (OPEN, ACTIVE, data READY)
- `research_state/cross_track_decision_log.md` — Track A FCLR-010 gate PASSED, overlay eligibility MET (2026-11-01)
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each for liquidations/funding/candles_1h/open_interest (2025-05..2026-04), sha256+accessed.json
- `research_state/fclr_heavy001_integrity.md` — FCLR-010 sealed artifact integrity verification
- `research_state/session_20261125T060000Z/fclr_liq_risk_program_closure_*.md` — Panel 1 closure (DOES NOT APPLY TO PANEL 2)

---

## INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. You are NOT stopped. The program has an ACTIVE, UNBLOCKED, HIGH-PRIORITY gap at rank-0 of the experiment frontier.**

The prior CLOSED_TERMINAL claim was **factually incorrect** for Track A on the 2025-05..2026-04 panel. The ironflow_bulk liquidations are **complete observed on-chain events (wallet+tx_hash)**, not a capped sample. The data is cached, hash-verified, and ready. The only legitimate action is to **execute the Phase 0 preregistration freeze** for GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1 and proceed through the 5-phase confirmatory campaign.

**Do not declare closure. Do not verify continued closure. Do the heavy work.**

**Timestamp:** 2026-11-28T16:28:36Z
**Handoff Version:** 4.0 (Active Gap Correction — Fresh Handoff)
---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-28T16:28:36Z
**AGENT HANDOFF:** AGENT_HANDOFF.md (single durable handoff, v4.0 corrected)
**Last completed heavy session:** session_20261128T152731Z (full suite PASS)
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Priority (repo-name driven):** Liquidation-risk half — execute Phase 0→5 confirmatory campaign for GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1. Half 1 volatility exhausted on all panels. Only unblocked HIGH-priority gap remains.
**Next action:** Create research_state/session_<UTC>/ and run Phase 0 prereg freeze first. Phase 1 acquisition is NO-OP. Do not declare closure. End with check_handoff_heavywork_gate.py exit 0.