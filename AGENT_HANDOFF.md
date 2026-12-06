# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T00:32:46Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` snapshots are archived
> under `handoff_archive/` and are NOT authoritative. If any other handoff file appears
> at the repo root, archive it and treat THIS file as the only source of truth.

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: the core estimand is **liquidation risk** (discrete-time
next-hour liquidation hazard), NOT volatility (QLIKE) and NOT forward-vol CV.
**Program Status**: CLOSED_TERMINAL (2026-12-01T15:09:11Z) EXCEPT the rank-0
liquidation-risk campaign **FCLR-GAP-TRACKA-03** (the only active work).
**Rank-0 Campaign**: `FCLR-GAP-TRACKA-03-20261203T150907Z` — discrete-time liquidation
hazard on the frozen dev panel 2025-06..2026-04 (SEALED holdout 2026-05..2026-10 is
never loaded).
**Session dir**: `research_state/session_20261205T094534Z/`

## ⚠ CRITICAL SCIENTIFIC FINDING (this session) — READ FIRST

**The frozen `fit_logistic` has a SIGN BUG and never computed the logistic MLE.**
It used `beta_new = beta + solve(hess, grad)` with `hess = -(XᵀWX)`. The correct
maximization update is `beta - H⁻¹g` with `H = +XᵀWX` (positive definite), so the
frozen code **descends** the log-likelihood. Consequences (all verified empirically):

- Coefficients **diverge**; predictions **oscillate** with iteration count
  (C2 C-index at maxit 10/20/30/50/100 = 0.535/0.553/0.542/0.543/**0.570**; log-loss
  even *rises* to 3.19). The "100-iteration" result is a pure artifact of the 100-cap.
- The frozen "promising signal" (C2 0.5700 vs B1 0.5351, +6.52%, log-loss 2.6) is
  **invalid** — log-loss 2.6 means wildly miscalibrated predictions (a calibrated model
  at 6% event rate has log-loss ~0.2).
- It is why every fit runs all 100 iterations (the 25h bootstrap) and why the recompute
  disagreed with eval (opposite C-index sign): both are diverging, differently.

**Corrected estimator** (`beta + solve(+(XᵀWX), grad)`, tiny L2=1e-6) **converges in
≤10 iterations** (maxit 10≡25≡50, identical) to a **valid, calibrated MLE**:

| metric | B1 (RV-HAR) | C2 (RV-HAR+funding) | diff |
|---|---|---|---|
| C-index | 0.627062 | 0.661896 | **+0.034834 (+5.56%)** |
| log-loss | 0.225246 | 0.343130 | +0.117884 |
| Brier | 0.056207 | 0.060889 | +0.004682 |

So a **real** liquidation signal exists (C2 > B1 by +5.56% C-index, exceeds the 2%
floor), but C2 is worse-calibrated (higher log-loss/Brier). The decisive >=2000-rep
bootstrap is now running on the CORRECTED estimator.

## BOTTLENECK REMOVAL DONE THIS SESSION

1. **Sign-bug fix** in a NEW resumable runner (frozen eval script left untouched):
   `research_state/session_20261205T094534Z/fclr_gapt03_bootstrap_resume_20261205T094534Z.py`
   monkeypatches `ev.fit_logistic` with the correct-sign MLE and recomputes point
   estimates. This alone cuts per-rep cost ~10× (100→~10 Newton iters).
2. **Resumable + checkpointed**: deterministic per-rep seed (`seed+1000003*rep`),
   atomic checkpoint every 50 reps to
   `...fclr_gapt03_eval_20261205T094534Z.bootstrap_ckpt.json`, ordered `imap`,
   completeness guard (eval JSON/MD patched ONLY when all 2000 reps done).
3. **BLAS pinned to 1 thread/worker** (removes ~3.6× oversubscription).
4. **Buggy artifacts archived** for provenance (not deleted):
   `...eval_...json.signbug_archive`, `...recompute_...json.stale_archive`. Buggy
   checkpoint deleted (its values must never mix with the corrected run).

**RUNNING NOW**: persistent background bootstrap
(`BOOT_CHUNK=50 python3 research_state/session_20261205T094534Z/fclr_gapt03_bootstrap_resume_20261205T094534Z.py`)
— parent PID 48251 with worker children PIDs 48290-48293 (confirmed ALIVE via `ps`
at 2026-12-06T00:32:46Z).
Measured throughput ≈ **26.6 reps/min** (4 workers) ⇒ full 2000 reps ≈ **~75 min**,
~60 min remaining at current 500/2000. It is resumable, so it accumulates across
sessions via the checkpoint (harness commits the workspace between sessions).
**Current progress (2026-12-06T00:32:46Z): checkpoint at 500/2000 reps (25%
complete), accumulating. ~60 min remaining at ~26.6 reps/min. Do NOT start a second
copy; PID 48251 (and workers 48290-48293) are ALIVE and must be allowed to continue.
Re-invoke the SAME resume command only if the process dies.**

---

## INITIAL TASK MESSAGE FOR THE NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T00:32:46Z. This is the single durable initial
task. Read it in full before acting.**

> **ANTI-AVOIDANCE HEAVY-WORK MANDATE (non-negotiable):** The only remaining work is the
> >=2000-rep block bootstrap on the frozen dev panel, now on the CORRECTED (valid)
> estimator. It is heavy (~60 min remaining) and MANDATORY. Do NOT defer, do NOT reduce
> reps below 2000, do NOT skip the bootstrap "for runtime", do NOT declare the campaign
> terminal without a valid non-NaN >=2000-rep bootstrap CI + Holm p-values, and do NOT
> create a new campaign to avoid this. The estimator bug is FIXED and the run is
> resumable — your job is to CONTINUE it, not restart it. Re-read this mandate if
> tempted to stop early.

### NEXT FOCUS (repo-name priority = liquidation risk): FINISH THE CORRECTED BOOTSTRAP

1. **Check progress / completion:**
   ```bash
   cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
   # checkpoint progress:
   python3 -c "import json; c=json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.bootstrap_ckpt.json')); print('done',sum(1 for v in c['values'] if v is not None),'/',c['n_reps'])"
   # confirm the live process is still running (do NOT start a 2nd copy if alive):
   ps aux | grep fclr_gapt03_bootstrap_resume | grep -v grep
   # final verdict (only meaningful once done==2000):
   python3 -c "import json; d=json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.json')); print('verdict',d['gate']['verdict'],'valid',d['inference'].get('valid_reps')); print('boot',d['bootstrap'])"
   ```
   - If `done == 2000` → heavy work DONE; record verdict (CI, materiality, Holm p) & stop.
   - If `done < 2000` AND the process (PID 48251 / workers 48290-48293) is still ALIVE
     → let it continue; do nothing, do NOT start a second copy.
   - If `done < 2000` AND the process has DIED → **RE-INVOKE the SAME resume command**
     (resumes from checkpoint, does NOT start over), as a persistent background process:
     ```bash
     BOOT_CHUNK=50 python3 research_state/session_20261205T094534Z/fclr_gapt03_bootstrap_resume_20261205T094534Z.py
     ```
     Repeat until `done == 2000`. **Do NOT start a 2nd copy** if PID 48251 (or a
     child) is alive — check `ps` / `background_process list`. Do NOT reduce reps or
     change the estimator (the sign fix is the validated correction; do not re-introduce
     ridge >1e-6 or revert the sign).

2. **Recompute (secondary, SAME sign bug):** `fclr_gapt03_recompute_*.py` shares the
   sign-bug pattern and its JSON is stale (opposite sign). Apply the identical sign fix
   (or import `fit_logistic_fixed` from the resume runner) and re-run so recompute agrees
   with the corrected eval. Do NOT tune λ beyond 1e-6 without human sign-off.

**Verification (once done==2000):**
```bash
python3 -c "import json; d=json.load(open('research_state/session_20261205T094534Z/fclr_gapt03_eval_20261205T094534Z.json')); g=d['gate']; print('VERDICT',g['verdict'],'PASS',g['gate_pass']); print('CI cindex',d['bootstrap']['c2_b1_cindex']); print('CI logloss',d['bootstrap']['c2_b1_logloss']); print('Holm',d['inference']['holm_adj_p'],g['holm_passes'])"
```

**Acceptance gate (frozen pre-registration — ALL must pass):**
- 95% CI for paired C2-B1 difference excludes zero in the improving direction.
- Relative improvement >=2% on >=1 metric (corrected: +5.56% C-index, meets floor).
- Holm-adjusted p passes across (C-index, log-loss, Brier).
- >=5 instruments (336) and >=3 non-overlapping 30-day blocks (10).
- No unresolved leakage/source/label/timestamp defects.
- Bootstrap replicates >=2000.
- Recompute and eval point estimates agree (recompute needs the same sign fix).

**DO NOT**: re-run terminal campaigns; threshold-shop; relabel exploratory as
confirmatory; reopen the sealed holdout (2026-05..2026-10); build a risk overlay;
reduce bootstrap reps below 2000; revert the sign fix; or create new campaigns that
need sealed-holdout data.

---

## CONTEXT FOR FUTURE SESSIONS

- **Repo-name priority**: liquidation risk first. GAP-TRACKA-03 is the only active
  rank-0 liquidation-risk campaign on the frozen dev panel.
- **Structural closure is final**: do not reopen without one of the 4 registered triggers
  in `fclr_final_structural_closure_20261201T150911.json:707-712`
  (GATE4_BRANCH_1, NEW_OBSERVED_LIQUIDATION_SOURCE, HL_LABEL_EXTENSION,
  EXPANSION_ROBUSTNESS_REDO). None satisfied; they require external/human action.
- **Evidence chain**: `*_recompute_*.json` (independent stdlib) + `*_eval_*.json` (full
  inference) + `*_evidence_audit_*.json` (leakage/admissibility). Maintain this pattern.
- **Signal (corrected, unproven until bootstrap completes)**: C2 C-index 0.662 vs B1
  0.627 (+5.56%) but C2 log-loss 0.343 vs B1 0.225 (worse calibration). The >=2000-rep
  bootstrap CI is decisive and is RUNNING.
- **State hygiene (secondary)**: `research_state/` ~657 entries (97 `session_*` dirs) vs
  soft cap 500 — prune stale non-session artifacts when convenient; do NOT delete active
  `session_20261205T094534Z/` artifacts or the bootstrap checkpoint.

---

**Next agent: the CORRECTED (sign-fixed, valid MLE) >=2000-rep bootstrap is RUNNING
(PID 48251 confirmed ALIVE at 2026-12-06T00:32:46Z, ~26.6 reps/min) and checkpointed
at 500/2000. Check `done`; if <2000 and the process died, RE-INVOKE the same resume
command (do not restart, do not reduce reps, do not revert the sign fix, do not create a
new campaign) until done==2000, then verify the eval JSON/MD has a non-NaN >=2000-rep
bootstrap CI, Holm-adjusted p-values, and an explicit PASS/FAIL gate verdict. Then apply
the same sign fix to the recompute and re-run so it agrees. Report PASS/FAIL with CI,
materiality, and Holm p-values. Do not defer. The data is frozen, the protocol is frozen —
finishing the corrected bootstrap is the only remaining heavy work.**

**Timestamp**: 2026-12-06T00:32:46Z
**Session**: `session_20261205T094534Z` (corrected resumable runner PID 48251)
