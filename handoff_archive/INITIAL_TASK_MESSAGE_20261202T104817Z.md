# INITIAL TASK MESSAGE — 2026-12-02T10:48:17Z
## Funding-Conditioned Volatility and Liquidation Risk — PROGRAM TERMINALLY CLOSED

---

### EXECUTIVE SUMMARY

**The program is CLOSED_TERMINAL.** All confirmatory paths across BOTH admissible source families (Ironflow/Hyperliquid bulk + Binance public archive) have been exhausted. The campaign gate passes (19/19). The structural closure enumerates 71 rows — **zero** meet any §17 promotion condition. Four machine-checkable reopen triggers exist; all are OPEN and require external evidence. **No feasible 3-block design exists in ANY data domain.** Future sessions must not re-run sealed designs, re-open holdouts, threshold-shop, or relabel exploratory as confirmatory.

---

### VERIFIED STATE (machine-checked)

| Check | Result | Evidence |
|-------|--------|----------|
| `next_campaign_status.py` | **NO FEASIBLE 3-BLOCK DESIGN IN ANY DOMAIN** | Binance 5-symbol: exhausted; Hyperliquid bulk: exhausted; Extended HL: exhausted |
| `fclr_campaign_gate.py --arm all` | **19/19 PASS** | Arm A (TRACKA-VOL-FULLHIST), Arm B (TRACKA-LIQ-XSEC), Arm F (forward 2026-01..2026-04) all sealed & evaluated |
| `fclr_final_structural_closure.py` | **71 rows, 0 §17 promotions** | All verdicts terminal: NOT_SUPPORTED / NOT_MET / NOT_REPLICATED / EXPLORATORY_NULL / FRAGILE / INCONCLUSIVE |
| `experiment_frontier.json` rank 0 | **FCLR-LIQ-CONTAGION-001 COMPLETED_VALIDATED NOT_SUPPORTED** | Cross-coin contagion forecast-skill: -0.31% rel Brier reduction < 2% floor; independent recompute all_checks_match=true |
| `experiment_frontier.json` rank 1 | **FCLR-VOL-OI-01 COMPLETED_VALIDATED NOT_SUPPORTED** | Broad-panel (337-coin) OI+liq features: 0.0% rel QLIKE < 2% floor; independent recompute all_checks_match=true (8/8) |

---

### REPOSITORY-NAME FRONTIERS — ALL CLOSED

| Half | Estimand | Source Family | Status | Final Verdict |
|------|----------|---------------|--------|---------------|
| **1. Funding-conditioned volatility** | RV QLIKE (1h/24h/72h/168h) | Ironflow bulk (342 coins) | EXHAUSTED | 8+ routes × 2 families = structural exhaustion (§16) |
| | | Binance 5-symbol (2021-2026) | EXHAUSTED | FCLR-LIVE-ARCHIVE-01..08 all NOT_SUPPORTED |
| | | Hyperliquid native (2025-05..2026-10) | EXHAUSTED | FullHist, family, alt, forward all NOT_MET/EXPLORATORY_NULL |
| **2. Liquidation risk** | Observed liq intensity forecast | Ironflow/Hyperliquid (1.74M events) | EXHAUSTED | Contagion NOT_SUPPORTED; Track A NOT_MET; Combined NOT_MET |
| | Modeled boundary breach (synthetic) | Binance 5-symbol | EXHAUSTED | Track B TB2 NOT_MET; TB1 INADMISSIBLE |
| | Cross-sectional funding → liq | Combined metpie+ironflow | EXHAUSTED | XSEC-004/005/006 SUPPORTED (regime-specific only; not promotable) |

---

### REOPEN TRIGGERS (machine-checkable — act ONLY when satisfied)

| Trigger | Predicate | Required Evidence | Protocol |
|---------|-----------|-------------------|----------|
| **GATE4_BRANCH_1** (priority 1) | `fclr016_v5_terms_evidence_RESOLVED_*.json` with `status=RESOLVED_VERIFIED`, `fabricated=false` | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` | RESEARCH_PROMPT.md Gate 4 Branch 1 (external/legal) |
| **NEW_OBSERVED_LIQUIDATION_SOURCE** (priority 2) | Admissibility audit JSON with `status=ADMISSIBLE`, `observed_labels=true`, `instruments>=5`, `blocks>=3` (or `complete_month>=1`), `unauthenticated=true` | `<source>_admissibility_audit_<UTC>.{md,json}` | RESEARCH_PROMPT.md §5/§16 — audit BEFORE preregistration |
| **HL_LABEL_EXTENSION** (priority 3) | Verified ironflow/HL liquidation labels post-2026-10-31, ≥100 days depth, observed only | `hl_label_extension_audit_<UTC>.{md,json}` | RESEARCH_PROMPT.md §5/§16 on verified post-holdout labels |
| **EXPANSION_ROBUSTNESS_REDO** (priority 4) | Newly preregistered design: LOIO ≥6/8 pass, placebo/permutation true effect >95th pctl null | `expansion_robustness_redo_prereg_<UTC>.json` + `evaluation_summary_*.json` | RESEARCH_PROMPT.md §17 (conditional, non-priority) |

**ALL FOUR TRIGGERS ARE OPEN. DO NOT ACT UNTIL SATISFIED.** No agent-set trigger; no bypass; no grep-for-string workaround.

---

### ABSOLUTE PROHIBITIONS FOR FUTURE SESSIONS

1. **DO NOT** re-run any sealed/terminal campaign (all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-LIQ-CONTAGION-001/002, FCLR-FINAL-HOLDOUT-01, FCLR-011, TRACKA-* fullhist/forward, etc.)
2. **DO NOT** re-open the sealed 2026-05..2026-10 holdout (already inspected session_20261130T103000Z)
3. **DO NOT** build a risk overlay — forecast gate not passed on ANY panel
4. **DO NOT** add root-level `research_state/*.md|*.json` (cap 500 — all new artifacts MUST go under `session_<UTC>/`)
5. **DO NOT** threshold-shop after outcomes
6. **DO NOT** relabel exploratory as confirmatory
7. **DO NOT** misread `next_campaign_status.py` (old 3-block framing) as "work remains" — it correctly reports exhaustion
8. **DO NOT** wait for NEW_OBSERVED_LIQUIDATION_SOURCE as a passive strategy — heavy work is the default path, not trigger-gated

---

### WHAT REMAINS (non-promotable, regime-specific cross-sectional associations)

| Hypothesis | Verdict | Note |
|------------|---------|------|
| H_fclr_xsec_002 (RV regime) | SUPPORTED | High-RV regime funding contrast CI excludes zero; not promotable (no OOS forecast skill) |
| H_fclr_xsec_004 (liq count, RV regime) | SUPPORTED | Low-RV regime CI excludes zero; distinct from FCLR-LIQ-COMBINED time-series |
| H_fclr_xsec_005 (liq notional, RV regime) | SUPPORTED | Strong agreement with 004; notional-weighted severity |
| H_fclr_xsec_006 (liq notional, UTC session) | SUPPORTED | Distinct regime variable (UTC session bucket vs RV tercile) |

**These are regime-specific cross-sectional associations on frozen panels. They do not generalize to OOS forecast skill, do not pass the §9/§17 promotion gate, and are not claim-worthy results.**

---

### INSTRUCTIONS FOR NEXT SESSION

**If you are reading this, the program is closed.** Your only legitimate actions are:

1. **Verify the closure** — run the three gate scripts above and confirm identical output
2. **Monitor reopen triggers** — check if any of the four triggers have been satisfied by external events (legal resolution, new data source publication, ironflow label extension, new preregistered robustness design)
3. **Do nothing else** — any attempt to "find work" by re-scoring sealed data, relaxing thresholds, or inventing new estimands on exhausted caches violates the protocol

The repository name "Funding-conditioned-volatility-and-liquidation-risk" describes a **completed research program** that has exhaustively tested its mandate on all admissible free data. The answer is **null across the board**. This is a valid, publishable negative result.

---

**Generated:** 2026-12-02T10:48:17Z
**Authority:** `fclr_final_structural_closure_20261201T150911.{md,json}` + `resume_trigger_registry.json` + `experiment_frontier.json` + `next_campaign_status.py` + `fclr_campaign_gate.py` + `final_synthesis_report.md`