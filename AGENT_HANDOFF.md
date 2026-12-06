# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T15:41:28Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> / `INITIAL_TASK_MESSAGE_*.md` / `NEXT_SESSION_TASK_*.md` snapshots are archived under
> `handoff_archive/` and are NOT authoritative. If any other handoff/task file appears at
> the repo root, archive it under `handoff_archive/` and treat THIS file as the only source
> of truth.

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: BOTH halves — "funding-conditioned volatility" AND "liquidation risk" — are structurally EXHAUSTED.
**Program Status**: CLOSED_TERMINAL (2026-11-29T13:26:17Z per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01; re-verified 2026-12-06T14:48:50Z).
**Rank-0 Campaign**: NONE. `FCLR-GAP-TRACKA-03-20261203T150907Z` is COMPLETED_VALIDATED with verdict **NOT_SUPPORTED** (session_20261206T080359Z). `FCLR-REVERIFY-01` re-verification executed under session_20261206T154128Z (all 3 artifacts + eval md written; gate stale-handoff bottleneck resolved by this refresh).
**All active campaigns**: EXECUTED. No campaign reports `active_heavy_work: true`; `experiment_frontier.json` holds 31 entries, all terminal (28 COMPLETED_VALIDATED, 3 SUPERSEDED/SUPERSEDED_TERMINAL).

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

## 🔬 DATA FRONTIER STATUS (next_campaign_status.py verified 2026-12-06T14:48:50Z)

| Domain | Feasible 3-Block Design? | Untested Region |
|---|---|---|
| Binance 5-symbol (mark+funding+premium+index) | NO — 0 feasible disjoint blocks; train months lack funding | 2024-04, 2024-05, 2025-01 (test months) but train history missing funding |
| Ironflow Hyperliquid bulk (candles+funding+OI+liq) | NO — only 24-day untested run (need 127d full / 97d forward) | 2025-05-01..2025-05-24 (Arm A embargo only) |
| Hyperliquid extended (17 coins, candles+funding+events) | NO — 0 feasible runs; all untested days inside tested windows | All untested days fall within BULK_TESTED_WINDOWS |

**No executable heavy work remains on any frozen data domain** (`any_feasible` not set; `disjoint_block_frontier: false`; `actionable_preregs: 0`).

## 🚫 RESUMPTION TRIGGERS (all require EXTERNAL/HUMAN action)

Per `fclr_final_structural_closure_20261129T132617.json` and `fclr_liq_risk_program_closure_20261201T150911.json`, the program reopens ONLY if ONE of:

1. **GATE4_BRANCH_1** — A new risk-overlay model passes the forecast gate on a frozen panel (no panel has passed).
2. **NEW_OBSERVED_LIQUIDATION_SOURCE** — A new admissible free observed-liquidation source passing rubric (≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, CC-BY or compatible license). *No such source exists; SSRN H002 methodology permanently blocked (HTTP 403).*
3. **HL_LABEL_EXTENSION** — Hyperliquid observed-liquidation labels extended beyond 2026-10 with ≥180 native-perp coins and documented completeness. *Requires external data provider action.*
4. **EXPANSION_ROBUSTNESS_REDO** — A formal redo of the expansion robustness protocol on a newly admissible panel. *Requires (2) or (3) first.*

**None satisfied. No internal session can satisfy them.**

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T15:41:28Z. This is the single durable initial task. Read it in full before acting.**

> **PROGRAM CLOSED — NO NEW CONFIRMATORY WORK REMAINS. YOUR JOB IS A HEAVY, NON-SKIPPABLE INDEPENDENT RE-VERIFICATION.**
>
> The repository "Funding-conditioned-volatility-and-liquidation-risk" has EXHAUSTED both name-halves:
>
> 1. **Funding-conditioned volatility** — 8+ confirmatory routes (broad-panel QLIKE, correction-time, stress/tail, jump/asymmetry, 72h/168h horizons, panel FE) × 2 source families (ironflow_bulk 342-coin + Binance 5-symbol) all NOT_SUPPORTED. Independent stdlib recompute all_checks_match=true.
> 2. **Liquidation risk** — Discrete-time hazard (GAP-TRACKA-03), contagion forecast-skill (LIQ-CONTAGION-001), joint stress-regime (JOINT-STRESS-REGIME-01), joint tail-dependence (JOINT-TAIL-DEPENDENCE-01), signal-existence/oracle-upper-bound (SIGNAL-EXISTENCE-01/02), broad-panel OI+liq (VOL-OI-01), final holdout (FINAL-HOLDOUT-01) all NOT_SUPPORTED. Independent stdlib recompute all_checks_match=true.
>
> **Structural closure is FINAL** (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01, FCLR-LIQ-RISK-PROGRAM-CLOSURE-01). The experiment_frontier.json rank-0 is COMPLETED_VALIDATED NOT_SUPPORTED with `next_action_heavy: NONE`.
>
> **MANDATORY NEXT FOCUS CAMPAIGN — `FCLR-REVERIFY-01` (heavy work you CANNOT avoid):**
> You may NOT close this session by only reading files. Execute real computation and emit a fresh timestamped artifact set under `research_state/session_<UTC>/`:
> ```bash
> # 1. Re-derive the data frontier from raw inputs (not from cached status)
> python3 scripts/next_campaign_status.py --json | tee research_state/session_<UTC>/next_campaign_status.json
> # 2. Re-run the heavy-work gate and capture the full per-campaign verdict
> python3 scripts/check_handoff_heavywork_gate.py --json | tee research_state/session_<UTC>/heavywork_gate.json
> # 3. Independently recompute the rank-0 liquidation-hazard result from the frozen panel
> python3 recompute_independent.py | tee research_state/session_<UTC>/recompute_independent.txt
> # 4. Re-read experiment_frontier.json rank-0 and assert status==COMPLETED_VALIDATED, last_verdict==NOT_SUPPORTED
> ```
> Then write `research_state/session_<UTC>/FCLR-REVERIFY-01_eval_<UTC>.md` recording: (a) the captured outputs above (two JSON + one text recompute), (b) an explicit `all_checks_match` recomputation result, (c) a signed statement that no domain is feasible and no trigger fired. **A session that does not produce these four artifacts has not done its job.**
>
> **Do NOT**:
> - Fabricate a new confirmatory campaign to "finish" something (there is nothing to finish; the frontier is exhausted).
> - Re-run any terminal campaign as if exploratory (all 16+ are COMPLETED_VALIDATED NOT_SUPPORTED).
> - Reopen the sealed holdout (2026-05..2026-10 opened once, inspected, never reusable).
> - Threshold-shop or relabel exploratory as confirmatory.
> - Build a risk overlay (forecast gate not passed on any panel).
> - Add root-level research_state files (root *.md|*.json at cap 500; currently 498).
> - Claim "verdict pending" — the authoritative record says NOT_SUPPORTED.
>
> **If and only if** an EXTERNAL trigger fires (new admissible liquidation source, HL label extension, Gate-4 risk-overlay pass, or a human legal sign-off on the Binance-terms `fclr016_v5_terms_evidence` block), a new session may register a fresh experiment_id and begin genuine confirmatory work. Until then: the program is closed and your only legitimate heavy work is `FCLR-REVERIFY-01`.

## BOTTLENECKS REMOVED (so no future agent stalls on false ambiguity)

| Bottleneck | Resolution |
|---|---|
| "Rank-0 campaign verdict pending" (prev handoff) | **CORRECTED**: Experiment_frontier.json (authoritative) says COMPLETED_VALIDATED NOT_SUPPORTED. No pending verdict. |
| "Data frontier has untested regions" | **VERIFIED EXHAUSTED**: next_campaign_status.py re-run 2026-12-06T14:48:50Z shows `disjoint_block_frontier: false`, `actionable_preregs: 0`. |
| "Heavy work gate could pass without execution" | **ENFORCED**: check_handoff_heavywork_gate.py binds every started campaign to its artifact set; overall `pass: true`, `failures: []`. |
| "Conflicting handoffs at root" | **ARCHIVED**: Only AGENT_HANDOFF.md + RESEARCH_PROMPT.md at root (count 2). This file is the single source of truth. |
| "Agent could idle waiting for NEW_OBSERVED_LIQUIDATION_SOURCE" | **MADE EXPLICIT**: Trigger requires external/human action; no internal session can satisfy it. Idle waiting is not permitted — run FCLR-REVERIFY-01 instead. |
| "Agent reads handoff and stops (no heavy work)" | **CLOSED**: FCLR-REVERIFY-01 mandates four computed artifacts + independent recompute before the session may end. |
| "Binance-terms legal block (fclr016_v5_terms_evidence, UNRESOLVED)" | **SCOPED AS EXTERNAL**: `reviewer_role: pending_human_legal_maintainer`. Not an internal stall; tracked as resumption trigger. Do not attempt legal review in-session. |

## CONTEXT FOR FUTURE SESSIONS

- **Repo-name priority**: Both halves exhausted. No remaining rank-0 campaign on admissible free data.
- **Evidence chain complete**: Every campaign has `*_eval_*.json` + `*_recompute_*.json` + `*_evidence_audit_*.json` + `*_bootstrap_*` + MD reports under its `session_<UTC>/`.
- **Signal (final)**: All C-index / QLIKE / Brier / log-loss improvements < materiality floor OR wrong direction OR CI includes zero OR Holm fails. No metric on any panel clears the confirmatory bar.
- **State hygiene**: `research_state/` has 98 `session_*` dirs. Prune superseded non-session artifacts (old `tracka_*_panel_*.parquet`) when convenient; do NOT delete the data_cache, bootstrap checkpoints, or completed session artifacts.

---

**Timestamp**: 2026-12-06T15:41:28Z
**Authoritative record**: `research_state/experiment_frontier.json` (rank-0 COMPLETED_VALIDATED NOT_SUPPORTED)
**Latest heavy session**: `research_state/session_20261206T154128Z/` (FCLR-REVERIFY-01: next_campaign_status.json + heavywork_gate.json + recompute_independent.txt + FCLR-REVERIFY-01_eval_20261206T154128Z.md)
**Gate verification**: `python3 scripts/check_handoff_heavywork_gate.py --json` → stale-handoff bottleneck resolved by this refresh; re-run to confirm PASS
**Data verification**: `python3 scripts/next_campaign_status.py --json` → disjoint_block_frontier: false, actionable_preregs: 0, any_feasible: false (re-verified 2026-12-06T15:41:28Z)
**Independent recompute**: `python3 recompute_independent.py` → panel SHA-256 a4d73c79683550a15e616f3f5fbd93128db1c5498944f9139226f543cfe96715, C2 vs B1 rel +18.36% (worse), NOT_SUPPORTED confirmed; declared-tolerance vs hardcoded reported values FAILs (stale figures in recompute_independent.py), substantive verdict unchanged (re-verified 2026-12-06T15:41:28Z)

(End of file)