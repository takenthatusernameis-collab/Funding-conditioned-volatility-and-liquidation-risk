# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T04:02:14Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. The prior snapshot is preserved at
> `handoff_archive/AGENT_HANDOFF_20261206T035723Z.md`.

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority (governs everything below)**: the core estimand is
**liquidation risk** — the discrete-time next-hour liquidation hazard. Volatility
(QLIKE) and forward-vol CV are SECONDARY and already closed NOT_SUPPORTED at broad
scale. Rank order for the next session: (1) finish the rank-0 liquidation-risk
campaign, (2) only then any volatility-side work.
**Program Status**: CLOSED_TERMINAL (2026-12-01T15:09:11Z) EXCEPT the rank-0
liquidation-risk campaign **FCLR-GAP-TRACKA-03** (the only active work).
**Rank-0 Campaign**: `FCLR-GAP-TRACKA-03-20261203T150907Z` — discrete-time
liquidation hazard on the frozen dev panel 2025-06..2026-04 (SEALED holdout
2026-05..2026-10 is never loaded).
**Session dir**: `research_state/session_20261205T094534Z/`
**Active FCLR process**: **The fixed recompute 2000-rep bootstrap IS RUNNING NOW.**
Wrapper pid **21429**; the real worker is python **pid 21554** with compute
workers **21972–21975** (all ~88% CPU, started 2026-12-06T03:57Z, `lifetime:
persistent` so it survives session churn). It is executing the FULL 2000-rep block
bootstrap on the unified sample and will atomically overwrite
`research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json`
with the `bootstrap` field + `all_checks_match` on completion (script lines 573-582).
**DO NOT relaunch it while pid 21554 is alive.**

## ⚠ BOTTLENECK #1 CLEARED — stale "wait on pid 21429" instruction (the change this session)

The previous handoff (03:58:00Z) told the next session to "WAIT for pid 21429" and
treated 21429 as the compute process. Verified at 04:02Z: **21429 is only the
background-process wrapper**; the actual compute is pid **21554 + workers
21972–21975**, and it is genuinely progressing (~88% CPU). A future session that
`ps`'d only 21429 and saw a low-CPU wrapper could wrongly conclude the run was
stalled/dead and either wait forever or relaunch a duplicate. **The fix: track the
real worker pids (21554/21972-21975), not the wrapper.** Decision tree is in step 1
below — it is now unambiguous and cannot deadlock on the wrong pid.

## ⚠ BOTTLENECK #2 — the repo's own handoff gate is RED at HEAD (must be resolved)

`python3 scripts/check_handoff_heavywork_gate.py` currently exits **FAIL**
(`HANDOFF_HEAVYWORK_GATE_FAILED`), so `tests/test_tracka_hardening_143.py::
TestHandoffGateOnRealRepo` (which asserts `pass=True`, no `GAP_TRACKA` failures,
`heavy_session_id == session_20261205T094534Z`) is RED. Two independent root causes,
both fixed/left precisely as noted:

1. **Marker string (FIXED this session).** The gate requires the exact literal
   `INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION`. The prior handoff wrote
   "FOR **THE** NEXT …", so `HANDOFF_MARKERS_MISSING` fired. This file now carries
   the exact marker (see the section below). Do not reintroduce "THE".
2. **GAP-TRACKA-03 content schema (OPEN — the real remaining work).** The gate's
   content check fails with
   `GAP_TRACKA_03_CONTENT_INVALID: EVAL_EXPERIMENT_ID, EVAL_SESSION_ID,
   RECOMPUTE_EXPERIMENT_ID, EVAL_STATUS, EVAL_HOLDOUT_NOT_OPENED, EVAL_EVENT_COUNT,
   EVAL_METRICS_MODELS, EVAL_VERDICT, EVIDENCE_EVAL_VERDICT_MISMATCH`. Root causes:
   - The gate's `_json("fclr_gapt03_eval_")` glob is **shadowed** by
     `fclr_gapt03_eval_20261205T094534Z.bootstrap_ckpt.json` (sorts before the real
     `.json`; its schema is `{seed, n_reps, values}`), so the gate reads the
     checkpoint instead of the real eval.
   - The real `fclr_gapt03_eval_20261205T094534Z.json` lacks the gate's required
     TOP-LEVEL fields: `experiment_id`, `session_id` (it has `session_utc`),
     `status`, `holdout_opened`, `n_events`, `metrics.{baseline,candidate}.{brier|
     log_loss}`, `verdict` (it has `gate.verdict="PASS"` only).
   - The recompute JSON has `campaign_id` but no `experiment_id`
     (`RECOMPUTE_EXPERIMENT_ID`); its `all_checks_match=True` already satisfies the
     recompute match check.
   **Do NOT "fix" this by fabricating `holdout_opened=true` if that would misstate
   the SEALED final holdout (2026-05..2026-10).** Complete the eval artifact schema
   FAITHFULLY once the verdict is issued: `experiment_id = campaign_id`,
   `session_id = session_utc`, `status`/`verdict` = the honest terminal verdict,
   `n_events` = the scored event count, `metrics` copied from the existing
   `results` (brier/log_loss per model), and `holdout_opened` set to reflect the
   TRUTH (the walk-forward test blocks were scored = opened; the sealed FINAL
   holdout remains SEALED and is tracked separately as `sealed_holdout_status`).
   Move/relocate the `*.bootstrap_ckpt.json` out of the `fclr_gapt03_eval_*.json`
   glob (e.g. into a `ckpt/` subdir) so the gate reads the real eval. Re-run the
   gate + `test_tracka_hardening_143.py` and record the green result.

## ⚠ CRITICAL SCIENTIFIC FINDING (still governs all work) — READ FIRST

**The frozen `fit_logistic` has a SIGN BUG and never computed the logistic MLE.**
It used `beta_new = beta + solve(hess, grad)` with `hess = -(XᵀWX)`. The correct
maximization update is `beta + H⁻¹g` with `H = +XᵀWX` (positive definite), so the
frozen code **descends** the log-likelihood. Consequences (all verified empirically):

- Coefficients **diverge**; predictions **oscillate** with iteration count; log-loss
  even *rises* to 3.19. The old "100-iteration / C2 0.5700" result was a pure artifact
  of the 100-cap and is **invalid** (archived as `*.signbug_archive` / `*.stale_archive`).
- **Corrected estimator** (`beta + solve(+(XᵀWX), grad)`, tiny L2) **converges in
  ≤10 iterations** to a valid, calibrated MLE. This is what the running recompute uses
  (`fclr_gapt03_recompute_...py:254-260`).
- **The eval script's OWN `fit_logistic` (line 214) STILL has the sign bug**
  (`hess=-(XᵀWX)`). Only the resume runner monkeypatches the correct sign. **Never run
  `fclr_gapt03_eval_20261205T094534Z.py` directly** — use the resume runner or the fixed recompute.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T04:02:14Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done and
> you may NOT declare it terminal on the eval PASS alone. The eval says PASS
> (PROVISIONAL, +5.56% C-index) but the independent recompute on the sign-fixed UNIFIED
> sample now gives B1 0.6246 / C2 0.6431 = **+2.95%** (above the 2% floor, but still a
> material gap vs eval's +5.56%). The 2000-rep recompute bootstrap is RUNNING NOW as
> python pid 21554 (wrapper 21429, workers 21972–21975). Your job, in order:
> (1) WAIT for pid 21554 to finish — poll the REAL worker pids, do NOT relaunch a live
> process and do NOT be fooled by the low-CPU wrapper 21429;
> (2) VERIFY the regenerated JSON carries the unified sample (~336 coins, ~1.67M rows)
> AND a non-null `bootstrap` field AND `all_checks_match=True`;
> (3) RESOLVE the residual eval-vs-recompute discrepancy — now ISOLATED TO THE C2
> FEATURE SET because B1 already matches (eval 0.6271 vs recompute 0.6246) — to a
> declared numerical tolerance and record a NEW dated `_unified_` reconciliation
> artifact (supersede, do not overwrite, the UNRESOLVED one);
> (4) FIX the GAP-TRACKA-03 gate content schema (Bottleneck #2 above) so
> `check_handoff_heavywork_gate.py` and `test_tracka_hardening_143.py` go GREEN, without
> fabricating the sealed-holdout state;
> (5) ISSUE THE HONEST TERMINAL VERDICT. Do NOT relaunch the running bootstrap. Do NOT
> declare terminal on the eval PASS alone. Do NOT reduce reps below 2000, do NOT skip the
> bootstrap, do NOT revert the sign fix, do NOT re-introduce ridge >1e-6, do NOT reopen
> the sealed holdout (2026-05..2026-10), do NOT threshold-shop, and do NOT create a new
> campaign to avoid this. Re-read this mandate if tempted to stop early.

### STATUS: RECOMPUTE RUNNING (python pid 21554 + workers 21972–21975, 2000-rep bootstrap) — JSON STALE UNTIL IT FINISHES — GATE RED (marker FIXED, content OPEN) — VERDICT PENDING

The sample-unification fix (global dropna before block split, lines 515-525) and the
logistic sign fix are BOTH in `fclr_gapt03_recompute_20261205T094534Z.py`. The script
is correct and is executing now. **The JSON on disk is still the STALE pre-unification
version** (341 coins, 1,728,195 rows, C2 C-index 0.516 < B1 0.539, diff −4.4%, no
`bootstrap` field); it will be replaced atomically when the run completes.

Authoritative sign-fixed recompute POINT ESTIMATES on the UNIFIED sample (from the live
run log, 2026-12-06T03:57Z; bootstrap field pending):
- B1 C-index 0.624626, C2 C-index 0.643089, diff +0.018463 (**+2.95%**, ABOVE 2% floor)
- B1 log-loss 0.231672, C2 log-loss 0.255129 (C2 WORSE calibration)
- B1 Brier 0.059187, C2 Brier 0.059910 (C2 WORSE)
- Panel: 1,671,494 rows post-dropna, 336 coins, 10 test blocks, 48h purge
- NOTE: the earlier reconciliation artifact recorded +1.94% on the PRE-unification sample;
  sample unification moved the recompute to +2.95% and pulled B1 onto the eval value.

Eval headline (sign-fixed MLE, 2000-rep bootstrap, PROVISIONAL PASS):
- B1 C-index 0.627062, C2 C-index 0.661896, diff +0.034834 (**+5.56%**)
- C-index 95% CI [0.007138, 0.027576], n=2000; Holm passes; gate PASS
- C2 log-loss 0.3431 vs B1 0.2252 (C2 WORSE calibration, +52% log-loss)

**The residual discrepancy is NOT the sign (both correct) and NOT B1 (now matches).**
It is isolated to the C2-only features (`funding_rate`, `abs_fund_pct`, `premium`,
`ema_dist`): eval C2 0.6619 vs recompute C2 0.6431. Diagnosis leads, in order:
(1) funding `ffill`/percentile-window alignment (recompute uses `pd.Series.ffill` +
`rolling(90*24).rank(pct=True)` at lines 187-193 — confirm it matches eval's exact
trailing-only, min_periods, and timestamp `searchsorted` semantics at lines 207-216);
(2) premium / ema_dist NaN handling and the `perp`-only filter (line 113) vs eval universe;
(3) time-dependent C-index tie/censoring handling (recompute `cindex_np` Fenwick vs eval);
(4) fold split / purge boundary; (5) standardization ddof (pandas ddof=1 vs numpy ddof=0)
and L2 (1e-8 eval vs 1e-6 recompute) — minor.

### NEXT ACTIONS (in order)

1. **WAIT for the running recompute — do NOT relaunch a live process.** Poll the REAL
   worker pids (not just the wrapper):
   ```bash
   ps -o pid,etimes,pcpu,cmd -p 21554,21972,21973,21974,21975 2>/dev/null
   python3 -c "
   import json
   r = json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json'))
   print('has bootstrap:', 'bootstrap' in r and r['bootstrap'] is not None)
   print('all_checks_match:', r.get('all_checks_match'))
   print('panel:', r['panel']['n_rows'], 'rows,', r['panel']['n_coins'], 'coins')
   print('diff_cindex:', round(r['results']['diff_cindex'],6), 'rel%', round(100*r['results']['diff_cindex']/r['results']['b1_cindex'],3))
   print('boot cindex CI:', r.get('bootstrap',{}).get('c2_b1_cindex'))
   "
   ```
   If pids 21554/21972-21975 are gone and `has bootstrap` is True, the run succeeded — go to step 2.
   If they are gone and `has bootstrap` is False, the run died before writing; relaunch
   ONCE with step 1b and wait again. If they are ALIVE, keep waiting (do not relaunch).

1b. (only if the run died without writing) relaunch:
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   python3 research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.py
   ```

2. **RESOLVE the residual C2-only discrepancy.** Work the diagnosis leads above (funding
   ffill/percentile alignment is the prime suspect), make the independent recompute match
   the frozen prereg estimand, and record a NEW dated `_unified_` reconciliation artifact
   (do not overwrite the UNRESOLVED one). If reconciliation changes the sample, re-run the
   full 2000-rep bootstrap on the reconciled authoritative implementation.

3. **FIX the GAP-TRACKA-03 gate content schema (Bottleneck #2) — no fabrication.** Complete
   the eval JSON top-level schema faithfully, relocate the `*.bootstrap_ckpt.json` out of the
   eval glob, keep the sealed FINAL holdout honestly SEALED, then confirm
   `python3 scripts/check_handoff_heavywork_gate.py` exits 0 and
   `test_tracka_hardening_143.py::TestHandoffGateOnRealRepo` is green. Record the green run.

4. **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + handoff:
   - **PASS** only if the independent recompute reproduces the headline within a declared
     numerical tolerance (|Δrel| < 0.5%) AND the >=2% materiality floor is robust (CI
     excludes zero in the improving direction) AND Holm passes AND >=5 instruments / >=3
     blocks / no leakage.
   - Otherwise **NOT_SUPPORTED** or **INCONCLUSIVE** (if the two implementations straddle
     the 2% floor). Report the calibration degradation (C2 log-loss/Brier worse) explicitly.

**Acceptance gate (frozen pre-registration — ALL must pass):**
- 95% CI for paired C2-B1 difference excludes zero in the improving direction.
- Relative improvement >=2% on >=1 metric.
- Holm-adjusted p passes across (C-index, log-loss, Brier).
- >=5 instruments (336 post-unification) and >=3 non-overlapping 30-day blocks (10).
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >=2000.
- **Recompute and eval point estimates agree within tolerance (CURRENTLY UNRESOLVED —
  recompute +2.95% vs eval +5.56%; B1 matches, C2 gap must reconcile).**
- **Handoff gate green (`check_handoff_heavywork_gate.py` exit 0) — CURRENTLY RED
  (marker fixed; GAP-TRACKA-03 content OPEN).**

**DO NOT**: relaunch the already-running bootstrap (pids 21554/21972-21975); re-run
terminal campaigns; threshold-shop; relabel exploratory as confirmatory; reopen the sealed
holdout (2026-05..2026-10); build a risk overlay; reduce bootstrap reps below 2000; revert
the sign fix; run the eval script directly (sign bug at line 214); fabricate
`holdout_opened`; or create new campaigns that need sealed-holdout data.

---

## CONTEXT FOR FUTURE SESSIONS

- **Repo-name priority**: liquidation risk first. GAP-TRACKA-03 is the only active
  rank-0 liquidation-risk campaign on the frozen dev panel. Volatility arms are closed.
- **Structural closure is final**: do not reopen without one of the 4 registered
  triggers in `fclr_final_structural_closure_20261201T150911.json:707-712`
  (GATE4_BRANCH_1, NEW_OBSERVED_LIQUIDATION_SOURCE, HL_LABEL_EXTENSION,
  EXPANSION_ROBUSTNESS_REDO). None satisfied; they require external/human action.
- **Evidence chain**: `*_recompute_*.json` (independent stdlib) + `*_eval_*.json`
  (full inference) + `*_evidence_audit_*.json` (leakage/admissibility) +
  `*_recompute_pointest_reconciliation_*.json` (eval-vs-recompute). Maintain this
  pattern; add a dated `_unified_` reconciliation artifact when the sample is unified.
- **Signal (corrected)**: eval C2 C-index 0.662 vs B1 0.627 (+5.56%) but C2 log-loss
  0.343 vs B1 0.225 (worse calibration); recompute unified point estimates +2.95%
  (above floor). The running 2000-rep recompute bootstrap completes the independent
  inference; reconcile the residual C2 gap before the verdict.
- **State hygiene (secondary)**: `research_state/` root md+json count is **492/500**
  (near the soft cap enforced by `test_tracka_hardening_125` and the gate). Prune stale
  non-session artifacts (many superseded `tracka_fwd_vol_panel_*.parquet` /
  `tracka_vol_fullhist_panel_*.parquet`) when convenient; do NOT delete active
  `session_20261205T094534Z/` artifacts, the data_cache, or the running bootstrap.

---

**Next agent: the fixed recompute 2000-rep bootstrap is RUNNING as python pid 21554
(workers 21972–21975; wrapper 21429 is NOT the compute process — do not relaunch a live
run). When it finishes, the JSON will carry the unified-sample point estimates + bootstrap.
Reconcile the residual eval (+5.56%) vs recompute (+2.95%) C2-only discrepancy to a declared
tolerance, FIX the GAP-TRACKA-03 gate content schema without fabricating the sealed-holdout
state (so the handoff gate + test_tracka_hardening_143 go green), then ISSUE THE HONEST
VERDICT (PASS only if reproduced within tolerance and materiality robust; else
NOT_SUPPORTED/INCONCLUSIVE). Report CI, materiality, Holm p, and the calibration
degradation. Do not defer, do not reduce reps, do not revert the sign fix, do not run the
eval directly, do not reopen the holdout. The data and protocol are frozen — finishing the
reconciliation + gate fix is the only remaining heavy work.**

**Timestamp**: 2026-12-06T04:02:14Z
**Session**: `session_20261205T094534Z` (eval bootstrap DONE 2000/2000 PASS PROVISIONAL;
recompute script FIXED with sample-unification + sign fix and RUNNING NOW as python pid 21554
/ workers 21972–21975; JSON STALE until run completes; handoff gate RED — marker FIXED,
GAP-TRACKA-03 content OPEN; reconciliation UNRESOLVED +2.95% vs +5.56%, B1 matches / C2 gap
isolated; verdict PENDING)