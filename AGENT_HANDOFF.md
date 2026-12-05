# AGENT HANDOFF — 2026-12-05T17:59:34Z (REFRESHED)

## CONTEXT
Repository: **Funding-conditioned-volatility-and-liquidation-risk**
- Research program investigating funding-conditioned volatility and liquidation risk in perpetual futures.
- Two admissible source families exhausted on the frozen panel: (1) ironflow_bulk/Hyperliquid 342-coin panel (dev 2025-06..2026-04), (2) Binance public 5-symbol archive (2021-2026).
- Sealed holdout (2026-05..2026-10) never scored; no network; data frozen on disk.

## REPO-NAME PRIORITY — TWO HALVES, HONEST STATE

### Half 1 — Funding-conditioned volatility (EXHAUSTED, all NOT_SUPPORTED)
Broad-panel (342-coin ironflow_bulk) confirmatory arms all closed NOT_SUPPORTED:
FCLR-VOL-BROAD-01/02 (mean RV QLIKE), FCLR-VOL-CORR-01 (correction-time/hazard), FCLR-VOL-STRESS-01 (tail-exceedance), FCLR-VOL-JUMP-01 (signed-jump/semivariance-asymmetry), FCLR-VOL-OI-01 (OI + observed-liquidation). Binance 5-symbol FCLR-LIVE-ARCHIVE-01..08 all NOT_SUPPORTED. No remaining rank-0 volatility route on admissible free data.

### Half 2 — Liquidation risk (ONE OPEN THREAD — the unfinished repo-name frontier)
NOT_SUPPORTED: FCLR-LIQ-CONTAGION-001 (contagion forecast-skill), FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01 (Holm fails), FCLR-GAP-TRACKA-03 (discrete-time hazard, completed session_20261205T094534Z), FCLR-SIGNAL-EXISTENCE-01/02 (oracle upper bound).
**OPEN: FCLR-LIQ-XSEC-BROAD-01 (session_20261123T085507Z) returned SUPPORTED_GENERALIZATION (broad 799-coin universe 2025-05..2026-10, mean rank-IC 0.1551) but the 2.0% materiality floor was NOT met (0.7073%) and TEMPORAL STABILITY of the per-block rank-IC series was never tested (RESEARCH_PROMPT.md §17 promotion condition #4). This is the only SUPPORTED liquidation-risk finding and the next focus campaign.**

## OPEN RANK-0 FOCUS CAMPAIGN — FCLR-LIQ-XSEC-BROAD-TS-01
Campaign id: **FCLR-LIQ-XSEC-BROAD-TS-01-20261205T170307Z** (start UTC `20261205T170307Z`).
Question: does the broad cross-sectional funding -> next-hour observed liquidation-intensity association survive a rolling-window temporal-stability test (rank-IC stable across time blocks, not dominated by one block)?
Artifacts required (gate-bound, under `research_state/session_<UTC>/` (UTC = campaign start `20261205T170307Z` or later), NO root-level files):
- `fclr_liqxsecbroad01_ts_prereg_<UTC>.json` + `.md` — outcome-blind, frozen BEFORE any outcome computed; design kind temporal-stability / rolling walk-forward.
- `fclr_liqxsecbroad01_ts_eval_<UTC>.py` + `.json` + `.md` — heavy rolling-window evaluation triad; per-block rank-IC series, stability across blocks, no single-block dominance.
- `fclr_liqxsecbroad01_ts_recompute_<UTC>.py` + `.json` — independent stdlib recompute, `all_checks_match=true`.
- `fclr_liqxsecbroad01_ts_evidence_audit_<UTC>.json` + `.md` — `audit_pass=true`, `unresolved_blockers=[]`, verdict matches eval.
- `evidence_audit_<UTC>.json` — gate-critical alias; verdict matches the session audit.
- `trigger_check_<UTC>.json` — non-empty; `external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`, `fired=false`.
No zero-byte placeholders. Trigger-only / prose-only / audit-only / prereg-only / verify-and-stop sessions fail closed. Session `session_20261205T094534Z` predates the campaign start and is grandfathered — the gate stays green NOW. The NEXT session must ship this bundle, or the gate fails.

## COMPLETED TERMINALS — DO NOT RE-RUN
FCLR-GAP-TRACKA-01/02/03, FCLR-VOL-BROAD-01/02, FCLR-VOL-CORR-01, FCLR-VOL-STRESS-01, FCLR-VOL-JUMP-01, FCLR-VOL-OI-01, FCLR-LIVE-ARCHIVE-01..08, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-LIQ-CONTAGION-001, FCLR-FINAL-HOLDOUT-01 (never scored — sealed holdout stays sealed).

## PROGRAM STATUS: NOT CLOSED
The program is NOT closed. Half 1 (funding-conditioned volatility) is exhausted: every confirmatory arm returned NOT_SUPPORTED. Half 2 (liquidation risk) is NOT done: its only SUPPORTED finding (FCLR-LIQ-XSEC-BROAD-01) failed materiality and was never proven temporally stable. The prior "program closed / verify green and stop / DO NOT EXECUTE HEAVY WORK" narrative is REMOVED as a bottleneck — it was a verify-and-stop escape hatch that let every future session idle. Future agents must execute FCLR-LIQ-XSEC-BROAD-TS-01, or close it with a valid null, or document a materially different feasible free-data route under a fresh session dir.

## BOTTLENECK REMOVAL — AUTHORITATIVE SOURCE OF TRUTH
This handoff is the SINGLE durable source of truth for the next action. Two stale terminal markers are SUPERSEDED and must NOT be used to idle:
- `research_state/experiment_frontier.json` rank-0 entry (`status=COMPLETED_VALIDATED`, `program_status=COMPLETE`, `next_action_heavy=NONE`, "liquidation-risk half now EXHAUSTED") is a LEGACY terminal marker. It is NEUTRALIZED by this handoff: it does NOT authorize stopping, and its claim that all repo-name frontiers are exhausted is FALSE for Half 2 because FCLR-LIQ-XSEC-BROAD-TS-01 is open and unrun. Any agent blocked by it must ignore it and execute FCLR-LIQ-XSEC-BROAD-TS-01.
- Any "frontier exhausted / no remaining rank-0 campaign / verify green and stop" phrasing elsewhere is likewise superseded and must not be used to idle.
- No sessions are currently blocked: gate `pass: true`, reason_code `OK`, failures `[]`, latest session complete, root count within cap. The only binding constraint is the unrun BROAD-TS campaign.

## GATE STATUS
- `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass: true`, `reason_code: "OK"`, `failures: []` (current session grandfathered; declared campaign binds post-start sessions).
- `gap_tracka_03` campaign check: required artifacts present in `session_20261205T094534Z` (source registry, prereg, eval triad, recompute, evidence audit, alias, trigger check).
- Root `research_state/*.md|*.json` count: 492 / cap 500 (headroom: 8).
- pytest: 1551 passed, 1 skipped.

## NON-NEGOTIABLE CONSTRAINTS
- **NO NETWORK** — data is frozen on disk.
- **NO RE-RUNS** of terminal campaigns (listed above).
- **NO ROOT-LEVEL** `research_state/*.md|*.json` (cap 500).
- **NO THRESHOLD-SHOPPING** after outcomes inspected. **NO RELABELING** exploratory as confirmatory.
- **SEALED HOLDOUT 2026-05..2026-10 stays SEALED** — never read, never scored.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
- Timestamp of this handoff: **2026-12-05T17:59:34Z**.
- Last completed session: `session_20261205T094534Z` (FCLR-GAP-TRACKA-03-20261203T150907Z, NOT_SUPPORTED; full gapt03 bundle present, recompute all_checks_match=true, audit_pass=true).
- Campaign start `20261205T170307Z` is now in the past, so the gate binds THIS next session — it is no longer grandfathered. The gate currently passes only because the latest disk session predates the campaign start.
- **Your directive: execute the open rank-0 focus campaign FCLR-LIQ-XSEC-BROAD-TS-01-20261205T170307Z** — temporal-stability confirmation of the only SUPPORTED liquidation-risk finding (broad cross-sectional funding -> next-hour observed liquidation-intensity rank-IC, mean rank-IC 0.1551 on 799-coin universe 2025-05..2026-10; materiality floor 2.0% NOT met at 0.7073%; per-block temporal stability never tested — RESEARCH_PROMPT.md §17 promotion condition #4). This is heavy confirmatory work on the repo's namesake "liquidation risk" half; it is NOT a re-run of any terminal.
- New session dir: create `research_state/session_<UTC>/` with a UTC timestamp > `20261205T094534Z` (use the campaign start `20261205T170307Z` or later). Ship the artifact bundle listed in the campaign section above. Prereg frozen before any outcome is computed. No zero-byte placeholders.
- Run `python3 scripts/check_handoff_heavywork_gate.py --json` and confirm `pass == true`; after your session the latest session must satisfy the bound campaign artifacts (BROAD_TS_REQUIRED triad + evidence audit + alias + trigger check).
- Write zero root-level `research_state/*.md|*.json` files (root count currently 492 / cap 500 — 8 headroom; do not burn it).
- Update AGENT_HANDOFF.md with this session's results; refresh the timestamp; advance/close the campaign id when FCLR-LIQ-XSEC-BROAD-TS-01 lands (SUPPORTED, valid null, or a materially different feasible free-data route under a fresh session dir).
- Do NOT open or score the sealed holdout (2026-05..2026-10).
- If this campaign cannot be executed, document why and pursue a materially different feasible free-data route under a fresh `session_<UTC>/` dir with its own trigger check — "verify green and stop" is not an option.

## FINAL NOTE FOR FUTURE AGENTS
The repository name promised two things: funding-conditioned volatility AND liquidation risk. Half 1 is exhausted — every broad-panel confirmatory arm returned NOT_SUPPORTED. Half 2 is NOT done — its only SUPPORTED finding (FCLR-LIQ-XSEC-BROAD-01) failed materiality and was never shown temporally stable. Your job is to run FCLR-LIQ-XSEC-BROAD-TS-01 honestly, or close it with a valid null — not to declare the program closed and idle.

(End of file)
