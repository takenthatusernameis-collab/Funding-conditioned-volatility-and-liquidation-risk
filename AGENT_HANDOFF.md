# AGENT HANDOFF — refreshed 20261205T211504Z

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Program Status**: CLOSED_TERMINAL (structural closure 2026-12-01) EXCEPT rank-0 liquidation-risk campaign FCLR-GAP-TRACKA-03 in PROTOCOL_FROZEN state with known fixable defects
**Latest Session**: `session_20261205T094534Z` (FCLR-GAP-TRACKA-03) — INCOMPLETE: recompute defective, eval skips bootstrap
**Rank-0 Campaign**: `FCLR-GAP-TRACKA-03-20261203T150907Z` — discrete-time liquidation hazard on frozen dev panel 2025-06..2026-04

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-05T21:15:04Z. This section is the single durable initial task for the next session. Read it in full before any action.**

### NEXT FOCUS (repo-name priority = liquidation risk): FIX AND RUN FCLR-GAP-TRACKA-03

The repository name is `Funding-conditioned-volatility-and-liquidation-risk` — the core estimand is **liquidation risk** (discrete-time hazard). GAP-TRACKA-03 is the only active rank-0 liquidation-risk campaign on the frozen dev panel. It is PROTOCOL_FROZEN with two fixable defects. No trigger wait, no data gaps.

**Defects:**
1. Recompute `research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py` missing `abs_fund_pct` in C2; N_BOOTSTRAP=300 (<2000).
2. Eval `research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.py` skips bootstrap (lines 446-452); N_BOOTSTRAP=500 (<2000). Panel row mismatch (1,728,195 vs 1,671,494).

**Execution (no deferral):**
1. Add `abs_fund_pct` trailing 90-day percentile in `build_panel()`, add to `c2_feats`, set N_BOOTSTRAP=2000, call bootstrap in recompute.
2. Set N_BOOTSTRAP=2000 in eval, remove skip block, call `block_bootstrap_ci()`, align NaN handling to recompute.
3. Run both scripts. Verify identical point estimates, all_checks_match=true, valid CI (>=2000 reps), Holm p-values.
4. Acceptance: 95% CI excludes zero in improving direction, >=2% relative improvement, Holm pass, >=5 instruments, >=3 non-overlap 30-day blocks, bootstrap>=2000, recompute/eval agree.

**DO NOT**: re-run terminal campaigns, threshold-shop, relabel exploratory, flood root research_state (cap 500, current 492), reopen sealed holdout (2026-05..2026-10), build risk overlay.

---
**Timestamp**: 2026-12-05T21:15:04Z
**Session**: `session_20261205T094534Z`
**Test Suite**: 1552 tests collected, critical path PASS