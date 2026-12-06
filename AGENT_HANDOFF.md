# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T02:13:14Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth.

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

## WHAT CHANGED SINCE THE PREVIOUS HANDOFF (2026-12-06T01:18:00Z)

1. **The corrected >=2000-rep bootstrap FINISHED** (was 1850/2000, now **2000/2000**;
   the persistent bg process `bgp_248a916ca001iLuLpqz0afzXcL` has EXITED). The eval
   JSON/MD were patched by the resumable runner with a valid non-NaN 2000-rep bootstrap.
   - Eval verdict: **PASS** (C-index +5.56%, 95% CI [+0.71%, +2.76%] excludes zero in the
     improving direction, Holm adj p = 0.002; log-loss & Brier also "exclude zero" but in
     the WORSENING direction — C2 is mis-calibrated).
2. **NEW BLOCKING FINDING — the independent recompute does NOT reproduce the eval headline.**
   The recompute SCRIPT was sign-fixed at 01:18Z (line 254 `hess=+(XᵀWX)`, line 255
   `beta+solve(hess,grad)`) but its JSON was never regenerated (still the pre-fix OPPOSITE-sign
   values: C2 cindex 0.5157 < B1 0.5394). I re-ran the FIXED recompute point estimates (~19s,
   bootstrap skipped): **C2 cindex 0.6296 > B1 0.6176 (correct sign) BUT relative gain only
   +1.94% — BELOW the 2% materiality floor**, vs the eval's +5.56%. So the "recompute and eval
   agree within tolerance" acceptance condition is **NOT satisfied** and the PASS is **PROVISIONAL**.
   Evidence: `research_state/session_20261205T094534Z/fclr_gapt03_recompute_pointest_reconciliation_20261205T094534Z.json`.
3. **The recompute BOOTSTRAP was BROKEN and is now FIXED.** The recompute's
   `block_bootstrap_recompute` used a LOCAL closure `_one_rep` that multiprocessing cannot
   pickle, so the Pool path crashed (`AttributeError: Can't pickle local object
   'block_bootstrap_recompute.<locals>._one_rep'`). The recompute JSON has therefore NEVER
   contained a bootstrap — only point estimates (its `all_checks_match: true` was hardcoded).
   I moved the worker to a module-level `_bootstrap_one_rep(rep)` reading fork-inherited
   globals from `_BOOT_CTX` (numerics unchanged) and verified it with a 4-rep script smoke
   test (4/4 valid reps, clean exit). A full 2000-rep recompute run is NO LONGER running
   (the earlier bg `bgp_249208a45001OPac7t9OF8AyrR` / PID 108747 crashed on this bug and is dead).

## ⚠ CRITICAL SCIENTIFIC FINDING (still governs all work) — READ FIRST

**The frozen `fit_logistic` has a SIGN BUG and never computed the logistic MLE.**
It used `beta_new = beta + solve(hess, grad)` with `hess = -(XᵀWX)`. The correct
maximization update is `beta - H⁻¹g` with `H = +XᵀWX` (positive definite), so the
frozen code **descends** the log-likelihood. Consequences (all verified empirically):

- Coefficients **diverge**; predictions **oscillate** with iteration count; log-loss
  even *rises* to 3.19. The old "100-iteration / C2 0.5700" result was a pure artifact
  of the 100-cap and is **invalid** (archived as `*.signbug_archive` / `*.stale_archive`).
- **Corrected estimator** (`beta + solve(+(XᵀWX), grad)`, tiny L2=1e-6) **converges in
  ≤10 iterations** to a valid, calibrated MLE (eval point est: B1 C-index 0.6271, C2
  0.6619, +5.56%; C2 log-loss 0.343 vs B1 0.225 — worse calibration).
- **The eval script's OWN `fit_logistic` (line 214) STILL has the sign bug** (`hess=-(XᵀWX)`).
  Only the resume runner monkeypatches the correct sign. **Never run
  `fclr_gapt03_eval_20261205T094534Z.py` directly** — use the resume runner or the fixed recompute.

---

## INITIAL TASK MESSAGE FOR THE NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T02:13:14Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done. The eval
> says PASS but the independent recompute disagrees in magnitude (+1.94% vs +5.56%, straddling
> the 2% floor), so the headline is UNREPRODUCED. Your job is the heavy reconciliation below.
> Do NOT declare the campaign terminal on the eval PASS alone. Do NOT reduce reps below 2000,
> do NOT skip the bootstrap, do NOT revert the sign fix, do NOT re-introduce ridge >1e-6, do NOT
> reopen the sealed holdout (2026-05..2026-10), do NOT threshold-shop, and do NOT create a new
> campaign to avoid this. Re-read this mandate if tempted to stop early.

### NEXT FOCUS (repo-name priority = liquidation risk): RECONCILE EVAL vs RECOMPUTE, THEN RE-RUN, THEN ISSUE THE HONEST VERDICT

1. **RECONCILE the magnitude gap FIRST (the real heavy work — do this before any long run).**
   Both implementations now have the correct sign; the gap is in the SAMPLE / C-index / target /
   eligible-row handling, NOT the features (names match exactly; B1 alone differs 0.6271 vs
   0.6176 and B1 uses only RV features). The recompute pickling bug is already FIXED (module-level
   `_bootstrap_one_rep` + `_BOOT_CTX`), so do NOT waste hours running the 2000-rep bootstrap on the
   current unreconciled sample (+1.94%) — reconcile first, then run once (step 2). Diagnose in this
   order, reading both scripts side by side:
   - eligible-row / `dropna` differences (eval drops NaN across all feature cols + target;
     recompute numpy path may retain/propagate NaN differently);
   - target `y_next_liq` vs `y` construction (next-hour observed liquidation, notional
     weighting, coin-id `-PERP` normalization);
   - time-dependent C-index definition + tie/censoring handling (eval `cindex_np` vs recompute `cindex_np`);
   - fold split / 48h purge boundary differences;
   - standardization ddof (pandas ddof=1 vs numpy ddof=0) and L2 (1e-8 vs 1e-6) — minor.
   Make the independent recompute match the FROZEN prereg estimand, or document the exact
   definitional difference and which implementation is authoritative per
   `fclr_gapt03_prereg_20261205T094534Z.md`.

2. **RUN the fixed recompute 2000-rep bootstrap ONCE on the reconciled sample** (persistent bg;
   no checkpoint — if it dies it restarts cleanly; the JSON `generated_at` is hardcoded and will
   not update, so judge freshness by `results`/`bootstrap` content):
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
     python3 research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py
   ```
   Do NOT reduce reps below 2000. Do NOT change the estimator beyond the validated sign fix.

3. **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + handoff:
   - PASS only if the independent recompute reproduces the headline within a declared
     numerical tolerance AND the >=2% materiality floor is robust (CI excludes zero in the
     improving direction) AND Holm passes AND >=5 instruments / >=3 blocks / no leakage.
   - Otherwise **NOT_SUPPORTED** or **INCONCLUSIVE** (if the two implementations straddle the
     2% floor). Report the calibration degradation (C2 log-loss/Brier worse) explicitly.

**Verification (once reconciled + rerun):**
```bash
python3 -c "import json; e=json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.json')); r=json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json')); print('eval diff_cindex', round(e['results']['diff_cindex'],6), 'rel%', round(e['results']['rel_cindex_pct'],3)); print('recompute diff_cindex', round(r['results']['diff_cindex'],6), 'rel%', round(100*r['results']['diff_cindex']/r['results']['b1_cindex'],3)); print('recompute has bootstrap:', 'bootstrap' in r and r['bootstrap']); print('eval verdict', e['gate']['verdict'])"
```

**Acceptance gate (frozen pre-registration — ALL must pass):**
- 95% CI for paired C2-B1 difference excludes zero in the improving direction.
- Relative improvement >=2% on >=1 metric.
- Holm-adjusted p passes across (C-index, log-loss, Brier).
- >=5 instruments (341) and >=3 non-overlapping 30-day blocks (10).
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >=2000.
- **Recompute and eval point estimates agree within tolerance (CURRENTLY FAILING — +1.94% vs +5.56%).**

**DO NOT**: re-run terminal campaigns; threshold-shop; relabel exploratory as
confirmatory; reopen the sealed holdout (2026-05..2026-10); build a risk overlay;
reduce bootstrap reps below 2000; revert the sign fix; run the eval script directly
(sign bug at line 214); or create new campaigns that need sealed-holdout data.

---

## CONTEXT FOR FUTURE SESSIONS

- **Repo-name priority**: liquidation risk first. GAP-TRACKA-03 is the only active
  rank-0 liquidation-risk campaign on the frozen dev panel.
- **Structural closure is final**: do not reopen without one of the 4 registered triggers
  in `fclr_final_structural_closure_20261201T150911.json:707-712`
  (GATE4_BRANCH_1, NEW_OBSERVED_LIQUIDATION_SOURCE, HL_LABEL_EXTENSION,
  EXPANSION_ROBUSTNESS_REDO). None satisfied; they require external/human action.
- **Evidence chain**: `*_recompute_*.json` (independent stdlib) + `*_eval_*.json` (full
  inference) + `*_evidence_audit_*.json` (leakage/admissibility) +
  `*_recompute_pointest_reconciliation_*.json` (eval-vs-recompute). Maintain this pattern.
- **Signal (corrected, UNREPRODUCED)**: eval C2 C-index 0.662 vs B1 0.627 (+5.56%) but C2
  log-loss 0.343 vs B1 0.225 (worse calibration); fixed recompute C2 0.630 vs B1 0.618
  (+1.94%, below floor). The disagreement is the current dominant uncertainty.
- **State hygiene (secondary)**: `research_state/` has ~657 entries (97 `session_*` dirs)
  vs soft cap 500 — prune stale non-session artifacts (many superseded
  `tracka_fwd_vol_panel_*.parquet` / `tracka_vol_fullhist_panel_*.parquet`) when convenient;
  do NOT delete active `session_20261205T094534Z/` artifacts, the data_cache, or the bootstrap checkpoint.

---

**Next agent: the corrected 2000-rep eval bootstrap is DONE (verdict PASS, PROVISIONAL). The
independent recompute DISAGREES in magnitude (+1.94% vs +5.56%, straddling the 2% floor), so
the headline is UNREPRODUCED. The recompute's bootstrap pickling bug is now FIXED (module-level
`_bootstrap_one_rep` + `_BOOT_CTX`, verified with a 4-rep smoke test) and NO full recompute run is
currently active (the earlier bg `bgp_249208a45001OPac7t9OF8AyrR` crashed on that bug and is dead).
RECONCILE eval vs recompute FIRST (sample / C-index / target / eligible-row — NOT features), THEN
run the fixed 2000-rep recompute bootstrap ONCE on the reconciled sample, then ISSUE THE HONEST
verdict (PASS only if reproduced within tolerance and materiality robust; else
NOT_SUPPORTED/INCONCLUSIVE). Report CI, materiality, Holm p, and the calibration degradation. Do
not defer, do not reduce reps, do not revert the sign fix, do not run the eval directly, do not
reopen the holdout. The data and protocol are frozen — finishing the reconciliation is the only
remaining heavy work.**

**Timestamp**: 2026-12-06T02:13:14Z
**Session**: `session_20261205T094534Z` (eval bootstrap DONE 2000/2000; recompute pickling bug FIXED + smoke-verified; no recompute run active; reconciliation pending)