# AGENT HANDOFF — Single Durable Handoff for Next Agentic Session
REFRESH_UTC: 2026-12-19T06:13:32Z (20261219T061332Z) — item 18 LANDED in session_20261219T051911Z (advance-37 COMPLETE: look3_execute_driver_premium_sha_binding_refuses_at_gate, driver-kind; driver 58/58, staging 21/21, audit 20/20 all_checks_match=true; prereg sha256 afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef; trigger FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108 with new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate and new_deliverable_checks_passed=true). Anti-churn baseline ratcheted to session_20261219T051911Z/58-21 (item 18 added to the gate driver frozenset; gate constants updated; gate PASS re-verified at this refresh: heavy_session=session_20261219T051911Z session_ok=True root=499/500). This refresh removed the last frontier/triage prose bottlenecks: rank-0 experiment_frontier.json blockers/latest_heavy_session/next_unfinished_task/evidence.prep_advance37_* and the handoff's stale advance-36/021449Z/57-21 anchors were re-synced to advance-37/item 18 / 051911Z / 58-21, with next focus advanced to PREP-advance-38/item 19; session triage and key-file pointers corrected. experiment_frontier.json re-synced; next focus campaign advanced to item 19. This is an announcing refresh, NOT item 19; after 2026-12-19T12:00:00Z a still-051911Z latest fails closed with PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE. Gate PASS confirmed (check_handoff_heavywork_gate.py PASS).

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP-advance-36 COMPLETE (item 17 LANDED in session_20261219T021449Z), PREP-advance-37/item 18 COMPLETE (item 18 LANDED in session_20261219T051911Z, before hard deadline 2026-12-19T12:00:00Z), advance-38/item-19 NEXT
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T06:13:32Z)

**BOTTOM LINE (read first):** Item 18 (advance-37) has LANDED in `session_20261219T051911Z` (driver-kind `look3_execute_driver_premium_sha_binding_refuses_at_gate`; driver 58/58, staging 21/21, audit 20/20, gate PASS, baseline ratcheted 58-21). The next heavy increment is therefore **PREP-advance-38 / item 19** (one new source-backed check beyond the 58/21 baseline, never a redo) in a fresh `session_<UTC>/` copied from `session_20261219T051911Z` before 12:00Z. No other blocked session needs work; do not reopen liquidation-risk or terminal BROAD/CORR/STRESS/JUMP arms. A handoff-only refresh with no new session never counts as item 19 and fails the gate after 2026-12-19T12:00:00Z (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).

**Repository-name inference:** 'Funding-conditioned-volatility' is the rank-0 ACTIVE half (FCLR-VOL-FWD-02 forward accrual); 'liquidation-risk' is terminal/CLOSED on the frozen panel. Item 18 landed before the hard grandfather expiry 2026-12-19T12:00:00Z, so the item-18/19 window is satisfied; do not treat the session as idle. The next heavy increment is therefore **PREP-advance-38 / item 19** (one new source-backed check beyond the ratcheted 58/21 baseline) in a fresh `session_<UTC>/` copied from `session_20261219T051911Z`. Do not reopen terminal BROAD/CORR/STRESS/JUMP or liquidation-risk arms.

**Next mandatory action:** PREP-advance-37 is COMPLETE — `session_20261219T051911Z` landed exactly one new source-backed driver-kind check, `look3_execute_driver_premium_sha_binding_refuses_at_gate` (item 18), driver 58/58, staging 21/21, audit 20/20 `all_checks_match=true` with `new_deliverable_checks_passed=true` bound to item 18, prereg sha256 `afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate` and `new_deliverable_checks_passed=true`. The anti-churn baseline is ratcheted to `session_20261219T051911Z` / 58 driver / 21 staging, and the gate constants were updated with item 18. The next mandatory action is **PREP-advance-38 / item 19** (one new source-backed check beyond the 58/21 baseline, never a redo) from template `session_20261219T051911Z`.

**Bottleneck status at this refresh:** No blocked or inefficient session requires intervention. The single heavy action remains PREP-advance-38/item 19 (one new source-backed check beyond the ratcheted 58/21 baseline, never a redo), template `session_20261219T051911Z` (advance-37, item 18 LANDED), baseline `session_20261219T051911Z`/58-21. This refresh removed the last stale-prose bottlenecks: rank-0 `experiment_frontier.json` `blockers`/`latest_heavy_session`/`next_unfinished_task` still named advance-35/234500Z/57-20 or advance-36/021449Z/57-21 while the live state was advance-37/051911Z/58-21, and the handoff's lower sections still carried advance-36/item 17 anchors; all were re-synced to advance-37/item 18 / 051911Z / 58-21 with next focus advanced to PREP-advance-38/item 19, and `evidence.prep_advance37_*` was added. Incomplete/quarantined sessions `session_20261218T111100Z` (backfill-only, no prereg/trigger/audit) and `session_20261217T083221Z` (never) remain explicitly excluded from template selection. This is an announcing refresh, not item 19; it is exempt from the anti-churn gate only before 2026-12-19T12:00:00Z and never counts as an advance. Archive quarantines are historical, not template candidates.

**HARD DEADLINE (gate-enforced):** `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. Item 18 landed before it (session_20261219T051911Z created 2026-12-19T05:19:11Z), so the item-18/19 window is satisfied. After it, a still-051911Z latest without a new heavy session FAILS the heavy-work gate (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`). A handoff-only refresh is INVALID as an advance at any time; before 2026-12-19T12:00:00Z it is merely an announcing refresh exempt from the anti-churn gate, and it never counts as item 19. Continue PREP advances until the EXECUTE gate 2027-01-08T00:00:00Z.

**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-ADV38-ITEM19-20261219T052812Z` — land PREP advance-38 with exactly one new source-backed check beyond the ratcheted 58/21 baseline in a fresh `session_<UTC>/` copied from `session_20261219T051911Z`. Explicit directions are present in this handoff (inherited, not absent), but the campaign is nevertheless mandatory and machine-enforced: the gate fails a still-051911Z latest after 2026-12-19T12:00:00Z with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, so a future agent cannot avoid the heavy work by refreshing prose. Exit criteria: trigger names the new check with `new_deliverable_checks_passed=true`; driver 59/59, staging 21/21 (driver-kind) or driver 58/58, staging 22/22 (staging-kind); audit 20/20 `all_checks_match=true`; new prereg sha; `prereg_binds_current_files` true; handoff rewritten LAST; `experiment_frontier.json` re-synced to advance-38/item 19; `scripts/check_handoff_heavywork_gate.py` PASS; anti-churn baseline ratcheted to the new session/59-21 (driver-kind) or /58-22 (staging-kind). The campaign ID timestamp 20261219T052812Z is the initial announcement stamp; this refresh does not renumber it. The anti-churn baseline is ratcheted to `session_20261219T051911Z` / 58 driver / 21 staging, so item 19 must be genuinely new beyond it.

**Chosen route for item 19:** not pre-approved; item 19 must be invented at the advance-38 session and verified absent from both the 051911Z scripts and both gate baseline frozensets (58 driver / 21 staging). A safe direction is a look-3 EXECUTE preflight path not covered by items 8-18 (all items 8-18 are now in the 051911Z scripts and the gate baseline frozensets). A genuinely new item 19: the driver's `--preflight-look3` itself re-verifies the frontier JSON sha256 binding against its prereg `frontier_recompute_json_sha256` binding (driver-level frontier integrity) and refuses EXECUTE_READY on frontier sha-drift even when the frontier is otherwise complete and the premium is clean (n_flagged=0, all_clear=true, n_missing_cells=0, n_cells_checked=425), restoring matching sha passes. This is distinct from item 17 (staging-level frontier sha-drift where preflight passes but staging refuses) and item 18 (driver-level premium sha-drift). Do not copy item 18 (`look3_execute_driver_premium_sha_binding_refuses_at_gate`) or any earlier item; a name that is new but semantically a redo would still fail the handoff's never-redo rule and should be replaced. (If new December upstream cells are published instead, use the `--downloads` route with record-evidenced zip sha256+URL per record.) Proposed check name (verify absence before use): `look3_execute_driver_frontier_sha_binding_refuses_at_gate`.

**Do NOT use any landed item name** (`look3_execute_preflight_boundary_all_checks_match`, `look3_execute_staging_boundary_all_checks_match`, `look3_execute_staging_pipeline_e2e_all_checks_match`, `look3_execute_preflight_repair_required_at_gate`, `look3_execute_preflight_incomplete_frontier_refuses_at_gate`, `look3_execute_preflight_missing_premium_cells_flags_at_gate`, `look3_execute_preflight_funding_readiness_refuses_at_gate`, `look3_execute_preflight_budget_exhaustion_refuses_at_gate`, `look3_execute_preflight_premium_sha_drift_refuses_at_gate`, `look3_execute_preflight_frontier_sha_drift_refuses_at_gate`, `look3_execute_driver_premium_sha_binding_refuses_at_gate`): these are baseline items 8-18, now in the 051911Z scripts and in the gate baseline frozenset (58/21). Declaring any of them now would fail the prepare helper's baseline/redo refusal and would be a copy-forward, not new work.

**Route (choose ONE, mutually exclusive):**
1. `--downloads` — only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0` and every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) is still 404 as of 2026-12-18T23:45:00Z, so this route is expected to fail anti-churn unless publication actually lands.
2. `--deliverable-check` (driver-kind, CHOSEN) — invent ONE new driver-level source-backed check (item 19 above), absent from both gate baseline frozensets (58/21). A staging-kind variant via `--deliverable-staging-check` is possible but NOT recommended because items 8-18 already occupy the staging-kind pattern; if ever used, it must be a genuinely new staging check and the counts swap to driver 58/58, staging 22/22.

**Execution command (dry-run first; substitute a genuinely new item-19 check name after verifying it is absent from the 051911Z scripts and both gate frozensets):**
```bash
python3 scripts/prepare_volfwd_session.py --advance 38 --template-session session_20261219T051911Z --deliverable-check look3_execute_driver_frontier_sha_binding_refuses_at_gate --deliverable-description "driver-level look-3 preflight frontier-JSON sha256 binding re-verification that refuses EXECUTE_READY on frontier sha-drift while the frontier is complete and the premium is clean" --dry-run
```
If dry-run clean, remove `--dry-run` and run for real. For driver-kind, land the item-19 check in the copied driver `.py` BEFORE its self-test (the helper only rewires audit references; it invents no rehearsal code), extend the copied driver self-test fixture tuples / E2E `_current_deliverable` if the rehearsal names the current deliverable, run driver/staging/audit self-tests (driver 59/59, staging 21/21, audit 20/20), build the PREP prereg, run the adapted audit/trigger, and **rewrite AGENT_HANDOFF.md LAST** with a fresh `REFRESH_UTC` at or after 2026-12-19T06:13:32Z (this refresh's stamp; any future session must not reuse or go below it), then pass `scripts/check_handoff_heavywork_gate.py`.

**Anti-Churn Guard (CRITICAL):**
- Gate baseline is ratcheted to **`session_20261219T051911Z` / 58 driver / 21 staging** (items 8-18 in the frozensets; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` and the gate driver frozenset updated with item 18).
- Copy-forwarding the 58/21 set **will FAIL** as advance-38 (zero new work detected).
- Item 19 **must be invented at the advance-38 session**, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).
- The baseline grandfather is **time-boxed**, not "satisfied by advances": `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. Before it, the announcing refresh is exempt; after it, a still-051911Z latest fails closed. The main phase marker `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` only controls PREP vs EXECUTE, not the anti-churn deadline. For this driver-kind item 19 the post-advance baseline is 59 driver / 21 staging.

**Deadline:** Hard item-19 window **2026-12-19T12:00:00Z** (baseline grandfather expiry; item 18 already landed before it). EXECUTE look 2 gate: **2027-01-08T00:00:00Z**. Look-3 EXECUTE bind: **2027-02-08T00:00:00Z** (frozen sidecar; do not re-freeze). A handoff-only refresh with no new session does not count as an advance and fails the gate after the item-19 deadline; before 2026-12-19T12:00:00Z it is an exempt announcing refresh, not item 19.

**Item 14 probe evidence (2026-12-18T21:36:57Z, driver `fclr_volfwd_execute_driver_20261218T194437Z.py --preflight-look3`, fake now `2027-02-08T00:00:00Z`)**

Incomplete-funding / daily-complete fixture (before restore):
```
"frontier_complete": false,
"frontier_reasons": ["funding monthly incomplete (funding_missing=[...5 symbols 2026-12...])"],
"daily_panel_complete": true,
"funding_monthly_complete": false,
"premium_complete_clear": true,
"EXECUTE_READY": false
```
Restored-funding fixture (after setting `funding_missing=[]`, `funding_monthly_complete=true`, `panel_and_funding_complete=true`):
```
"frontier_complete": true,
"daily_panel_complete": true,
"funding_monthly_complete": true,
"premium_complete_clear": true,
"EXECUTE_READY": true
```
These are the exact assertions item 14 encoded (synthetic fixture only; no outcome read).

**Item 16 evidence (session_20261218T234500Z, advance-35):** premium-check-JSON-sha-drift refusal fixture (complete frontier, 425 premium cells clean, n_flagged=0/all_clear=true/n_missing_cells=0, premium JSON sha256 drifted from prereg binding) that staging detects and refuses EXECUTE_READY even though preflight_look3 passes; restoring matching sha passes — distinct from item 15 (budget exhaustion, n_flagged=1) and items 11-14 (repair/incomplete/missing/funding).

**Item 17 evidence (session_20261219T021449Z, advance-36):** frontier JSON sha-drift refusal fixture (complete frontier + clean 425 premium cells, n_flagged=0/all_clear=true/n_missing_cells=0, n_cells_checked=425; frontier JSON sha256 drifted from prereg `frontier_recompute_json_sha256` binding) that staging detects and refuses EXECUTE_READY even though preflight_look3 returns EXECUTE_READY=true (preflight does not re-verify the frontier binding); restoring matching sha passes — distinct from item 16 (premium sha-drift) and items 11-15 (flags/missing/frontier/funding/budget).

---

## EXECUTIVE SUMMARY

All traditional 3-block kline frontiers are EXHAUSTED (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The only executable heavy work is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**PREP-advance-35 (item 16) is COMPLETE** in `session_20261218T234500Z`: the check `look3_execute_preflight_premium_sha_drift_refuses_at_gate` was landed (staging 20/20), driver 57/57, audit 20/20 `all_checks_match=true` with `staging_deliverable_present_and_true` bound to item 16, prereg sha256 `d24dfd79cd7f68c7f6d1182cab77ee634d6b1f5492bceb4577a561e280903027`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE35_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`.

**PREP-advance-37 (item 18) is COMPLETE** in `session_20261219T051911Z`: the check `look3_execute_driver_premium_sha_binding_refuses_at_gate` was landed (driver-kind; driver 58/58, staging 21/21, audit 20/20 `all_checks_match=true` with `new_deliverable_checks_passed=true` bound to item 18, prereg sha256 `afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate` and `new_deliverable_checks_passed=true`.

**Next session MUST execute PREP-advance-38 with item 19** (one new source-backed check beyond the 58/21 baseline, never a redo). The ratcheted anti-churn baseline is advance-37 itself (`session_20261219T051911Z`/58-21); for this driver-kind item the post-advance baseline will be 59-21; the baseline grandfather is time-boxed to 2026-12-19T12:00:00Z and is NOT satisfied by advance-29/30/31/32/33/34/35/36/37 completion.

**Counts note:** the actual latest-session counts are **driver 58/58, staging 21/21, audit 20/20**. The audit check count is 20 because `staging_deliverable_present_and_true` is a single key reassigned across advances; its current value is bound to item 18 and is true. For the driver-kind item 19 the post-advance counts are 59/59 driver, 21/21 staging, 20/20 audit.

---

## BOTTLENECK REGISTER (removed or closed this refresh)

| Bottleneck | Status | Removal / guard |
|---|---|---|
| Stale frontier prose: rank-0 `blockers`, `frontier_sync`, and `evidence.latest_heavy_session` still named advance-35 / `session_20261218T234500Z` / 57-20 although advance-36/item 17 was LANDED | REMOVED | `experiment_frontier.json` rank-0 re-synced to advance-36 / 021449Z / 57-21; `evidence.prep_advance36_*`, `next_focus_campaign_item_18`, and the new `last_refresh` added; `next_campaign_status.py` now reports the true advance-36 state |
| Stale mandatory-next-action heading and template anchors still pointed at advance-36/item 17 and 234500Z although item 17 was LANDED and 021449Z was latest | REMOVED | Heading re-pointed to PREP-advance-37/item 18; 'still-234500Z' and 'Latest valid = 234500Z' constraints re-pointed to 021449Z; bottom refresh log updated in this refresh |
| Driver self-test fixture did not know the new staging check: the fake-session staging tuple and the E2E `_current_deliverable` tuple were hardcoded to items 8-16, so landing item 17 produced false E2E rehearsals | REMOVED | Both tuples extended with `look3_execute_preflight_frontier_sha_drift_refuses_at_gate`; copied driver self-test restored to 57/57 (recorded in session_20261219T021449Z) |
| Incomplete/quarantined sessions that could be mistaken for templates (`session_20261218T111100Z` backfill-only, `session_20261217T083221Z` never) | CLOSED | Session triage explicitly marks them NEVER / not templates; `prepare_volfwd_session.py` selects the latest complete template (021449Z), never these |
| Handoff-only refresh dodge (prose refresh with no new heavy session presented as satisfying the window) | CLOSED (time-boxed) | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T12:00:00Z`: before it an announcing refresh is exempt; after it a still-021449Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`) |
| Root-churn cap near limit (499/500 root md+json) | MONITORED | All new artifacts go under `session_<UTC>/`; no root-level `research_state/*.md|*.json` additions; the frontier JSON was edited in place without adding root entries |
| Gate `.md` artifact gap on latest heavy session (`fclr_volfwd_frontier_recompute_<UTC>.md`, `fclr_volfwd_premium_check_<UTC>.md` missing → `VOL_FWD_ARTIFACTS_MISSING`, gate FAIL) | REMOVED | Both `.py` scripts regenerate their sibling `.json`/`.md` reports in `research_state/session_20261219T021449Z/`; running them restored both `.md` files; `check_handoff_heavywork_gate.py` now PASS (root=499/500, heavy_session=021449Z, session_ok=true) |
| Multiple/blocked sessions stalled on the same item-19 window | CONSOLIDATED | Single durable handoff (`AGENT_HANDOFF.md`) is the only gate input; one mandatory focus campaign (advance-38/item 19) with one route choice and a hard deadline |
| Gate constant/handoff inconsistency (anti-churn baseline constant on disk still `session_20261218T234500Z`/57-20 while handoff claimed `session_20261219T021449Z`/57-21; item 17 missing from `VOL_FWD_BASELINE_STAGING_CHECKS`) | FIXED | `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` updated to `session_20261219T021449Z` and `look3_execute_preflight_frontier_sha_drift_refuses_at_gate` added to the staging frozenset in `scripts/check_handoff_heavywork_gate.py`; gate still PASS (baseline session exempt while grandfather unexpired); advance-37 now forced to invent item 18 genuinely new beyond item 17 |
| Post-deadline fail-close (after 2026-12-19T12:00:00Z) | ARMED | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`: after it, a still-051911Z latest fails closed with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`; no handoff-only/prose-only refresh can satisfy the gate |
| Stale experiment_frontier.json session_triage.latest_valid_template named advance-35/session_20261218T234500Z although advance-36/item 17 LANDED in session_20261219T021449Z | REMOVED | `session_triage.latest_valid_template` re-pointed to `session_20261219T021449Z (advance-36, latest/template; item 17 LANDED)`; advance-35/234500Z moved to `older_advance`; `refreshed` re-stamped to 2026-12-19T03:19:54Z so a future agent cannot select a superseded template |
| Single durable handoff consolidation (one gate input, one mandatory focus campaign) | RE-CONFIRMED | `AGENT_HANDOFF.md` is the only gate input; gate re-PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true) at 2026-12-19T06:05:00Z; no parallel sessions, no idle/prose-only escape, item 19 is the single mandatory heavy action before 2026-12-19T12:00:00Z |

| Stale rank-0 frontier fields and handoff lower sections after advance-37/item 18 (blockers/latest_heavy_session/next_unfinished_task named 234500Z/021449Z/57-20/57-21; session triage and key files still pointed at 021449Z) | REMOVED | `experiment_frontier.json` rank-0 blockers/latest_heavy_session/next_unfinished_task/evidence.prep_advance37_* re-synced to advance-37/item 18 / 051911Z / 58-21 with next focus item 19; handoff triage/key files/verification checklists re-pointed to 051911Z/58-21 and advance-38/item 19; gate re-PASS (heavy_session=051911Z) at 2026-12-19T06:05:00Z |
| Item-18 kind/checklist inconsistency (recommended driver-kind but checklist and command assumed staging-kind: driver 57/57 + staging 22/22) | REMOVED | Committed to driver-kind `--deliverable-check`; command, checklist, expected counts, and anti-churn note updated to driver 58/58 + staging 21/21; staging-kind alternative documented as not recommended with swapped counts |

---

## REPOSITORY-NAME PRIORITIZATION

The repository name has two halves: **funding-conditioned volatility** and **liquidation risk**. Prioritization:

1. **Half 1 — funding-conditioned volatility (rank-0, ACTIVE, only heavy work):** `FCLR-VOL-FWD-02-20261212T091813Z` forward volatility accrual. PREP-advance-37 COMPLETE (item 18 LANDED in `session_20261219T051911Z`); advance-38/item 19 NEXT. This is the campaign the next session must advance.
2. **Half 1 — broad 342-coin arms (CLOSED, do not reopen):** `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` returned NOT_SUPPORTED on the frozen ironflow_bulk panel. They are terminal; a new admissible source or a new estimand would be required, not a re-run.
3. **Half 2 — liquidation risk (terminal/CLOSED, do not reopen):** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. The liquidation-risk confirmatory paths on the frozen panel are exhausted; do not reopen them or the sealed holdout (2026-05..2026-10).
4. **Program closure:** closing on kline exhaustion would be a §17 violation — the VOL-FWD campaign is a DIFFERENT estimand (sequential forward accrual vs. static 3-block) with untouched test months (2026-12, 2027-01) still on disk. Keep advancing VOL-FWD-02 PREP until the 2027-01-08 EXECUTE gate, then EXECUTE.

---

## CAMPAIGN STATUS (from `next_campaign_status.py` + `experiment_frontier.json`)

| Domain | Status |
|--------|--------|
| Binance 5-symbol (contiguous 3-block) | EXHAUSTED — no feasible run >=127 days |
| Binance 5-symbol (disjoint 30-day blocks) | 0 feasible — 2024-01/02 infeasible (missing train history) |
| Mark+funding-only (B0/B1/C1) | 0 individually feasible months |
| Hyperliquid bulk (ironflow) | No untouched region >=127 days (24d max) |
| Hyperliquid extended (candles+funding+liq events) | No untouched contiguous region |
| **FCLR-VOL-FWD-02 (rank-0)** | **ACTIVE — PREP-advance-37 COMPLETE (item 18 LANDED in session_20261219T051911Z), advance-38/item-19 NEXT, hard window closes 2026-12-19T12:00:00Z** |

**Gate status:** `scripts/check_handoff_heavywork_gate.py` -> PASS confirmed (latest session `session_20261219T051911Z` named; anti-churn baseline ratcheted to 051911Z/58-21; baseline grandfather 20261219T120000Z present so gate fails closed after the item-18 window if no new heavy session lands).
**Latest valid template for advance-38:** `session_20261219T051911Z` (advance-37, item 18 LANDED, all_checks_match=true).

---

## MANDATORY NEXT ACTION: PREP-advance-38 / item 19

### Deadline
**Hard item-19 window: 2026-12-19T12:00:00Z** via `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. After it, a still-051911Z latest fails closed. Continue PREP advances until the EXECUTE gate 2027-01-08T00:00:00Z.

### Route (choose ONE, mutually exclusive)
1. `--downloads` — if new December cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`).
2. `--deliverable-check` (driver-kind, CHOSEN) — invent ONE NEW driver-level source-backed check beyond the 58/21 baseline (never a redo; must be absent from gate baseline frozensets). A staging-kind variant is possible but not recommended; if used, declare `staging-kind` and swap the count expectations.

### Recommended Item 19 Candidate
None is pre-approved. A safe direction is a **driver-kind** look-3 EXECUTE preflight path not covered by items 8-18 — all items 8-18 are now in the 051911Z scripts and the gate baseline frozensets (58 driver / 21 staging). Recommended concrete item 19: the driver's `--preflight-look3` itself re-verifies the frontier JSON sha256 binding against its prereg `frontier_recompute_json_sha256` binding (driver-level frontier integrity) and refuses EXECUTE_READY on frontier sha-drift even when the frontier is otherwise complete and the premium is clean (n_flagged=0, all_clear=true, n_missing_cells=0, n_cells_checked=425), restoring matching sha passes. This is distinct from item 17 (staging-level frontier sha-drift where preflight passes but staging refuses) and item 18 (driver-level premium sha-drift). Invent it, prove it source-backed in the copied `.py`, and confirm it is absent from both the 051911Z scripts and both gate baseline frozensets (58/21). Do not copy item 18 or any earlier item.
- Must be source-backed in the copied driver `.py` (driver-kind), absent from the 051911Z scripts and from both gate baseline frozensets (58/21); a staging-kind choice would instead use the staging `.py`/JSON.
- Chosen kind: driver-kind — declare `driver-kind` up front in the trigger JSON (do not mix with the staging-kind items 8-18).

### Execution Command (dry-run first; substitute a genuinely new item-19 check name after verifying absence)
```bash
python3 scripts/prepare_volfwd_session.py --advance 38 --template-session session_20261219T051911Z --deliverable-check look3_execute_driver_frontier_sha_binding_refuses_at_gate --deliverable-description "driver-level look-3 preflight frontier-JSON sha256 binding re-verification that refuses EXECUTE_READY on frontier sha-drift while the frontier is complete and the premium is clean" --dry-run
# If dry-run clean, remove --dry-run and run for real. For driver-kind, land the check in the copied driver .py and extend the driver self-test fixture tuples / E2E _current_deliverable if the rehearsal names the current deliverable before running the driver self-test.
```

### Verification Checklist for Advance-38 / Item 19
Before declaring advance-38 complete, verify:
- [ ] New `session_<UTC>/` created via `prepare_volfwd_session.py` (before 2026-12-19T12:00:00Z)
- [ ] Item 19 check **invented at session** (never a redo of items 1-18)
- [ ] Check present+true in the copied driver `.py` (driver-kind) and named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` -> **59/59** (driver-kind item adds one driver check)
- [ ] Staging `--self-test` -> **21/21** (driver-kind item leaves staging unchanged)
- [ ] Evidence audit `--self-test` -> **20/20** `all_checks_match=true`, with the deliverable key bound to item 19
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable` + `new_deliverable_checks_passed=true` and declares `driver-kind`
- [ ] New PREP prereg sha captured; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session and the then-item-20 campaign
- [ ] `experiment_frontier.json` re-synced to advance-38/item 19 (it is synced to advance-37/item 18 now) (rank-0 headline, `next_focus_campaign` -> item 20)
- [ ] `scripts/check_handoff_heavywork_gate.py` PASS; anti-churn baseline ratcheted to the new session/59-21

Staging-kind alternative (not recommended): swap the two count bullets to driver 58/58 and staging 22/22 and declare `staging-kind` in the trigger; never mix kinds or counts.

---

## FUTURE EXECUTE GATES (time-gated, do NOT attempt early)

| Look | Execute On/After | Prereg Binding |
|------|------------------|----------------|
| Look 2 (2026-12 block, k=2, alpha_2=0.05/6=0.00833) | **2027-01-08T00:00:00Z** | Current PREP prereg chain |
| Look 3 (2027-01 block, k=3, alpha_3=0.05/12) | **2027-02-08T00:00:00Z** | **FROZEN sidecar** `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`) — **DO NOT RE-FREEZE** |

---

## HARD CONSTRAINTS (violation = gate FAIL)

| Constraint | Enforcement |
|------------|-------------|
| **No root-level `research_state/*.md|*.json`** | Root cap 499/500 — all artifacts under `session_<UTC>/` |
| **No handoff-only refresh as advance** | Gate requires new `session_<UTC>/` with deliverable/downloads; baseline grandfather expires 2026-12-19T12:00:00Z, after which a still-051911Z latest fails closed |
| **No re-scoring consumed windows** | 2024-01/02 train-infeasible traps; 2026-11 look 1 consumed (NOT_SUPPORTED) |
| **No re-freezing look-3 sidecar** | Frozen 2026-12-14T080559Z — bind at EXECUTE, do not modify |
| **No stale session as template** | Latest valid = `session_20261219T051911Z` (advance-37); 021449Z advance-36 superseded; 234500Z advance-35 superseded; 194437Z advance-33 superseded |
| **No idle/verify-only session** | Must land exactly ONE new driver-kind section-2C check (item 19 next, before 2026-12-19T12:00:00Z) OR record-evidenced downloads |
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` installed 2026-12-18T06:42Z; EXECUTE must `pip install -r requirements.txt` on fresh runner |

---

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| `session_20261219T051911Z` | **advance-37, LATEST (item 18 LANDED)** | YES |
| `session_20261219T021449Z` | advance-36 (item 17 LANDED) | Superseded |
| `session_20261218T234500Z` | advance-35 (item 16 LANDED) | Superseded |
| `session_20261218T224504Z` | advance-34 (item 15 LANDED) | Superseded |
| `session_20261218T194437Z` | advance-33 (item 14 LANDED) | Superseded |
| `session_20261218T183337Z` | advance-32 (item 13 LANDED) | Superseded |
| `session_20261218T174306Z` | advance-31 (item 12 LANDED) | Superseded |
| `session_20261218T164055Z` | advance-30 (item 11 LANDED) | Superseded |
| `session_20261218T124500Z` | advance-29 (item 10 LANDED) | Superseded |
| `session_20261218T055600Z` | advance-28 (item 9 LANDED) | Superseded |
| `session_20261217T230558Z` | advance-27 (item 8 LANDED) | Older |
| `session_20261217T181607Z` | advance-26 (item 7 LANDED) | Older |
| `session_20261217T083221Z` | Incomplete (no prereg/trigger/audit) | NEVER / quarantined |
| `session_20261218T111100Z` | Incomplete PREP attempt (code only) | NEVER / not a template |
| `session_20261217T071500Z` | Older advance | NEVER |

---

## VERIFICATION CHECKLIST FOR NEXT SESSION (advance-38 / item 19)

- [ ] New `session_<UTC>/` directory created via `prepare_volfwd_session.py` before 2026-12-19T12:00:00Z
- [ ] Item 19 check **invented at session** (never a redo of items 1-18)
- [ ] Check present+true in driver source (driver-kind) or staging source (if staging-kind)
- [ ] Check named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` -> **59/59** (driver-kind item adds one driver check)
- [ ] Staging `--self-test` -> **21/21** (driver-kind item leaves staging unchanged)
- [ ] Evidence audit `--self-test` -> **20/20** `all_checks_match=true`, deliverable key for item 19
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable + new_deliverable_checks_passed=true` and declares `driver-kind`
- [ ] New PREP prereg sha; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session and then-item-20 campaign
- [ ] `experiment_frontier.json` re-synced to advance-38/item 19 (it is synced to advance-37/item 18 now) (rank-0 headline, `next_focus_campaign` -> item 20)
- [ ] Gate PASS; anti-churn baseline ratcheted to the new session/59-21

Staging-kind alternative (not recommended): swap the two count bullets to driver 57/57 and staging 22/22 and declare `staging-kind` in the trigger; never mix kinds or counts.

---

## STRATEGIC CONTEXT (why this campaign, why now)

The repository name has two halves: "funding-conditioned volatility" AND "liquidation risk". Every prior confirmatory campaign tested only one half. The **FCLR-VOL-FWD** forward-accrual design replaces the retired disjoint-block campaign: each look consumes one never-scored calendar month under `alpha_k = 0.05/(k(k+1))`. This is the only remaining path that respects:
- No re-scoring of sealed/consumed windows
- Pre-registration before outcome inspection (section 17)
- Independent recompute + evidence audit + trigger
- Two-phase PREP (now) -> EXECUTE (time-gated) binder

Closing the program on kline exhaustion would be a section-17 violation — the VOL-FWD campaign is a DIFFERENT estimand (sequential forward accrual vs. static 3-block) with untouched test months (2026-12, 2027-01) still on disk. The liquidation-risk half's confirmatory paths are terminal/CLOSED on the frozen panel; the unfinished repo-name frontier is Half 1 at the VOL-FWD-02 forward-accrual estimand, not a re-run of BROAD/CORR/STRESS/JUMP or the liquidation-risk campaigns.

---

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/prepare_volfwd_session.py` — session factory (18/18 tests, fail-closed)
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline 051911Z/58-21, baseline grandfather 20261219T120000Z, phase grandfather 20270108T000000Z)
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing)
4. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; re-synced to advance-37/item 18 with blockers/latest_heavy_session/next_unfinished_task corrected this refresh; next focus item 19)
5. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report)
6. `research_state/session_20261219T051911Z/` — latest session (advance-37, item 18 LANDED)

---

This handoff is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.

**Bottlenecks removed this refresh:** (a) advance-36/item 17 landed in `session_20261219T021449Z` with a frontier-JSON-sha-drift refusal fixture (complete frontier, 425 premium cells clean, n_flagged=0/all_clear=true/n_missing_cells=0/n_cells_checked=425, frontier JSON sha256 drifted from prereg `frontier_recompute_json_sha256` binding) that staging detects and refuses EXECUTE_READY even though preflight_look3 passes; restoring matching sha passes — distinct from item 16 (premium sha-drift) and items 11-15 (flags/missing/frontier/funding/budget); (b) the driver self-test's fake-session staging tuple and E2E `_current_deliverable` tuple were extended with item 17, restoring 57/57 after the new staging check landed; (c) the anti-churn baseline ratcheted to `session_20261219T021449Z`/57-21 (item 17 added to the gate staging frozenset, driver session constant updated) so item 18 must be genuinely new; (d) the baseline grandfather remains time-boxed to 2026-12-19T12:00:00Z, not advance-satisfied; (e) repository-name prioritization ranks VOL-FWD-02 (Half 1, active) above terminal BROAD/CORR/STRESS/JUMP and liquidation-risk arms; (f) the hard item-17/18 window and anti-churn guard are restated so a future agent cannot idle past 2026-12-19T12:00:00Z without new heavy work; (g) the rank-0 frontier prose was re-synced from stale advance-35/234500Z/57-20 to advance-36/021449Z/57-21, with `evidence.prep_advance36_*` and `next_focus_campaign_item_18` added and `last_refresh` updated; (h) this 2026-12-19T04:13:50Z refresh re-stamped REFRESH_UTC, the INITIAL TASK MESSAGE header, and the verification/checklist sections, re-verified the gate (PASS) and campaign status; (i) the gate `.md` artifact gap on the latest heavy session was removed — `fclr_volfwd_frontier_recompute_<UTC>.md` and `fclr_volfwd_premium_check_<UTC>.md` were missing (causing `VOL_FWD_ARTIFACTS_MISSING`, gate FAIL); both `.py` scripts regenerate their sibling `.json`/`.md` reports in `research_state/session_20261219T021449Z/`; running them restored both `.md` files; `check_handoff_heavywork_gate.py` now PASS (root=499/500, heavy_session=021449Z, session_ok=true); (j) this 2026-12-19T04:23:28Z refresh removed the item-18 kind/checklist inconsistency by committing to driver-kind `--deliverable-check` and updating the command, checklists, expected counts (driver 58/58, staging 21/21, audit 20/20), and anti-churn post-advance baseline note to 58-21; the staging-kind alternative is documented with swapped counts and marked not recommended; (k) a bottleneck sweep found no additional blocked or inefficient active sessions — research_state contains only the complete/latest advance-36/021449Z and the superseded advance-35/234500Z, and the archive quarantines are historical, not template candidates; the gate was re-run and still PASS (heavy_session=session_20261219T051911Z, session_ok=true, root=499/500); (j) this 2026-12-19T06:05:00Z announcing refresh re-synced the rank-0 frontier blockers/latest_heavy_session/next_unfinished_task/evidence.prep_advance37_* and the handoff's stale advance-36/021449Z/57-21 anchors to advance-37/item 18 / 051911Z / 58-21, corrected the session triage (051911Z latest, 021449Z superseded) and key-file pointers, advanced the mandatory next focus to PREP-advance-38/item 19, and re-verified the gate PASS; this refresh is NOT item 19 and is exempt from the anti-churn gate only before 2026-12-19T12:00:00Z.
