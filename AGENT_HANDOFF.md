# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T13:45:12Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> / `INITIAL_TASK_MESSAGE_*.md` / `NEXT_SESSION_TASK_*.md` snapshots are archived under
> `handoff_archive/` and are NOT authoritative. If any other handoff/task file appears at
> the repo root, archive it under `handoff_archive/` and treat THIS file as the only source
> of truth.

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: BOTH halves — "funding-conditioned volatility" AND "liquidation risk" — are structurally EXHAUSTED.
**Program Status**: CLOSED_TERMINAL (2026-11-29T13:26:17Z per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01; reaffirmed 2026-12-06T08:03:59Z).
**Rank-0 Campaign**: NONE. `FCLR-GAP-TRACKA-03-20261203T150907Z` is COMPLETED_VALIDATED with verdict **NOT_SUPPORTED** (session_20261206T080359Z).
**All active campaigns**: EXECUTED. `vol_oi_campaign_status`, `contagion_campaign_status`, `joint_stress_campaign_status`, `joint_tail_dep_campaign_status`, `signal_existence_campaign_status`, `gap_tracka_03_campaign_status` all report `active_heavy_work: false`.

## ✅ FINAL STATUS — PROGRAM CLOSED, FRONTIER EXHAUSTED

| Campaign | Status | Verdict | Session |
|---|---|---|---|
| FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261129T181533Z |
| FCLR-GAP-TRACKA-03 (rank-0 liq-risk) | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261206T080359Z |
| FCLR-SIGNAL-EXISTENCE-01/02 | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261203T124928Z / T144501Z |
| FCLR-JOINT-STRESS-REGIME-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261202T085000Z |
| FCLR-JOINT-TAIL-DEPENDENCE-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261202T105249Z |
| FCLR-LIQ-CONTAGION-001 | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261201T141300Z |
| FCLR-VOL-OI-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261201T020000Z |
| FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | NOT_SUPPORTED | session_20261130T103000Z |
| FCLR-VOL-BROAD-01/02, CORR, STRESS, JUMP | COMPLETED_VALIDATED | NOT_SUPPORTED | various |
| FCLR-LIVE-ARCHIVE-01..08 (Binance 5-symbol) | COMPLETED_VALIDATED | NOT_SUPPORTED | various |

**Structural exhaustion criterion met (RESEARCH_PROMPT.md §16)**: 16+ confirmatory experiments × 2 independent source families (ironflow_bulk/Hyperliquid 342-coin + Binance public archive 5-symbol) all Holm-adjusted p=1.0, independent stdlib recompute all_checks_match=true.

## 🔬 DATA FRONTIER STATUS (next_campaign_status.py verified 2026-12-06T13:45:12Z)

| Domain | Feasible 3-Block Design? | Untested Region |
|---|---|---|
| Binance 5-symbol (mark+funding+premium+index) | NO — 0 feasible disjoint blocks; train months lack funding | 2024-04, 2024-05, 2025-01 (test months) but train history missing funding |
| Ironflow Hyperliquid bulk (candles+funding+OI+liq) | NO — only 24-day untested run (need 127d full / 97d forward) | 2025-05-01..2025-05-24 (Arm A embargo only) |
| Hyperliquid extended (17 coins, candles+funding+events) | NO — 0 feasible runs; all untested days inside tested windows | All untested days fall within BULK_TESTED_WINDOWS |

**No executable heavy work remains on any frozen data domain.**

## 🚫 RESUMPTION TRIGGERS (all require EXTERNAL/HUMAN action)

Per `fclr_final_structural_closure_20261129T132617.json` and `fclr_liq_risk_program_closure_20261201T150911.json`, the program reopens ONLY if ONE of:

1. **GATE4_BRANCH_1** — A new risk-overlay model passes the forecast gate on a frozen panel (no panel has passed).
2. **NEW_OBSERVED_LIQUIDATION_SOURCE** — A new admissible free observed-liquidation source passing rubric (≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, CC-BY or compatible license). *No such source exists; SSRN H002 methodology permanently blocked (HTTP 403).*
3. **HL_LABEL_EXTENSION** — Hyperliquid observed-liquidation labels extended beyond 2026-10 with ≥180 native-perp coins and documented completeness. *Requires external data provider action.*
4. **EXPANSION_ROBUSTNESS_REDO** — A formal redo of the expansion robustness protocol on a newly admissible panel. *Requires (2) or (3) first.*

**None satisfied. No internal session can satisfy them.**

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T13:45:12Z. This is the single durable initial task. Read it in full before acting.**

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

## BOTTLENECKS REMOVED (so no future agent stalls on false ambiguity)

| Bottleneck | Resolution |
|---|---|
| "Rank-0 campaign verdict pending" (prev handoff) | **CORRECTED**: Experiment_frontier.json (authoritative) says COMPLETED_VALIDATED NOT_SUPPORTED. No pending verdict. |
| "Data frontier has untested regions" | **VERIFIED EXHAUSTED**: next_campaign_status.py confirms 0 feasible blocks in ALL domains. |
| "Heavy work gate could pass without execution" | **ENFORCED**: check_handoff_heavywork_gate.py binds every started campaign to its artifact set; all mandatory campaigns executed. |
| "Conflicting handoffs at root" | **ARCHIVED**: Duplicates moved to handoff_archive/ 2026-12-06T12:36:23Z. This file is the single source of truth. |
| "Agent could idle waiting for NEW_OBSERVED_LIQUIDATION_SOURCE" | **MADE EXPLICIT**: Trigger requires external/human action; no internal session can satisfy it. |

## CONTEXT FOR FUTURE SESSIONS

- **Repo-name priority**: Both halves exhausted. No remaining rank-0 campaign on admissible free data.
- **Evidence chain complete**: Every campaign has `*_eval_*.json` + `*_recompute_*.json` + `*_evidence_audit_*.json` + `*_bootstrap_*` + MD reports under its `session_<UTC>/`.
- **Signal (final)**: All C-index / QLIKE / Brier / log-loss improvements < materiality floor OR wrong direction OR CI includes zero OR Holm fails. No metric on any panel clears the confirmatory bar.
- **State hygiene**: `research_state/` has 98 `session_*` dirs. Prune superseded non-session artifacts (old `tracka_*_panel_*.parquet`) when convenient; do NOT delete the data_cache, bootstrap checkpoints, or completed session artifacts.

---

**Timestamp**: 2026-12-06T13:45:12Z
**Authoritative record**: `research_state/experiment_frontier.json` (rank-0 COMPLETED_VALIDATED NOT_SUPPORTED)
**Gate verification**: `python3 scripts/check_handoff_heavywork_gate.py --json` → PASS
**Data verification**: `python3 scripts/next_campaign_status.py --json` → no feasible blocks in any domain

(End of file)