# AGENT HANDOFF — 2026-12-05T07:42:18Z

## CONTEXT
Repository: **Funding-conditioned-volatility-and-liquidation-risk**
- Research program investigating funding-conditioned volatility and liquidation risk in perpetual futures
- Two admissible source families exhausted: (1) ironflow_bulk/Hyperliquid 342-coin panel, (2) Binance public 5-symbol archive
- Program closure synthesis COMPLETED (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01): 16 confirmatory experiments across both families all NOT_SUPPORTED
- **BUT**: The repo name has TWO halves — "funding-conditioned volatility" AND "liquidation risk" — and the joint/regime/tail/transition estimands remain untested on the reusable development panel

## CURRENT RANK-0 CAMPAIGN (MUST EXECUTE)
**FCLR-GAP-TRACKA-03-20261203T150907Z** — Discrete-time liquidation HAZARD / time-to-event confirmatory study

| Field | Value |
|-------|-------|
| **Campaign ID** | FCLR-GAP-TRACKA-03-20261203T150907Z |
| **Status** | READY_EXECUTE |
| **Program Status** | ACTIVE |
| **Estimand** | C2 (RV-HAR + signed funding + trailing \|funding\| percentile + mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier |
| **Design** | Walk-forward with 48h purge+embargo, ≥3 non-overlapping 30-day test blocks, ≥5 instruments, block-bootstrap 95% CI, Holm, ≥2% materiality floor |
| **Data Domain** | Frozen ironflow_bulk development panel: 2025-06..2026-04 (on disk, read-only, unauthenticated, no network) |
| **Sealed Holdout** | 2026-05..2026-10 — **DO NOT READ / DO NOT SCORE** |
| **Phases** | All 4 phases NOT_STARTED |

## REQUIRED ARTIFACTS (ALL UNDER ONE FRESH SESSION DIR)
Emit the complete `fclr_gapt03_*` artifact set under `research_state/session_<UTC>/` where **UTC > 20261203T150907Z**:

1. `fclr_gapt03_source_registry_<UTC>.json` + `.md` — source registry with sha256 sidecars
2. `fclr_gapt03_prereg_<UTC>.json` + `.md` — outcome-blind pre-registration frozen before outcomes
3. `fclr_gapt03_eval_<UTC>.py` + `.json` + `.md` — heavy discrete-time hazard evaluation
4. `fclr_gapt03_recompute_<UTC>.py` + `.json` — independent stdlib recompute (distinct code path)
5. `fclr_gapt03_evidence_audit_<UTC>.json` + `.md` — evidence audit + alias
6. `trigger_check_<UTC>.json` + `.py` — trigger check (required for gate pass)

## VALIDATION GATE
**MUST PASS** before declaring campaign complete:
```bash
python3 scripts/check_handoff_heavywork_gate.py --json
# gap_tracka_03.pass must be true
```

## NON-NEGOTIABLE CONSTRAINTS
- **NO NETWORK** — data is frozen on disk
- **NO RE-RUNS** of terminal campaigns (FCLR-GAP-TRACKA-01/02, all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-LIQ-CONTAGION-001, FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01)
- **NO ROOT-LEVEL** `research_state/*.md|*.json` (cap 500, currently 492) — all new artifacts under `session_<UTC>/`
- **NO THRESHOLD-SHOPPING** after outcomes inspected
- **NO RELABELING** exploratory as confirmatory
- **SEALED HOLDOUT** 2026-05..2026-10 stays SEALED — never read, never scored

## FOCUS CAMPAIGN SEQUENCE (NON-AVOIDABLE)
After FCLR-GAP-TRACKA-03 completes, the gate-enforced focus campaign ladder requires (in order):
1. **FCLR-JOINT-TAIL-DEPENDENCE-01** — joint upper-tail dependence / conditional joint-exceedance (rank 27, COMPLETED_VALIDATED NOT_SUPPORTED but must be re-executed as distinct estimand if gap_tracka_03 passes)
2. **FCLR-JOINT-STRESS-REGIME-01** — joint vol AND liquidation stress-regime transition (rank 26, COMPLETED_VALIDATED NOT_SUPPORTED but distinct estimand)
3. **FCLR-LIQ-CONTAGION-001** — cross-coin liquidation contagion forecast-skill (rank 1, COMPLETED_VALIDATED NOT_SUPPORTED but distinct estimand)
4. **FCLR-VOL-OI-01** — broad-panel OI + observed-liquidation intensity (rank 2, COMPLETED_VALIDATED NOT_SUPPORTED but distinct estimand)
5. **FCLR-SIGNAL-EXISTENCE-02** — oracle upper-bound / signal-existence (rank 30, COMPLETED_VALIDATED NOT_SUPPORTED but distinct estimand)

**Each campaign is a DIFFERENT ESTIMAND** on the same reusable development panel (RESEARCH_PROMPT.md §14). The 3-block kline frontier exhaustion does NOT cover these campaigns. A future session MUST NOT declare exhaustion on kline frontier alone.

## IMMEDIATE NEXT ACTION
Start a fresh session with UTC > 20261203T150907Z and execute **Phase 0**: source registry + outcome-blind pre-registration for FCLR-GAP-TRACKA-03. The frozen ironflow_bulk development panel (2025-06..2026-04) is on disk with sha256 sidecars verified. No blockers.
## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
Session: session_20261203T144501Z
Timestamp: 2026-12-05T07:45:47Z
Task: Execute FCLR-GAP-TRACKA-03 Phase 0 — source registry + outcome-blind pre-registration on frozen ironflow_bulk development panel (2025-06..2026-04). Emit fclr_gapt03_* artifacts under research_state/session_<UTC>/ with UTC > 20261203T150907Z. Sealed holdout 2026-05..2026-10 must remain sealed.
