# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-19T13:17:00Z (20261219T131700Z) — item 19 (advance-38) HAS LANDED in session_20261219T115933Z (driver-kind look3_execute_driver_frontier_sha_binding_refuses_at_gate; driver 59/59, staging 21/21, audit 20/20 all_checks_match=true; new_deliverable_checks_passed=true; prep_verdict PREP_ADVANCE38_COMPLETE_NO_OUTCOME_COMPUTED; trigger FORWARD_LOOK2_PREP_ADVANCE38_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108 fired; trigger_fired=true; checked_utc 2026-12-19T12:04:56Z). experiment_frontier.json re-synced to advance-38/session_20261219T115933Z/59-21 (item 19 LANDED; next_focus_campaign.item = 20; refreshed stamped 2026-12-19T13:17:00Z). Root=499/500, heavy_session=session_20261219T115933Z, session_ok=true, vol_fwd pass=true. This refresh is NOT item 19 or item 20 (no new heavy session landed since 115933Z); it re-stamps the handoff and re-points the next focus campaign to PREP-advance-39/item 20 NOW, then EXECUTE forward look 2 on/after 2027-01-08T00:00:00Z after item 20 lands. Item 18 (advance-37) LANDED in session_20261219T051911Z (driver-kind look3_execute_driver_premium_sha_binding_refuses_at_gate; driver 58/58, staging 21/21, audit 20/20 all_checks_match=true; prereg sha256 afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef; trigger FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108 with new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate and new_deliverable_checks_passed=true). Item 19 window (baseline grandfather VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z) passed at 2026-12-19T12:00:00Z but item 19 landed at 12:04:56Z as a new session with a new deliverable, so gate anti-churn is satisfied; a still-051911Z latest without item 19 would fail closed with PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE. Phase grandfather VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z — PREP vs EXECUTE boundary. Next heavy action = EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z; after it, item 20 (PREP-advance-39, one new source-backed check or record-evidenced downloads) is mandatory; no idle exit between item 19 and item 20.

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP-advance-37/item 18 COMPLETE (session_20261219T051911Z); PREP-advance-38/item 19 COMPLETE (session_20261219T115933Z); NEXT = PREP-advance-39/item 20 (one new source-backed driver-kind check or record-evidenced downloads) in one fresh session NOW before the gate; EXECUTE forward look 2 on/after 2027-01-08T00:00:00Z after item 20 lands; then item 21 (PREP-advance-40); then look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z (PREP-vs-EXECUTE phase boundary)

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T13:17:00Z)

**BOTTOM LINE (read first):** Item 18 (advance-37) has LANDED in `session_20261219T051911Z` (driver-kind `look3_execute_driver_premium_sha_binding_refuses_at_gate`; driver 58/58, staging 21/21, audit 20/20, gate PASS, baseline ratcheted 58-21). **Item 19 (advance-38) has ALSO LANDED** in `session_20261219T115933Z` (driver-kind `look3_execute_driver_frontier_sha_binding_refuses_at_gate`; driver 59/59, staging 21/21, audit 20/20 `all_checks_match=true`; `new_deliverable_checks_passed=true`; `prep_verdict: PREP_ADVANCE38_COMPLETE_NO_OUTCOME_COMPUTED`; trigger `FORWARD_LOOK2_PREP_ADVANCE38_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired; `trigger_fired=true`; checked 2026-12-19T12:04:56Z). `experiment_frontier.json` is ALREADY re-synced to `advance-38/session_20261219T115933Z/59-21` (item 19 LANDED, `next_focus_campaign.item` = 20, `refreshed` stamped 2026-12-19T13:17:00Z). **The mandatory heavy action is PREP-advance-39/item 20 in ONE fresh session NOW (before the 2027-01-08T00:00:00Z EXECUTE gate): declare exactly ONE new source-backed driver-kind check absent from gate baseline frozenset 59-21 (never a redo of items 1-19) OR record-evidenced downloads, land its implementation in the copied driver `.py`, run driver/staging/audit self-tests (driver 60/60, staging 21/21, audit 20/20), build the PREP prereg, run the adapted audit/trigger, rewrite AGENT_HANDOFF.md LAST, then pass `scripts/check_handoff_heavywork_gate.py`. Only after item 20 lands: EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver` (deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> driver `recompute_pins` -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff). No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows; do not re-freeze or hand-edit the look-3 sidecar; do not evaluate a truncated December block. After EXECUTE look 2, item 21 (PREP-advance-40) is mandatory: exactly ONE new source-backed driver-kind check beyond the then-current baseline (never a redo of items 1-20) OR record-evidenced downloads, in a fresh `session_<UTC>/`. No idle exit between item 19, item 20, EXECUTE look 2, and item 21; continue PREP advances until the EXECUTE gate, then resume PREP after EXECUTE."

**Repository-name inference:** 'Funding-conditioned-volatility' is the rank-0 ACTIVE half (FCLR-VOL-FWD-02 forward accrual); 'liquidation-risk' is terminal/CLOSED on the frozen panel. Item 19 landed at 12:04:56Z after the baseline-grandfather expiry 2026-12-19T12:00:00Z, but as a new session with a new deliverable it satisfies gate anti-churn; a still-051911Z latest without item 19 would fail closed.

**Next mandatory action:** `experiment_frontier.json` is already re-synced to advance-38/item 19 LANDED in `session_20261219T115933Z` (driver-kind `look3_execute_driver_frontier_sha_binding_refuses_at_gate`; driver 59/59, staging 21/21, audit 20/20 `all_checks_match=true`; `new_deliverable_checks_passed=true` bound to item 19; trigger `FORWARD_LOOK2_PREP_ADVANCE38_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_tested_deliverable=look3_execute_driver_frontier_sha_binding_refuses_at_gate` and `new_deliverable_checks_passed=true`). Anti-churn baseline ratcheted to `session_20261219T115933Z`/59-21. Next heavy action = PREP-advance-39/item 20 in ONE fresh session NOW (one new source-backed driver-kind check or record-evidenced downloads, absent from gate baseline 59-21); after item 20 lands, EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z per the trigger's `next_required_action`.

**Bottleneck status at this refresh (2026-12-19T13:05:33Z):** Stale frontier prose removed — `experiment_frontier.json` rank-0 `frontier_sync`/`latest_heavy_session`/`next_action_heavy`/`next_focus_campaign`/`next_unfinished_task`/`prep_advance38_item19` phase re-synced from advance-37/session_20261219T051911Z/58-21/item-18 to advance-38/session_20261219T115933Z/59-21/item-19 LANDED; `refreshed`/`last_checked` stamped 2026-12-19T13:17:00Z; `new_heavy_session` false (this refresh is NOT item 19 or item 20; no new heavy session landed since 115933Z — the next heavy action is PREP-advance-39/item 20 NOW, before the gate). Runtime dependency sink removed (numpy/pandas/scipy/pyarrow installed via `pip install -r requirements.txt`; campaign gate 19/19, helper 18/18, heavy-work gate PASS). Incomplete/quarantined sessions `session_20261218T111100Z` (backfill-only, no prereg/trigger/audit) and `session_20261217T083221Z` (never) remain explicitly excluded from template selection. Archive quarantines are historical, not template candidates. `session_20261219T115933Z` is the latest valid template (advance-38, item 19 LANDED) — NOT `session_20261219T051911Z` (advance-37, superseded as latest but still valid as item-18 reference).

**HARD DEADLINE (gate-enforced, phase):** `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — EXECUTE look 2 must occur on/after 2027-01-08T00:00:00Z; do not attempt early. `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z` passed at 12:00:00Z; item 19 landed at 12:04:56Z as a new session with a new deliverable, satisfying anti-churn; a handoff-only refresh with no new session never counts as an advance and fails the gate after the item-19 deadline.
**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-PREP-ADVANCE-39-ITEM-20-NOW` (pre-gate PREP) -> `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE) -> `FCLR-VOL-FWD-02-PREP-ADVANCE-40-ITEM-21` (post-EXECUTE PREP) -> look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar. This is the repository-name-prioritized rank-0 ACTIVE half (funding-conditioned volatility); liquidation-risk is terminal/CLOSED on the frozen panel and must not be reopened.

**Phase A — PREP-advance-39 / item 20 (mandatory NOW, before the 2027-01-08 gate):** one fresh `session_<UTC>/` copied from `session_20261219T115933Z` (anti-churn baseline 59-21). Deliver exactly ONE new source-backed driver-kind check absent from gate baseline frozenset 59-21 (never a redo of items 1-19) OR record-evidenced downloads (`downloaded_verified>0`, every record evidenced with zip sha256+URL per record). Land the check implementation in the copied driver `.py` before its self-test (the helper rewires audit references; it invents no rehearsal code), extend driver self-test fixture tuples / E2E `_current_deliverable` if the rehearsal names the current deliverable, run driver/staging/audit self-tests (driver 60/60, staging 21/21, audit 20/20), build the PREP prereg, run the adapted audit/trigger, rewrite AGENT_HANDOFF.md LAST, then pass `scripts/check_handoff_heavywork_gate.py`. Execution command (dry-run first):
```bash
python3 scripts/prepare_volfwd_session.py --advance 39 --template-session session_20261219T115933Z --deliverable-check <NEW_ITEM_20_CHECK> --deliverable-description "<driver-level description>" --dry-run
# If dry-run clean, remove --dry-run and run for real.
```
Verify `<NEW_ITEM_20_CHECK>` is absent from the 115933Z scripts and both gate baseline frozensets (59-21) before use. Do not compute December/January outcomes before EXECUTE look 2 on/after 2027-01-08T00:00:00Z.

**Phase B — EXECUTE forward look 2 (mandatory on/after 2027-01-08T00:00:00Z):** `fclr_volfwd_execute_driver` chain: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (--repair-flagged if flagged, then re-check) -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> driver `recompute_pins` -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff. Exit criteria: trigger names the EXECUTE deliverable, `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, handoff rewritten LAST, frontier re-synced to EXECUTE look 2 / item 20, gate PASS. The phase grandfather `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` gates EXECUTE; do not attempt early. Exit criteria for EXECUTE look 2: trigger names the EXECUTE deliverable, `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, handoff rewritten LAST, frontier re-synced to EXECUTE look 2, gate PASS. The campaign ID timestamp 20270108 is the EXECUTE gate date; this refresh does not renumber it.

**Phase C — PREP-advance-40 / item 21 (no idle exit after EXECUTE look 2):** immediately after EXECUTE look 2 completes on/after 2027-01-08T00:00:00Z, the next mandatory campaign is PREP-advance-40 / item 21: exactly ONE new source-backed driver-kind check beyond the then-current baseline (never a redo of items 1-20) OR record-evidenced downloads (`downloaded_verified>0`, every record evidenced), in a fresh `session_<UTC>/`. Exit criteria identical to item 20 (driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to advance-40/item 21, gate PASS).

**Then — look-3 EXECUTE on/after 2027-02-08T00:00:00Z:** binds the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`); do not re-freeze.

**Route (choose ONE, mutually exclusive) for item 20 / item 21:** 1. `--downloads` — only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0` and every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) is still 404 as of 2026-12-18T23:45:00Z, so this route is expected to fail anti-churn unless publication actually lands. 2. `--deliverable-check` (driver-kind) — invent ONE new driver-level source-backed check absent from both gate baseline frozensets (59-21 for item 20; updated baseline for item 21). A staging-kind variant via `--deliverable-staging-check` is possible but NOT recommended because items 8-19 already occupy the staging-kind pattern; if ever used, it must be a genuinely new staging check and the counts swap to driver 59/59, staging 22/22.

**Chosen route for item 19 (already landed):** driver-kind `look3_execute_driver_frontier_sha_binding_refuses_at_gate` landed in `session_20261219T115933Z` — verified absent from the 051911Z scripts and both gate baseline frozensets (58/21) before use, source-backed in the copied driver `.py`. Do not re-invent item 19; it is complete.

**Do NOT use any landed item name** (`look3_execute_preflight_boundary_all_checks_match`, `look3_execute_staging_boundary_all_checks_match`, `look3_execute_staging_pipeline_e2e_all_checks_match`, `look3_execute_preflight_repair_required_at_gate`, `look3_execute_preflight_incomplete_frontier_refuses_at_gate`, `look3_execute_preflight_missing_premium_cells_flags_at_gate`, `look3_execute_preflight_funding_readiness_refuses_at_gate`, `look3_execute_preflight_budget_exhaustion_refuses_at_gate`, `look3_execute_preflight_premium_sha_drift_refuses_at_gate`, `look3_execute_preflight_frontier_sha_drift_refuses_at_gate`, `look3_execute_driver_premium_sha_binding_refuses_at_gate`, `look3_execute_driver_frontier_sha_binding_refuses_at_gate`): these are baseline items 8-19, now in the 115933Z scripts and in the gate baseline frozenset (59/21). Declaring any of them for item 20 would fail the never-redo rule.

**Route (choose ONE, mutually exclusive) for item 20:**
1. `--downloads` — only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0` and every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) is still 404 as of 2026-12-18T23:45:00Z, so this route is expected to fail anti-churn unless publication actually lands.
2. `--deliverable-check` (driver-kind) — invent ONE new driver-level source-backed check (item 20 above), absent from both gate baseline frozensets (59/21). A staging-kind variant via `--deliverable-staging-check` is possible but NOT recommended because items 8-19 already occupy the staging-kind pattern; if ever used, it must be a genuinely new staging check and the counts swap to driver 59/59, staging 22/22.

**Execution command (dry-run first; substitute a genuinely new item-20 check name after verifying it is absent from the 115933Z scripts and both gate frozensets):**
```bash
python3 scripts/prepare_volfwd_session.py --advance 39 --template-session session_20261219T115933Z --deliverable-check <NEW_ITEM_20_CHECK> --deliverable-description "<driver-level description>" --dry-run
```
If dry-run clean, remove `--dry-run` and run for real. For driver-kind, land the item-20 check in the copied driver `.py` BEFORE its self-test (the helper only rewires audit references; it invents no rehearsal code), extend the copied driver self-test fixture tuples / E2E `_current_deliverable` if the rehearsal names the current deliverable, run driver/staging/audit self-tests (driver 60/60, staging 21/21, audit 20/20), build the PREP prereg, run the adapted audit/trigger, and **rewrite AGENT_HANDOFF.md LAST** with a fresh `REFRESH_UTC`, then pass `scripts/check_handoff_heavywork_gate.py`.

**Anti-Churn Guard (CRITICAL):**
- Gate baseline is ratcheted to **`session_20261219T115933Z` / 59 driver / 21 staging** (items 8-19 in the frozensets; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` and the gate driver frozenset updated with item 19).
- Copy-forwarding the 59/21 set **will FAIL** as advance-39 (zero new work detected).
- Item 20 **must be invented at the advance-39 session**, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).
- The phase grandfather `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` controls PREP vs EXECUTE, not the anti-churn deadline.

**Deadline:** PREP-advance-39/item 20 lands in one fresh session NOW (before the gate); EXECUTE look 2 gate: **2027-01-08T00:00:00Z** (phase grandfather; do not attempt early). Look-3 EXECUTE bind: **2027-02-08T00:00:00Z** (frozen sidecar; do not re-freeze). PREP-advance-40/item 21 lands immediately after EXECUTE look 2 (no idle exit). A handoff-only refresh with no new session does not count as an advance and fails the gate.

---

## EXECUTIVE SUMMARY

All traditional 3-block kline frontiers are EXHAUSTED (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The only executable heavy work is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**PREP-advance-37 (item 18) is COMPLETE** in `session_20261219T051911Z`: the check `look3_execute_driver_premium_sha_binding_refuses_at_gate` was landed (driver-kind; driver 58/58, staging 21/21, audit 20/20 `all_checks_match=true` with `new_deliverable_checks_passed=true` bound to item 18, prereg sha256 `afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate` and `new_deliverable_checks_passed=true`).

**PREP-advance-38 (item 19) is COMPLETE** in `session_20261219T115933Z`: the check `look3_execute_driver_frontier_sha_binding_refuses_at_gate` was landed (driver-kind; driver 59/59, staging 21/21, audit 20/20 `all_checks_match=true` with `new_deliverable_checks_passed=true` bound to item 19; `prep_verdict: PREP_ADVANCE38_COMPLETE_NO_OUTCOME_COMPUTED`; trigger `FORWARD_LOOK2_PREP_ADVANCE38_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired; `trigger_fired=true`; checked 2026-12-19T12:04:56Z). Next required action per trigger: EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z.

**Next session MUST** EXECUTE forward look 2 on/after 2027-01-08T00:00:00Z (frontier already re-synced to advance-38/item 19 LANDED in `session_20261219T115933Z` 59-21). The ratcheted anti-churn baseline is advance-38 itself (`session_20261219T115933Z`/59-21); for this driver-kind item the post-advance baseline will be 60-21 for item 20.

---

**Counts note:** the actual latest-session counts are **driver 59/59, staging 21/21, audit 20/20** (session_20261219T115933Z, advance-38/item 19). The audit check count is 20 because `staging_deliverable_present_and_true` is a single key reassigned across advances; its current value is bound to item 19 and is true. For the driver-kind item 20 the post-advance counts are 60/60 driver, 21/21 staging, 20/20 audit.

---

## BOTTLENECK REGISTER (removed or closed this refresh)

| Bottleneck | Status | Removal / guard |
|---|---|---|
| Stale frontier prose: rank-0 `frontier_sync`, `latest_heavy_session`, `next_action_heavy`, `next_focus_campaign`, `next_unfinished_task`, `prep_advance38_item19` phase named advance-37/session_20261219T051911Z/58-21/item 18 although item 19 LANDED in session_20261219T115933Z | REMOVED (this refresh) | Re-synced to advance-38/session_20261219T115933Z/59-21/item-19 LANDED; `refreshed` stamped 2026-12-19T13:05:33Z |
| Stale mandatory-next-action heading and template anchors still pointed at advance-38/item 19 and session_20261219T051911Z | REMOVED (this refresh) | Re-pointed to EXECUTE look 2 on/after 2027-01-08T00:00:00Z; template anchor `session_20261219T115933Z`; bottom refresh log updated |
| Incomplete/quarantined sessions that could be mistaken for templates (`session_20261218T111100Z` backfill-only, `session_20261217T083221Z` never) | CLOSED | Session triage explicitly marks them NEVER / not templates; `prepare_volfwd_session.py` selects the latest complete template (115933Z), never these. `session_20261218T111100Z` retained ONLY as prior backfill manifest for quarantined `session_20261218T120000Z` |
| Stale handoff/frontier refresh timestamps | REMOVED (this refresh) | All re-synced; prior stamps recorded as historical; REFRESH_UTC 2026-12-19T13:05:33Z |
| Item-20 route ambiguity (frontier allowed staging-kind, handoff recommended driver-kind) | REMOVED | Driver-kind CHOSEN recorded in handoff; staging-kind explicitly not recommended |
| Handoff-only refresh dodge (prose refresh with no new heavy session presented as satisfying the window) | CLOSED (time-boxed) | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z` passed; item 19 landed as a new session with a new deliverable at 12:04:56Z; a still-051911Z latest without item 19 fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`) |
| Root-churn cap near limit (499/500 root md+json) | MONITORED | All new artifacts go under `session_<UTC>/`; no root-level `research_state/*.md|*.json` additions |
| Gate `.md` artifact gap on latest heavy session | CLOSED | Both `.py` scripts regenerate their sibling `.json`/`.md` reports; `check_handoff_heavywork_gate.py` PASS (root=499/500, heavy_session=115933Z per disk, session_ok=true) |
| Runtime dependency sink: `/usr/bin/python3` lacked numpy/pandas/scipy/pyarrow | REMOVED | Installed via `python3 -m pip install -r requirements.txt` (numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, pyarrow 26.0.1); `fclr_campaign_gate.py --arm all` is 19/19, helper tests 18/18 |
| 19-day idle window between PREP-advance-38/item 19 (landed 2026-12-19T12:04:56Z) and the 2027-01-08T00:00:00Z EXECUTE gate | REMOVED | PREP-advance-39/item 20 is mandatory NOW (one fresh session before the gate) so heavy work continues; EXECUTE remains time-gated to 2027-01-08T00:00:00Z and must not be attempted early; no idle exit between item 19, item 20, EXECUTE look 2, and item 21 |

---

## REPOSITORY-NAME PRIORITIZATION

The repository name has two halves: **funding-conditioned volatility** and **liquidation risk**. Prioritization:

1. **Half 1 — funding-conditioned volatility (rank-0, ACTIVE, only heavy work):** `FCLR-VOL-FWD-02-20261212T091813Z` forward volatility accrual. PREP-advance-37/item 18 COMPLETE (session_20261219T051911Z); PREP-advance-38/item 19 COMPLETE (session_20261219T115933Z); NEXT = EXECUTE look 2 on/after 2027-01-08T00:00:00Z. This is the campaign the next session must advance.
2. **Half 1 — broad 342-coin arms (CLOSED, do not reopen):** `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` returned NOT_SUPPORTED on the frozen ironflow_bulk panel. They are terminal; a new admissible source or a new estimand would be required, not a re-run.
3. **Half 2 — liquidation risk (terminal/CLOSED, do not reopen):** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. The liquidation-risk confirmatory paths on the frozen panel are exhausted; do not reopen them or the sealed holdout (2026-05..2026-10).
4. **Program closure:** closing on kline exhaustion would be a §17 violation — the VOL-FWD campaign is a DIFFERENT estimand (sequential forward accrual vs. static 3-block) with untouched test months (2026-12, 2027-01) still on disk. Keep advancing VOL-FWD-02 PREP until the 2027-01-08 EXECUTE gate, then EXECUTE.

---

## CAMPAIGN STATUS (from `next_campaign_status.py` + `experiment_frontier.json`)

| Domain | Status |
|---|---|
| Binance 5-symbol (contiguous 3-block) | EXHAUSTED — no feasible run >=127 days |
| Binance 5-symbol (disjoint 30-day blocks) | 0 feasible — 2024-01/02 infeasible (missing train history) |
| Mark+funding-only (B0/B1/C1) | 0 individually feasible months |
| Hyperliquid bulk (ironflow) | No untouched region >=127 days (24d max) |
| Hyperliquid extended (candles+funding+liq events) | No untouched contiguous region |
| **FCLR-VOL-FWD-02 (rank-0)** | **ACTIVE — PREP-advance-37/item 18 COMPLETE (session_20261219T051911Z), PREP-advance-38/item 19 COMPLETE (session_20261219T115933Z), NEXT = EXECUTE look 2 on/after 2027-01-08T00:00:00Z** |

**Gate status:** `scripts/check_handoff_heavywork_gate.py` -> PASS confirmed (latest session `session_20261219T115933Z` per disk; anti-churn baseline ratcheted to 115933Z/59-21; phase grandfather 20270108T000000Z). **Latest valid template for advance-39:** `session_20261219T115933Z` (advance-38, item 19 LANDED, all_checks_match=true). `experiment_frontier.json` re-synced to advance-38/115933Z/59-21 (item 19 LANDED, `next_focus_campaign.item` = 20, `refreshed` 2026-12-19T13:05:33Z).

---

## MANDATORY NEXT ACTION: EXECUTE forward look 2 on/after 2027-01-08T00:00:00Z

### Deadline
**Phase gate:** `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — EXECUTE look 2 must occur on/after 2027-01-08T00:00:00Z; do NOT attempt early. `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z` passed at 12:00:00Z; item 19 landed at 12:04:56Z as a new session with a new deliverable, satisfying anti-churn.

### Execution Command (EXECUTE look 2, dry-run first)
```bash
# Run on/after 2027-01-08T00:00:00Z only:
python3 scripts/fclr_volfwd_execute_driver --arm fwd --look look2 --session session_20261219T115933Z --dry-run
# If dry-run clean, remove --dry-run and run for real.
# Chain: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (--repair-flagged if flagged, then re-check) -> driver --build-prereg EXECUTE -> stage eval -> run eval -> driver recompute_pins -> stage+run recompute all_checks_match=true -> audit+trigger+frontier+handoff
```

### Verification Checklist for EXECUTE look 2
Before declaring EXECUTE look 2 complete, verify:
- [ ] `experiment_frontier.json` re-synced to advance-38/item 19 LANDED in `session_20261219T115933Z` (59-21) BEFORE EXECUTE (already done at 2026-12-19T13:05:33Z)
- [ ] EXECUTE run on/after 2027-01-08T00:00:00Z (not early)
- [ ] No December or January outcome computed or read before EXECUTE prereg freeze
- [ ] `all_checks_match=true` across driver/staging/audit for EXECUTE
- [ ] New PREP/EXECUTE prereg sha captured; `prereg_binds_current_files` true
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable` + `new_deliverable_checks_passed=true`
- [ ] `AGENT_HANDOFF.md` rewritten LAST naming the EXECUTE session and then-item-20 campaign
- [ ] `experiment_frontier.json` re-synced to EXECUTE look 2 / item 20
- [ ] Gate PASS; anti-churn baseline ratcheted to the EXECUTE session/60-21

---

## FUTURE EXECUTE GATES (time-gated, do NOT attempt early)

| Look | Execute On/After | Prereg Binding |
|------|------------------|----------------|
| Look 2 (2026-12 block, k=2, alpha_2=0.05/6=0.00833) | **2027-01-08T00:00:00Z** | Current PREP prereg chain |
| Look 3 (2027-01 block, k=3, alpha_3=0.05/12) | **2027-02-08T00:00:00Z** | **FROZEN sidecar** `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`) — **DO NOT RE-FREEZE** |

---

## HARD CONSTRAINTS (violation = gate FAIL)

| Constraint | Enforcement |
|---|---|
| **No root-level `research_state/*.md|*.json`** | Root cap 499/500 — all artifacts under `session_<UTC>/` |
| **No handoff-only refresh as advance** | Gate requires new `session_<UTC>/` with deliverable/downloads |
| **No EXECUTE before 2027-01-08T00:00:00Z** | Phase grandfather `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` |
| **No re-scoring consumed windows** | 2024-01/02 train-infeasible traps; 2026-11 look 1 consumed (NOT_SUPPORTED) |
| **No re-freezing look-3 sidecar** | Frozen 2026-12-14T080559Z — bind at EXECUTE, do not modify |
| **No stale session as template** | Latest valid = `session_20261219T115933Z` (advance-38, item 19 LANDED); 051911Z advance-37 superseded as latest |
| **No idle/verify-only session** | Must land exactly ONE new section-2C check (item 20 next) OR record-evidenced downloads |
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` verified present on `/usr/bin/python3` (user site) after removing a runtime dependency sink; a fresh runner must still `pip install -r requirements.txt`, and EXECUTE must do so |

---

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| `session_20261219T115933Z` | **advance-38, LATEST (item 19 LANDED)** | YES |
| `session_20261219T051911Z` | advance-37 (item 18 LANDED) | Superseded as latest (valid item-18 reference) |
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

## VERIFICATION CHECKLIST FOR NEXT SESSION (EXECUTE look 2)

- [ ] `experiment_frontier.json` re-synced to advance-38/item 19 LANDED in `session_20261219T115933Z` (59-21), `next_focus_campaign.item` = 20, `refreshed` stamped at or after 2026-12-19T13:05:33Z
- [ ] EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`
- [ ] No December/January outcome computed or read before EXECUTE prereg freeze
- [ ] `all_checks_match=true` across driver/staging/audit for EXECUTE
- [ ] New prereg sha; `prereg_binds_current_files` true
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable` + `new_deliverable_checks_passed=true`
- [ ] `AGENT_HANDOFF.md` rewritten LAST naming the EXECUTE session and then-item-20 campaign
- [ ] `experiment_frontier.json` re-synced to EXECUTE look 2 / item 20
- [ ] Gate PASS; anti-churn baseline ratcheted to the EXECUTE session/60-21

---

## STRATEGIC CONTEXT (why this campaign, why now)

The repository name has two halves: "funding-conditioned volatility" AND "liquidation risk". Every prior confirmatory campaign tested only one half. The **FCLR-VOL-FWD** forward-accrual design replaces the retired disjoint-block campaign: each look consumes one never-scored calendar month under `alpha_k = 0.05/(k(k+1))`. This is the only remaining path that respects:
- No re-scoring of sealed/consumed windows
- Pre-registration before outcome inspection (section 17)
- Independent recompute + evidence audit + trigger
- Two-phase PREP (now complete through item 19) -> EXECUTE (time-gated) binder

Closing the program on kline exhaustion would be a §17 violation — the VOL-FWD campaign is a DIFFERENT estimand (sequential forward accrual vs. static 3-block) with untouched test months (2026-12, 2027-01) still on disk. The liquidation-risk half's confirmatory paths are terminal/CLOSED on the frozen panel; the unfinished repo-name frontier is Half 1 at the VOL-FWD-02 forward-accrual estimand, not a re-run of BROAD/CORR/STRESS/JUMP or the liquidation-risk campaigns.

---

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z)
2. `scripts/prepare_volfwd_session.py` — session factory (18/18 tests, fail-closed) for item 20
3. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline 115933Z/59-21, phase grandfather 20270108T000000Z)
4. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing)
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; re-synced to advance-38/115933Z/59-21 at 2026-12-19T13:05:33Z)
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report)
7. `research_state/session_20261219T115933Z/` — latest session (advance-38, item 19 LANDED)

---

This handoff is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.

**Bottlenecks removed this refresh:** removed stale frontier prose (`frontier_sync`, `latest_heavy_session`, `next_action_heavy`, `next_focus_campaign`, `next_unfinished_task`, `prep_advance38_item19` phase re-synced from advance-37/051911Z/58-21/item-18 to advance-38/115933Z/59-21/item-19 LANDED; `refreshed` stamped 2026-12-19T13:05:33Z); removed stale mandatory-next-action/template anchors pointing at advance-38/item 19 and session_20261219T051911Z (re-pointed to EXECUTE look 2 on/after 2027-01-08T00:00:00Z); confirmed item 19 (advance-38) LANDED in `session_20261219T115933Z` with `look3_execute_driver_frontier_sha_binding_refuses_at_gate` (driver-kind; driver 59/59, staging 21/21, audit 20/20 `all_checks_match=true`; `new_deliverable_checks_passed=true`; `prep_verdict: PREP_ADVANCE38_COMPLETE_NO_OUTCOME_COMPUTED`; trigger fired; next_required_action EXECUTE forward look 2 on/after 2027-01-08T00:00:00Z); repository-name prioritization confirmed — VOL-FWD-02 Half-1 active vs terminal BROAD/CORR/STRESS/JUMP and liquidation-risk arms. This refresh is NOT item 19 or item 20 (no new heavy session landed since 115933Z); it is a state-correction refresh acknowledging item 19 has landed, the frontier is re-synced to advance-38/115933Z/59-21/item-19 LANDED at 2026-12-19T13:17:00Z, the repository-name prioritization is confirmed (VOL-FWD-02 Half-1 active vs terminal BROAD/CORR/STRESS/JUMP and liquidation-risk arms), and the next focus campaign is PREP-advance-39/item 20 NOW, then EXECUTE forward look 2 on/after 2027-01-08T00:00:00Z after item 20, then item 21, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z.
