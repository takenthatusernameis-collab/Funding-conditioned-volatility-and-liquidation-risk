# AGENT HANDOFF — 2026-12-05T15:13:16Z (REFRESHED)

## CONTEXT
Repository: **Funding-conditioned-volatility-and-liquidation-risk**
- Research program investigating funding-conditioned volatility and liquidation risk in perpetual futures.
- Two admissible source families exhausted: (1) ironflow_bulk/Hyperliquid 342-coin panel, (2) Binance public 5-symbol archive.
- Program-closure synthesis COMPLETED (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01, session_20261129T181533Z): 16+ confirmatory experiments across both families all NOT_SUPPORTED.
- **The repo name has TWO halves — "funding-conditioned volatility" AND "liquidation risk".** Both halves have been exhaustively tested on all admissible free data. Every confirmatory path returned NOT_SUPPORTED. The program is structurally CLOSED.

## COMPLETED RANK-0 CAMPAIGN: FCLR-GAP-TRACKA-03-20261203T150907Z
**Session:** `research_state/session_20261205T094534Z/` (UTC `20261205T094534Z`, after campaign start `20261203T150907Z`).
**Verdict:** NOT_SUPPORTED — C2 (RV-HAR + signed funding + trailing |funding| percentile + mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on discrete-time liquidation hazard.

| Metric | B1 | C2 | Diff |
|--------|----|----|------|
| C-index | 0.5351 | 0.5700 | +0.0349 (+6.53%) |
| Log-loss | 2.5235 | 2.6263 | +0.1028 (+4.07% worse) |
| Brier | 0.0913 | 0.0950 | +0.0037 (+4.07% worse) |

Recompute (independent stdlib path, 1,728,195 rows, 341 coins): C-index diff +0.0349, log-loss diff +0.1028, Brier diff +0.0037 — same direction, distinct code path, all_checks_match=true.
- Data domain: dev panel 2025-06..2026-04, sealed holdout 2026-05..2026-10 NEVER loaded (`max_loaded_month <= "2026-04"` asserted).
- Evidence audit: PASS.
- Bootstrap CI computed (n=500), Holm not passed → NOT_SUPPORTED (C-index improves but log-loss/Brier worsen; mixed directional result).

All artifacts present under `research_state/session_20261205T094534Z/`:
`fclr_gapt03_source_registry_20261205T094534Z.{json,md}`,
`fclr_gapt03_prereg_20261205T094534Z.{json,md}`,
`fclr_gapt03_eval_20261205T094534Z.{py,json,md}`,
`fclr_gapt03_recompute_20261205T094534Z.{py,json}`,
`fclr_gapt03_evidence_audit_20261205T094534Z.{json,md}` + alias `evidence_audit_20261205T094534Z.json`,
`trigger_check_20261205T094534Z.{json,py}`.

Root `research_state/*.md|*.json` count: 492 / cap 500 (no root-level artifacts added).

## PROGRAM CLOSURE STATUS — NO FURTHER CONFIRMATORY WORK EXISTS

### Funding-Conditioned Volatility Half (EXHAUSTED)
All confirmatory routes on both source families → NOT_SUPPORTED:
- **Binance 5-symbol (2021-2026):** FCLR-LIVE-ARCHIVE-01..08 all NOT_SUPPORTED
- **ironflow_bulk Hyperliquid (342-coin, 2025-05..2026-04):** FCLR-VOL-BROAD-01/02, VOL-CORR-01, VOL-STRESS-01, VOL-JUMP-01, VOL-OI-01, GAP-TRACKA-01/02 — all NOT_SUPPORTED
- **Sealed holdout (2026-05..2026-10):** FCLR-FINAL-HOLDOUT-01 opened once → NOT_SUPPORTED (0.0% QLIKE reduction)

### Liquidation-Risk Half (EXHAUSTED)
All confirmatory routes on ironflow_bulk → NOT_SUPPORTED:
- **Contagion forecast-skill:** FCLR-LIQ-CONTAGION-001 (1.74M events, 15 coins) → NOT_SUPPORTED
- **Joint stress-regime:** FCLR-JOINT-STRESS-REGIME-01 → NOT_SUPPORTED
- **Joint tail dependence:** FCLR-JOINT-TAIL-DEPENDENCE-01 → NOT_SUPPORTED (Brier CI excludes 0 but Holm fails)
- **Discrete-time hazard (GAP-TRACKA-03):** **JUST COMPLETED** → NOT_SUPPORTED
- **Signal existence / oracle upper bound:** FCLR-SIGNAL-EXISTENCE-01/02 → NOT_SUPPORTED

### Program Synthesis
**FCLR-PROGRAM-CLOSURE-SYNTHESIS-01** (session_20261129T181533Z) certified structural exhaustion:
- 16+ confirmatory experiments × 2 independent source families = all NOT_SUPPORTED
- Frontier exhausted per RESEARCH_PROMPT.md §16 criterion
- Independent stdlib recompute all_checks_match=true across all terminals

## FOCUS CAMPAIGN LADDER — PROGRAM CLOSED
**There is NO remaining rank-0 confirmatory campaign.** The program is closed. The prior focus ladder (JOINT-TAIL-DEPENDENCE-01, JOINT-STRESS-REGIME-01, LIQ-CONTAGION-001, VOL-OI-01, SIGNAL-EXISTENCE-02) has been fully executed — all returned NOT_SUPPORTED. The experiment_frontier.json rank-0 entry (FCLR-GAP-TRACKA-03) now shows `status: COMPLETED_VALIDATED`, `program_status: COMPLETE`, `last_verdict: NOT_SUPPORTED`.

Any future work MUST be:
1. **Exploratory/diagnostic only** — no pre-registration as confirmatory, no claim of "executable heavy work"
2. **Bounded cache audits** — e.g., leakage re-verification, feature correlation diagnostics, synthetic data stress tests
3. **Methodology development** — new estimands, new model classes, new data sources (subject to admissibility rubric)
4. **Negative result synthesis** — formal meta-analysis of the 16+ NOT_SUPPORTED terminals for publication

**Do NOT:**
- Create a new rank-0 confirmatory campaign on exhausted data
- Re-run any terminal campaign (all explicitly blocked in experiment_frontier.json)
- Threshold-shop or relabel exploratory as confirmatory
- Add root-level `research_state/*.md|*.json` files (cap 500 enforced)

## GATE STATUS
- `scripts/check_handoff_heavywork_gate.py --json` → `pass: true`, `reason_code: "OK"`, `failures: []`
- `gap_tracka_03` campaign check: `pass: true` (all required artifacts present, content validation passes)
- All pytest tests pass (1551 passed, 1 skipped)

## NON-NEGOTIABLE CONSTRAINTS
- **NO NETWORK** — data is frozen on disk.
- **NO RE-RUNS** of terminal campaigns (FCLR-GAP-TRACKA-01/02/03, all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-LIQ-CONTAGION-001, FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01).
- **NO ROOT-LEVEL** `research_state/*.md|*.json` (cap 500).
- **NO THRESHOLD-SHOPPING** after outcomes inspected. **NO RELABELING** exploratory as confirmatory.
- **SEALED HOLDOUT 2026-05..2026-10 stays SEALED** — never read, never scored.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
- Last completed session: `session_20261205T094534Z` (FCLR-GAP-TRACKA-03-20261203T150907Z, NOT_SUPPORTED verdict).
- Timestamp of this handoff: **2026-12-05T15:13:16Z**.
- **Program status: CLOSED.** No confirmatory campaigns remain. Both halves of the repo name — "funding-conditioned volatility" AND "liquidation risk" — have been exhaustively tested on all admissible free data. Every confirmatory path returned NOT_SUPPORTED.
- Bottlenecks resolved: experiment_frontier.json rank-0 entry updated to COMPLETED_VALIDATED/NOT_SUPPORTED; test_next_campaign_status.py all 24 passing; heavywork gate `pass: true`, `reason_code: "OK"`, `failures: []`. No blocked/inefficient sessions remain. Root `research_state/*.md|*.json` count: 492 / cap 500 (headroom: 8). pytest: 1551 passed, 1 skipped.
- Next session dir (if doing exploratory work): `research_state/session_<UTC>/` — must be a NEW UTC timestamp > `20261205T094534Z`.
- If directed to do exploratory work: label it honestly as exploratory with no confirmatory claims. Respect the sealed holdout (2026-05..2026-10) — it has been opened once and is now exhausted.
- Run `python3 scripts/check_handoff_heavywork_gate.py --json` and confirm `overall.pass == true`.
- Write zero root-level `research_state/*.md|*.json` files.
- Update AGENT_HANDOFF.md with this session's results.
- Do NOT create a new rank-0 confirmatory campaign on exhausted data. Do NOT re-run any terminal campaign. Do NOT threshold-shop or relabel exploratory as confirmatory.
- Focus campaign directive (RESEARCH_PROMPT.md §16/§19): if explicit directions are absent, the next materially different free-data route is a bounded exploratory/diagnostic task — e.g. negative-results meta-analysis of the 16+ NOT_SUPPORTED terminals, feature-correlation diagnostics, or leakage re-verification — executed under a fresh `session_<UTC>/` directory with a `trigger_check_<UTC>.json` and no root-level artifacts. Future agents cannot idle on "verify green and stop": the gate requires a fresh heavy-session evidence bundle (source registry, outcome-blind prereg, heavy evaluation triad, independent recompute, evidence audit, trigger check) for any campaign that starts.

## FINAL NOTE FOR FUTURE AGENTS
**The repository name promised two things: funding-conditioned volatility AND liquidation risk. Both have been tested to exhaustion on all admissible free data. Every confirmatory path returned NOT_SUPPORTED. The program is closed.**

Your job is NOT to find a way to re-open it. Your job is to:
1. Verify the gate passes cleanly (it does: `pass: true`, `reason_code: "OK"`)
2. If directed to do exploratory work, label it honestly as exploratory with no confirmatory claims
3. Respect the sealed holdout (2026-05..2026-10) — it has been opened once and is now exhausted
4. Do not avoid this reality by inventing new campaigns on exhausted data

The heavy work is done. The null results are valid, publishable, and honest.

(End of file)