# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T07:09:05Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. Root handoff hygiene RE-VERIFIED 2026-12-06T07:00:55Z: the only
> root handoff file is `AGENT_HANDOFF.md` (root also holds `RESEARCH_PROMPT.md`); root
> `research_state/*.md+*.json` count = 492/500. No `*.lock`/`*.lck` files anywhere;
> `research_state/watch/` holds only stale 2026-11-04 probe JSONs (subdir, not counted).
> The `origin/docs/fclr006-interval-flag-errata-20261030` branch is a docs-only FCLR-006
> (volatility, CLOSED) errata side branch — NOT a rank-0 priority change; do not merge it
> to chase volatility work. Rank-0 liquidation-risk reconciliation below still governs.

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority (governs everything below)**: the core estimand is
**liquidation risk** — the discrete-time next-hour liquidation hazard. Volatility
(QLIKE) and forward-vol CV are SECONDARY and already closed NOT_SUPPORTED at broad
scale. Rank order for the next session: (1) finish the rank-0 liquidation-risk
campaign **FCLR-GAP-TRACKA-03** (reconcile + verdict — the ONLY remaining work),
(2) only then any volatility-side work.
**Program Status**: CLOSED_TERMINAL (2026-12-01T15:09:11Z) EXCEPT the rank-0
liquidation-risk campaign **FCLR-GAP-TRACKA-03** (the only active work).
**Rank-0 Campaign**: `FCLR-GAP-TRACKA-03-20261203T150907Z` — discrete-time
liquidation hazard on the frozen dev panel 2025-06..2026-04 (SEALED holdout
2026-05..2026-10 is never loaded).
**Session dir (heavy_session_id)**: `session_20261205T094534Z` (do NOT change this id;
`test_tracka_hardening_143` asserts `heavy_session_id == "session_20261205T094534Z"`).

**Active FCLR process (verified live 2026-12-06T07:00:55Z)**: **The fixed recompute
   2000-rep bootstrap HAS FINISHED — no FCLR python process is alive.** The recompute
   JSON was regenerated at 2026-12-06T05:51:59Z and now carries `bootstrap` (n=2000) +
   `all_checks_match=True`. Do NOT relaunch it; there is nothing running to wait on.

## BOTTLENECK REVIEW (re-verified 2026-12-06T07:00:55Z)

- **All bottlenecks are REMOVED.** The recompute bootstrap completed and the single
   blocking gate item (`RECOMPUTE_EXPERIMENT_ID`) has been fixed: `experiment_id` was
   patched into `fclr_gapt03_recompute_20261205T094534Z.json` = `campaign_id` =
   `FCLR-GAP-TRACKA-03-20261203T150907Z`. **The handoff gate is now GREEN**
   (`python3 scripts/check_handoff_heavywork_gate.py` → `EXIT=0 reason=OK`) and
   `tests/test_tracka_hardening_143.py` is **GREEN (80 tests OK)**.
- **Only ONE active work item remains** (the C2 reconciliation + verdict below). There
   are NOT multiple blocked sessions to unblock; do NOT invent parallel campaigns to
   "make progress" — that is avoidance.
- **No lock files, no stale watch locks, no zombie workers.** `research_state/watch/`
   holds only stale 2026-11-04 probe JSONs (subdir, not counted, harmless).
- **Root state cap 492/500 is NOT a blocker.** The next session's ~2-3 new artifacts
   (a dated `_unified_` reconciliation JSON, updated eval MD, verdict) fit under 500.
   `test_tracka_hardening_125` counts only `research_state/*.md` + `*.json` (cap 500).
   Do NOT delete active `session_20261205T094534Z/` artifacts or the cache.

## ⚠ CRITICAL SCIENTIFIC FINDING (still governs all work) — READ FIRST

**The frozen `fit_logistic` had a SIGN BUG and never computed the logistic MLE.**
It used `beta_new = beta + solve(hess, grad)` with `hess = -(XᵀWX)`. The correct
maximization update is `beta + H⁻¹g` with `H = +XᵀWX` (positive definite), so the frozen
code **descended** the log-likelihood. Consequences (all verified empirically):
- Coefficients **diverged**; predictions **oscillated**; log-loss even *rose* to 3.19. The old
  "100-iteration / C2 0.5700" result was a pure artifact of the 100-cap and is **invalid**
  (archived as `*.signbug_archive` / `*.stale_archive`).
- **Corrected estimator** (`beta + solve(+(XᵀWX), grad)`, tiny L2) **converges in ≤10
  iterations** to a valid, calibrated MLE. This is what the recompute uses.
- **The eval script's OWN `fit_logistic` (line 214) STILL has the sign bug.** Only the
  resume runner monkeypatches the correct sign. **Never run `fclr_gapt03_eval_...py`
  directly** — use the resume runner or the fixed recompute.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T07:09:05Z. This is the single durable initial
task. Read it in full before acting.** (Re-verified this session at 2026-12-06T07:09:05Z: no FCLR procs alive;
recompute JSON `has bootstrap=True`, `all_checks_match=True`, n=2000, experiment_id =
campaign_id; `check_handoff_heavywork_gate.py` EXIT=0 reason=OK; `test_tracka_hardening_143`
GREEN 80 tests; root 492/500; reconciliation still UNRESOLVED — the on-disk
`..._recompute_pointest_reconciliation_...json` predates the unified 336-coin/2.96% recompute
and still cites the OLD 341-coin/+1.94% sample, so a NEW dated `_unified_` artifact is required.)

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The campaign is NOT done and
> you may NOT declare it terminal on the eval PASS alone. The recompute 2000-rep
> bootstrap is FINISHED (JSON regenerated 2026-12-06T05:51:59Z; `has bootstrap=True`,
> `all_checks_match=True`, n=2000; the `experiment_id` patch is DONE and the handoff
> gate + `test_tracka_hardening_143` are GREEN). **The gate being green does NOT mean
> the science is settled — it only means the artifacts are structurally complete.** Your
> job, in order:
>
> (1) **DO NOT relaunch any bootstrap and do NOT wait on any pid** — nothing is running.
>     Confirm the finished state yourself:
>     ```bash
>     ps aux | grep -E "fclr_gapt03_recompute|recompute_20261205" | grep -v grep || echo "no recompute procs (expected)"
>     python3 -c "
>     import json
>     r = json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_recompute_20261205T094534Z.json'))
>     print('has bootstrap:', r.get('bootstrap') is not None, '| all_checks_match:', r.get('all_checks_match'))
>     print('experiment_id:', r.get('experiment_id'))
>     print('panel:', r['panel']['n_rows'], 'rows,', r['panel']['n_coins'], 'coins')
>     print('recompute point diff_cindex:', round(r['results']['diff_cindex'],6), 'rel%',
>           round(100*r['results']['diff_cindex']/r['results']['b1_cindex'],3))
>     print('recompute boot mean/lo/hi:', r['bootstrap']['c2_b1_cindex'])
>     "
>     ```
> (2) **RESOLVE the eval-vs-recompute discrepancy to a declared numerical tolerance and
>     record a NEW dated `_unified_` reconciliation artifact** (supersede, do NOT
>     overwrite, the UNRESOLVED `fclr_gapt03_recompute_pointest_reconciliation_20261205T094534Z.json`).
>     **CRITICAL NEW LEAD (verified 2026-12-06T05:57:55Z — start here):** both
>     implementations now run the SAME unified panel (336 coins, 1,671,494 rows) and
>     their 2000-rep bootstrap C2−B1 distributions are IDENTICAL to ~9 significant
>     digits (mean +0.017707, 95% CI [0.007138, 0.027576]). Yet the eval **point**
>     diff is +0.034834 while the recompute **point** diff is +0.018463. The recompute
>     point (+0.0185) matches the shared bootstrap mean (+0.0177); **the eval point
>     (+0.0348) is ~2× its OWN bootstrap mean and is therefore the statistical
>     OUTLIER.** A difference-of-means point estimate must lie inside its own bootstrap
>     distribution, so the eval point estimate is the defective number. Diagnose WHY the
>     eval point diverges from its own bootstrap (prime suspects: the eval point is
>     computed on a different row set / fold alignment than the eval bootstrap, or a
>     stale/pre-unification point is being reported, or a tie/censoring or `searchsorted`
>     timestamp-alignment path differs between the eval point and the eval bootstrap).
>     Confirm the recompute point and the shared bootstrap are the authoritative pair.
>     Diagnosis leads, in order: (a) funding `ffill`/percentile-window alignment
>     (recompute `pd.Series.ffill` + `rolling(90*24).rank(pct=True)` at recompute lines
>     187-193 vs eval trailing-only/min_periods/`searchsorted` at eval lines 207-216);
>     (b) premium/`ema_dist` NaN handling and the `perp`-only filter vs eval universe;
>     (c) time-dependent C-index tie/censoring (recompute Fenwick vs eval); (d) fold
>     split / purge boundary; (e) standardization ddof (pandas ddof=1 vs numpy ddof=0)
>     and L2 (1e-8 eval vs 1e-6 recompute) — minor. **If reconciliation changes the
>     sample, re-run the FULL 2000-rep bootstrap on the reconciled authoritative
>     implementation (do NOT reduce reps below 2000).**
> (3) **ISSUE THE HONEST TERMINAL VERDICT** and record it in the eval MD + handoff:
>     - **PASS** only if the independent recompute reproduces the headline within a
>       declared numerical tolerance (|Δrel| < 0.5%) AND the >=2% materiality floor is
>       robust (CI excludes zero in the improving direction) AND Holm passes AND >=5
>       instruments / >=3 blocks / no leakage.
>     - Otherwise **NOT_SUPPORTED** or **INCONCLUSIVE** (if the two implementations
>       straddle the 2% floor). Report the calibration degradation (C2 log-loss/Brier
>       worse) explicitly. **Note the materiality arithmetic on the authoritative
>       bootstrap:** +0.0177 / B1 0.6246 ≈ **+2.84% relative** (above the 2% floor),
>       CI [0.0071, 0.0276] excludes zero — so if the recompute point is confirmed
>       authoritative the verdict trends PASS; if the eval point is somehow vindicated
>       it is a stronger PASS; only a confirmed sub-floor authoritative estimate yields
>       NOT_SUPPORTED/INCONCLUSIVE. Decide from evidence, not from the green gate.
> (4) Re-confirm `python3 scripts/check_handoff_heavywork_gate.py` exits 0 and
>     `python3 -m unittest tests.test_tracka_hardening_143` is GREEN after your writes;
>     record the green run. Keep root `research_state/*.md+*.json` <= 500.
>
> Do NOT relaunch a bootstrap that already finished; do NOT declare terminal on the eval
> PASS alone; do NOT reduce reps below 2000; do NOT skip the bootstrap; do NOT revert
> the sign fix; do NOT re-introduce ridge >1e-6; do NOT reopen the sealed holdout
> (2026-05..2026-10); do NOT threshold-shop; and do NOT create a new campaign to avoid
> this. Re-read this mandate if tempted to stop early.

### STATUS: RECOMPUTE DONE (2026-12-06T05:51:59Z) — GATE GREEN — VERDICT PENDING (reconcile C2 first; re-verified 2026-12-06T07:06:29Z)
### Only remaining heavy work = the `_unified_` reconciliation + honest terminal verdict.

Authoritative sign-fixed recompute on the UNIFIED sample (bootstrap COMPLETE, n=2000):
- B1 C-index 0.624626, C2 C-index 0.643089, point diff +0.018463 (**+2.95%**)
- Bootstrap C2−B1 mean +0.017707, 95% CI [0.007138, 0.027576], n=2000 (excludes zero)
- B1 log-loss 0.231672, C2 log-loss 0.255129 (C2 WORSE calibration)
- B1 Brier 0.059187, C2 Brier 0.059910 (C2 WORSE)
- Panel: 1,671,494 rows post-dropna, 336 coins, 10 test blocks, 48h purge
- `all_checks_match=True`, `experiment_id` patched = campaign_id

Eval headline (sign-fixed MLE, 2000-rep bootstrap, PROVISIONAL PASS):
- B1 C-index 0.627062, C2 C-index 0.661896, point diff +0.034834 (**+5.56%**)
- Bootstrap C2−B1 mean +0.017707, 95% CI [0.007138, 0.027576], n=2000 (IDENTICAL to recompute)
- Holm passes; gate PASS; C2 log-loss 0.3431 vs B1 0.2252 (C2 WORSE calibration, +52% log-loss)

**The residual discrepancy is NOT the sign (both correct) and NOT B1 (matches) and NOT
the bootstrap (identical). It is the eval POINT estimate (+0.0348) being ~2× its own
bootstrap mean (+0.0177) — the eval point is the outlier to be explained.**

## ACCEPTANCE GATE (frozen pre-registration — ALL must pass)
- 95% CI for paired C2-B1 difference excludes zero in the improving direction. **[PASS on shared bootstrap]**
- Relative improvement >=2% on >=1 metric. **[+2.84% on authoritative bootstrap — PASS; eval point +5.56%]**
- Holm-adjusted p passes across (C-index, log-loss, Brier). **[PASS]**
- >=5 instruments (336) and >=3 non-overlapping 30-day blocks (10). **[PASS]**
- No unresolved leakage/source/label/timestamp defects. **[evidence audit PASS]**
- Bootstrap replicates >=2000. **[PASS n=2000]**
- Recompute and eval point estimates agree within tolerance. **[OPEN — eval point +5.56% vs recompute +2.95%; eval point is the outlier vs shared bootstrap]**
- Handoff gate green. **[PASS — exit 0 reason=OK]**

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
- **State hygiene (secondary)**: `research_state/` root md+json count is **492/500**
  (soft cap enforced by `test_tracka_hardening_125` and the gate). Only prune clearly-
  superseded non-session artifacts if you need headroom; do NOT delete active
  `session_20261205T094534Z/` artifacts, the data_cache, or the recompute JSON.

**Next agent: the recompute 2000-rep bootstrap is DONE (2026-12-06T05:51:59Z) and the
handoff gate + test_tracka_hardening_143 are GREEN. The ONLY remaining heavy work is
scientific: reconcile the eval POINT (+5.56%) vs recompute point (+2.95%) — the eval
point is a ~2× outlier vs the IDENTICAL shared bootstrap (mean +1.77%, CI excludes
zero) — record a dated `_unified_` reconciliation artifact, then ISSUE THE HONEST
TERMINAL VERDICT (PASS only if reproduced within tolerance and materiality robust; else
NOT_SUPPORTED/INCONCLUSIVE). Report CI, materiality, Holm p, and the calibration
degradation. Do not defer, do not reduce reps, do not revert the sign fix, do not run
the eval directly, do not reopen the holdout. The data and protocol are frozen —
finishing the reconciliation + verdict is the only remaining heavy work.**

**Timestamp**: 2026-12-06T07:09:05Z
**Session**: `session_20261205T094534Z` (recompute 2000-rep bootstrap DONE 2026-12-06T05:51:59Z,
`has bootstrap=True`, `all_checks_match=True`, n=2000, experiment_id PATCHED = campaign_id;
handoff gate GREEN exit 0 reason=OK; test_tracka_hardening_143 GREEN 80 tests; eval schema
fixed; ckpt shadowing removed; verdicts aligned to INCONCLUSIVE/PENDING; reconciliation
OPEN — eval point +5.56% is the outlier vs the identical shared bootstrap +1.77% / recompute
point +2.95%; verdict PENDING the `_unified_` reconciliation; ALL BOTTLENECKS REMOVED,
nothing blocked, next-agent heavy-work mandate in force)