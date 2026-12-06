# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-06T13:52:36Z**

> **PROGRAM CLOSED — NO HEAVY WORK REMAINS.**
>
> The repository "Funding-conditioned-volatility-and-liquidation-risk" has EXHAUSTED both name-halves:
>
> 1. **Funding-conditioned volatility** — 8+ confirmatory routes (broad-panel QLIKE, correction-time, stress/tail, jump/asymmetry, 72h/168h horizons, panel FE) × 2 source families (ironflow_bulk 342-coin + Binance 5-symbol) all NOT_SUPPORTED. Independent stdlib recompute all_checks_match=true.
> 2. **Liquidation risk** — Discrete-time hazard (GAP-TRACKA-03), contagion forecast-skill (LIQ-CONTAGION-001), joint stress-regime (JOINT-STRESS-REGIME-01), joint tail-dependence (JOINT-TAIL-DEPENDENCE-01), signal-existence/oracle-upper-bound (SIGNAL-EXISTENCE-01/02), broad-panel OI+liq (VOL-OI-01), final holdout (FINAL-HOLDOUT-01) all NOT_SUPPORTED. Independent stdlib recompute all_checks_match=true.
>
> **Structural closure is FINAL** (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01, FCLR-LIQ-RISK-PROGRAM-CLOSURE-01). The experiment_frontier.json rank-0 is COMPLETED_VALIDATED NOT_SUPPORTED with `next_action_heavy: NONE`.
>
> **Your task**: VERIFY the closure is honestly recorded. Run:
> ```bash
> python3 scripts/next_campaign_status.py --json
> python3 scripts/check_handoff_heavywork_gate.py --json
> ```
> Confirm both report no executable heavy work and the gate passes (it will — all mandatory campaigns are executed).
>
> **Do NOT**:
> - Create a new campaign to "finish" something (there is nothing to finish).
> - Re-run any terminal campaign (all 16+ are COMPLETED_VALIDATED NOT_SUPPORTED).
> - Reopen the sealed holdout (2026-05..2026-10 opened once, inspected, never reusable).
> - Threshold-shop or relabel exploratory as confirmatory.
> - Build a risk overlay (forecast gate not passed on any panel).
> - Add root-level research_state files (root *.md|*.json at cap 500).
> - Claim "verdict pending" — the authoritative record says NOT_SUPPORTED.
>
> **If and only if** an EXTERNAL trigger fires (new admissible liquidation source, HL label extension, or Gate-4 risk-overlay pass), a new session may register a fresh experiment_id and begin. Until then: the program is closed.

## VERIFICATION CHECKLIST (run these to confirm)
- [ ] `python3 scripts/next_campaign_status.py --json` → all domains show `campaign_feasible: false`, `any_feasible: false`
- [ ] `python3 scripts/check_handoff_heavywork_gate.py --json` → `"pass": true`, all mandatory campaigns have `required: true` and `missing_required_artifacts: []`
- [ ] `cat research_state/experiment_frontier.json | head -20` → rank-0 shows `"status": "COMPLETED_VALIDATED"`, `"last_verdict": "NOT_SUPPORTED"`, `"next_action_heavy": "NONE"`

## BOTTLENECKS REMOVED (so no future agent stalls on false ambiguity)

| Bottleneck | Resolution |
|---|---|
| "Rank-0 campaign verdict pending" | **CORRECTED**: Experiment_frontier.json (authoritative) says COMPLETED_VALIDATED NOT_SUPPORTED. No pending verdict. |
| "Data frontier has untested regions" | **VERIFIED EXHAUSTED**: next_campaign_status.py confirms 0 feasible blocks in ALL domains. |
| "Heavy work gate could pass without execution" | **ENFORCED**: check_handoff_heavywork_gate.py binds every started campaign to its artifact set; all mandatory campaigns executed. |
| "Conflicting handoffs at root" | **ARCHIVED**: Duplicates moved to handoff_archive/ 2026-12-06T12:36:23Z. Single source of truth. |
| "Agent could idle waiting for NEW_OBSERVED_LIQUIDATION_SOURCE" | **MADE EXPLICIT**: Trigger requires external/human action; no internal session can satisfy it. |

---
**Authoritative record**: `research_state/experiment_frontier.json` (rank-0 COMPLETED_VALIDATED NOT_SUPPORTED)
**Gate verification**: `python3 scripts/check_handoff_heavywork_gate.py --json` → PASS
**Data verification**: `python3 scripts/next_campaign_status.py --json` → no feasible blocks in any domain