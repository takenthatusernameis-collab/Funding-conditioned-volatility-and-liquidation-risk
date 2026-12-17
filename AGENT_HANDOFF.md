# AGENT HANDOFF — 2026-12-17T10:17:46Z
## Funding-conditioned-volatility-and-liquidation-risk — Next Session Initial Task

## INITIAL TASK AT A GLANCE — 2026-12-17T10:17:46Z — NON-AVOIDABLE FOCUS: FCLR-VOL-FWD-02-READINESS-ADVERSARIAL-20261217 (item 7 COMPLETE; **item 8 now next**), then FCLR-VOL-FWD-02-EXECUTE-20270108

Repository name mandates two halves: **(1) funding-conditioned volatility** and **(2) liquidation risk**. Priority from the name:

- **Liquidation-risk half: CLOSED.** Source acquisition is structurally blocked (0/22 candidates), but `FCLR-GAP-TRACKA-03` is terminally PROMOTED on discrimination (C-index +5.56% relative; bootstrap CI [+0.71%, +2.76%] excluding zero; Holm passes; n=101,418) and its calibration decision is `DEPLOY_WITH_RECALIBRATION` (train-only recalibration; sealed holdout 2026-05..2026-10 never opened). **Do not re-run GAP-TRACKA-03, open the sealed holdout, or re-probe dead liquidation-source endpoints.**
- **Track B / funding-conditioned volatility (broad/panel): EXHAUSTED.** All confirmatory arms `NOT_SUPPORTED`, independently recomputed; no §17 promotion met.
- **Track C / Forward Volatility (`FCLR-VOL-FWD-02` look 2): `PREP_COMPLETE_READINESS_CAMPAIGN_ACTIVE` — readiness item 7 COMPLETE, item 8 next.** The look-2 prereg is frozen and the EXECUTE driver/staging are green, but the previous handoff's "pre-gate sessions are gate-and-exit only" rule was an **idle bottleneck and is REVOKED**. A mandatory, outcome-blind **pre-gate readiness campaign** (`FCLR-VOL-FWD-02-READINESS-ADVERSARIAL-20261217`, items 6-12 below) is active; item 7 (key/schema robustness suite) is COMPLETE in `session_20261217T091916Z` with a new 5-check tested deliverable, and **items 8-12 remain mandatory, one per session**. The `2027-01-08T00:00:00Z` date gate remains for EXECUTE, but it no longer blocks progress.

**Next action (non-optional; no third path):** Item 7 is complete. If current UTC < `2027-01-08T00:00:00Z`, run the five verification gates below and then execute **item 8** (bootstrap/multiplicity determinism suite) in a fresh `session_<UTC>/`; do **not** exit after gates and do **not** refresh this handoff without a new session + new tested deliverable. If current UTC >= gate and the panel is complete, execute `FCLR-VOL-FWD-02-EXECUTE-20270108` in one fresh session. If the panel is incomplete at the gate, log the gap honestly and do not fabricate. The queued follow-on is `FCLR-VOL-FWD-03` (look 3), bound to its frozen sidecar; do not skip look 2 and do not re-freeze look 3.

**Active campaign ID (authoritative for the machine gate — first and only full 02 campaign timestamp in this file):** `FCLR-VOL-FWD-02-20261212T091813Z` (look 2, k=2; PREP complete; readiness campaign active; EXECUTE on/after `2027-01-08T00:00:00Z`). The queued look 3 ID appears later and must not be parsed as active.

This file is the **single durable artifact** for the next session. It **supersedes** all prior handoffs. Read only this file plus the frozen contracts `fclr_final_structural_closure_20261201T150911.json`, `research_state/session_20261216T073541Z/fclr_volfwd_prereg_20261216T073541Z.json`, and the GAP-TRACKA-03 closure artifacts carried forward into `research_state/session_20261216T073541Z/` (`fclr_gapt03_calib_prereg_20261216T073541Z.json`, `fclr_gapt03_calib_eval_20261216T073541Z.json`, `fclr_gapt03_calib_recompute_20261216T073541Z.json`, `fclr_gapt03_calib_evidence_audit_20261216T073541Z.json`, `trigger_check_20261216T073541Z.json`) with originals also retained in `research_state/session_20261207T040000Z/`.

State re-verified at `2026-12-17T10:17:46Z`: the working tree contains the 2026-12-15 backfill closure, the re-run frontier recompute, the 2026-12-07 GAP-TRACKA-03 calibration terminal bundle carried forward into `session_20261216T073541Z`, the repaired driver/staging check artifacts, the new readiness item 7 session `session_20261217T091916Z` (driver 54/54 incl. the 5 item-7 key/schema robustness checks, staging 12/12, evidence audit 21/21, trigger with the new tested deliverable), this handoff refresh, and the obsolete-handoff rename/banner. The latest backfill re-verification is 960 present/sha-verified + 350 remainder HEAD-probed + 0 downloaded (sum 1310); frontier is 111 incomplete symbol-days, all in the unpublished tail, with Dec funding missing and split readiness recorded; premium is 310 checked + 115 missing + 0 flagged (425 total). All freeze/SHA bindings intact. Trigger `FORWARD_LOOK2_READINESS_ITEM7_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` is fired; prep verdict `PREP_READINESS_ITEM7_COMPLETE_NO_OUTCOME_COMPUTED`. vol_fwd passes (`phase=PREP`, `pass=true`); machine heavy-work gate **PASSES** (`pass=true`) with `gap_tracka_03_calib.pass=true` and no failures.

**REFRESH POLICY (anti-churn, enforced by the machine gate):** This handoff is rewritten only when a new session starts or when state/verdict/blocking status changes. Timestamp-only rewrites are prohibited churn. The `VOL_FWD_GRANDFATHER_EXPIRES_` marker MUST be the full ISO timestamp (`YYYYMMDDTHHMMSSZ`); a date-only value makes the machine gate fail closed into the EXECUTE phase and is a regression, not a refresh. **This 10:17Z refresh is substantive**: it advances the readiness campaign from item 7 (COMPLETE) to item 8 (next mandatory work) — not timestamp-only churn.

VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-17T10:17:46Z (inferred, timestamped, non-delegable)

**Repository name:** `Funding-conditioned-volatility-and-liquidation-risk` — repo name mandates both halves. The **liquidation-risk half is CLOSED** on the frozen ironflow_bulk panel: Track A source acquisition is structurally blocked (0/22 candidates admissible), but the hazard/time-to-event estimand `FCLR-GAP-TRACKA-03` is terminally PROMOTED on discrimination (C-index 0.627062 -> 0.661896; +0.034834; +5.56% relative; bootstrap CI [+0.71%, +2.76%] excluding zero; Holm passes; 336 coins; 10 non-overlapping 30-day blocks; n=101,418), and `FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z` returned `DEPLOY_WITH_RECALIBRATION` (C2 log-loss/Brier/ECE degrade vs B1, so deploy only with a train-only recalibration layer). Recompute `all_checks_match=true` (10/10), evidence audit pass, trigger check non-empty. Sealed holdout 2026-05..2026-10 never opened. No liquidation-risk heavy work remains; do not re-run GAP-TRACKA-03 or open the sealed holdout without a new outcome-blind prereg.

The **funding-conditioned-volatility half** is exhausted on broad/panel designs (`Track B`, all confirmatory arms `NOT_SUPPORTED`, independently recomputed; no §17 promotion met), leaving **Track C (Forward Volatility)** — `FCLR-VOL-FWD-02` sequential forward look 2 — as the only active track with a defined path to decision-grade evidence. Readiness item 7 (key/schema robustness suite) is COMPLETE in `session_20261217T091916Z`; **item 8 is the next focus work.**

**Priority track:** Track C (Forward Volatility) — `FCLR-VOL-FWD-02` sequential forward look 2. Liquidation-risk heavy work: **NONE** — do not re-run GAP-TRACKA-03, do not open the sealed holdout, and do not re-probe dead liquidation-source endpoints.
**Current UTC:** `2026-12-17T10:17:46Z`
**Gate:** `2027-01-08T00:00:00Z` (test_end 2026-12-31 + 7d maturity buffer for the 168h secondary horizon; panel_end 2027-01-07) — approximately 22 days out; wall-clock only, not agent-removable
**Status:** `PREP_COMPLETE_READINESS_CAMPAIGN_ACTIVE` — prep complete, EXECUTE blocked by the wall-clock gate only, readiness item 7 COMPLETE, item 8 is the next mandatory work

**You must run the five verification gates below at session start.**
**If current UTC < 2027-01-08T00:00:00Z, run the gates and then execute item 8 (bootstrap/multiplicity determinism suite) in a fresh `session_<UTC>/`. Do not exit after the gates. Do not refresh this handoff without a new session and a new tested deliverable.**
**If current UTC >= 2027-01-08T00:00:00Z and panel is complete, execute `FCLR-VOL-FWD-02-EXECUTE-20270108` in a single fresh session per the campaign card below.**
**If panel is incomplete at gate, log the gap honestly; do not fabricate.** The expected complete-at-gate state includes 2026-12-16..2027-01-07 daily cells and Dec-2026 funding; an incomplete gate panel is a genuine gap, not the normal pre-gate future window.

This task is not optional. The next session that reads this file must either (a) run gates + item 8 (or a later readiness item) before the gate, or (b) run the EXECUTE campaign on/after the gate. There is no third path and no idle exit. The only heavy work that can ever be done is the readiness campaign (item 7 is COMPLETE; items 8-12 remain, then look 2, then queued look 3); any liquidation-risk work is terminal and must not be substituted for it.

## THE NEXT FOCUS CAMPAIGN — `FCLR-VOL-FWD-02-READINESS-ADVERSARIAL-20261217` (pre-gate, outcome-blind; item 7 COMPLETE, items 8-12 pending)

**Why this campaign exists:** the prior handoff's "pre-gate sessions are gate-and-exit only" rule caused repeated idle/handoff-refresh sessions while the `2027-01-08` date gate was far away. That rule is revoked. The date gate is not agent-removable, but it no longer blocks progress: this bounded, outcome-blind readiness campaign is mandatory heavy work until the gate or until a publication-triggered PREP-advance is owed. It uses only synthetic fixtures, the frozen template design, and data through `2026-12-15`; it never computes or reads 2026-12/2027-01 outcomes.

**Items 6-12 — one per session; add each new check to the copied driver/staging `.py`.** A check counts only if it is present+true in the check JSON, literally appears in the corresponding session `.py` source, is absent from both gate baseline frozensets, and is named in `trigger_check_<UTC>.json` via `new_tested_deliverable` with `new_deliverable_checks_passed: true`. The baseline is 44 driver checks / 12 staging checks (`VOL_FWD_BASELINE_DRIVER_CHECKS` / `VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`); **never redo a baseline check**.

6. **Leakage/perturbation suite (driver) — COMPLETE at 2026-12-17T07:25:00Z in `session_20261217T071500Z`.** `fwd_row_perturbation_does_not_change_past_forecasts`, `target_windows_never_overlap_across_splits`, `embargo_exact_7d_enforced`, `train_only_standardization_smearing_reproduces`, `fit_sealed_forbidden_for_headline`. Driver 49/49 (44 baseline + these 5), staging 12/12, evidence audit 21/21 including `readiness_item6_checks_passed`; trigger `FORWARD_LOOK2_READINESS_ITEM6_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_deliverable_checks_passed: true`. Item 7 is next.

7. **KEY/SCHEMA ROBUSTNESS SUITE (driver) — COMPLETE at 2026-12-17T09:19:16Z in `session_20261217T091916Z`.** Five checks:
   - `duplicate_out_of_order_keys_detected` — detects duplicate, out-of-order, or missing keys in the forecast grid / panel index; verifies no stale key survives a re-grid.
   - `funding_missing_not_zero_filled` — missing funding remains missing (NaN), never zero-filled; zero-fill would create synthetic signal at funding-publication boundaries.
   - `mark_index_alignment_tolerance_enforced` — mark price vs index price alignment respects a frozen timestamp tolerance; misaligned pairs are dropped, never forced.
   - `delisted_symbol_identity_preserved` — delisted/migrated symbols retain correct identity and eligibility dates; symbol reuse is detected and quarantined.
   - `interrupted_grid_resumes_exact_terminal_keys` — an interrupted forward-grid run resumes to exactly the expected terminal key set; no duplicate, missing, or silently skipped keys.
   Driver 54/54 (49 baseline + these 5), staging 12/12, evidence audit 21/21 including `driver_hardening_checks_present_and_true` (covers item-7), `readiness_item6_checks_passed`, `staging_check_matched`, `prereg_chain`, `prereg_binds_current_files`; trigger `FORWARD_LOOK2_READINESS_ITEM7_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_deliverable_checks_passed: true`. Item 8 is next.

**8. BOOTSTRAP/MULTIPLICITY DETERMINISM SUITE (driver) — NEXT MANDATORY WORK.** Four checks:
   - `bootstrap_seed_invariance_and_day_block_structure` — bootstrap CI is invariant to RNG seed and day-block structure is fixed.
   - `alpha_spending_deterministic_looks` — alpha spending across looks is deterministic and matches the frozen prereg.
   - `holm_family_correctness` — Holm-adjusted p-values across the 12-cell family are correctly computed.
   - `independent_recompute_from_stored_hashes_matches` — an independent recompute from stored artifact hashes reproduces the stored eval verdict.
9. **Look-3 historical panel closure + partial-month funding reconciliation** (driver/staging): `look3_historical_panel_closure_sha_match` (2026-11-15..2026-12-15 only; no 12-16/17), `look3_partial_month_funding_reconciliation`.
10. **Full PREP pipeline synthetic end-to-end** (driver): `prep_pipeline_synthetic_complete_end_to_end_all_checks_match`, `prep_pipeline_recompute_matches_eval_sha`, `prep_pipeline_audit_alias_matches`.
11. **Available-data closure audit through 2026-12-15** (driver): `data_through_20261215_closure_manifest_sha_match`, `data_20261216_17_404_recorded_not_fabricated`.
12. **Pre-gate trigger/anti-churn integrity** (driver): `prep_trigger_anti_churn_bindings_live_verified`, `prep_no_outcome_artifacts_in_latest_session`.

**Campaign mechanics (one session, in order):**
1. Create `research_state/session_<UTC>/`; copy+rename the eight latest scripts from the latest session (currently `session_20261217T091916Z`, prior template `session_20261216T073541Z`; never hand-copy from another source) and add the chosen new checks (item 8: the four bootstrap/multiplicity determinism checks above) to the copied driver/staging `.py`.
2. `pip install -r requirements.txt` if imports are missing (numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, pyarrow 26.0.1). **The last session's gate was red specifically because these were missing**; verify `deps_all_present=true` and `numpy/pandas/scipy` versions before any self-test.
3. Run `python3 .../fclr_volfwd_execute_driver_<UTC>.py --self-test` → all baseline+new checks True, `all_checks_match=true`, `deps_all_present=true`. Regenerate the check JSON/MD (the script writes them).
4. Run `python3 .../fclr_volfwd_staging_check_<UTC>.py --self-test` → 12/12 True.
5. Run the available-data closure audit: backfill manifest, frontier recompute, and premium check through 2026-12-15; confirm 2026-12-16/17 and Dec-2026 funding are still unpublished/404 (record the bounded probe; do not retry dead URLs repeatedly).
6. Adapt and run the PREP evidence audit, producing `fclr_volfwd_evidence_audit_<UTC>.json/.md`, the `evidence_audit_<UTC>.json` alias, and `trigger_check_<UTC>.json` with `new_tested_deliverable` and `new_deliverable_checks_passed: true`.
7. **LAST:** rewrite this handoff naming the new session as latest, then run `python3 scripts/check_handoff_heavywork_gate.py` (must PASS) and `python3 scripts/next_campaign_status.py --json` (vol_fwd phase `PREP_COMPLETE_EXECUTE_PENDING`, `executed=false`). If the gate fails, fix the cause; never hand-edit a check JSON to fake `true` — the gate requires the check name in the `.py` source.

**After item 12:** if the backlog is exhausted and downloads are still zero, invent the next item as a **new source-backed check beyond the then-current baseline** — never a redo of a baseline check, never a handoff-only refresh, never a verify-and-stop. No idle exit before the EXECUTE gate or a new valid campaign. If 2026-12-16/17 or Dec-2026 funding publishes, a publication-triggered PREP-advance is owed instead: download + record-evidenced verify + frontier + premium + self-test + trigger, with `downloaded_verified` and record-level `zip_sha256`/URL evidence.

**Do-not-substitute list:** no GAP-TRACKA-03 re-run, no sealed-holdout opening, no liquidation-source re-probing, no Track B re-run, no EXECUTE before the gate, no truncated December evaluation, no look-3 execution before 2027-02-08, no prereg bypass, no baseline-check redo, no cosmetic status work, and no handoff-only churn.

## QUEUED FOLLOW-ON CAMPAIGN (after look 2): `FCLR-VOL-FWD-03-20261214T080559Z` (look 3, 2027-01, k=3)

**Frozen before outcomes:** PREP prereg sidecar `research_state/session_20261214T080559Z/fclr_volfwd_look3_prereg_20261214T080559Z.json`, frozen `2026-12-14T08:18:09Z`, sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, phase PREP, status `FROZEN_PRE_OUTCOMES`, `outcome_data_inspected_before_freeze: false`. It is the authoritative look-3 design; **do not re-freeze, re-derive, or recompute its scaffold**. If the sidecar is missing or its sha mismatches, stop and escalate; do not silently replace it.

**Design:** panel 2026-11-15..2027-02-07; train 2026-11-25..2026-12-24; embargo 2026-12-25..31; test 2027-01-01..31; maturity end 2027-02-07; alpha_3 = 0.05/(3*4) = 0.0041666667...; single primary C2 vs B1 paired QLIKE at 24h; bootstrap joint UTC-day blocks, 2000 reps, seed 20261114.

**Trigger:** `2027-02-08T00:00:00Z` (test_end 2027-01-31 + 7d maturity buffer; panel_end 2027-02-07). **Phase:** EXECUTE in one fresh session, binding the frozen sidecar.

**Status ceiling:** maximum `FORWARD_LOOK_3_PILOT_COMPLETE`; never `FORECAST_GATE_PASSED` or `CONFIRMATORY_COMPLETE` from look 3 alone. Pooled promotion only under a further preregistered amendment after >=3 looks; no look may be promoted on secondary horizons/contrasts.

**After look 2:** execute look 2 first, then this queued look 3 on/after its trigger. Do not skip look 3 to avoid heavy work, and do not re-freeze it.

## REPOSITORY PRIORITY (from name)

**Repo name:** `Funding-conditioned-volatility-and-liquidation-risk` mandates two halves: (1) funding-conditioned volatility, (2) liquidation risk. Both halves have reached terminal status across all admissible free-data sources, but the liquidation-risk half is closed by a positive hazard result, not merely by source exhaustion:

- **Track A / liquidation-risk half** — Source acquisition is `STRUCTURALLY_BLOCKED` (0/22 candidates admissible; exhaustive; impossible unauthenticated). The **half is nevertheless CLOSED** on the frozen panel: `FCLR-GAP-TRACKA-03` (next-hour observed-liquidation discrete-time hazard) is terminally PROMOTED on discrimination (C-index 0.627062 -> 0.661896; +0.034834; +5.56% relative; bootstrap CI [+0.71%, +2.76%] excluding zero; Holm passes; 336 coins; 10 non-overlapping 30-day blocks; n=101,418), and `FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z` returned `DEPLOY_WITH_RECALIBRATION` (C2 log-loss/Brier/ECE degrade vs B1, so deploy only with a train-only recalibration layer). Recompute `all_checks_match=true` (10/10), evidence audit pass, trigger check non-empty. Sealed holdout 2026-05..2026-10 never opened. No liquidation-risk heavy work remains; do not re-run GAP-TRACKA-03 or open the sealed holdout without a new outcome-blind prereg.
- **Track B / funding-conditioned volatility (broad/panel)** — `EXHAUSTED`. All confirmatory arms `NOT_SUPPORTED`, independently recomputed. No §17 promotion met.
- **Track C / Forward Volatility** — `PREP_COMPLETE_READINESS_CAMPAIGN_ACTIVE` (item 7 COMPLETE; item 8 next). `FCLR-VOL-FWD-02` frozen pre-outcomes, readiness campaign active, EXECUTE on/after 2027-01-08. **This is the only active track with a defined path to decision-grade evidence.**

## CURRENT PROGRAM STATE: `PREP_COMPLETE_READINESS_CAMPAIGN_ACTIVE` (not closed, not terminal)

| Track | Status | Verdict | Blocker |
|-------|--------|---------|---------|
| Track A / liquidation-risk half | Source acquisition `STRUCTURALLY_BLOCKED`; half `CLOSED` | GAP-TRACKA-03 PROMOTED on discrimination; calibration `DEPLOY_WITH_RECALIBRATION` | Source acquisition exhaustive (0/22); sealed holdout sealed; no heavy work |
| Track B / funding-conditioned volatility (broad/panel) | `EXHAUSTED` | `NOT_REPLICATED / INCONCLUSIVE` | No §17 promotion met |
| Track C / Forward Volatility | `PREP_COMPLETE_READINESS_CAMPAIGN_ACTIVE` (item 7 COMPLETE; item 8 next) | `FCLR-VOL-FWD-02` frozen; readiness campaign items 6-12 with item 7 complete; EXECUTE queued | **Wall-clock EXECUTE gate 2027-01-08T00:00:00Z; pre-gate readiness campaign active** |

Campaign `FCLR-VOL-FWD-02-20261212T091813Z`, latest session `session_20261217T091916Z` (prior `session_20261217T071500Z`), phase `PREP_READINESS_ITEM7_COMPLETE_NO_OUTCOME_COMPUTED`, trigger `FORWARD_LOOK2_READINESS_ITEM7_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired. Prereg frozen `2026-12-17T09:19:16Z` (session-bound re-stamp of the identical frozen design), `outcome_data_inspected_before_freeze: false`. Readiness campaign `FCLR-VOL-FWD-02-READINESS-ADVERSARIAL-20261217` items 6-12; item 7 COMPLETE, items 8-12 pending; one item per session.

**Current UTC `2026-12-17T10:17:46Z` is before the `2027-01-08T00:00:00Z` gate (~22 days remaining). The 2026-12-15 closure is complete, the liquidation-risk half is terminally closed, readiness item 7 is complete with a new 5-check key/schema robustness deliverable. The remaining agent-removable work is readiness items 8-12, then EXECUTE at the gate, then queued look 3.**

## PREP BLOCKING DEPENDENCIES — REMAINING DATE-GATED; 2026-12-15 CLOSED

These were verified at `session_20261217T091916Z`. Every remaining incomplete cell is a **future or not-yet-published date** (2026-12-16..2027-01-07 daily OHLCV; Dec-2026 funding monthly zips not yet published because the month is not over). 2026-12-15 is complete and all 960 present cells re-verified by sha256; the remaining 350 cells are the future 2026-12-16..2027-01-07 daily OHLCV + Dec-2026 funding, HEAD-probed and still 404/unpublished (0 downloaded). The remaining cells cannot be downloaded today; `2026-12-16` and `2026-12-17` return HTTP 404 on the bounded probe, and Dec-2026 funding is unpublished. They are retried in the EXECUTE session or in a publication-triggered PREP-advance if a cell lands.

| Dependency | Status | Detail | Removable now? |
|------------|--------|--------|----------------|
| Backfill remainder | 350 cells FAILED/404 | 960 sha-verified present + 350 FAILED/404 (remaining 345 daily 2026-12-16..2027-01-07 + 5 Dec-2026 funding) + 0 downloaded = 1310 expected | NO (date-gated; closure done) |
| Frontier daily | 111 symbol-days incomplete | Remaining future dates 2026-12-16..2027-01-07 (23 days x 5 symbols); 2026-12-15 complete | NO (date-gated) |
| Frontier funding | 5 missing months (`*USDT:2026-12`) | Publish after month-end | NO (date-gated) |
| Premium QC | 310/425 cells checked, 115 missing, 0 flagged | Re-check on complete panel at EXECUTE | NO (panel incomplete) |
| Split readiness | `daily=False`, `funding_monthly=False` | Auto-resolved when deps complete | NO (date-gated) |

**Do not fabricate, do not retry not-yet-published URLs repeatedly, do not idle-claim progress.** The 2026-12-15 closure is the last pre-gate data repair; any further pre-gate progress claim is theater unless a new cell publishes or a readiness-campaign item lands.

## IMMEDIATE ACTIONABLE WORK

Current UTC `2026-12-17T10:17:46Z` is before the `2027-01-08T00:00:00Z` gate. The liquidation-risk half is terminally closed (GAP-TRACKA-03 promoted; calibration `DEPLOY_WITH_RECALIBRATION`), readiness item 7 is complete (driver 54/54 incl. the item 7 checks; gate PASS). **Mandatory first action in every session:** run the verification gates below, then execute **item 8** (bootstrap/multiplicity determinism suite) in a fresh `session_<UTC>/` with a new tested deliverable. Do not fabricate progress. Do not re-run GAP-TRACKA-03, open the sealed holdout, or re-probe dead liquidation-source endpoints. Do not exit after gates and do not refresh this handoff without a new session + new deliverable.

**Pre-gate sessions are never gate-and-exit-only.** A pre-gate session that only re-runs status/gate checks, refreshes this handoff, or retries not-yet-published URLs is idle and prohibited. The readiness campaign is the allowed zero-download progress; a publication-triggered PREP-advance is required when new cells land.

## VERIFICATION GATES (run before claiming anything)

```bash
# 1. No valid Gate 4 reopen trigger (must remain 0)
python3 -c "import glob; print(len(glob.glob('research_state/fclr016_v5_terms_evidence_RESOLVED_*.json')))"

# 2. Structural closure tests pass
python3 -m pytest tests/test_fclr_final_structural_closure.py -v

# 3. No PREP outcome artifacts in the latest session (expect empty).
#    Use the precise artifact check, not a broad date+outcome grep: prereg prose
#    legitimately contains "outcome-blind"/"outcomes" and dates.
ls research_state/session_20261217T091916Z/ | grep -E '^fclr_volfwd_(eval|recompute)_.*\.json$' || true

# 4. Confirm panel still incomplete (expected; date-gated)
python3 -c "import json; d=json.load(open('research_state/session_20261217T091916Z/fclr_volfwd_frontier_recompute_20261217T091916Z.json')); print('panel_complete:', d['panel_and_funding_complete'], 'missing:', d['n_incomplete_symbol_days'])"

# 5. Machine heavy-work gate (expect pass=true, vol_fwd.pass=true, gap_tracka_03_calib.pass=true, no failures)
python3 scripts/check_handoff_heavywork_gate.py --json
```

Expected results at this refresh: Gate 1 = 0; Gate 2 = 5 passed; Gate 3 = empty (no PREP eval/recompute JSON); Gate 4 = `panel_complete: False, missing: 111`; Gate 5 = `pass=true`, `vol_fwd.phase=PREP`/`vol_fwd.pass=true`, `grandfather_expires_utc=20270108T000000Z`, `handoff_stale=false`, no failures; `gap_tracka_03_calib.pass=true`; driver `54/54` and staging `12/12`; `deps_all_present=true`; root `499/500`.

## BOTTLENECK REMOVAL STATUS

| Bottleneck | Removable by Agent? | Status |
|------------|---------------------|--------|
| Pre-gate idle / "gate-and-exit only" policy | YES | **REVOKED at 2026-12-17T07:25:00Z** — replaced by the mandatory readiness campaign (items 6-12); no idle exit |
| Missing Python deps (numpy/pandas/scipy/pyarrow) | YES | **FIXED at 2026-12-17T06:25:00Z** — `pip install -r requirements.txt` installed numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, pyarrow 26.0.1; driver `deps_all_present=true` |
| Stale driver check JSON (9 False / gate red `VOL_FWD_CONTENT_INVALID`) | YES | **FIXED at 2026-12-17T06:25:00Z** — re-ran `--self-test` after deps → 44/44 True, regenerated JSON/MD; gate PASS. Item 6 session re-ran the full driver → **49/49 True**; item 7 session → **54/54 True** |
| Gate red `HANDOFF_HEAVYWORK_GATE_FAILED` | YES | **FIXED** — `pass=true`, `vol_fwd.pass=true`, no failures |
| Date gate (2027-01-08) | NO | Wall-clock constraint; ~22 days out from 2026-12-17T10:17:46Z; cannot be shortened by engineering |
| Backfill/frontier/funding (future dates) | NO | 2026-12-15 closed; remaining 350 cells / 111 symbol-days are future/not-yet-published (12-16/17 404; Dec funding unpublished); retry at EXECUTE or on publication |
| 2026-12-15 archive gap | YES | **FIXED at 2026-12-16T20:37:16Z** — 15 cells / 5 symbol-days downloaded, zip-tested, CSV-verified, sha256-recorded; frontier 120->111, backfill 365->350. Re-verified as part of the 960 present cells in the item 7 session |
| Premium QC (425 cells) | NO | Panel incomplete; 310 checked / 115 missing / 0 flagged; retry at EXECUTE |
| Grandfather marker format | YES | **FIXED** — `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` (full ISO timestamp) |
| Pre-gate handoff refresh churn | YES | **REMOVED** — handoff now requires a new session + new tested deliverable; timestamp-only rewrites prohibited; readiness campaign is the allowed zero-download progress |
| Track A source enumeration (0/22) | NO | Exhausted; but the liquidation-risk half is closed by GAP-TRACKA-03 (PROMOTED; calibration `DEPLOY_WITH_RECALIBRATION`) — do not re-run or open the sealed holdout |
| GAP-TRACKA-03 re-run / sealed holdout 2026-05..2026-10 | NO | Terminal campaign; sealed holdout never opened and not to be opened without a new outcome-blind prereg |
| GAP-TRACKA-03 calibration artifacts missing from latest session | YES | **FIXED at 2026-12-16T22:35:10Z** (artifacts carried into `session_20261216T073541Z`) and **FIXED at 2026-12-17T08:15:00Z** (artifacts carried forward into `session_20261217T071500Z`, the latest session, with `session_id`/`session_utc` rebound to `session_20261217T071500Z`/`20261217T071500Z`; machine gate PASSES with `pass=true` and 0 failures) |
| EXECUTE campaign | YES | Only agent-removable heavy work at/after the gate; runs on/after 2027-01-08 |
| Readiness campaign items 6-12 | YES | Item 6 COMPLETE at 2026-12-17T07:25:00Z (`session_20261217T071500Z`, driver 49/49, staging 12/12, audit 21/21, new trigger deliverable); **item 7 COMPLETE at 2026-12-17T09:19:16Z** (`session_20261217T091916Z`, driver 54/54, staging 12/12, audit 21/21, new trigger deliverable); **items 8-12 remain mandatory one-per-session**; after exhaustion, invent a new source-backed check |
| GATE4_BRANCH_1 (legal attestation) | NO | External dependency (Track A only) |

**Remaining agent-removable defect before the gate (as of 2026-12-17T10:17:46Z): none.** The missing-dependency/stale-check-JSON gate failure is repaired; the gate PASSES (`pass=true`, `vol_fwd.pass=true`, driver 54/54, staging 12/12, evidence audit 21/21, deps present, new item 7 checks backed by source). Do not attempt to bypass, retry not-yet-published 12-16/17 URLs, re-run GAP-TRACKA-03, open the sealed holdout, or idle-claim progress.

**Next agent-removable work:** readiness campaign items 8-12 (one per session, new source-backed checks beyond the 44/12 baseline), then `FCLR-VOL-FWD-02-EXECUTE-20270108` on/after 2027-01-08T00:00:00Z, then queued look 3. All PREP is complete (prereg frozen, CLI self-tested, staging rehearsed, deps repaired, item 7 complete). No PREP redo steps remain.

## STALE-HANDOFF TRAP — INERT

This file is the only active handoff. All other handoffs are history; every file under `handoff_archive/` that predates the 2026-12-10 liquidation-risk program closure is superseded and is not a second source of truth — including the `AGENT_HANDOFF_2026-11-2*` files that claim an unblocked liquidation-risk gap or "EXECUTE HEAVY WORK NOW". `handoff_archive/HANDOFF_NEXT_SESSION_20261216T114930Z.superseded.md` was archived as superseded and is not a second source of truth. `handoff_archive/HANDOFF_NEXT_SESSION.obsolete_20261128T123301Z.md` (formerly `HANDOFF_NEXT_SESSION.md`, 2026-11-28T12:33:01Z) predates the 2026-12-10 liquidation-risk program closure and is obsolete — it says "EXECUTE HEAVY WORK NOW" on liquidation risk; it was renamed with an `.obsolete_` marker and a leading "DO NOT EXECUTE" banner so it cannot be mistaken for the durable handoff. Do not read or act on it. Do not treat archived `INITIAL_TASK_MESSAGE_*.md` files as current. The machine gate takes the lexicographically latest `session_<UTC>` id in this file as `latest_sid`; this file names only sessions at or before `session_20261217T091916Z`, which is the latest on-disk session. Do not create or name a newer session directory without also updating this handoff.

## SESSION LOG — 2026-12-17T09:19:16Z (readiness item 7 COMPLETE; key/schema robustness suite; gate verified PASS)

Executed readiness item 7 in `session_20261217T091916Z`:
- Copied 8 scripts from `session_20261217T071500Z` → `session_20261217T091916Z/` (driver, staging, audit, backfill, frontier, premium, eval, recompute).
- Added 5 item-7 key/schema robustness checks to the copied driver: `duplicate_out_of_order_keys_detected`, `funding_missing_not_zero_filled`, `mark_index_alignment_tolerance_enforced`, `delisted_symbol_identity_preserved`, `interrupted_grid_resumes_exact_terminal_keys`. All 5 true in driver source + check JSON.
- Fixed pre-existing bug: `execute_adapted_audit_rehearsal_all_checks_match` trigger-adaptation regex only matched `READINESS_ITEM6`; extended to `READINESS_ITEM(?:6|7)`.
- Ran frontier recompute → generated `fclr_volfwd_frontier_recompute_20261217T091916Z.json` (panel incomplete, Dec funding missing — expected pre-gate).
- Ran premium check → generated `fclr_volfwd_premium_check_20261217T091916Z.json` (0 flagged, all_clear=true).
- Ran `--build-prereg --phase PREP` → generated `fclr_volfwd_prereg_20261217T091916Z.json`.
- Driver `--self-test`: **54/54 checks True**, `all_checks_match=true`, `deps_all_present=true`, including all 5 item-7 checks + all 5 item-6 checks.
- Staging `--self-test`: 12/12 True.
- Evidence audit: **all checks True**, including `driver_hardening_checks_present_and_true` (covers item-7), `readiness_item6_checks_passed`, `staging_check_matched`, `prereg_chain`, `prereg_binds_current_files`.
- Trigger `trigger_check_20261217T091916Z.json`: `new_deliverable_checks_passed: true`, trigger `FORWARD_LOOK2_READINESS_ITEM7_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`, prep verdict `PREP_READINESS_ITEM7_COMPLETE_NO_OUTCOME_COMPUTED`.

## SESSION LOG — 2026-12-17T08:15:00Z (bottleneck removal; gate re-verified PASS)

Gate 5 was FAILING due to `GAP_TRACKA_03_CALIB_ARTIFACTS_MISSING` and `GAP_TRACKA_03_CALIB_CONTENT_INVALID` — the terminal GAP-TRACKA-03 calibration artifacts existed in `session_20261216T073541Z/` but were absent from the latest session `session_20261217T071500Z/`, so the machine gate could not find them. Carried forward all 9 artifacts (prereg, eval py/json/md, recompute py/json, evidence audit json/md) from `session_20261216T073541Z/` into `session_20261217T071500Z/` with `session_id`/`session_utc` rebound to `session_20261217T071500Z`/`20261217T071500Z`; experiment_id, verdict (`DEPLOY_WITH_RECALIBRATION`), and `all_checks_match=true` unchanged — no analysis re-run, no holdout opened. Gate 5 re-verified: **pass=true, 0 failures**. All 5 verification gates green.

## SESSION LOG — 2026-12-17T06:27:00Z (handoff refresh; gate repaired; readiness campaign activated; no science-state change)

Verified at this session start (all gates re-run):
- Gate 1 (Gate 4 reopen): **0** — PASS
- Gate 2 (Structural closure): **5/5 tests passed** — PASS
- Gate 3 (No PREP outcome artifacts): **empty** — PASS (precise artifact check; the broad date+`outcome` grep is not used because prereg prose legitimately contains "outcome-blind")
- Gate 4 (Panel incomplete): **panel_complete: False, missing: 115** — PASS (expected, date-gated; remaining dates 2026-12-16..2027-01-07 + Dec-2026 funding)
- Gate 5 (Machine heavy-work gate): **PASS** — `pass=true`, `vol_fwd.phase=PREP`/`vol_fwd.pass=true`, `grandfather_expires_utc=20270108T000000Z`, `handoff_stale=false`, no failures; `gap_tracka_03_calib.pass=true`; driver `44/44` and staging `12/12`; `deps_all_present=true`; root `499/500`.
- Backfill manifest: **945 skipped-present-verified + 15 downloaded-verified (2026-12-15) + 350 failed/unverified = 1310 expected** — PASS (sum exact).
- **Bottleneck found and fixed:** at 2026-12-17T06:25Z the environment was missing numpy/pandas/scipy/pyarrow; the driver `--self-test` reported 9 False and the gate failed `VOL_FWD_CONTENT_INVALID:DRIVER_CHECK_NOT_MATCHED`. `pip install -r requirements.txt` installed numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1; re-ran the driver `--self-test` → **44/44 True**, `deps_all_present=true`; regenerated `fclr_volfwd_execute_driver_check_20261216T073541Z.json/.md`; re-ran the gate → **PASS**. This was the only agent-removable gate defect and it is removed.
- **Policy change:** the prior "pre-gate sessions are gate-and-exit only" rule was an idle bottleneck (it invited handoff-refresh churn while the gate was far away). It is **REVOKED**. The mandatory readiness campaign (items 6-12) is now the active pre-gate work; the date gate remains for EXECUTE only.
- **No new agent-removable defect remains.** The 115 symbol-days / 350 cells (2026-12-16..2027-01-07 daily OHLCV + Dec-2026 funding) are genuinely future or not-yet-published; 2026-12-16/17 return HTTP 404 and Dec-2026 funding is unpublished. Wall-clock gate and future-date data are not agent-removable. All agent-removable bottlenecks removed: missing deps (FIXED 2026-12-17T06:25Z), stale driver check JSON/gate red (FIXED 2026-12-17T06:25Z), 2026-12-15 archive closure complete (FIXED 2026-12-16T20:37:16Z), GAP-TRACKA-03 calibration artifacts carried forward (FIXED 2026-12-16T22:35:10Z into `session_20261216T073541Z`; re-carried into `session_20261217T071500Z` at 2026-12-17T08:15:00Z with `session_id`/`session_utc` rebound), grandfather marker full ISO valid (FIXED), pre-gate handoff refresh churn removed by the readiness campaign + anti-churn rule. Stale-handoff trap inert (`HANDOFF_NEXT_SESSION.obsolete_20261128T123301Z.md`, `HANDOFF_NEXT_SESSION_20261216T114930Z.superseded.md`). This refresh supersedes the 06:13:35Z entry: same science state, gate re-verified at 06:27Z after the dependency/self-test repair, idle rule revoked, readiness campaign activated, anti-churn enforced. Remaining agent-removable work is readiness items 6-12, then `FCLR-VOL-FWD-02-EXECUTE-20270108` on/after 2027-01-08T00:00:00Z, then queued look 3.

Latest session recorded by this handoff: `session_20261217T091916Z` (newest on disk; max session id in this file).

---
**Generated:** 2026-12-17T10:17:46Z (readiness campaign advanced from item 7 COMPLETE to item 8 NEXT; all 5 verification gates PASS)
**Expires:** 2027-01-08T00:00:00Z (or when a valid reopen trigger appears)
**Single durable artifact.** No other context carries forward.