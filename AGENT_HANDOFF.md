# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T03:10:42Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. The prior snapshot is preserved at
> `handoff_archive/AGENT_HANDOFF_20261206T030823Z.md`.

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: the core estimand is **liquidation risk** (discrete-time
next-hour liquidation hazard), NOT volatility (QLIKE) and NOT forward-vol CV.
**Program Status**: CLOSED_TERMINAL (2026-12-01T15:09:11Z) EXCEPT the rank-0
liquidation-risk campaign **FCLR-GAP-TRACKA-03** (the only active work).
**Rank-0 Campaign**: `FCLR-GAP-TRACKA-03-20261203T150907Z` — discrete-time
liquidation hazard on the frozen dev panel 2025-06..2026-04 (SEALED holdout
2026-05..2026-10 is never loaded).
**Session dir**: `research_state/session_20261205T094534Z/`
**Active FCLR processes**: NONE. The prior background bootstrap process
(pid 6942, `bgp_24951e9cb001S30W3VKkymYTLh`) is DEAD — no bootstrap field was
written to the recompute JSON. The bottleneck is NOT cleared; it must be
re-started by the next session.

## WHAT CHANGED SINCE THE PREVIOUS HANDOFF (2026-12-06T03:08:23Z)

1. **Background bootstrap process CONFIRMED DEAD** — no process is running; the
   recompute JSON at `research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json`
   has NO `bootstrap` field and still contains STALE pre-unification results
   (341 coins, C2 C-index 0.516 vs B1 0.539, diff -4.4%).

2. **Recompute script HAS the sample-unification fix** (lines 515-525:
   global dropna before block split) and the corrected logistic sign
   (`beta + solve(+(XᵀWX), grad)`). The script is correct; the JSON on disk is stale.

3. **Eval script STILL has the sign bug** (line 214: `hess=-(XᵀWX)`) — its PASS
   verdict (+5.56% C-index) is an artifact of the bug and 100-iteration cap.
   NEVER run the eval script directly.

4. **Critical discrepancy**: The prior handoff claimed point estimates on the
   unified sample were B1 0.625 / C2 0.643 (+2.96%), but the ACTUAL recompute
   JSON shows 341 coins (pre-dropna) with C2 WORSE than B1 (-4.4%). The fix is
   in the script but the JSON was never regenerated. The next session MUST run
   the fixed recompute script to produce the true unified-sample point estimates
   AND the 2000-rep bootstrap.

## ⚠ CRITICAL SCIENTIFIC FINDING (still governs all work) — READ FIRST

**The frozen `fit_logistic` has a SIGN BUG and never computed the logistic MLE.**
It used `beta_new = beta + solve(hess, grad)` with `hess = -(XᵀWX)`. The correct
maximization update is `beta - H⁻¹g` with `H = +XᵀWX` (positive definite), so the
frozen code **descends** the log-likelihood. Consequences (all verified empirically):

- Coefficients **diverge**; predictions **oscillate** with iteration count; log-loss
  even *rises* to 3.19. The old "100-iteration / C2 0.5700" result was a pure artifact
  of the 100-cap and is **invalid** (archived as `*.signbug_archive` / `*.stale_archive`).
- **Corrected estimator** (`beta + solve(+(XᵀWX), grad)`, tiny L2) **converges in
  ≤10 iterations** to a valid, calibrated MLE.
- **The eval script's OWN `fit_logistic` (line 214) STILL has the sign bug**
  (`hess=-(XᵀWX)`). Only the resume runner monkeypatches the correct sign. **Never run
  `fclr_gapt03_eval_20261205T094534Z.py` directly** — use the resume runner or the fixed recompute.

---

## INITIAL TASK MESSAGE FOR THE NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T03:10:42Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done.
> The eval says PASS (PROVISIONAL) but the independent recompute JSON on disk is STALE
> (pre-unification, 341 coins, C2 worse than B1). The fixed recompute script exists
> but has NOT been run to produce the unified-sample point estimates + bootstrap.
> Your job is to RUN the fixed recompute script, AWAIT the 2000-rep bootstrap, then
> ISSUE THE HONEST TERMINAL VERDICT. Do NOT declare the campaign terminal on the eval
> PASS alone. Do NOT reduce reps below 2000, do NOT skip the bootstrap, do NOT revert
> the sign fix, do NOT re-introduce ridge >1e-6, do NOT reopen the sealed holdout
> (2026-05..2026-10), do NOT threshold-shop, and do NOT create a new campaign to
> avoid this. Re-read this mandate if tempted to stop early.

### STATUS: RECOMPUTE SCRIPT FIXED — JSON STALE — BOOTSTRAP NOT RUN — VERDICT PENDING

The sample-unification fix (global dropna before block split) and the logistic sign
fix are BOTH in `fclr_gapt03_recompute_20261205T094534Z.py` (lines 515-525 and
the `fit_logistic` function). **But the JSON on disk is stale** — it still shows
341 coins (pre-dropna) with C2 C-index 0.516 vs B1 0.539 (diff -4.4%).

The eval script (sign-bugged) shows: 336 coins, B1 C-index 0.627, C2 C-index 0.662,
diff +5.56% (PASS, PROVISIONAL). The eval bootstrap completed 2000/2000 reps.

**The independent recompute MUST be re-run from the fixed script to produce:**
1. Unified-sample point estimates (expected ~336 coins, matching eval panel size)
2. 2000-rep block bootstrap CIs for (C2-B1) on C-index, log-loss, Brier

### NEXT ACTIONS (in order)

1. **RUN the fixed recompute script** to regenerate point estimates + bootstrap:
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   python3 research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py
   ```
   This will take ~10-20 minutes (2000 bootstrap reps). The script writes the
   updated JSON with `bootstrap` field to the same path.

2. **VERIFY the new recompute JSON** has the unified sample and bootstrap:
   ```bash
   python3 -c "
   import json
   r = json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json'))
   e = json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.json'))
   print('Recompute panel:', r['panel']['n_rows'], 'rows,', r['panel']['n_coins'], 'coins')
   print('Eval panel:', e['panel']['n_rows'], 'rows,', e['panel']['n_coins'], 'coins')
   print('Recompute diff_cindex:', round(r['results']['diff_cindex'],6), 'rel%', round(100*r['results']['diff_cindex']/r['results']['b1_cindex'],3))
   print('Eval diff_cindex:', round(e['results']['diff_cindex'],6), 'rel%', round(e['results']['rel_cindex_pct'],3))
   print('Recompute has bootstrap:', 'bootstrap' in r and r['bootstrap'] is not None)
   print('Eval verdict:', e['gate']['verdict'])
   "
   ```

3. **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + handoff:
   - **PASS** only if the independent recompute reproduces the headline within a
     declared numerical tolerance (|Δrel| < 0.5%) AND the >=2% materiality floor is
     robust (CI excludes zero in the improving direction) AND Holm passes AND
     >=5 instruments / >=3 blocks / no leakage.
   - Otherwise **NOT_SUPPORTED** or **INCONCLUSIVE** (if the two implementations
     straddle the 2% floor). Report the calibration degradation (C2 log-loss/Brier
     worse) explicitly.
   - Record a new dated `_unified_` reconciliation artifact (supersede the
     UNRESOLVED one; do not overwrite it).

**Acceptance gate (frozen pre-registration — ALL must pass):**
- 95% CI for paired C2-B1 difference excludes zero in the improving direction.
- Relative improvement >=2% on >=1 metric.
- Holm-adjusted p passes across (C-index, log-loss, Brier).
- >=5 instruments (336 post-unification) and >=3 non-overlapping 30-day blocks (10).
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >=2000.
- **Recompute and eval point estimates agree within tolerance (CURRENTLY UNKNOWN —
  must run fixed recompute script first).**

**DO NOT**: re-run terminal campaigns; threshold-shop; relabel exploratory as
confirmatory; reopen the sealed holdout (2026-05..2026-10); build a risk overlay;
reduce bootstrap reps below 2000; revert the sign fix; run the eval script directly
(sign bug at line 214); or create new campaigns that need sealed-holdout data.

---

## CONTEXT FOR FUTURE SESSIONS

- **Repo-name priority**: liquidation risk first. GAP-TRACKA-03 is the only active
  rank-0 liquidation-risk campaign on the frozen dev panel.
- **Structural closure is final**: do not reopen without one of the 4 registered
  triggers in `fclr_final_structural_closure_20261201T150911.json:707-712`
  (GATE4_BRANCH_1, NEW_OBSERVED_LIQUIDATION_SOURCE, HL_LABEL_EXTENSION,
  EXPANSION_ROBUSTNESS_REDO). None satisfied; they require external/human action.
- **Evidence chain**: `*_recompute_*.json` (independent stdlib) + `*_eval_*.json`
  (full inference) + `*_evidence_audit_*.json` (leakage/admissibility) +
  `*_recompute_pointest_reconciliation_*.json` (eval-vs-recompute). Maintain this
  pattern; add a dated `_unified_` reconciliation artifact when the sample is unified.
- **Signal (corrected, UNREPRODUCED)**: eval C2 C-index 0.662 vs B1 0.627 (+5.56%)
  but C2 log-loss 0.343 vs B1 0.225 (worse calibration); recompute JSON is STALE
  (pre-unification, shows C2 WORSE). The fixed recompute script must be run to
  resolve the true unified-sample result.
- **State hygiene (secondary)**: `research_state/` has ~657 entries (97 `session_*`
  dirs) vs soft cap 500 — prune stale non-session artifacts (many superseded
  `tracka_fwd_vol_panel_*.parquet` / `tracka_vol_fullhist_panel_*.parquet`) when
  convenient; do NOT delete active `session_20261205T094534Z/` artifacts, the
  data_cache, or the bootstrap checkpoint.

---

**Next agent: the fixed recompute script exists with sample-unification + sign fix,
but the JSON on disk is STALE (pre-unification, 341 coins, C2 worse than B1). The
background bootstrap process is DEAD. You MUST run the fixed recompute script to
produce unified-sample point estimates + 2000-rep bootstrap, then ISSUE THE HONEST
VERDICT (PASS only if reproduced within tolerance and materiality robust; else
NOT_SUPPORTED/INCONCLUSIVE). Report CI, materiality, Holm p, and the calibration
degradation. Do not defer, do not reduce reps, do not revert the sign fix, do not
run the eval directly, do not reopen the holdout. The data and protocol are frozen
— finishing the reconciliation is the only remaining heavy work.**

**Timestamp**: 2026-12-06T03:10:42Z
**Session**: `session_20261205T094534Z` (eval bootstrap DONE 2000/2000 PASS PROVISIONAL;
recompute script FIXED with sample-unification + sign fix; JSON STALE — must rerun
script to produce unified-sample results + 2000-rep bootstrap; verdict PENDING)