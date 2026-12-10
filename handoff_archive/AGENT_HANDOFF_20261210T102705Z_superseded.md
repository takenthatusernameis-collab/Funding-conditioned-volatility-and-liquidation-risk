# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-10T10:14:23Z
**Session State:** Gate `python3 scripts/check_handoff_heavywork_gate.py` => **PASS** (re-verified at this refresh; latest heavy session `session_20261207T133351Z`; root count 498/500 — do not add root-level research_state *.md|*.json). `python3 scripts/next_campaign_status.py` => "no feasible 3-block design in ANY domain" — confirmatory program CLOSED per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (both repo-name frontiers exhausted). Previous handoff archived at `handoff_archive/AGENT_HANDOFF_20261210T094757Z_superseded.md`. This refresh gate-binds the previously prose-only RISK-07 recompute (see Bottlenecks); binder tests in `tests/test_tracka_hardening_143.py` (102 tests across 143/144/145 OK).

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-10T10:14:23Z**

> **Repository-name priority:** "Funding-conditioned-volatility-and-liquidation-risk". Both halves EXHAUSTED — 16+ confirmatory arms across two source families (ironflow_bulk/Hyperliquid 336-coin + Binance 5-symbol) all closed NOT_SUPPORTED, except FCLR-GAP-TRACKA-03 discrimination TERMINAL PROMOTED (C-index CI [+0.71%, +2.76%] excludes zero; +5.56% relative over B1 RV-HAR; Holm passes; independent stdlib recompute all_checks_match: true; sealed holdout 2026-05..2026-10 never opened). The FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z campaign is COMPLETE via fast execution (below): verdict **DEPLOY_WITH_RECALIBRATION_PAVA** per frozen decision rule, with the preserved caveat that PAVA-calibrated C2 remains marginally worse than B1 on Brier/log-loss/ECE (CIs exclude zero) while recovering most of the uncalibrated degradation and retaining the discrimination gain. Its json still records `recompute_all_checks_match: false / PENDING` — closing that out is part of your task and is now gate-bound.
>
> **Your task (mandatory, non-avoidable, gate-bound):** Execute the formal program-closure campaign **FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T101423Z** in ONE fresh `research_state/session_<your-UTC>/` directory. `check_handoff_heavywork_gate.py` binds this campaign ID: once your session_ dir is the latest heavy session, the gate fails closed until ALL 20 non-empty artifacts below exist in that dir (exact prefixes from `PROGRAM_CLOSURE_REQUIRED` in the gate script; binder pinned by `TestProgramClosureCampaignGate` in `tests/test_tracka_hardening_143.py`):
> - `fclr_liq_risk_program_closure_protocol_freeze_<UTC>.json` + `.md` — outcome-blind closure protocol freeze
> - `fclr_liq_risk_program_closure_synthesis_report_<UTC>.json` + `.md` — complete negative-results synthesis (both repo-name halves; every arm, verdict, estimand)
> - `fclr_liq_risk_program_closure_frontier_exhaustion_audit_<UTC>.json` + `.md` — frontier exhaustion audit (cite `next_campaign_status.py` output)
> - `fclr_liq_risk_program_closure_negative_results_preservation_<UTC>.json` + `.md` — negative-results preservation record
> - `fclr_liq_risk_program_closure_meta_analysis_<UTC>.py` + `.json` + `.md` — quantitative meta-analysis triad (Holm family-wise meta-analysis, effect-size forest data, per-estimand verdict table)
> - `fclr_liq_risk_program_closure_recompute_<UTC>.py` + `.json` — independent stdlib recompute (no numpy/pandas)
> - `fclr_risk07_fast_recompute_<UTC>.py` + `.json` + `.md` — independent stdlib recompute of the RISK-07 fast execution point metrics + key bootstrap CIs from `fclr_risk07_recalibration_fast_20261210T093614Z.json` (closes its `PENDING` status; do not merely copy its numbers — recompute from the fast script's inputs/logic and report match/mismatch honestly)
> - `fclr_risk07_recalibration_limitations_<UTC>.md` — recalibration-methods limitation note (Platt/base-rate identity finding below, preserved verbatim in substance)
> - `evidence_audit_<UTC>.json` + `.md` — gate-critical evidence audit alias
> - `trigger_check_<UTC>.json` — non-empty trigger check
>
> **Verification before you stop:**
> ```bash
> python3 scripts/check_handoff_heavywork_gate.py        # must PASS with program_closure required+pass (20 artifacts incl. RISK-07 recompute)
> python3 scripts/next_campaign_status.py                # must still say: no feasible 3-block design in ANY domain
> ls -la research_state/session_<your-UTC>/              # all 20 closure artifacts present and non-empty
> ```
> Update this AGENT_HANDOFF.md (single durable handoff; archive the superseded copy to `handoff_archive/` first) only AFTER the closure artifacts exist and the gate passes. Do not add root-level research_state files (498/500 cap); write only under your fresh session_ dir.
>
> **Do NOT:**
> - Create new confirmatory campaigns (program CLOSED; `experiment_frontier.json` blockers: "Do NOT create new campaigns").
> - Re-run the terminal FCLR-GAP-TRACKA-03 discrimination bootstrap, or the frozen RISK-07 script `fclr_risk07_recalibration_20261207T133351Z.py` (structurally incapable of finishing — see Bottlenecks).
> - Reopen the sealed holdout (2026-05..2026-10); never load months >2026-04 from ironflow_bulk.
> - Revert the `fit_logistic` sign fix (corrected estimator converges to valid MLE; recompute all_checks_match: true).
> - Emit zero-byte/fabricated placeholder artifacts, threshold-shop, or relabel exploratory as confirmatory.
> - Submit a trigger-only/audit-only/verify-and-stop session — the gate fails closed on all of these by design, including a closure set that skips the RISK-07 recompute.

---

## 📋 RISK-07 RESULT (COMPLETE 2026-12-10, fast execution)

Artifact triad in `research_state/session_20261207T133351Z/`: `fclr_risk07_recalibration_fast_20261210T093614Z.py/.json/.md` (+ `.log`, 25s runtime). Gate PASS verified after emission.

Pooled walk-forward test rows: 1,395,996 (9 usable folds; fold 0 has empty train), events 84,944, test days 327, 2000-rep bootstrap.

| Model | C-index | Brier | LogLoss | ECE | CalSlope |
|---|---|---|---|---|---|
| B1 | 0.633767 | 0.056373 | 0.225022 | 0.003000 | 0.7703 |
| C2 uncalibrated | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |
| C2_PLATT | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |
| C2_PAVA | 0.649233 | 0.057858 | 0.228689 | 0.007319 | 0.5449 |
| C2_BASE_RATE | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |

Key bootstrap contrasts (95% CI, Holm adj p over 28 contrasts): C2_PAVA vs B1 C-index diff +0.0155 [+0.0069, +0.0243] (gain retained); vs B1 Brier +0.00148 [+0.00122, +0.00172], log-loss +0.00366 [+0.00251, +0.00477], ECE +0.00409 [+0.00210, +0.00600] — calibrated C2 still worse than B1 on calibration metrics, CIs exclude zero. Vs uncalibrated C2: PAVA log-loss −0.1557 [−0.1714, −0.1404], Brier −0.00488 [−0.00537, −0.00439] (degradation mostly recovered). Overall `holm_passes: false` is driven by (a) Platt/base-rate vs C2 contrasts being exactly zero (identity maps ⇒ p=1), and (b) `c2_pava_vs_c2_ece` Holm adj p=0.198; all decision-relevant PAVA contrasts Holm-pass. Decision rule replicated from frozen script: lowest ECE among C-index-preserved calibrators ⇒ **DEPLOY_WITH_RECALIBRATION_PAVA**. Preserve the caveat verbatim in closure synthesis: PAVA recovers most, not all, of the calibration degradation relative to B1.

**Preserved methods finding (do not re-litigate, do not hide):** Platt (A=1.000000, B=0.000000) and base-rate (factor=1.000000) fitted on in-sample train predictions are mathematically identity maps for an intercept logistic MLE (train pred mean = event rate 0.06002895 exactly on fold 9; verified 2026-12-10). Fitting calibrators on train predictions instead of out-of-fold predictions is a frozen-design flaw; only PAVA's remap is non-identity. A correct OOF-calibrated variant would be a new estimand — program is closed, so record it as a limitation (`fclr_risk07_recalibration_limitations_<UTC>.md`), do not run it as a rescue.

## ⚠ CRITICAL SCIENTIFIC FINDING (unchanged)

The frozen `fit_logistic` had a SIGN BUG and never computed the logistic MLE (`beta + solve(hess, grad)` with `hess = -(XᵀWX)` descends the log-likelihood). Corrected estimator (`beta + solve(+(XᵀWX), grad)`) converges to valid MLE; recompute path used correct sign (`all_checks_match: true`). **Do NOT revert.**

---

## 🗑 BOTTLENECK REMOVALS

| Bottleneck | Evidence | Disposition |
|---|---|---|
| Frozen RISK-07 script cannot finish: `pava_isotonic_fit:405` `blocks.pop(i+1)` O(n) list shift in pure-Python loop over ~1M train rows, per fold | py-spy dump of PID 5918 at 85+ min: still in INITIAL `run_folds_with_calibration` (main:689), never reached bootstrap; no Pool workers; parent bash orphaned (ppid 1), stdout = dead socket, zero log/checkpoint (2026-12-10) | PID 5917/5918 terminated 2026-12-10. Frozen script preserved untouched in session dir as design record; execution superseded by fast script (merge-stack PAVA, fixture-validated stepwise-identical, max stepwise diff 4e-17; interp-knot tie deviation disclosed in json). Never re-run the frozen script. |
| Refit-inside-bootstrap on `isin()` mask (collapses resampling multiplicity; refits 10 folds × 2000 reps on 1.67M-row copies) | Frozen `_eval_boot_one_rep` lines 546-587 | Replaced with fixed-OOS-prediction UTC-day multiplicity-weighted bootstrap (exact day-aggregated Brier/log-loss/ECE; day-pair concordance matrices for C-index, strictly-later-time pairs). Same per-rep seeds `SEED+1000003*rep`, 2000 reps, ~3s. Disclosed in fast json `implementation_correction`. |
| "Wait for the running process" sessions (54m → 77m → 85m → 89m across handoffs, progress invisible) | Successive handoffs instructed waiting on an orphaned process with no observable progress channel | Retired. Rule: any long run must write a log file + checkpoint inside its session dir and expose progress; if py-spy/`/proc` shows no phase advance, diagnose and terminate — never instruct a successor to wait blind. |
| Output to orphaned socket stdout (fd 1 = socket:[24760]) | `/proc/5918/fd` | Fast run redirected to `fclr_risk07_recalibration_fast_20261210T093614Z.log` in session dir. |
| Platt/base-rate identity presented as three competing calibrators | Fold-9 diagnostic: A=1, B=0, factor=1 exactly (MLE self-calibration) | Recorded as preserved limitation above; closure synthesis + limitations note must carry it. No OOF-rescue campaign (program closed). |
| RISK-07 fast recompute PENDING but prose-only "mandatory" — a closure session could pass the gate while never closing it | Fast json: `recompute_all_checks_match: false`, `recompute_status: PENDING`; `PROGRAM_CLOSURE_REQUIRED` had no RISK-07 recompute prefix (2026-12-10 audit) | **Removed this session (2026-12-10T10:14Z):** added `fclr_risk07_fast_recompute_` (.py/.json/.md) + `fclr_risk07_recalibration_limitations_` (.md) to `PROGRAM_CLOSURE_REQUIRED` in `scripts/check_handoff_heavywork_gate.py`; pinned by `TestProgramClosureCampaignGate` (incl. missing-recompute fails-closed test). |
| Permanently red test suite from stale pinned session id | `tests/test_tracka_hardening_143.py:46` asserted `heavy_session_id == "session_20261206T185618Z"` while latest disk session is `session_20261207T133351Z` (1 failure at audit) | **Removed this session:** replaced pin with invariant (`heavy_session_id == latest_session_id == latest_disk_session_id`); 143/144/145 now 102 tests OK. |
| No dedicated program-closure binder test | `PROGRAM_CLOSURE_REQUIRED` binder existed with zero direct tests | **Removed this session:** `TestProgramClosureCampaignGate` (5 tests: audit-only fails, missing-RISK07-recompute fails, empty fails, full package passes, pre-start grandfathered). |
| "Verify green and stop" / trigger-only / audit-only sessions | Gate binds RISK-07 (done) and now PROGRAM-CLOSURE-01 (20 artifacts) | Fail-closed by gate design. Next session's only acceptable outcome is the 20-artifact closure set (incl. RISK-07 recompute + limitations) + gate PASS. |
| Root research_state cap 498/500 | Gate output | All new artifacts under fresh `session_<UTC>/` only. |

---

## 📌 EXPERIMENT_FRONTIER.JSON — NOTE

Rank 0 reads `COMPLETED_VALIDATED` / `next_unfinished_task: null` / program CLOSED (refreshed 2026-12-07T04:00:00Z) with verdict DEPLOY_WITH_RECALIBRATION. Consistent with gate PASS and `next_campaign_status.py` exhaustion. This handoff is the source of truth for sequencing: closure campaign next, no new confirmatory work.

## 📌 IMMEDIATE NEXT STEPS FOR NEXT SESSION

1. Confirm current state (fast, do not re-run anything heavy yet):
   ```bash
   python3 scripts/check_handoff_heavywork_gate.py   # PASS, risk_07 pass, program_closure required=false until your post-start session exists
   ls -la research_state/session_20261207T133351Z/fclr_risk07_recalibration_fast_20261210T093614Z.{py,json,md,log}
   ```
2. Create ONE fresh `research_state/session_<UTC>/` and emit the 20 FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T101423Z artifacts listed in the Initial Task Message (exact gate prefixes from `PROGRAM_CLOSURE_REQUIRED`), including the RISK-07 fast independent recompute (stdlib-only, recomputed not copied) and the limitations note. No zero-byte files; synthesis must carry the PAVA caveat and Platt/base-rate identity finding accurately.
3. Run gate to PASS (program_closure required + pass), confirm `next_campaign_status.py` still reports no feasible 3-block design, then update this handoff (archive superseded copy first) recording closure as the terminal state.

**THIS IS THE FINAL MANDATORY WORK SEQUENCE. Program closed, RISK-07 complete, gate green. The only remaining obligation is formal closure — executed in full, not narrated.**
