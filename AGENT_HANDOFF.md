# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T12:42:00Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. Root-level duplicate handoffs
> `AGENT_HANDOFF_NEXT_SESSION.md` and `AGENT_HANDOFF_20261206T115341Z.md` were
> archived (2026-12-06T12:36:23Z) as `handoff_archive/AGENT_HANDOFF_NEXT_SESSION_20261206T115651Z.archived.md`
> and `handoff_archive/AGENT_HANDOFF_20261206T115341Z.archived.md` because they
> conflicted with this file (claimed program COMPLETE/EXHAUSTED) and created a
> conflicting-direction bottleneck.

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

## ⚠ STATUS — CAMPAIGN NOT DONE; RECONCILIATION PENDING; VERDICT PENDING

Both 2000-rep block bootstraps have completed, but the campaign is **NOT terminal**.
The C-index CIs are numerically identical [+0.71%, +2.76%] (exclude zero), yet the
absolute **point estimates diverge**:

- **Eval** (full inference, sign-fixed MLE via monkeypatch, 2000-rep bootstrap, gate PASS,
  verdict INCONCLUSIVE pending reconciliation):
  - B1 C-index 0.627062, C2 C-index 0.661896, diff +0.03483 (**+5.56%**, clears 2% floor)
  - B1 log-loss 0.22525, C2 log-loss 0.34313, diff +0.11788 (C2 WORSE calibration)
  - B1 Brier 0.05621, C2 Brier 0.06089, diff +0.00468 (C2 WORSE)
- **Recompute** (independent stdlib/numpy; `generated_at` 2026-12-05T09:45:34Z, i.e.
  **BEFORE** the sign fix at 2026-12-06T01:18Z — possibly stale/pre-sign-fix):
  - B1 C-index 0.624626, C2 C-index 0.643089, diff +0.01846 (**+2.95%**, clears floor)
  - B1 log-loss 0.23167, C2 log-loss 0.25513, diff +0.02346 (C2 WORSE)
  - B1 Brier 0.05919, C2 Brier 0.05991, diff +0.00072 (C2 WORSE)

**Raw eval-vs-recompute diff_cindex gap: +0.016371.** The acceptance condition
"recompute and eval point estimates agree within tolerance" is **NOT satisfied**.
`all_checks_match: true` refers to bootstrap CI identity, **not** point-estimate
agreement. Relative gains straddle the 2% floor (recompute +2.95% vs eval +5.56%),
so the terminal verdict cannot be issued until reconciled.

**Artifact-state warnings (do not trust blindly):**
- `fclr_gapt03_recompute_pointest_reconciliation_20261205T094534Z.json` records a
  *sign-fixed but never re-run* recompute at +1.94% (BELOW floor, bootstrap skipped,
  ~19s). The recompute JSON (+2.95%) was generated before the sign fix and may be
  stale. **Re-run the sign-fixed recompute before trusting any recompute number.**
- `fclr_gapt03_l2_diagnostic_20261206T114550Z.json` results show l2=1e-6 and l2=1e-8
  are **IDENTICAL** (both reproduce the eval headline, gap 0.000000) → L2 makes zero
  difference **within the eval pipeline** and is ruled out as the gap cause. The
  diagnostic JSON's `conclusion` field ("L2 is the prime suspect and alignment closes
  the gap") is STALE and contradicts its own results — disregard it.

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

Both panels match exactly: 1,671,494 rows, 336 coins,
event_rate 0.06067506075403202, so the row set is unified. L2 is ruled out. Remaining
diagnosis leads, in priority order:

1. **Standardization ddof / scaling path.** Recompute uses numpy `np.std(..., ddof=1)`
   (`recompute.py:347`); eval uses pandas `.std()` (ddof=1) (`eval.py:234`). Verify
   numerically that recompute's standardized test features equal eval's on identical
   rows; a scaling difference shifts coefficients and C-index.
2. **Time-dependent C-index tie/censoring handling.** Eval `c_index_event` vs recompute
   `cindex_np`. Verify identical tie=0.5 and at-risk-set (`tj >= ti`) semantics. Run
   recompute's test predictions through eval's `c_index_event` (and vice versa) to
   isolate whether C-index, not coefficients, is the diverging component.
3. **Fold split / 48h purge boundary.** Eval `split_walk_forward` (recorded
   `design.blocks` in eval JSON) vs recompute `split_blocks`. Verify `test_start`/
   `test_end` match exactly and train/test masks are identical per fold.
4. **Target `y_next_liq` construction.** Eval:
   `panel["liq_count"].fillna(0).gt(0).astype(int)` (`eval.py:151`); recompute
   `build_panel()` `y` construction — compare `build_panel()` vs `prepare_panel()`.
   Notional weighting / coin-id `-PERP` normalization matches on both
   (`eval.py:102`, `recompute.py:122`).
5. **Eligible-row / dropna.** Post-dropna panel is 1,671,494 rows / 336 coins /
   event_rate 0.06067506075403202, matching eval exactly. Verify eval's
   `prepare_panel()` `dropna(...)` (`eval.py:157-158`) yields the identical row set.

## INITIAL TASK MESSAGE FOR THE NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T12:42:00Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done.
> Both implementations have valid 2000-rep bootstraps with IDENTICAL C-index CIs
> [+0.71%, +2.76%] that exclude zero. The recompute relative gain is +2.95% (ABOVE
> the 2% floor) vs eval +5.56%. The absolute point estimates differ (B1: 0.6246 vs
> 0.6271; C2: 0.6431 vs 0.6619; raw gap +0.016371). Your job is to (1) RESOLVE the
> eval-vs-recompute absolute point-estimate discrepancy to a declared tolerance,
> (2) if reconciliation changes the sample/estimates, re-run the sign-fixed
> recompute 2000-rep bootstrap ONCE on the reconciled sample, then (3) ISSUE THE
> HONEST TERMINAL VERDICT. Do NOT reduce reps below 2000, do NOT skip the bootstrap,
> do NOT revert the sign fix, do NOT re-introduce ridge >1e-6, do NOT reopen the sealed
> holdout (2026-05..2026-10), do NOT threshold-shop, and do NOT create a new campaign
> to avoid this. Re-read this mandate if tempted to stop early.

### STATUS: NOT DONE — RECONCILIATION NEEDED — VERDICT PENDING — L2 RULED OUT

## NEXT ACTIONS (in order)

1. **WORK THE REMAINING DIAGNOSIS LEADS** (standardization → C-index → fold → target)
   to isolate the exact definitional/sample difference between eval and recompute.
   Use the diagnostic artifact pattern: import the eval module, monkeypatch one
   component at a time, compare point estimates to eval headline
   (B1 0.627062 / C2 0.661896 / diff +0.034834) and recompute headline
   (B1 0.624626 / C2 0.643089 / diff +0.018463). Do NOT re-run
   `fclr_gapt03_eval_*.py` directly (sign bug at line 214).

2. **FIRST RE-RUN THE SIGN-FIXED RECOMPUTE** (`fclr_gapt03_recompute_20261205T094534Z.py`)
   on the frozen dev panel, since its JSON was generated before the sign fix and may
   be stale. Confirm it converges (≤10 iterations) and record fresh point estimates.

3. **RESOLVE the discrepancy to a declared tolerance.** Make the independent recompute
   match the frozen prereg estimand
   (`fclr_gapt03_prereg_20261205T094534Z.md`), or document the exact definitional
   difference and which implementation is authoritative. Record a NEW dated
   `_unified_` reconciliation artifact (supersede the UNRESOLVED one at
   `fclr_gapt03_recompute_pointest_reconciliation_20261205T094534Z.json`; do not
   overwrite it).

4. **If reconciliation changes the sample/estimates, re-run the fixed recompute
   2000-rep bootstrap ONCE on the reconciled sample** (persistent bg; the JSON
   `generated_at` is hardcoded and will not update, so judge freshness by
   `results`/`bootstrap` content):
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
     python3 research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py
   ```
   Do NOT reduce reps below 2000. Do NOT change the estimator beyond the validated sign fix.

5. **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + handoff:
   - **PASS** only if the independent recompute reproduces the headline within a declared
     numerical tolerance (|Δrel| < 0.5%) AND the >=2% materiality floor is robust (CI
     excludes zero in the improving direction) AND Holm passes AND >=5 instruments /
     >=3 blocks / no leakage.
   - Otherwise **NOT_SUPPORTED** or **INCONCLUSIVE** (if the two implementations straddle
     the 2% floor after reconciliation). Report the calibration degradation (C2 log-loss/Brier
     worse) explicitly.

**Verification (once reconciled + any rerun):**
```bash
python3 -c "
import json
e = json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.json'))
r = json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json'))
print('eval   diff_cindex', round(e['results']['diff_cindex'],6), 'rel%', round(e['results']['rel_cindex_pct'],3))
print('recomp diff_cindex', round(r['results']['diff_cindex'],6), 'rel%', round(100*r['results']['diff_cindex']/r['results']['b1_cindex'],3))
print('recomp has bootstrap:', 'bootstrap' in r and r['bootstrap'] is not None)
print('eval verdict:', e['gate']['verdict'])
"
```

**Acceptance gate (frozen pre-registration — ALL must pass):**
- 95% CI for paired C2-B1 difference excludes zero in the improving direction.
- Relative improvement >=2% on >=1 metric.
- Holm-adjusted p passes across (C-index, log-loss, Brier).
- >=5 instruments (336 post-unification) and >=3 non-overlapping 30-day blocks (10).
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >=2000.
- **Recompute and eval point estimates agree within tolerance (CURRENTLY NOT SATISFIED:
  recompute +2.95% vs eval +5.56%; absolute B1/C2 differ — must reconcile).**

**DO NOT**: re-run terminal campaigns; threshold-shop; relabel exploratory as confirmatory;
reopen the sealed holdout (2026-05..2026-10); build a risk overlay; reduce bootstrap reps
below 2000; revert the sign fix; run the eval script directly (sign bug at line 214); or
create new campaigns that need sealed-holdout data.

---

## BOTTLENECK REMOVAL (so progress continues)

| Bottleneck | Removal |
|---|---|
| `fclr_gapt03_eval_*.py` line 214 still has the sign bug (`hess=-(XᵀWX)` → descends) | Never run eval directly. Always use the resume runner (`fclr_gapt03_bootstrap_resume_*.py`) which monkeypatches the correct sign, or use the fixed recompute (`fit_logistic_np`, `hess=+(XᵀWX)`). |
| Recompute JSON may be stale (pre-sign-fix, ~19s, bootstrap skipped) | Re-run `fclr_gapt03_recompute_20261205T094534Z.py` first (Action 2) before trusting any recompute number. |
| Reconciliation artifact is UNRESOLVED; duplicate/archived handoffs claimed COMPLETE | Ignore archived handoffs. Record a NEW dated `_unified_` reconciliation artifact; do not overwrite the UNRESOLVED one. |
| No terminal verdict | Issue verdict only after Action 3-5 complete; do not declare COMPLETE early. |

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
  `*_recompute_pointest_reconciliation_*.json` (eval-vs-recompute) + `*_l2_diagnostic_*.json`
  (L2 ruled out). Maintain this pattern; add a dated `_unified_` reconciliation artifact
  when the sample is unified.
- **Signal (corrected, RECONCILIATION NEEDED)**: Both have IDENTICAL bootstrap C-index
  CI [+0.71%, +2.76%] excluding zero. Recompute relative gain +2.95% (clears 2% floor),
  eval +5.56%. C2 is WORSE on log-loss and Brier in BOTH (calibration degradation).
  L2 ruled out; standardization/C-index/fold/target remain. The point-estimate
  discrepancy is the only remaining blocker to the terminal verdict.
- **State hygiene (secondary)**: `research_state/` has ~657 entries (97 `session_*`
  dirs) vs soft cap 500 — prune stale non-session artifacts (many superseded
  `tracka_fwd_vol_panel_*.parquet` / `tracka_vol_fullhist_panel_*.parquet`) when
  convenient; do NOT delete active `session_20261205T094534Z/` artifacts, the
  data_cache, or the bootstrap checkpoint.

---

**Next agent: The only remaining heavy work is to isolate the recompute-vs-eval
component difference (standardization → C-index → fold → target), reconcile to a
declared tolerance, re-run the sign-fixed recompute + 2000-rep bootstrap if the sample
changes, and issue the honest terminal verdict (PASS / NOT_SUPPORTED / INCONCLUSIVE)
reporting CI, materiality, Holm p, and the C2 calibration degradation. Do not defer, do
not reduce reps, do not revert the sign fix, do not run the eval directly, do not reopen
the holdout. The data and protocol are frozen — finishing the reconciliation is the only
remaining heavy work.**

**Timestamp**: 2026-12-06T12:42:00Z
**Session**: `session_20261205T094534Z` (eval bootstrap DONE 2000/2000 gate PASS;
recompute bootstrap DONE 2000/2000 +2.95% gain but possibly pre-sign-fix stale;
C-index CIs IDENTICAL; point-estimate reconciliation NEEDED; verdict PENDING; L2
RULED OUT; remaining leads: standardization → C-index → fold → target)

(End of file)
