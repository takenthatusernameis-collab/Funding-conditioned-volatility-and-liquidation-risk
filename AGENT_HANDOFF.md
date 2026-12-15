# AGENT HANDOFF — 2026-12-15T19:47:30Z
## Funding-Conditioned Volatility and Liquidation Risk — Next Session Initial Task

---

### PROGRAM STATE: CLOSED_TERMINAL
**Structural closure** (fclr_final_structural_closure_20261203T093003Z): `NO_CLAIM_WORTHY_RESULT_PROMOTABLE; ALL_P1_P2_P3_SEALED`
All 68 enumerated experiments/hypotheses/sealed verdicts have `section_17_promotion_met=false` and every §17 condition `false`.
**4 reopen triggers remain OPEN** (machine-checkable, `do_not_act_until_satisfied=true`):
1. `GATE4_BRANCH_1` — external/legal evidence (fclr016_v5_terms_evidence_RESOLVED_*.json)
2. `NEW_OBSERVED_LIQUIDATION_SOURCE` — admissibility audit (≥5 instruments, ≥3 blocks OR ≥1 complete month, unauthenticated, provenance/license)
3. `HL_LABEL_EXTENSION` — verified post-2026-10-31 ironflow labels, ≥100 days depth
4. `EXPANSION_ROBUSTNESS_REDO` — newly preregistered design: LOIO ≥6/8, placebo true > 95th pctl null (forbidden: re-scoring sealed 19.04%)

**No trigger is satisfied.** Do NOT act on any trigger until its machine predicate is met.

---

### RANK-0 CAMPAIGN: FCLR-VOL-FWD-02 (Forward Volatility Look 2)
**experiment_frontier.json rank 0**: `FCLR-VOL-FWD-02-20261212T091813Z`
- `status`: `READY_EXECUTE` | `program_status`: `ACTIVE` | `last_verdict`: `LOOK_1_NOT_SUPPORTED`
- **Time-gated EXECUTE only**: December 2026 daily cells + fundingRate-2026-12 monthly + 168h secondary maturity complete **2027-01-08**
- **Phase**: `PREP_COMPLETE_EXECUTE_PENDING` (vol_fwd_campaign_status)
- **PREP complete through advance-13** (session_20261215T013443Z):
  - 930 cache cells sha-verified, 380 remainder (Dec-14/Dec-15 markPriceKlines + fundingRate-2026-12 still HTTP 404)
  - Look-3 prereg **FROZEN** as sidecar: `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 e7859748) — campaign FCLR-VOL-FWD-03-20261214T080559Z, EXECUTE on/after 2027-02-08 **binds it, do NOT re-freeze**
  - Driver self-test 39/39, staging helper 12/12 (incl. CLI in-place staging checks)
  - Gate anti-churn baseline ratcheted to advance-13 (driver 37, staging 12)

---

### CAMPAIGN GATE (fclr_campaign_gate.py --arm all): 17/19 PASS
**Blocking (non-fatal for forward campaign):**
- `A3_panel` FAIL — no `tracka_vol_fullhist_panel_*.parquet` on disk
- `A3_report` FAIL — build report lacks `panel_sha256`
*These are Arm A (P1 primary) artifacts already consumed; Arm F (forward) checks F0–F6_deep all PASS.*

---

### EXECUTABLE FRONTIERS (next_campaign_status.py): **NONE**
- **Binance 5-symbol**: 2024-01/02 ready but train-infeasible (missing 2023-11/12) — **traps, do NOT propose**
- **Hyperliquid bulk (ironflow)**: 2025-05..2026-10 on disk, but tested windows consume all feasible spans:
  - 2025-05-25..2026-01-17 (Arm A/B FullHist)
  - 2026-01-18..2026-04-30 (Forward reserve — exhausted by TRACKA-LIQ-XSEC-FORWARD + TRACKA-VOL-FORWARD)
  - 2026-05-01..2026-08-06 (FCLR-011 sealed PASS + FWD-VOL-011-CONFIRM)
  - 2026-08-03..2026-10-31 (FWD-VOL-011-CONFIRM forward walk — NOT_REPLICATED)
- **Hyperliquid extended** (candles+funding+events): 12 usable months (2025-11..2026-10) but all inside tested windows — **0 feasible runs**

**No 3-block pre-registered design is feasible in any data domain.** The only remaining heavy work is the time-gated FCLR-VOL-FWD-02 EXECUTE.

---

### MANDATORY NEXT SESSION ACTIONS

#### IF BEFORE 2027-01-08 (current date: 2026-12-15):
**Only PREP-advance sessions are valid.** Do NOT attempt EXECUTE.
1. Run `scripts/prepare_volfwd_session.py --downloads --deliverable-check --deliverable-staging-check --deliverable-description "PREP-advance-<N> <purpose>"` to create the session directory with mechanised copy-forward + audit-trigger/prose rewiring (never hand-copy scripts, never hand-rewrite audit block).
2. In the new session: probe remainder cache (Dec-14/Dec-15 markPriceKlines, fundingRate-2026-12), extend backfill, harden driver/staging checks.
3. Run `scripts/check_handoff_heavywork_gate.py` — it enforces the vol_fwd two-phase binder (PREP now, EXECUTE after 2027-01-08).
4. Run `scripts/next_campaign_status.py` — verify `vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING"` and `active_heavy_work == true`.
5. **Root-level research_state/*.md|*.json at 498/500 cap (2 slots left). Do NOT write root-level files.**

#### IF ON/AFTER 2027-01-08:
**EXECUTE FCLR-VOL-FWD-02 forward look 2 in ONE fresh session.**
1. Create session via `scripts/prepare_volfwd_session.py` (incl. `--downloads` rewiring + `--deliverable-check` section-2C rewiring).
2. `pip install -r requirements.txt` **first** (driver preflight enforces deps: numpy 2.5.5/pandas 3.1.2/scipy 1.18.1 verified present 2026-12-13 but fresh runner needs install).
3. Run driver `fclr_volfwd_execute_driver_<UTC>.py --preflight` — refuses until `frontier panel_and_funding_complete=true` (daily + funding-monthly split readiness + premium-repair --repair-flagged + look-3 scaffold prereg-chain binds advance-8 key + generic prereg-chain preservation + dynamic latest-prior derivation).
4. Driver `--build-prereg` produces EXECUTE prereg (sha256 dad73e60... from advance-6 locked).
5. Driver `--stage-eval` / `--stage-recompute` staging dress rehearsal (CLI in-place checks must pass).
6. Full EXECUTE artifact set: evaluation JSON + markdown + panel + build report + evidence audit + trigger check.
7. **Never re-score consumed windows** (2024-01/02 are train-infeasible traps; 2024-03/04/05/2025-01 in TESTED_WINDOWS from VOL-BACKFILL; 2025-06/11/12, 2024-06 in TESTED_WINDOWS from disjoint cells; 2026-11 in TESTED_WINDOWS from VOL-FWD look 1).
8. **Never re-open sealed holdouts** (2026-05..2026-10 exhausted per FCLR-FINAL-HOLDOUT-01 + FCLR-011 + FWD-VOL-011-CONFIRM).

---

### FORBIDDEN ACTIONS (gate-enforced, observed violations cause session FAIL)
- ❌ Re-probe dead discovery endpoints (SSRN HTTP 403 permanent)
- ❌ Re-score any consumed/sealed test window (all in TESTED_WINDOWS / BULK_TESTED_WINDOWS)
- ❌ Write root-level `research_state/*.md|*.json` (498/500 cap)
- ❌ Leave a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL)
- ❌ Hand-copy the 8 stage scripts or the frozen look-3 sidecar (use `prepare_volfwd_session.py`)
- ❌ Re-freeze look-3 prereg (sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` is final)
- ❌ Threshold-shop, relabel exploratory as confirmatory, create new campaigns without trigger satisfaction
- ❌ Act on any reopen trigger until its machine predicate is satisfied (all 4 have `do_not_act_until_satisfied=true`)

---

### VERIFICATION COMMANDS (run at session start)
```bash
python3 scripts/next_campaign_status.py --json      # confirms no feasible 3-block frontiers, vol_fwd active_heavy_work=true
python3 scripts/fclr_campaign_gate.py --arm all     # Arm F (F0-F6_deep) must all PASS
python3 scripts/check_handoff_heavywork_gate.py     # vol_fwd two-phase binder enforcement
```

---

### SESSION NAMING
Name the session directory `session_<UTC>` (e.g., `session_20261215T194730Z`) and record it in this file's next update. The stale-handoff gate checks `AGENT_HANDOFF.md` for a non-empty latest session entry.

---

**This handoff is the single durable truth. The next agent must execute the heavy work (FCLR-VOL-FWD-02 EXECUTE when time-gate opens, or PREP-advance before then) and cannot avoid it. All other paths are closed.**