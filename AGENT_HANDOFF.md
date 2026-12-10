# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-10T07:53:04Z
**Session State:** Program CLOSED per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (both repo-name frontiers exhausted). Gate `python3 scripts/check_handoff_heavywork_gate.py` => **FAIL** (RISK_07_ARTIFACTS_MISSING: `fclr_risk07_recalibration_<UTC>.json`, `fclr_risk07_recalibration_<UTC>.md`). The recalibration script `fclr_risk07_recalibration_20261207T133351Z.py` exists in `session_20261207T133351Z/` and **IS CURRENTLY RUNNING** (multiple processes visible: PID 7240 started 04:57, ~183 min elapsed; 4 multiprocessing workers PIDs 36114-36117 at ~87-89% CPU each, started ~06:44, ~82 min elapsed). `python3 scripts/next_campaign_status.py` => "no feasible 3-block design in ANY domain" — program CLOSED. Root count: 498/500 (at cap — do not add root-level research_state *.md|*.json).

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-10T07:53:04Z**

> **Repository-name priority:** "Funding-conditioned-volatility-and-liquidation-risk". Both halves EXHAUSTED — 16+ confirmatory arms across two source families (ironflow_bulk/Hyperliquid 342-coin + Binance 5-symbol) all closed NOT_SUPPORTED per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01. The FCLR-GAP-TRACKA-03 discrimination campaign is TERMINAL PROMOTED (C-index CI [+0.71%, +2.76%] excludes zero; +5.56% relative gain over B1 RV-HAR; Holm passes; independent stdlib recompute all_checks_match: true; 336 coins; 10 blocks; 2000-rep bootstrap; sealed holdout 2026-05..2026-10 never opened). The mandatory follow-up FCLR-GAP-TRACKA-03-CALIBRATION-DECISION verdict is **DEPLOY_WITH_RECALIBRATION** (C2 calibration degrades vs B1: log-loss 0.225→0.343, Brier 0.056→0.061, ECE 0.015→0.035; discrimination improves).
>
> **CURRENT STATE:** The RISK-07 recalibration campaign binder (`FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z`) is enforced by `check_handoff_heavywork_gate.py`. The required artifacts `fclr_risk07_recalibration_20261207T133351Z.json` and `fclr_risk07_recalibration_20261207T133351Z.md` are **NOT YET EMITTED**. The script `fclr_risk07_recalibration_20261207T133351Z.py` exists in `research_state/session_20261207T133351Z/` and **IS ACTIVELY RUNNING** (visible processes: PID 7240 + 4 multiprocessing workers at ~87% CPU each, started ~06:44Z, ~1h elapsed). The 2000-rep block bootstrap is the bottleneck.
>
> **Your task (mandatory, non-avoidable):**
> 1. **Verify the running recalibration script completes and emits the two missing gate-required artifacts:**
>    - `fclr_risk07_recalibration_20261207T133351Z.json` — OOS application of each calibrator (Platt/PAVA/base-rate); ECE/Brier/log-loss vs B1 and vs uncalibrated C2; C-index preservation; calibration-slope/intercept; bootstrap CI; Holm; verdict (`DEPLOY_WITH_RECALIBRATION_PAVA` or `FALL_BACK_TO_B1`).
>    - `fclr_risk07_recalibration_20261207T133351Z.md` — human-readable report with the final deployment decision.
>    Check with:
>    ```bash
>    ps aux | grep fclr_risk07_recalibration | grep -v grep
>    ls -la research_state/session_20261207T133351Z/fclr_risk07_recalibration_20261207T133351Z.{json,md}
>    ```
> 2. **If still running, wait for completion** (the 2000-rep bootstrap is the slow phase; it prints progress every 200 reps). Do NOT kill the running processes.
> 3. **If completed but artifacts missing**, re-run the script:
>    ```bash
>    cd research_state/session_20261207T133351Z/
>    python3 fclr_risk07_recalibration_20261207T133351Z.py
>    ```
> 4. **Run the gate until PASS:**
>    ```bash
>    python3 scripts/check_handoff_heavywork_gate.py
>    ```
> 5. **Confirm program closure:**
>    ```bash
>    python3 scripts/next_campaign_status.py
>    ```
>
> **Do NOT:**
> - Create new campaigns (program CLOSED per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01; experiment_frontier.json blockers: "Do NOT create new campaigns").
> - Re-run the terminal 2000-rep bootstrap for FCLR-GAP-TRACKA-03 discrimination (already TERMINAL PROMOTED).
> - Reopen the sealed holdout (2026-05..2026-10).
> - Revert the `fit_logistic` sign fix (corrected estimator converges to valid MLE; recompute path uses correct sign; all_checks_match: true).
> - Add root-level research_state files (root *.md|*.json at cap 498/500).
> - Emit zero-byte or fabricated placeholder artifacts.
> - Threshold-shop or relabel exploratory as confirmatory.
>
> **Verification:**
> - `python3 scripts/check_handoff_heavywork_gate.py` => PASS (RISK-07 binder: `fclr_risk07_recalibration_<UTC>.json` + `.md` present and non-empty).
> - `python3 scripts/next_campaign_status.py` => confirm no feasible 3-block confirmatory design in ANY domain (program closed).

---

# POST-RISK-07 CAMPAIGN (unlocks after gate PASS + program closure confirmation)

Upon RISK-07 gate PASS, the next mandatory heavy campaign is **FCLR-LIQ-RISK-PROGRAM-CLOSURE-01** — formal program closure + complete negative-results synthesis per RESEARCH_PROMPT.md §13/§19/§20. Emit under one fresh `session_<UTC>/` with NO zero-byte placeholders:
- Outcome-blind closure protocol freeze (json+md)
- Complete negative-results synthesis report (json+md)
- Frontier exhaustion audit (json+md)
- Negative-results preservation record (json+md)
- Quantitative meta-analysis triad (py+json+md) with Holm family-wise meta-analysis, effect-size forest, per-estimand verdict table
- Independent stdlib recompute (py+json)
- Gate-critical evidence_audit alias (json+md)
- Non-empty trigger check (json)

The gate `check_handoff_heavywork_gate.py` binds this via `PROGRAM_CLOSURE_CAMPAIGN_RE` and `PROGRAM_CLOSURE_REQUIRED`. No trigger-only, audit-only, or verify-and-stop session can pass after the campaign start. The confirmatory liquidation-risk program has exhausted all feasible paths on the frozen ironflow_bulk panel: Track A STRUCTURALLY_BLOCKED; Track B NOT_SUPPORTED; Track C NOT_SUPPORTED; Cross-sectional SUPPORTED_GENERALIZATION but NOT_STABLE + materiality floor NOT_MET.

---

## 📋 EXECUTIVE SUMMARY

The rank-0 liquidation-risk campaign **FCLR-GAP-TRACKA-03** discrimination is **TERMINAL PROMOTED** (C-index CI [+0.71%, +2.76%] excluding zero; +5.56% relative gain over B1 RV-HAR baseline; Holm-adjusted p passes; 336 coins; 10 non-overlapping 30-day blocks; 2000-rep walk-forward block bootstrap; independent stdlib recompute `all_checks_match: true`). The sealed holdout (2026-05..2026-10) was never opened.

The mandatory follow-up **FCLR-GAP-TRACKA-03-CALIBRATION-DECISION** verdict is **DEPLOY_WITH_RECALIBRATION**, but the RISK-07 recalibration-layer artifacts (`fclr_risk07_recalibration_<UTC>.json/.md`) have NOT been emitted — the script exists and **IS CURRENTLY RUNNING** (2000-rep block bootstrap, ~183 min elapsed for main process PID 7240, ~82 min for 4 workers PIDs 36114-36117 at ~87-89% CPU each). The handoff heavy-work gate currently FAILS (RISK_07_ARTIFACTS_MISSING).

**Calibration decision (from walk-forward reference): DEPLOY_WITH_RECALIBRATION_PAVA.** C2 calibration DEGRADES vs B1 (candidate log-loss 0.385 vs 0.225, Brier 0.063 vs 0.056, ECE 0.009 vs 0.003). Discrimination IMPROVES (C-index +3.16% absolute, +5.56% relative). PAVA isotonic calibration restores calibration (LogLoss ~0.229, ECE ~0.007, CalSlope ~0.545) while preserving most discrimination gain (C-index ~0.649 vs 0.654 uncalibrated). Final decision requires the recalibration script's bootstrap CI + Holm output.

---

## ⚠ CRITICAL SCIENTIFIC FINDING

The frozen `fit_logistic` had a SIGN BUG and never computed the logistic MLE. It used `beta_new = beta + solve(hess, grad)` with `hess = -(XᵀWX)`. The correct maximization update is `beta - H⁻¹g` with `H = +XᵀWX` (positive definite), so the frozen code descended the log-likelihood. The corrected estimator (`beta + solve(+(XᵀWX), grad)`, tiny L2) converges in ≤10 iterations to a valid, calibrated MLE. The eval sign bug is FIXED and the recompute path already used the correct sign (`all_checks_match: true`). **Do NOT revert the sign fix.**

---

## 🗑 BOTTLENECK REMOVALS (excuses retired, progress unblocked)

| Bottleneck / escape hatch | Disposition |
|---|---|
| "Data exhaustion / only 4 Binance instruments" | Not real. ironflow_bulk holds 336 coins with observed liquidation labels (2025-05..2026-10). The Binance 4-instrument ceiling does not apply to this panel. No new data acquisition. |
| Track 1/2/3 instrument expansion | Retired. Not an escape from the calibration mandate. No new instruments. |
| "Verify green and stop" after prereg | Retired. Prereg is done; calibrators + recalibration eval + recompute + audit + trigger are mandatory heavy work. |
| Re-running terminal bootstrap / verdict | Retired. FCLR-GAP-TRACKA-03 discrimination is TERMINAL PROMOTED. Do not re-run. |
| Trigger-only / source-probe-only sessions | Fail closed by gate. Heavy quantitative artifacts mandatory (RISK-07 binder). |
| Sealed holdout (2026-05..2026-10) | Never opened. Walk-forward test blocks scored only within dev window 2025-06..2026-04. |
| HEAVY_SESSION_ARTIFACTS_MISSING (rca011 phase-B + phase-C) | Resolved — emitted into session_20261207T133351Z/ (consolidated from session_20261207T040000Z). |
| GAP_TRACKA_03_CALIB + trigger_check artifacts | Resolved — present in session_20261207T133351Z/. |
| Two scattered sessions (T040000Z vs T133351Z) | Resolved — single latest heavy session session_20261207T133351Z/. |
| RISK-07 recalibration script exists but never executed | **IN PROGRESS** — the .py script is running (PID 7240 ~183 min + 4 workers PIDs 36114-36117 ~82 min at ~87-89% CPU, 2000-rep block bootstrap). Must complete to emit .json + .md. |

The only remaining bottleneck is the completing recalibration script. The next session's sole obligation is to verify completion, ensure the two artifacts emit, run the gate to PASS, confirm program closure, then execute FCLR-LIQ-RISK-PROGRAM-CLOSURE-01. No new campaign, no source probe, no audit-only session can substitute.

---

## 📌 EXPERIMENT_FRONTIER.JSON — NOTE

`research_state/experiment_frontier.json` rank 0 reads `COMPLETED_VALIDATED` / `next_unfinished_task: null` / program CLOSED (refreshed 2026-12-07T04:00:00Z). That claim is consistent with the gate: `check_handoff_heavywork_gate.py` FAILS only on RISK_07_ARTIFACTS_MISSING. Treat this AGENT_HANDOFF.md as the source of truth: program closed, both repo-name frontiers exhausted, no remaining rank-0 confirmatory campaign on admissible free data; the only remaining work is the RISK-07 recalibration emission (script currently running), followed by program closure.

---

## 📌 IMMEDIATE NEXT STEPS FOR NEXT SESSION

1. **Check running status and wait for completion:**
   ```bash
   ps aux | grep fclr_risk07_recalibration | grep -v grep
   ls -la research_state/session_20261207T133351Z/fclr_risk07_recalibration_20261207T133351Z.{json,md}
   ```

2. **If artifacts present, verify non-empty and run gate:**
   ```bash
   python3 scripts/check_handoff_heavywork_gate.py
   ```

3. **Confirm program closure:**
   ```bash
   python3 scripts/next_campaign_status.py
   ```

4. **After gate PASS + closure confirmed, begin FCLR-LIQ-RISK-PROGRAM-CLOSURE-01** under one fresh `session_<UTC>/` emitting the full closure artifact set (closure protocol freeze, negative-results synthesis, frontier exhaustion audit, negative-results preservation, meta-analysis triad, independent stdlib recompute, evidence_audit alias, non-empty trigger check). No zero-byte placeholders.

**THIS IS THE FINAL MANDATORY WORK SEQUENCE. The program is closed. No new campaigns will be created. The only acceptable outcome is the two RISK-07 artifacts emitted and the gate passing, followed by program closure.**