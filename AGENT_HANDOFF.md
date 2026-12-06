# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T03:08:23Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. The prior snapshot is preserved at
> `handoff_archive/AGENT_HANDOFF_20261206T022021Z.md`.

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
**Active FCLR processes**: recompute 2000-rep bootstrap RE-STARTED RUNNING in
background (process `bgp_2495483b0001nl7Ef1TTk0fdRs`, pid 10050). The prior
process `bgp_24951e9cb001S30W3VKkymYTLh` (pid 6942) died during the bootstrap
without writing the `bootstrap` field to the recompute JSON — that bottleneck is
cleared by this restart. Nothing else is blocked on a dead job.

## WHAT CHANGED SINCE THE PREVIOUS HANDOFF (2026-12-06T02:54:44Z)

1. **UNIFY SAMPLE code fix APPLIED to recompute script**
   (`fclr_gapt03_recompute_20261205T094534Z.py`, lines 515-525). Verified by run:
   post-dropna panel = **336 coins / 1,671,494 rows** — matches eval exactly. The
   5 all-NaN coins (`cash:CAR`, `flx:USA100`, `hyna:LIT`, `km:EUR`, `vntl:SOY`)
   drop out; block edges now computed on identical row set as eval.

2. **Point estimates re-ran on unified sample:** B1 C-index 0.624626, C2 C-index
   0.643089, diff +0.018463 (**+2.96% rel**). This is ABOVE the 2% materiality
   floor but does NOT match eval within tolerance (eval: B1 0.627062, C2 0.661896,
   diff +0.034834, +5.56% rel). Gap in diff_cindex: |0.018463 − 0.034834| = 0.0164
   — far above the 0.5% tolerance target.

3. **Residual knobs checked, no effect:** L2 changed 1e-6 → 1e-8 (matching eval's
   no-coefficient-penalty) — results IDENTICAL (L2 too small to matter). ddof
   already matching (both ddof=1). The remaining gap is NOT explained by ddof/L2;
   source of residual magnitude difference still OPEN (possible: standardization
   complete-case vs pandas skipna, block-boundary hour alignment, or numerical
   differences in Newton-Raphson vs scipy minimize).

4. **BOTTLECLEAR — bootstrap restart:** The previous 2000-rep recompute bootstrap
   process died mid-bootstrap (no `bootstrap` field written to the recompute JSON).
   The recompute script was RE-STARTED as background process
   `bgp_24951e9cb001S30W3VKkymYTLh` (pid 6942) at 2026-12-06T03:08:23Z. Point
   estimates completed first; bootstrap is the long-running portion. JSON on disk
   is still STALE (pre-unification values, no `bootstrap` key). Must await
   bootstrap completion before issuing verdict.

5. **Eval bootstrap DONE and PASS (PROVISIONAL)** — unchanged: B1 0.6271, C2
   0.6619, +5.56%, CI [+0.71%, +2.76%], Holm p = 0.002. C2 mis-calibrated
   (log-loss 0.343 vs B1 0.225; Brier 0.0609 vs 0.0562).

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

**Message timestamp (UTC): 2026-12-06T03:08:23Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done.
> The eval says PASS (PROVISIONAL) but the independent recompute disagrees in
> magnitude (+2.96% vs +5.56%, straddling the 2% floor differently), so the headline
> is UNREPRODUCED. Your job is to finish the reconciliation below. Do NOT declare the
> campaign terminal on the eval PASS alone. Do NOT reduce reps below 2000, do NOT
> skip the bootstrap, do NOT revert the sign fix, do NOT re-introduce ridge >1e-6, do
> NOT reopen the sealed holdout (2026-05..2026-10), do NOT threshold-shop, and do NOT
> create a new campaign to avoid this. Re-read this mandate if tempted to stop early.

### STATUS: UNIFY SAMPLE FIX APPLIED — BOOTSTRAP RE-STARTED & RUNNING — VERDICT PENDING

The sample-unification code fix is ALREADY applied to
`fclr_gapt03_recompute_20261205T094534Z.py` (lines 515-525). Verified: post-dropna
panel = 336 coins / 1,671,494 rows, identical to eval.

**Point estimates on unified sample:** B1 C-index 0.624626, C2 C-index 0.643089, diff
+0.018463 (**+2.96% rel**). Above the 2% floor but does NOT match eval within tolerance
(eval diff +0.034834, +5.56% rel; gap |0.018463 − 0.034834| = 0.0164). Residual knobs
checked with no effect: L2 1e-6→1e-8 (identical results), ddof already matching
(both ddof=1). Source of residual magnitude difference still OPEN.

**2000-rep recompute bootstrap is RUNNING in background** (process
`bgp_24951e9cb001S30W3VKkymYTLh`, pid 6942). Check with:
```
kilo background_process status --id bgp_24951e9cb001S30W3VKkymYTLh
kilo background_process logs --id bgp_24951e9cb001S30W3VKkymYTLh
```
When done, the recompute JSON at
`research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json`
will have a populated `bootstrap` field (2000 reps). If the process died, restart the
script `python3 research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py`.

### NEXT ACTIONS (in order)

1. **WAIT for the background bootstrap to finish.** Check status/logs as above. Do
   NOT re-start it unless it has died. When done, the recompute JSON will have a
   populated `bootstrap` field.

2. **VERIFY point estimates match eval within tolerance** (target |Δrel| < 0.5%).
   Current result: +2.96% vs +5.56% — NOT within tolerance. If still out of tolerance
   after bootstrap completes, investigate the residual source (standardization
   complete-case vs pandas skipna, block-boundary hour alignment, Newton-Raphson vs
   scipy minimize differences) but do NOT change the estimator beyond the validated
   sign fix.

3. **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + handoff:
   - PASS only if the independent recompute reproduces the headline within a declared
     numerical tolerance AND the >=2% materiality floor is robust (CI excludes zero in
     the improving direction) AND Holm passes AND >=5 instruments / >=3 blocks / no
     leakage.
   - Otherwise **NOT_SUPPORTED** or **INCONCLUSIVE** (if the two implementations
     straddle the 2% floor). Report the calibration degradation (C2 log-loss/Brier
     worse) explicitly.
   - Record a new dated `_unified_` reconciliation artifact (supersede the UNRESOLVED
     one; do not overwrite it).

**Verification (once unified + rerun):**
```bash
python3 -c "import json; e=json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.json')); r=json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json')); print('eval rows/coins', e['panel']['n_rows'], e['panel']['n_coins'], 'diff_cindex', round(e['results']['diff_cindex'],6), 'rel%', round(e['results']['rel_cindex_pct'],3)); print('recompute rows/coins', r['panel']['n_rows'], r['panel']['n_coins'], 'diff_cindex', round(r['results']['diff_cindex'],6), 'rel%', round(100*r['results']['diff_cindex']/r['results']['b1_cindex'],3)); print('recompute has bootstrap:', 'bootstrap' in r and r['bootstrap']); print('eval verdict', e['gate']['verdict'])"
```

**Acceptance gate (frozen pre-registration — ALL must pass):**
- 95% CI for paired C2-B1 difference excludes zero in the improving direction.
- Relative improvement >=2% on >=1 metric.
- Holm-adjusted p passes across (C-index, log-loss, Brier).
- >=5 instruments (336 post-unification) and >=3 non-overlapping 30-day blocks (10).
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >=2000.
- **Recompute and eval point estimates agree within tolerance (CURRENTLY FAILING —
  +2.96% vs +5.56% after sample unification; root cause identified = sample mismatch,
  FIX APPLIED but residual magnitude gap remains UNRESOLVED).**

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
  but C2 log-loss 0.343 vs B1 0.225 (worse calibration); recompute (post-unification)
  C2 0.643 vs B1 0.625 (+2.96%, above floor but not matching eval). The disagreement
  is the current dominant uncertainty; sample-unification fix is applied but residual
  magnitude gap persists.
- **State hygiene (secondary)**: `research_state/` has ~657 entries (97 `session_*`
  dirs) vs soft cap 500 — prune stale non-session artifacts (many superseded
  `tracka_fwd_vol_panel_*.parquet` / `tracka_vol_fullhist_panel_*.parquet`) when
  convenient; do NOT delete active `session_20261205T094534Z/` artifacts, the
  data_cache, or the bootstrap checkpoint.

---

**Next agent: the corrected 2000-rep eval bootstrap is DONE (verdict PASS,
PROVISIONAL). The independent recompute DISAGREES in magnitude (+2.96% vs +5.56%
post-unification), so the headline is UNREPRODUCED. Root cause PINPOINTED and FIX
APPLIED: both implementations now run on identical 336-coin / 1,671,494-row panel
(global dropna before block split). Residual magnitude gap remains (+2.96% vs +5.56%,
not within 0.5% tolerance); L2 and ddof checked with no effect. 2000-rep recompute
bootstrap is RUNNING in background (process `bgp_24951e9cb001S30W3VKkymYTLh`) — await
completion, verify point estimates, then ISSUE THE HONEST VERDICT (PASS only if
reproduced within tolerance and materiality robust; else NOT_SUPPORTED/INCONCLUSIVE).
Report CI, materiality, Holm p, and the calibration degradation. Do not defer, do not
reduce reps, do not revert the sign fix, do not run the eval directly, do not reopen
the holdout. The data and protocol are frozen — finishing the reconciliation is the
only remaining heavy work.**

**Timestamp**: 2026-12-06T03:08:23Z
**Session**: `session_20261205T094534Z` (eval bootstrap DONE 2000/2000 PASS PROVISIONAL;
recompute sample-unification FIX APPLIED + point estimates run +2.96%; 2000-rep
recompute bootstrap RUNNING in background; reconciliation UNRESOLVED — recompute
+2.96% vs eval +5.56%, not within tolerance)
