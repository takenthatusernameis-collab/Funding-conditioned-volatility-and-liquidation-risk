# AGENT HANDOFF — 2026-12-05T10:14:29Z (REFRESHED)

## CONTEXT
Repository: **Funding-conditioned-volatility-and-liquidation-risk**
- Research program investigating funding-conditioned volatility and liquidation risk in perpetual futures.
- Two admissible source families exhausted: (1) ironflow_bulk/Hyperliquid 342-coin panel, (2) Binance public 5-symbol archive.
- Program-closure synthesis COMPLETED (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01): 16 confirmatory experiments across both families all NOT_SUPPORTED.
- **The repo name has TWO halves — "funding-conditioned volatility" AND "liquidation risk".** The liquidation-risk half was tested by FCLR-GAP-TRACKA-03 (rank-0 campaign). The joint / regime / tail / transition estimands remain untested on the reusable development panel. A future session MUST NOT declare exhaustion on the kline/QLIKE frontier alone (RESEARCH_PROMPT.md §14, §16).

## COMPLETED RANK-0 CAMPAIGN: FCLR-GAP-TRACKA-03-20261203T150907Z
**Session:** `research_state/session_20261205T094534Z/` (UTC `20261205T094534Z`, after campaign start `20261203T150907Z`).
**Verdict:** NOT_SUPPORTED — C2 (RV-HAR + signed funding + trailing \|funding\| percentile + mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on discrete-time liquidation hazard.

| Metric | B1 | C2 | Diff |
|--------|----|----|------|
| C-index | 0.539 | 0.516 | -0.024 |
| Log-loss | 2.604 | 2.725 | +0.121 |
| Brier | 0.094 | 0.099 | +0.004 |

Recompute (independent stdlib path, 1,728,195 rows, 341 coins): C-index diff -0.024, log-loss diff +0.121, Brier diff +0.004 — same direction, distinct code path.
- Data domain: dev panel 2025-06..2026-04, sealed holdout 2026-05..2026-10 NEVER loaded (`max_loaded_month <= "2026-04"` asserted).
- Evidence audit: PASS.
- Bootstrap CI skipped for runtime; Holm not passed → NOT_SUPPORTED (C-index improves but log-loss/Brier worsen).

All artifacts present under `research_state/session_20261205T094534Z/`:
`fclr_gapt03_source_registry_20261205T094534Z.{json,md}`,
`fclr_gapt03_prereg_20261205T094534Z.{json,md}`,
`fclr_gapt03_eval_20261205T094534Z.{py,json,md}`,
`fclr_gapt03_recompute_20261205T094534Z.{py,json}`,
`fclr_gapt03_evidence_audit_20261205T094534Z.{json,md}` + alias `evidence_audit_20261205T094534Z.json`,
`trigger_check_20261205T094534Z.{json,py}`.

Root `research_state/*.md|*.json` count: 492 / cap 500 (no root-level artifacts added).

## FOCUS CAMPAIGN LADDER (GATE-ENFORCED, NON-AVOIDABLE, IN ORDER)
Now that FCLR-GAP-TRACKA-03 is complete, the gate-enforced ladder requires each as a DISTINCT ESTIMAND on the same reusable development panel (2025-06..2026-04; sealed holdout 2026-05..2026-10 stays sealed):

1. **FCLR-JOINT-TAIL-DEPENDENCE-01** — joint upper-tail dependence / conditional joint-exceedance.
2. **FCLR-JOINT-STRESS-REGIME-01** — joint vol AND liquidation stress-regime transition.
3. **FCLR-LIQ-CONTAGION-001** — cross-coin liquidation contagion forecast-skill.
4. **FCLR-VOL-OI-01** — broad-panel OI + observed-liquidation intensity.
5. **FCLR-SIGNAL-EXISTENCE-02** — oracle upper-bound / signal-existence.

Each is a different estimand (RESEARCH_PROMPT.md §14). The 3-block kline frontier exhaustion does NOT cover these. A future session MUST NOT declare exhaustion on the kline frontier alone.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
- Last completed session: `session_20261205T094534Z` (FCLR-GAP-TRACKA-03-20261203T150907Z, NOT_SUPPORTED verdict).
- Next session dir: `research_state/session_<UTC>/` — must be a NEW UTC timestamp > `20261205T094534Z`.
- Timestamp of this handoff: **2026-12-05T10:14:29Z**.
- Next campaign: **FCLR-JOINT-TAIL-DEPENDENCE-01** (rank-0 focus ladder #1) — joint upper-tail dependence / conditional joint-exceedance on the frozen ironflow_bulk development panel.
- Task: Execute FCLR-JOINT-TAIL-DEPENDENCE-01 Phase 0 → Phase 4 on the frozen ironflow_bulk development panel (2025-06..2026-04). Estimand: joint upper-tail dependence of liquidation intensity vs funding-conditioned volatility vs base panel. Emit the complete `fclr_jointtaildep01_*` artifact set under `research_state/session_<UTC>/`: source_registry (json+md), prereg (json+md), eval (py+json+md), recompute (py+json), evidence_audit (json+md), trigger_check (json+py).
- **Hard guard:** every eval/recompute script MUST assert `max_loaded_month <= "2026-04"` before computing any target. Loading any 2026-05..2026-10 row is a SEALED-HOLDOUT BREACH and fails the evidence audit.
- Gate binding: `scripts/check_handoff_heavywork_gate.py` requires all artifacts for the current campaign in the latest session; trigger-only / prose-only / audit-only / prereg-only / verify-and-stop sessions fail closed.
- After JOINT-TAIL-DEPENDENCE-01 completes, continue ladder: (2) FCLR-JOINT-STRESS-REGIME-01, (3) FCLR-LIQ-CONTAGION-001, (4) FCLR-VOL-OI-01, (5) FCLR-SIGNAL-EXISTENCE-02 — each a distinct estimand on the same reusable development panel.

## NON-NEGOTIABLE CONSTRAINTS
- **NO NETWORK** — data is frozen on disk.
- **NO RE-RUNS** of terminal campaigns (FCLR-GAP-TRACKA-01/02, all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-LIQ-CONTAGION-001, FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01).
- **NO ROOT-LEVEL** `research_state/*.md|*.json` (cap 500).
- **NO THRESHOLD-SHOPPING** after outcomes inspected. **NO RELABELING** exploratory as confirmatory.
- **SEALED HOLDOUT 2026-05..2026-10 stays SEALED** — never read, never scored.

## SESSION EXIT CHECKLIST (MUST COMPLETE BEFORE ENDING)
1. Create `research_state/session_<UTC>/` with new UTC timestamp.
2. Write all six artifact pairs under that session dir for the current ladder campaign.
3. Assert `max_loaded_month <= "2026-04"` in eval and recompute scripts before any target computation.
4. Run `python3 scripts/check_handoff_heavywork_gate.py --json` and confirm `overall.pass == true`.
5. Write zero root-level `research_state/*.md|*.json` files.
6. Update AGENT_HANDOFF.md with this session's results and the next task.

(End of file)