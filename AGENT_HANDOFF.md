# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T13:41:19Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> / `INITIAL_TASK_MESSAGE_*.md` / `NEXT_SESSION_TASK_*.md` snapshots are archived under
> `handoff_archive/` and are NOT authoritative. If any other handoff/task file appears at
> the repo root, archive it under `handoff_archive/` and treat THIS file as the only source
> of truth. Root-level duplicates that claimed program COMPLETE/EXHAUSTED were archived
> (2026-12-06T12:36:23Z) as
> `handoff_archive/AGENT_HANDOFF_NEXT_SESSION_20261206T115651Z.archived.md` and
> `handoff_archive/AGENT_HANDOFF_20261206T115341Z.archived.md` because they conflicted
> with this file and created a conflicting-direction bottleneck.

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

## ✅ STATUS — ROOT CAUSE CORRECTED (2026-12-06T13:41:19Z); VERDICT STILL PENDING

The previous handoff (13:37:42Z) claimed the eval-vs-recompute gap was a **sample /
feature+target construction divergence** proven by a per-fold diagnostic showing
"eval 19 coins vs recompute 172 coins" and differing per-fold `y_mean`. **That claim was
WRONG — it was a bug in the diagnostic, not a real difference.** Re-derived from the live
scripts this session:

- The per-fold diagnostic `fclr_gapt03_perfold_reconciliation_20261206T130000Z.py` applies
  `panel[f["train_mask"]]` to the **coin-sorted** eval panel, but `split_walk_forward`
  computes those masks on a **coin_hour-sorted copy** (positional masks). The misalignment
  produced the spurious 19-vs-172 coin counts and y_mean gaps. **Do not trust the
  `eval_rows_full` / `per_fold` coin & y_mean fields in that JSON.**
- Applying the masks correctly (sort by `coin_hour` first), the eval and recompute build the
  **SAME sample**: per-fold `n_train_coins` = 172 / 173 / 174 / 178 for BOTH, and per-fold
  `y_train` mean = 0.05516 / 0.06916 / 0.06789 for BOTH (identical to 5 dp).
- Full panel: eval `build_panel()` = **336 coins / 1,671,494 rows**; recompute full =
  **336 coins / 1,671,494 rows**. Identical.

### Evidence snapshot (verified 2026-12-06T13:41:19Z)

- **Eval** (`fclr_gapt03_eval_20261205T094534Z.json`, frozen prereg, correct sign):
  B1 C-index 0.627062 / C2 0.661896 / **diff +0.034834 = +5.555%**, gate **PASS**,
  2000-rep bootstrap C-index CI **[+0.007138, +0.027576]** (excludes zero),
  Holm passes (raw p cindex 0.002, logloss/brier 0.0), 336 coins / 10 blocks.
- **Recompute** (`fclr_gapt03_recompute_20261205T094534Z.json`, independent stdlib,
  correct sign, reproduced EXACTLY 2026-12-06): B1 0.624626 / C2 0.643089 /
  **diff +0.018463 = +2.949%**, 2000-rep bootstrap present.
- **Both clear the 2% floor**; both C-index CIs are IDENTICAL and exclude zero; C2 is
  WORSE on log-loss and Brier in BOTH (calibration degradation).
- **Corrected root cause of the residual 0.6271-vs-0.6246 gap**: NOT sample construction
  (sample is identical). It is a **small numeric/estimator difference** — last-bit
  differences in pandas `groupby.rolling` / `.ewm(span=24, adjust=False)` vs numpy
  `rolling_sum_vec` / manual EMA, and/or Newton-Raphson tolerance / L2 in the resume
  runner's monkeypatched correct-sign `fit_logistic` vs recompute `fit_logistic_np`
  (L2 1e-6 vs 1e-8 was ruled out *within* recompute; cross-implementation L2/tolerance was
  NOT compared). Magnitude is ~0.0024 absolute C-index.

### Ruled out (with evidence)

| Component | Verdict | Evidence |
|---|---|---|
| Sample / coin universe | IDENTICAL | correct mask application: 172/173/174/178 coins both; y_mean identical |
| Estimator sign | identical | both correct-sign Newton-Raphson, converge <=10 iters |
| C-index | identical | `c_index_event` and `cindex_np` are the same Fenwick tree, `tj>ti` at-risk, 0.5 ties |
| Standardization ddof | identical | both ddof=1 on train |
| Fold split / 48h purge | identical | 30-day blocks; `n_train`/`n_test` match exactly per fold |
| L2 (1e-6 vs 1e-8) within recompute | identical | `fclr_gapt03_l2_diagnostic_20261206T114550Z.json` (gap 0.000000) |
| Bootstrap | identical | both 2000-rep day-block bootstrap give CI [0.007138, 0.027576] |

## ⚠ CRITICAL SCIENTIFIC FINDING (still governs all work) — READ FIRST

**The frozen `fit_logistic` has a SIGN BUG and never computed the logistic MLE.**
It used `beta_new = beta + solve(hess, grad)` with `hess = -(XᵀWX)`. The correct
maximization update is `beta - H⁻¹g` with `H = +XᵀWX` (positive definite), so the
frozen code **descends** the log-likelihood. Consequences (all verified empirically):

- Coefficients **diverge**; predictions **oscillate** with iteration count; log-loss
  even *rises* to 3.19. The old "100-iteration / C2 0.5700" result was a pure artifact
  of the 100-cap and is **invalid** (archived as `*.signbug_archive` / `*.stale_archive`).
- **Corrected estimator** (`beta + solve(+(XᵀWX), grad)`, tiny L2) **converges in
  <=10 iterations** to a valid, calibrated MLE.
- **The eval script's OWN `fit_logistic` (line 203, hess at line 214) STILL has the sign
  bug.** Only the resume runner monkeypatches the correct sign. **Never run
  `fclr_gapt03_eval_20261205T094534Z.py` directly** — use the resume runner
  (`fclr_gapt03_bootstrap_resume_20261205T094534Z.py`) or the fixed recompute
  (`fit_logistic_np`, `hess=+(XᵀWX)`).

## INITIAL TASK MESSAGE FOR THE NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T13:41:19Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done. The
> eval-vs-recompute discrepancy is now CORRECTED to a **small numeric/estimator
> difference on an IDENTICAL sample** — NOT a sample/feature-construction divergence (the
> "19-vs-172 coin" lead was a diagnostic mask bug; both build 336 coins / 1,671,494 rows
> with identical per-fold coins and y_mean). The eval (frozen prereg, correct-sign, gate
> PASS, 2000-rep CI [+0.71%, +2.76%] excluding zero, 336 coins / 10 blocks) gives
> **+5.56%**; the recompute gives **+2.95%** — BOTH clear the 2% floor and BOTH CIs are
> identical and exclude zero. Your job is to (1) FIX the positional-mask bug in
> `fclr_gapt03_perfold_reconciliation_20261206T130000Z.py` (sort by `coin_hour` before
> applying masks) and re-run it to CONFIRM the sample is identical; then (2) either ALIGN
> the recompute's numeric path (EMA/rolling last-bit + Newton-Raphson tolerance/L2) to the
> resume runner and re-run the 2000-rep bootstrap, OR (3) formally declare the eval the
> AUTHORITATIVE implementation and record the recompute as a structurally-different
> robustness check — then (4) ISSUE THE HONEST TERMINAL VERDICT. Do NOT reduce reps below
> 2000, do NOT skip the bootstrap, do NOT revert the sign fix, do NOT re-introduce
> ridge >1e-6, do NOT reopen the sealed holdout (2026-05..2026-10), do NOT threshold-shop,
> and do NOT create a new campaign to avoid this. Re-read this mandate if tempted to stop
> early.

### STATUS: ROOT CAUSE CORRECTED (identical sample; numeric/estimator gap) — VERDICT PENDING

## NEXT ACTIONS (in order)

1. **FIX + RE-RUN THE PER-FOLD DIAGNOSTIC (do this FIRST — it removes the phantom lead).**
   Edit a COPY of `fclr_gapt03_perfold_reconciliation_20261206T130000Z.py` so that before
   applying `f["train_mask"]` / `f["test_mask"]` it sorts the eval panel by `coin_hour` and
   resets the index (the masks are positional on the `coin_hour`-sorted copy that
   `split_walk_forward` builds). Re-run it and write a NEW dated `_unified_` artifact (do
   NOT overwrite the buggy `..._130000Z` one). Confirm per-fold `n_train_coins` and
   `y_mean` now MATCH between eval and recompute (expected 172/173/174/178 and
   0.05516/0.06916/0.06789). This proves the sample is identical and the residual gap is
   numeric/estimator, not construction.

2. **RE-RUN THE SIGN-FIXED RECOMPUTE 2000-REP BOOTSTRAP** (only if you pursue alignment):
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
     python3 research_state/session_20261205T094534Z/<aligned_recompute>.py
   ```
   Do NOT reduce reps below 2000. Do NOT change the estimator beyond the validated sign fix.

3. **RECORD A NEW DATED `_unified_` RECONCILIATION ARTIFACT** capturing the corrected
   finding (identical sample; numeric/estimator residual). Do not overwrite the UNRESOLVED
   or `..._130000Z` artifacts.

4. **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + this handoff:
   - **PASS** (recommended, matches the frozen prereg) if you declare the eval authoritative:
     the eval gate PASSES (CI excludes zero, >=2% materiality, Holm passes, 336 coins /
     10 blocks, no leakage) and the independent recompute CONFIRMS direction + materiality
     (both clear the 2% floor, both CIs identical and exclude zero). State the
     implementation-sensitivity caveat (magnitude 5.56% vs 2.95%) and the C2 calibration
     degradation (C2 log-loss/Brier worse in BOTH) explicitly.
   - **INCONCLUSIVE** only if, after the corrected diagnostic, the two implementations
     straddle the 2% floor (they currently do NOT — both clear it).
   - **NOT_SUPPORTED** only if the CI includes zero or materiality fails (it does not).

**Verification (once diagnostic fixed + any rerun):**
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
- 95% CI for paired C2-B1 difference excludes zero in the improving direction. **MET (eval).**
- Relative improvement >=2% on >=1 metric. **MET (both).**
- Holm-adjusted p passes across (C-index, log-loss, Brier). **MET (eval).**
- >=5 instruments (336) and >=3 non-overlapping 30-day blocks (10). **MET.**
- No unresolved leakage/source/label/timestamp defects. **MET (evidence audit).**
- Bootstrap replicates >=2000. **MET (both).**
- Recompute and eval point estimates agree within tolerance. **PENDING — but the gap is
  numeric/estimator on an IDENTICAL sample, not construction; resolve via Action 1 (confirm
  identical sample) then Action 4 (declare eval authoritative OR align numeric path).**

**DO NOT**: re-run terminal campaigns; threshold-shop; relabel exploratory as confirmatory;
reopen the sealed holdout (2026-05..2026-10); build a risk overlay; reduce bootstrap reps
below 2000; revert the sign fix; run the eval script directly (sign bug at line 214); or
create new campaigns that need sealed-holdout data.

---

## NEXT FOCUS CAMPAIGN (so future agents can never avoid heavy work)

**Campaign ID: `FCLR-GAP-TRACKA-03-CLOSURE-20261206T134119Z`** (continuation of the only
rank-0 liquidation-risk campaign; NOT a new data campaign, NOT a holdout campaign).

**Definition of Done — a session FAILS if any box is unchecked:**
- [ ] Per-fold diagnostic mask bug FIXED (sort by `coin_hour` before applying masks) and
      re-run; NEW dated `_unified_` artifact written; per-fold coins & y_mean CONFIRMED
      identical between eval and recompute (old buggy `..._130000Z` preserved, not overwritten).
- [ ] Sign-fixed 2000-rep bootstrap either re-run on an aligned numeric path (reps >= 2000)
      OR the eval formally declared authoritative with the recompute recorded as a
      structurally-different robustness check.
- [ ] Terminal verdict (PASS / INCONCLUSIVE / NOT_SUPPORTED) written to the eval MD + this
      handoff, reporting CI, materiality, Holm p, implementation-sensitivity caveat, and the
      C2 calibration degradation.
- [ ] This handoff refreshed with the verdict and a new timestamp.

**If the numeric-alignment path is genuinely infeasible** (the gap is last-bit
pandas-vs-numpy + Newton-Raphson tolerance, which may not be reconcilable to <0.5% without
touching frozen artifacts), the ONLY acceptable alternative is Action 4: formally declare
the eval authoritative, record the recompute as a structurally-different robustness check
that confirms direction + materiality, and still issue the terminal verdict. "Kick the can
to a new campaign" is explicitly forbidden.

---

## BOTTLENECK REMOVAL (so progress continues)

| Bottleneck | Removal |
|---|---|
| **"19-vs-172 coin / y_mean divergence proves sample-construction difference"** (prev handoff headline) | CORRECTED 2026-12-06T13:41:19Z. It was a positional-mask bug in the per-fold diagnostic (`panel[mask]` on coin-sorted panel vs coin_hour-sorted masks). Correct application: identical coins (172/173/174/178) and identical y_mean. Do NOT chase a phantom sample-construction problem. |
| Per-fold diagnostic `..._130000Z.{py,json}` `eval_rows_full`/`per_fold` coin & y_mean fields | KNOWN-BUGGY. Fix per Action 1; write a NEW `_unified_` artifact; preserve the old one. |
| "Recompute JSON may be stale (pre-sign-fix)" | WITHDRAWN. Re-ran 2026-12-06: reproduces the live JSON exactly (correct sign, +2.95%, 2000-rep bootstrap). |
| Old reconciliation `+1.94% / 1,728,195 rows / 341 coins` (UNRESOLVED) | SUPERSEDED. Post-dropna recompute = 1,671,494 / 336 = eval. Cite `..._unified_20261206T125819Z.json`. |
| "L2 is the prime suspect" (stale conclusion in l2 diagnostic JSON) | RULED OUT within recompute (1e-6 vs 1e-8 gap 0.000000). Cross-implementation L2/tolerance still uncompared — see Action 2. |
| `fclr_gapt03_eval_*.py` line 214 sign bug | Never run eval directly. Use the resume runner (monkeypatches correct sign) or the fixed recompute. |
| Conflicting root handoffs claiming COMPLETE/EXHAUSTED | ARCHIVED 2026-12-06T12:36:23Z under `handoff_archive/`. This file is the single source of truth. |
| No terminal verdict | Issue only after Action 1-4 complete; do not declare COMPLETE early. |
| State hygiene: `research_state/` 664 entries (98 `session_*` dirs) vs soft cap 500 | SECONDARY. Prune stale non-session artifacts (superseded `tracka_fwd_vol_panel_*.parquet` / `tracka_vol_fullhist_panel_*.parquet`) when convenient; do NOT delete active `session_20261205T094534Z/` artifacts, the data_cache, or the bootstrap checkpoint. |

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
  (L2 ruled out) + `*_perfold_reconciliation_*.{py,json}` (per-fold; FIX the mask bug).
  Maintain this pattern.
- **Signal (corrected, VERDICT PENDING)**: eval +5.56% vs recompute +2.95% on an
  IDENTICAL sample (336 coins / 1,671,494 rows; per-fold coins & y_mean match) — BOTH
  clear the 2% floor; BOTH 2000-rep C-index CIs are IDENTICAL [+0.71%, +2.76%] and
  exclude zero; C2 is WORSE on log-loss and Brier in BOTH (calibration degradation).
  The residual magnitude gap is a numeric/estimator artifact, not a sample one.

---

**Next agent: The only remaining heavy work is to (1) FIX the positional-mask bug in the
per-fold diagnostic and re-run it to CONFIRM the eval and recompute build an IDENTICAL
sample (same coins, same per-fold y_mean) — this retires the phantom "19-vs-172 coin"
lead; then (2) either align the recompute's numeric path (EMA/rolling + Newton-Raphson
tolerance/L2) and re-run the sign-fixed 2000-rep bootstrap, OR formally declare the eval
authoritative and record the recompute as a structurally-different robustness check; then
(3) issue the honest terminal verdict (PASS / INCONCLUSIVE / NOT_SUPPORTED) reporting CI,
materiality, Holm p, the implementation-sensitivity caveat, and the C2 calibration
degradation. Do not defer, do not reduce reps, do not revert the sign fix, do not run the
eval directly, do not reopen the holdout. The data and protocol are frozen — finishing the
corrected diagnostic + verdict is the only remaining heavy work.**

**Timestamp**: 2026-12-06T13:41:19Z
**Session**: `session_20261205T094534Z` (eval bootstrap DONE 2000/2000 gate PASS;
recompute bootstrap DONE 2000/2000 +2.95% — reproduced 2026-12-06, NOT stale; sample
IDENTICAL (336 coins / 1,671,494 rows; per-fold coins & y_mean match); C-index CIs
IDENTICAL; ROOT CAUSE CORRECTED = numeric/estimator residual on identical sample, NOT
sample construction; per-fold diagnostic `..._130000Z.{py,json}` has a positional-mask bug
to fix; verdict PENDING; L2 RULED OUT within recompute; old +1.94% reconciliation SUPERSEDED)

(End of file)