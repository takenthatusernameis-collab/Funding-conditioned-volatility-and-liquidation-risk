# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T03:31:00Z)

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
**Active FCLR processes**: **The fixed recompute IS RUNNING RIGHT NOW.** Parent pid
13721 + 4 worker pids 13732/13733/13734/13735, ~96% CPU each, started 2026-12-06T03:14Z
(ELAPSED ~1000s at handoff time). It is executing the FULL 2000-rep block bootstrap on
the unified sample and will atomically overwrite
`research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json`
with the `bootstrap` field on completion (script line 582). **DO NOT relaunch it.**

## ⚠ BOTTLENECK CLEARED (this is the change since the previous handoff)

The previous handoff (03:10:42Z) stated the bootstrap process was DEAD and instructed
the next session to re-run the recompute script. **That is now FALSE and was the
bottleneck.** Verified at 03:31Z via `ps`: the recompute is alive and ~16 min into a
2000-rep run. A future session that trusted the old handoff would have launched a
DUPLICATE 2000-rep bootstrap (wasting ~20 min of 5-core CPU and risking a write race on
the same JSON). The corrected instruction is: **WAIT for the running process to finish,
then verify and issue the verdict.** Do not start a second copy.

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

**Message timestamp (UTC): 2026-12-06T03:31:00Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done.
> The eval says PASS (PROVISIONAL, +5.56% C-index) but the independent recompute
> point estimates on the sign-fixed unified sample are B1 0.6176 / C2 0.6296
> (**+1.94%**, BELOW the 2% materiality floor) — the two implementations disagree
> materially and the reconciliation is UNRESOLVED. The FULL 2000-rep recompute
> bootstrap is RUNNING NOW (pids above). Your job is to (1) WAIT for it to finish,
> (2) VERIFY the regenerated JSON has the unified sample + `bootstrap` field, (3)
> RESOLVE the eval-vs-recompute discrepancy to a declared tolerance, then (4) ISSUE
> THE HONEST TERMINAL VERDICT. Do NOT relaunch the running bootstrap. Do NOT declare
> the campaign terminal on the eval PASS alone. Do NOT reduce reps below 2000, do NOT
> skip the bootstrap, do NOT revert the sign fix, do NOT re-introduce ridge >1e-6, do
> NOT reopen the sealed holdout (2026-05..2026-10), do NOT threshold-shop, and do NOT
> create a new campaign to avoid this. Re-read this mandate if tempted to stop early.

### STATUS: RECOMPUTE RUNNING (2000-rep bootstrap in progress) — JSON STALE UNTIL IT FINISHES — VERDICT PENDING

The sample-unification fix (global dropna before block split, lines 515-525) and the
logistic sign fix are BOTH in `fclr_gapt03_recompute_20261205T094534Z.py`. The script
is correct and is executing now. **The JSON on disk is still the STALE pre-unification
version** (341 coins, C2 C-index 0.516 < B1 0.539, diff -4.4%); it will be replaced
atomically when the run completes.

Authoritative sign-fixed RECOMPUTE point estimates already recorded in
`fclr_gapt03_recompute_pointest_reconciliation_20261205T094534Z.json`:
- B1 C-index 0.6176, C2 C-index 0.6296, diff +0.0120 (**+1.94%**, below 2% floor)
- B1 log-loss 0.2316, C2 log-loss 0.2457 (C2 WORSE calibration)
- B1 Brier 0.0592, C2 Brier 0.0596 (C2 WORSE)

Eval headline (sign-fixed MLE, 2000-rep bootstrap, PROVISIONAL PASS):
- B1 C-index 0.6271, C2 C-index 0.6619, diff +0.0348 (**+5.56%**)
- C-index 95% CI [0.0071, 0.0276], n=2000
- C2 log-loss 0.3431 vs B1 0.2252 (C2 WORSE calibration)

**The discrepancy is NOT the sign (both now correct) and NOT the feature set (B1 alone
differs: eval 0.6271 vs recompute 0.6176, and B1 uses only log_rv1h/24h/168h).**
Diagnosis leads (in order): (1) eligible-row/dropna differences; (2) target
y_next_liq construction / notional weighting / coin-id normalization; (3) time-dependent
C-index tie/censoring handling; (4) fold split / purge boundary; (5) standardization ddof
(pandas ddof=1 vs numpy ddof=0) and L2 (1e-8 eval vs 1e-6 recompute).

### NEXT ACTIONS (in order)

1. **WAIT for the running recompute to finish — do NOT relaunch.** Confirm it is still
   alive, then poll the JSON for the `bootstrap` field:
   ```bash
   ps -o pid,etimes,pcpu,cmd -p 13721 13732 13733 13734 13735 2>/dev/null
   python3 -c "
   import json
   r = json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json'))
   print('has bootstrap:', 'bootstrap' in r and r['bootstrap'] is not None)
   print('panel:', r['panel']['n_rows'], 'rows,', r['panel']['n_coins'], 'coins')
   print('diff_cindex:', round(r['results']['diff_cindex'],6), 'rel%', round(100*r['results']['diff_cindex']/r['results']['b1_cindex'],3))
   "
   ```
   If the pids are gone and `has bootstrap` is True, the run succeeded — go to step 2.
   If the pids are gone and `has bootstrap` is False, the run died before writing;
   relaunch ONCE with the command in step 1b and wait again.

1b. (only if the run died without writing) relaunch:
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   python3 research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py
   ```

2. **RESOLVE the eval-vs-recompute discrepancy.** Identify the exact definitional/sample
   difference (work the diagnosis leads above), make the independent recompute match the
   frozen prereg estimand, and record a NEW dated `_unified_` reconciliation artifact
   (supersede the UNRESOLVED one; do not overwrite it). If reconciliation changes the
   sample, re-run the full 2000-rep bootstrap on the reconciled authoritative implementation.

3. **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + handoff:
   - **PASS** only if the independent recompute reproduces the headline within a declared
     numerical tolerance (|Δrel| < 0.5%) AND the >=2% materiality floor is robust (CI
     excludes zero in the improving direction) AND Holm passes AND >=5 instruments / >=3
     blocks / no leakage.
   - Otherwise **NOT_SUPPORTED** or **INCONCLUSIVE** (if the two implementations straddle
     the 2% floor — which is the CURRENT state: recompute +1.94% vs eval +5.56%). Report
     the calibration degradation (C2 log-loss/Brier worse) explicitly.

**Acceptance gate (frozen pre-registration — ALL must pass):**
- 95% CI for paired C2-B1 difference excludes zero in the improving direction.
- Relative improvement >=2% on >=1 metric.
- Holm-adjusted p passes across (C-index, log-loss, Brier).
- >=5 instruments (336 post-unification) and >=3 non-overlapping 30-day blocks (10).
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >=2000.
- **Recompute and eval point estimates agree within tolerance (CURRENTLY UNRESOLVED —
  recompute +1.94% vs eval +5.56%; must reconcile).**

**DO NOT**: relaunch the already-running bootstrap; re-run terminal campaigns;
threshold-shop; relabel exploratory as confirmatory; reopen the sealed holdout
(2026-05..2026-10); build a risk overlay; reduce bootstrap reps below 2000; revert the
sign fix; run the eval script directly (sign bug at line 214); or create new campaigns
that need sealed-holdout data.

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
  but C2 log-loss 0.343 vs B1 0.225 (worse calibration); recompute point estimates
  +1.94% (below floor). The running 2000-rep recompute bootstrap will complete the
  independent inference; reconcile the two before the verdict.
- **State hygiene (secondary)**: `research_state/` has ~657 entries (97 `session_*`
  dirs) vs soft cap 500 — prune stale non-session artifacts (many superseded
  `tracka_fwd_vol_panel_*.parquet` / `tracka_vol_fullhist_panel_*.parquet`) when
  convenient; do NOT delete active `session_20261205T094534Z/` artifacts, the
  data_cache, or the bootstrap checkpoint.

---

**Next agent: the fixed recompute 2000-rep bootstrap is RUNNING (do not relaunch).
When it finishes, the JSON will carry the unified-sample point estimates + bootstrap.
Reconcile the eval (+5.56%) vs recompute (+1.94%) discrepancy to a declared tolerance,
then ISSUE THE HONEST VERDICT (PASS only if reproduced within tolerance and materiality
robust; else NOT_SUPPORTED/INCONCLUSIVE — the current straddle is INCONCLUSIVE-leaning).
Report CI, materiality, Holm p, and the calibration degradation. Do not defer, do not
reduce reps, do not revert the sign fix, do not run the eval directly, do not reopen the
holdout. The data and protocol are frozen — finishing the reconciliation is the only
remaining heavy work.**

**Timestamp**: 2026-12-06T03:31:00Z
**Session**: `session_20261205T094534Z` (eval bootstrap DONE 2000/2000 PASS PROVISIONAL;
recompute script FIXED with sample-unification + sign fix and RUNNING NOW; JSON STALE
until run completes; reconciliation UNRESOLVED +1.94% vs +5.56%; verdict PENDING)