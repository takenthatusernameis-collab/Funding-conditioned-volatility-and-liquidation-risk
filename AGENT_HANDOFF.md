# AGENT HANDOFF — single durable handoff (refreshed 2026-12-05T21:18:30Z)

> This file is the ONE durable handoff for this repository. Dated `HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative.
> If any other handoff file appears at the repo root, it is a bottleneck: archive it
> and treat THIS file as the only source of truth.

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: the core estimand is **liquidation risk** (discrete-time
next-hour liquidation hazard), NOT volatility (QLIKE) and NOT forward-vol
cross-validation. Prioritize liquidation-risk work above all else.
**Program Status**: CLOSED_TERMINAL (structural closure 2026-12-01T15:09:11Z)
EXCEPT the rank-0 liquidation-risk campaign **FCLR-GAP-TRACKA-03**, which is
PROTOCOL_FROZEN with two known, fixable code defects.
**Latest Session**: `session_20261205T094534Z` (FCLR-GAP-TRACKA-03) — INCOMPLETE:
recompute is defective, eval skips the bootstrap entirely.
**Rank-0 Campaign**: `FCLR-GAP-TRACKA-03-20261203T150907Z` — discrete-time
liquidation hazard on the frozen dev panel 2025-06..2026-04 (SEALED holdout
2026-05..2026-10 is never loaded).

---

## INITIAL TASK MESSAGE FOR THE NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-05T21:18:30Z. This section is the single durable
initial task for the next session. Read it in full before taking any action.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The ONLY remaining work is
> the >= 2000-rep block bootstrap on the frozen dev panel. This is heavy work and it
> is MANDATORY. Do NOT defer, do NOT reduce reps, do NOT skip the bootstrap "for
> runtime", do NOT declare the campaign terminal without a valid non-NaN bootstrap CI
> and computed Holm p-values, and do NOT create a new campaign to avoid this one.
> If tempted to stop early, re-read this mandate: the data is frozen, the protocol is
> frozen, the defects are known and line-located below. The next session MUST end with
> the eval JSON/MD containing a valid >= 2000-rep bootstrap CI, Holm-adjusted p-values,
> and an explicit PASS/FAIL gate verdict. There is no legitimate reason to defer.

### NEXT FOCUS (repo-name priority = liquidation risk): FIX AND RUN FCLR-GAP-TRACKA-03

GAP-TRACKA-03 is the only active rank-0 liquidation-risk campaign on the frozen dev
panel. It is PROTOCOL_FROZEN with two fixable defects. There is NO trigger wait and
NO data gap: every dev-month parquet (2025-06..2026-04) is present and SHA256-verified
under `research_state/data_cache/ironflow_bulk/{candles_1h,funding,liquidations}/`.
The heavy work (block bootstrap >= 2000 reps x 10 folds x ~336 coins) is mandatory
and must NOT be deferred, skipped, or reduced.

**Defects (verified 2026-12-05T21:18:30Z):**

1. Recompute `research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py`
   - line 32: `N_BOOTSTRAP = 300` (below the >= 2000 requirement; the value is also unused — no bootstrap is called at all).
   - line 187-192: panel dtype has NO `abs_fund_pct` field; `build_panel()` never computes the trailing 90-day percentile of absolute funding.
   - line 301: `c2_feats` is missing `"abs_fund_pct"` (only 6 features instead of 7).
   - `main()` never calls any bootstrap routine.
   - Net effect: recompute reports C2 WORSE than B1 (C-index diff = -0.0237) because C2 is missing the funding-percentile feature that drives the signal.

2. Eval `research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.py`
   - line 35: `N_BOOTSTRAP = 500` (below >= 2000).
   - lines 446-452: bootstrap CI explicitly skipped ("bootstrap CI skipped for runtime"); `block_bootstrap_ci()` (defined lines 353-398) is NEVER called.
   - Consequence: all CI bounds are NaN, `n=0`, Holm p-values NaN, gate fails on `holm_passes:false` and `ci_excludes_zero:false`.
   - Note: eval DOES compute `abs_fund_pct` correctly (lines 126, 132, 154, 431) and shows the promising signal (C2 C-index 0.570 vs B1 0.535, +6.52%). The bootstrap is the missing piece that decides statistical robustness.

3. Panel row mismatch: recompute = 1,728,195 rows / 341 coins; eval = 1,671,494 rows / 336 coins. Cause: different NaN handling (recompute `get_X()` drops per-feature NaN rows independently for B1 vs C2; eval does `panel.dropna(subset=feature_cols + ["y_next_liq"])`). Align NaN handling so both scripts yield identical rows and identical point estimates.

**Execution (no deferral, no trigger wait):**
1. Recompute fixes: add `abs_fund_pct` (trailing 90-day percentile of |funding|) in `build_panel()`, add the field to the panel dtype and to `c2_feats`, set `N_BOOTSTRAP = 2000`, and call a block bootstrap in `main()` after `run_folds_np()`.
2. Eval fixes: set `N_BOOTSTRAP = 2000`, DELETE the skip block at lines 446-452, CALL `block_bootstrap_ci()` and feed its output into `ci`, raw/p-adjusted p-values, and Holm; align NaN handling to match recompute exactly.
3. Run both:
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   python research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py
   python research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.py
   ```
4. Verify: identical point estimates (B1/C2 C-index, log-loss, Brier and their diffs) within numerical precision; identical 10-block structure; recompute `all_checks_match:true`; eval bootstrap `n >= 2000`; valid (non-NaN) CI; Holm p-values computed.

**Acceptance gate (from frozen pre-registration — ALL must pass):**
- 95% CI for the paired C2-B1 difference excludes zero in the improving direction (C-index higher OR log-loss/Brier lower).
- Relative improvement >= 2% (materiality floor) on at least one metric.
- Holm-adjusted p-value passes across the declared metric family (C-index, log-loss, Brier).
- >= 5 instruments represented in test blocks.
- >= 3 non-overlapping 30-day test blocks.
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >= 2000.
- Recompute and eval point estimates agree.

**Output location**: update `research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.json` + `.md` and the recompute `.json` with valid bootstrap CI, Holm-adjusted p-values, and the gate verdict (PASS/FAIL).

**DO NOT**: re-run terminal campaigns; threshold-shop; relabel exploratory as confirmatory; reopen the sealed holdout (2026-05..2026-10); build a risk overlay; reduce bootstrap reps below 2000; or create new campaigns that require sealed-holdout data.

---

## BOTTLENECK REMOVAL (done this session)

1. **Competing handoffs eliminated**: `HANDOFF_20261205T182029Z.md` (factually WRONG — claimed "recompute script ready / no code gaps", which would have sent the next agent to run broken scripts) and `HANDOFF_20261205T211300Z.md` (accurate but redundant) were moved to `handoff_archive/`. `AGENT_HANDOFF.md` is now the single durable handoff.
2. **No trigger wait**: `trigger_check_20261205T094534Z.json` confirms `trigger_active:false` and `heavy_work_executed:true`. This campaign runs on frozen dev data; no external trigger is required or permitted.
3. **No data gaps**: all dev-month parquet files (2025-06..2026-04) present and SHA256-verified.
4. **Defects localized**: exact file:line targets above; the heavy work is the >= 2000-rep block bootstrap and must not be skipped.
5. **Known state-hygiene note (secondary)**: `research_state/` currently holds ~657 entries (97 `session_*` dirs) versus the noted soft cap of 500. This does not block the campaign but should be pruned (archive stale non-session artifacts) when convenient — do NOT delete the active `session_20261205T094534Z/` artifacts.

---

## IF RECOMPUTE/EVAL FAILS
- Re-read `research_state/session_20261205T094534Z/trigger_check_20261205T094534Z.json`; if `heavy_work_executed:false`, the session was blocked — report the error and re-run.
- Verify the `MAX_LOADED_MONTH` guard (recompute asserts <= "2026-04" before any target computation — SEALED holdout protection).
- Verify `MIN_INSTRUMENTS=5`, `MIN_TEST_BLOCKS=3`, `PURGE_HOURS=48` are enforced in `split_blocks()` / `split_walk_forward()`.
- If the bootstrap is slow: the pre-registration mandates >= 2000 reps — do NOT reduce. Optimize (vectorize/parallelize) only.

---

## CONTEXT FOR FUTURE SESSIONS
- **Repo-name priority**: liquidation risk first. GAP-TRACKA-03 is the only active rank-0 liquidation-risk campaign on the frozen dev panel.
- **Structural closure is final**: do not reopen without one of the 4 registered triggers in `fclr_final_structural_closure_20261201T150911.json:707-712` (GATE4_BRANCH_1, NEW_OBSERVED_LIQUIDATION_SOURCE, HL_LABEL_EXTENSION, EXPANSION_ROBUSTNESS_REDO). None are satisfied; they require external/human action.
- **Evidence chain**: every session produces `*_recompute_*.json` (independent stdlib path) + `*_eval_*.json` (full inference) + `*_evidence_audit_*.json` (leakage/admissibility). Maintain this pattern.
- **Current signal is promising but unproven**: eval C2 C-index 0.570 vs B1 0.535 (+6.52%, exceeds the 2% floor) while log-loss is worse for C2. The >= 2000-rep bootstrap CI is the decisive scientific test.

---

**Next agent: fix the two scripts per the defect list, run both commands, and produce the evaluation JSON/MD with a valid bootstrap CI (>= 2000 reps), Holm-adjusted p-values, and the gate verdict. Verify recompute and eval agree. Report PASS/FAIL with CI, materiality, and Holm p-values. Do not defer. Do not wait for triggers. The data is frozen, the protocol is frozen, the defects are known and fixable — the only remaining work is the heavy bootstrap.**

**Timestamp**: 2026-12-05T21:18:30Z
**Session**: `session_20261205T094534Z`