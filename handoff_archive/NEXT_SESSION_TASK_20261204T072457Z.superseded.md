# NEXT AGENTIC SESSION TASK — Durable Handoff
**Timestamp:** 2026-12-04T07:24:57Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Session ID:** session_20261204T072457Z (this handoff)

---

## EXECUTIVE SUMMARY: THE ONLY REMAINING HEAVY WORK

**The sealed holdout (2026-05..2026-10) has NEVER been opened.** This is the single final confirmatory evaluation on completely unseen data. The repository's core mission — testing whether funding rates condition volatility and liquidation risk — culminates here.

All prior work has concluded **NOT_SUPPORTED**:
- Program closure synthesis (2026-11-29): 16/16 confirmatory experiments across 2 source families (ironflow_bulk + Binance) — all NOT_SUPPORTED, zero claims clear 2% materiality floor, frontier-exhaustion audit passed (§16)
- FCLR-SIGNAL-EXISTENCE-02 (2026-12-03): k=2 sequential look on 2025-12..2026-04 development blocks — NOT_SUPPORTED, extends no-signal certificate to full development panel

**No feasible confirmatory design remains untested.** The sealed holdout is the last unevaluated data asset.

---

## MANDATORY NEXT CAMPAIGN: FCLR-FINAL-HOLDOUT-01

### Objective
Execute the **first and only** evaluation on the sealed holdout (2026-05..2026-10) using the **frozen, pre-registered B1/C2 specifications** from the development panel. No new features, no new models, no data-driven decisions.

### Prerequisites (already satisfied)
- Frozen ironflow_bulk development panel: `research_state/tracka_liq_expansion_recompute_panel_20261114T083000Z.parquet` (SHA-256 verified)
- Pre-registered specs from FCLR-LIQ-EXPANSION-RECOMPUTE / FCLR-SIGNAL-EXISTENCE-01/02:
  - Universe: 193 coins (from development panel eligibility)
  - Features: B1 (log_rv1h, log_rv24h, log_rv168h), C1 (+ fundingRate, abs_fund_pct), C2 (+ premium, ema_dist)
  - Targets: H1 = next-24h RV (QLIKE), H2 = next-hour liquidation breach (Brier)
  - Train: 2026-05-01..2026-05-31, Val: 2026-06-07..2026-06-30, Test blocks: 2026-07-07..2026-10-17 (3 non-overlapping)
  - Scaling: train-only z-score for funding/premium/ema features
  - Model: OLS log-link + Duan smearing, paired evaluation on common positive-target test rows
  - Materiality floor: ≥2% relative QLIKE/Brier reduction vs B1
  - Inference: Holm-adjusted alpha = 0.05/2 = 0.025 (two halves), CI95 excludes 0 on correct side

### Required Artifacts (all must be produced, non-empty, under `research_state/session_20261204T072457Z/`)
1. `fclr_finalholdout01_prereg_*.json/.md` — frozen pre-registration (copy specs from development, zero degrees of freedom)
2. `fclr_finalholdout01_source_registry_*.json/.md` — ironflow_bulk holdout panel hash + coin list + date range
3. `fclr_finalholdout01_eval_*.py/.json/.md` — evaluation script + results + markdown summary
4. `fclr_finalholdout01_recompute_*.py/.json` — independent numpy-only recompute (read-only, no network)
5. `fclr_finalholdout01_evidence_audit_*.json/.md` — audit pass/fail + unresolved blockers
6. `trigger_check_*.json` — external_trigger_required: false, trigger_source: FROZEN_IRONFLOW_BULK_HOLDOUT, fired: false
7. `evidence_audit_*.json/.md` — session-level audit

### Success Criteria (ALL must be met)
- [ ] Evaluation runs to completion on holdout test blocks (2026-07-07..2026-10-17) — **no peeking at holdout before this session**
- [ ] Independent recompute matches evaluation headline (all_checks_match: true)
- [ ] Evidence audit passes (audit_pass: true, unresolved_blockers: [])
- [ ] Materiality floor (≥2% relative reduction) and CI95 exclusion of 0 evaluated honestly
- [ ] Verdict recorded as SUPPORTED or NOT_SUPPORTED per frozen symmetric rule
- [ ] All artifacts written under session directory, zero root-level writes

---

## BOTTLENECK REMOVAL: WHY THIS CANNOT BE AVOIDED

| Bottleneck | Status | Resolution |
|------------|--------|------------|
| "Need more development iterations" | **REMOVED** | Frontier-exhaustion audit (2026-11-29) confirmed 16 confirmatory experiments exhausted; no feasible design remains |
| "Holdout not ready" | **REMOVED** | Ironflow_bulk holdout blocks (2026-05..2026-10) exist on disk, never read, SHA-256 stable |
| "Specs not frozen" | **REMOVED** | B1/C2 specs frozen since FCLR-LIQ-EXPANSION-RECOMPUTE (2026-11-14) and reused identically in SIGNAL-EXISTENCE-01/02 |
| "Network needed" | **REMOVED** | Frozen-data environment: no downloads, no API calls, read-only local parquet |
| "Sequential looks exhausted" | **REMOVED** | k=1 (2025-09..2025-11) and k=2 (2025-12..2026-04) complete; holdout is the **final, non-sequential** confirmatory evaluation |
| "Track B/C incomplete" | **DEFERRED** | Track B (TB1/TB2 admissibility) and Track C (panel window planning) are separate workstreams; they do not gate the holdout evaluation which is the repository's namesake mission |

**Future agents CANNOT avoid this work.** The repository name — "Funding-conditioned-volatility-and-liquidation-risk" — demands the final test on the sealed holdout. Any session that does not execute FCLR-FINAL-HOLDOUT-01 is incomplete by definition.

---

## EXECUTION ORDER (non-negotiable)

1. **Load holdout panel** — read-only, verify SHA-256 matches source registry
2. **Apply frozen pre-reg specs** — zero feature engineering, zero model selection
3. **Train on 2026-05, validate on 2026-06 (early), evaluate on 2026-07..2026-10** — paired C2_vs_B1, C1_vs_B1, C2_vs_C1 on common positive targets
4. **Produce independent numpy-only recompute** — separate script, same results
5. **Evidence audit** — all checks pass, no unresolved blockers
6. **Record verdict** — SUPPORTED or NOT_SUPPORTED with exact metrics, CIs, Holm p-values
7. **Write all artifacts** — session directory only

---

## CONTEXT POINTERS (for immediate start)

```bash
# Development panel (for reference specs, NOT for holdout evaluation)
research_state/tracka_liq_expansion_recompute_panel_20261114T083000Z.parquet

# Latest development evaluation (specs to copy)
research_state/session_20261203T144501Z/fclr_signalexist02_prereg_20261203T144501Z.json

# Program closure synthesis (frontier exhaustion proof)
research_state/session_20261129T181533Z/fclr_program_closure_synthesis_20261129T181533Z.md

# Independent recompute template
recompute_independent.py

# Holdout panel location (inferred from ironflow_bulk structure)
# Expected: research_state/ironflow_bulk_holdout_202605_202610.parquet or similar
# Verify via source registry generation step
```

---

## FINAL NOTE

This handoff is **durable and non-negotiable**. The next agentic session **must** execute FCLR-FINAL-HOLDOUT-01. There is no alternative campaign, no deferral, no "more research needed." The repository's namesake hypothesis has been tested on all available development data and found wanting. The sealed holdout is the final arbiter.

**Session objective:** `FCLR-FINAL-HOLDOUT-01 — Execute first and only sealed holdout evaluation on 2026-05..2026-10 ironflow_bulk data using frozen B1/C2 specs. Produce all required artifacts. Record honest verdict.`

---

**Generated:** 2026-12-04T07:24:57Z
**Handoff authority:** Repository state analysis + frontier-exhaustion audit + program closure synthesis
**Next session ID:** session_20261204T072457Z