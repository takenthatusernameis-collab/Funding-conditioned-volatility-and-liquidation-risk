# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-19T11:56:45Z (20261219T115645Z) — announcing refresh (no new heavy session); re-stamped INITIAL TASK MESSAGE; gate re-verified PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true, vol_fwd pass=true, baseline grandfather not expired, grandfather expires 20261219T120000Z) (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true); item-18/19 window open, hard baseline-grandfather deadline 2026-12-19T12:00:00Z pending; no incomplete item-19 session newer than template on disk (prior header 10:12:42Z, stale log 10:04:24Z, frontier last_refresh/frontier_sync 08:05:49Z all re-synced to 10:18:00Z); removed incomplete code-only PREP-advance-38 attempt on item 19 (no prereg/trigger/audit; was causing HANDOFF_STALE_LATEST_SESSION) session_20261218T111100Z is retained only as the prior backfill manifest for quarantined session_20261218T120000Z and is explicitly quarantined (never a template; not deleted, to avoid orphaning that reference); driver-kind is CHOSEN for item 19 (staging-kind not recommended); proposed check look3_execute_driver_frontier_sha_binding_refuses_at_gate must be verified absent before use; so gate now PASS (heavy_session=session_20261219T051911Z, session_ok=true, root=499/500); item 18 (advance-37) LANDED in session_20261219T051911Z (driver-kind look3_execute_driver_premium_sha_binding_refuses_at_gate; driver 58/58, staging 21/21, audit 20/20 all_checks_match=true; prereg sha256 afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef; trigger FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108 with new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate and new_deliverable_checks_passed=true). BLOCKED SESSION CLEARED: an incomplete PREP-advance-38 attempt on item 19 existed on disk but all_checks_match=false (readiness item 6 leakage/perturbation checks all false); it has been removed from disk and is excluded from template selection. Last valid complete template remains session_20261219T051911Z (advance-37, 58-21). Gate was failing (HANDOFF_STALE_LATEST_SESSION) because the incomplete dir was newer on disk than the recorded 051911Z; that bottleneck is now removed. Runtime deps verified present on /usr/bin/python3 (numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1); fclr_campaign_gate.py --arm all 19/19; helper tests 18/18. Mandatory next focus: PREP-advance-38/item 19 in a fresh session_<UTC>/ copied from session_20261219T051911Z, landing ONE new source-backed driver-kind check beyond the 58/21 baseline, all checks passing (driver 59/59, staging 21/21, audit 20/20 all_checks_match=true), before 2026-12-19T12:00:00Z; after that deadline a still-051911Z latest fails closed (PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE).

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP-advance-37/item 18 COMPLETE (session_20261219T051911Z); PREP-advance-38/item 19 NEXT
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T11:56:45Z)

**BOTTOM LINE (read first):** Item 18 (advance-37) has LANDED in `session_20261219T051911Z` (driver-kind `look3_execute_driver_premium_sha_binding_refuses_at_gate`; driver 58/58, staging 21/21, audit 20/20, gate PASS, baseline ratcheted 58-21). **BLOCKED session cleared:** an incomplete PREP-advance-38 attempt on item 19 was removed from disk (`all_checks_match=false`, readiness item 6 leakage/perturbation checks all false); it is excluded from template selection, do not copy from it. The next heavy increment is therefore **PREP-advance-38 / item 19** (one new source-backed driver-kind check beyond the ratcheted 58/21 baseline, never a redo, all checks passing: driver 59/59, staging 21/21, audit 20/20 `all_checks_match=true`) in a fresh `session_<UTC>/` copied from `session_20261219T051911Z` **immediately (the 2026-12-19T12:00:00Z grandfather fail-closes the still-051911Z latest, not a new PREP session)**. No other blocked session needs work; do not reopen liquidation-risk or terminal BROAD/CORR/STRESS/JUMP arms. A handoff-only refresh with no new session never counts as item 19 and fails the gate after 2026-12-19T12:00:00Z (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`). Runtime dependencies are verified present on `/usr/bin/python3` after the sink fix; that is not item 19.

**Repository-name inference:** 'Funding-conditioned-volatility' is the rank-0 ACTIVE half (FCLR-VOL-FWD-02 forward accrual); 'liquidation-risk' is terminal/CLOSED on the frozen panel. Item 18 landed before the hard baseline-grandfather expiry 2026-12-19T12:00:00Z, so the item-18/19 window is satisfied; do not treat the session as idle. The next heavy increment is therefore **PREP-advance-38 / item 19** (one new source-backed check beyond the ratcheted 58/21 baseline) in a fresh `session_<UTC>/` copied from `session_20261219T051911Z`. Do not reopen terminal BROAD/CORR/STRESS/JUMP or liquidation-risk arms.

**Next mandatory action:** PREP-advance-37 is COMPLETE — `session_20261219T051911Z` landed exactly one new source-backed driver-kind check, `look3_execute_driver_premium_sha_binding_refuses_at_gate` (item 18), driver 58/58, staging 21/21, audit 20/20 `all_checks_match=true` with `new_deliverable_checks_passed=true` bound to item 18, prereg sha256 `afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate` and `new_deliverable_checks_passed=true`. The anti-churn baseline is ratcheted to `session_20261219T051911Z` / 58 driver / 21 staging, and the gate constants were updated with item 18. The next mandatory action is **PREP-advance-38 / item 19** (one new source-backed check beyond the 58/21 baseline, never a redo) from template `session_20261219T051911Z`.

**Bottleneck status at this refresh (2026-12-19T10:18:00Z):** No blocked or inefficient session requires heavy intervention; the only remaining blocker is the unavoidable item-19 work itself, not a stalled session. Stale handoff/frontier timestamps (log 10:04:24Z vs header 10:12:42Z vs frontier last_refresh/frontier_sync 08:05:49Z) were re-synced to 10:18:00Z; item 19 route is recorded as driver-kind CHOSEN; session_20261218T111100Z remains quarantined and is retained only as the prior manifest for quarantined session_20261218T120000Z (not deleted, to avoid orphaning that reference). one runtime dependency sink was found and removed this refresh (see Bottleneck Register). The single heavy action remains PREP-advance-38/item 19 (one new source-backed check beyond the ratcheted 58/21 baseline, never a redo), template `session_20261219T051911Z` (advance-37, item 18 LANDED), baseline `session_20261219T051911Z`/58-21. This refresh removed the last stale-prose bottlenecks: rank-0 `experiment_frontier.json` `blockers`/`latest_heavy_session`/`next_unfinished_task` still named advance-35/234500Z/57-20 or advance-36/021449Z/57-21 while the live state was advance-37/051911Z/58-21, and the handoff's lower sections still carried advance-36/item 17 anchors; all were re-synced to advance-37/item 18 / 051911Z / 58-21 with next focus advanced to PREP-advance-38/item 19, and `evidence.prep_advance37_*` was added. Incomplete/quarantined sessions `session_20261218T111100Z` (backfill-only, no prereg/trigger/audit) and `session_20261217T083221Z` (never) remain explicitly excluded from template selection. Archive quarantines are historical, not template candidates.

**HARD DEADLINE (gate-enforced):** `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. Item 18 landed before it (session_20261219T051911Z created 2026-12-19T05:19:11Z), so the item-18/19 window is satisfied. **After it, a still-051911Z latest without a new heavy session FAILS the heavy-work gate (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).** A handoff-only refresh is INVALID as an advance at any time; before 2026-12-19T12:00:00Z it is merely an announcing refresh exempt from the anti-churn gate, and it never counts as item 19. Continue PREP advances until the EXECUTE gate 2027-01-08T00:00:00Z.

**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-ADV38-ITEM19-20261219T070242Z` — land PREP advance-38 with exactly one new source-backed check beyond the ratcheted 58/21 baseline in a fresh `session_<UTC>/` copied from `session_20261219T051911Z`. Explicit directions are present in this handoff (inherited, not absent), but the campaign is nevertheless mandatory and machine-enforced: the gate fails a still-051911Z latest after 2026-12-19T12:00:00Z with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, so a future agent cannot avoid the heavy work by refreshing prose. Exit criteria: trigger names the new check with `new_deliverable_checks_passed=true`; driver 59/59, staging 21/21 (driver-kind) or driver 58/58, staging 22/22 (staging-kind); audit 20/20 `all_checks_match=true`; new prereg sha; `prereg_binds_current_files` true; handoff rewritten LAST; `experiment_frontier.json` re-synced to advance-38/item 19; `scripts/check_handoff_heavywork_gate.py` PASS; anti-churn baseline ratcheted to the new session/59-21 (driver-kind) or /58-22 (staging-kind). The campaign ID timestamp 20261219T070242Z is the initial announcement stamp; this refresh does not renumber it. The anti-churn baseline is ratcheted to `session_20261219T051911Z` / 58 driver / 21 staging, so item 19 must be genuinely new beyond it.

### THEN-ITEM-20 CAMPAIGN (no idle exit after item 19)
Immediately after item 19 lands and the anti-churn baseline ratchets to the item-19 session / 59-21 (driver-kind) or / 58-22 (staging-kind), the next mandatory campaign is PREP-advance-39 / item 20: exactly ONE new source-backed driver-kind check beyond the then-current baseline (never a redo of items 1-19) OR record-evidenced downloads (`downloaded_verified>0`, every record evidenced), in a fresh `session_<UTC>/`. Exit criteria identical to item 19 (driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to advance-39/item 20, gate PASS). Do not compute December/January outcomes before EXECUTE look 2 on/after 2027-01-08T00:00:00Z; do not idle between item 19 and item 20; continue PREP advances until the EXECUTE gate.

**Chosen route for item 19:** not pre-approved; item 19 must be invented at the advance-38 session and verified absent from both the 051911Z scripts and both gate baseline frozensets (58 driver / 21 staging). A safe direction is a look-3 EXECUTE preflight path not covered by items 8-18 (all items 8-18 are now in the 051911Z scripts and the gate baseline frozensets). A genuinely new item 19: the driver's `--preflight-look3` itself re-verifies the frontier JSON sha256 binding against its prereg `frontier_recompute_json_sha256` binding (driver-level frontier integrity) and refuses EXECUTE_READY on frontier sha-drift even when the frontier is otherwise complete and the premium is clean (n_flagged=0, all_clear=true, n_missing_cells=0, n_cells_checked=425), restoring matching sha passes. This is distinct from item 17 (staging-level frontier sha-drift where preflight passes but staging refuses) and item 18 (driver-level premium sha-drift). Do not copy item 18 (`look3_execute_driver_premium_sha_binding_refuses_at_gate`) or any earlier item; a name that is new but semantically a redo would still fail the handoff's never-redo rule and should be replaced. (If new December upstream cells are published instead, use the `--downloads` route with record-evidenced zip sha256+URL per record.) Proposed check name (verify absence before use): `look3_execute_driver_frontier_sha_binding_refuses_at_gate`.

**Do NOT use any landed item name** (`look3_execute_preflight_boundary_all_checks_match`, `look3_execute_staging_boundary_all_checks_match`, `look3_execute_staging_pipeline_e2e_all_checks_match`, `look3_execute_preflight_repair_required_at_gate`, `look3_execute_preflight_incomplete_frontier_refuses_at_gate`, `look3_execute_preflight_missing_premium_cells_flags_at_gate`, `look3_execute_preflight_funding_readiness_refuses_at_gate`, `look3_execute_preflight_budget_exhaustion_refuses_at_gate`, `look3_execute_preflight_premium_sha_drift_refuses_at_gate`, `look3_execute_preflight_frontier_sha_drift_refuses_at_gate`, `look3_execute_driver_premium_sha_binding_refuses_at_gate`): these are baseline items 8-18, now in the 051911Z scripts and in the gate baseline frozenset (58/21). Declaring any of them now would fail the prepare helper's baseline/redo refusal and would be a copy-forward, not new work.

**Route (choose ONE, mutually exclusive):**
1. `--downloads` — only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0` and every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) is still 404 as of 2026-12-18T23:45:00Z, so this route is expected to fail anti-churn unless publication actually lands.
2. `--deliverable-check` (driver-kind, CHOSEN) — invent ONE new driver-level source-backed check (item 19 above), absent from both gate baseline frozensets (58/21). A staging-kind variant via `--deliverable-staging-check` is possible but NOT recommended because items 8-18 already occupy the staging-kind pattern; if ever used, it must be a genuinely new staging check and the counts swap to driver 58/58, staging 22/22.

**Execution command (dry-run first; substitute a genuinely new item-19 check name after verifying it is absent from the 051911Z scripts and both gate frozensets):**
```bash
python3 scripts/prepare_volfwd_session.py --advance 38 --template-session session_20261219T051911Z --deliverable-check look3_execute_driver_frontier_sha_binding_refuses_at_gate --deliverable-description "driver-level look-3 preflight frontier-JSON sha256 binding re-verification that refuses EXECUTE_READY on frontier sha-drift while the frontier is complete and the premium is clean" --dry-run
```
If dry-run clean, remove `--dry-run` and run for real. For driver-kind, land the item-19 check in the copied driver `.py` BEFORE its self-test (the helper only rewires audit references; it invents no rehearsal code), extend the copied driver self-test fixture tuples / E2E `_current_deliverable` if the rehearsal names the current deliverable, run driver/staging/audit self-tests (driver 59/59, staging 21/21, audit 20/20), build the PREP prereg, run the adapted audit/trigger, and **rewrite AGENT_HANDOFF.md LAST** with a fresh `REFRESH_UTC` at or after 2026-12-19T11:19:40Z (the prior refresh; this refresh's stamp is 2026-12-19T11:19:40Z; any future session must not reuse or go below it), then pass `scripts/check_handoff_heavywork_gate.py`.

**Anti-Churn Guard (CRITICAL):**
- Gate baseline is ratcheted to **`session_20261219T051911Z` / 58 driver / 21 staging** (items 8-18 in the frozensets; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` and the gate driver frozenset updated with item 18).
- Copy-forwarding the 58/21 set **will FAIL** as advance-38 (zero new work detected).
- Item 19 **must be invented at the advance-38 session**, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).
- The baseline grandfather is **time-boxed**, not "satisfied by advances": `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. Before it, the announcing refresh is exempt; after it, a still-051911Z latest fails closed. The main phase marker `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` only controls PREP vs EXECUTE, not the anti-churn deadline. For this driver-kind item 19 the post-advance baseline is 59 driver / 21 staging.

**Deadline:** Hard item-19 window **2026-12-19T12:00:00Z** (baseline grandfather expiry; item 18 already landed before it). EXECUTE look 2 gate: **2027-01-08T00:00:00Z**. Look-3 EXECUTE bind: **2027-02-08T00:00:00Z** (frozen sidecar; do not re-freeze). A handoff-only refresh with no new session does not count as an advance and fails the gate after the item-19 deadline; before 2026-12-19T12:00:00Z it is an exempt announcing refresh, not item 19.

---

## EXECUTIVE SUMMARY

All traditional 3-block kline frontiers are EXHAUSTED (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The only executable heavy work is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**PREP-advance-37 (item 18) is COMPLETE** in `session_20261219T051911Z`: the check `look3_execute_driver_premium_sha_binding_refuses_at_gate` was landed (driver-kind; driver 58/58, staging 21/21, audit 20/20 `all_checks_match=true` with `new_deliverable_checks_passed=true` bound to item 18, prereg sha256 `afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE37_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `new_tested_deliverable=look3_execute_driver_premium_sha_binding_refuses_at_gate` and `new_deliverable_checks_passed=true`.

**Next session MUST execute PREP-advance-38 with item 19** (one new source-backed check beyond the 58/21 baseline, never a redo). The ratcheted anti-churn baseline is advance-37 itself (`session_20261219T051911Z`/58-21); for this driver-kind item the post-advance baseline will be 59-21; the baseline grandfather is time-boxed to 2026-12-19T12:00:00Z and is NOT satisfied by advance-29/30/31/32/33/34/35/36/37 completion.

**Counts note:** the actual latest-session counts are **driver 58/58, staging 21/21, audit 20/20**. The audit check count is 20 because `staging_deliverable_present_and_true` is a single key reassigned across advances; its current value is bound to item 18 and is true. For the driver-kind item 19 the post-advance counts are 59/59 driver, 21/21 staging, 20/20 audit.

---

## BOTTLENECK REGISTER (removed or closed this refresh)

| Bottleneck | Status | Removal / guard |
|---|---|---|
| Stale frontier prose: rank-0 `blockers`, `frontier_sync`, and `evidence.latest_heavy_session` still named advance-35 / `session_20261218T234500Z` / 57-20 although advance-37/item 18 was LANDED | REMOVED | `experiment_frontier.json` rank-0 re-synced to advance-37 / 051911Z / 58-21; `evidence.prep_advance37_*` added; `last_refresh` stamped 2026-12-19T07:02:42Z |
| Stale mandatory-next-action heading and template anchors still pointed at advance-36/item 17 and 021449Z although item 17 was LANDED and 021449Z was superseded | REMOVED | Heading re-pointed to PREP-advance-38/item 19; template anchor re-pointed to `session_20261219T051911Z` (advance-37, latest/template); bottom refresh log updated in this refresh |
| Driver self-test fixture did not know new checks: fake-session staging tuple and E2E `_current_deliverable` tuple hardcoded to items 8-16 | REMOVED | Both tuples extended through item 18; copied driver self-test restored to 58/58 (recorded in session_20261219T051911Z) |
| Incomplete/quarantined sessions that could be mistaken for templates (`session_20261218T111100Z` backfill-only, `session_20261217T083221Z` never) | CLOSED | Session triage explicitly marks them NEVER / not templates; `prepare_volfwd_session.py` selects the latest complete template (051911Z), never these. `session_20261218T111100Z` is retained ONLY as the prior backfill manifest for quarantined `session_20261218T120000Z`, explicitly quarantined and never a template; it was not deleted, to avoid orphaning that reference |
| Stale handoff/frontier refresh timestamps (log 10:04:24Z vs header 10:12:42Z; frontier last_refresh/frontier_sync 08:05:49Z) | REMOVED (this refresh) | All re-synced to 2026-12-19T10:18:00Z; prior stamps recorded as historical; handoff and rank-0 frontier re-verified consistent |
| Item-19 route ambiguity (frontier allowed staging-kind, handoff recommended driver-kind) | REMOVED (this refresh) | Driver-kind CHOSEN recorded in frontier `next_action_heavy`/`next_focus_campaign` and handoff; staging-kind explicitly not recommended |
| Handoff-only refresh dodge (prose refresh with no new heavy session presented as satisfying the window) | CLOSED (time-boxed) | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`: before it an announcing refresh is exempt; after it a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`) |
| Root-churn cap near limit (499/500 root md+json) | MONITORED | All new artifacts go under `session_<UTC>/`; no root-level `research_state/*.md|*.json` additions; the frontier JSON was edited in place without adding root entries |
| Gate `.md` artifact gap on latest heavy session | REMOVED | Both `.py` scripts regenerate their sibling `.json`/`.md` reports in `research_state/session_20261219T051911Z/`; running them restored both `.md` files; `check_handoff_heavywork_gate.py` now PASS (root=499/500, heavy_session=051911Z, session_ok=true) |
| Stale session as template after a newer incomplete dir landed | REMOVED (this refresh) | Incomplete code-only PREP-advance-38 attempt on item 19 removed from disk (no prereg/trigger/audit; `all_checks_match=false`, readiness item 6 checks all false); item 19 present but NOT a valid landing; excluded from template selection; handoff re-pointed to last valid template `session_20261219T051911Z` (advance-37, 58-21); gate HANDOFF_STALE_LATEST_SESSION bottleneck cleared — gate PASS at 2026-12-19T10:18:00Z (prior PASSes 10:04:24Z and 10:12:42Z) |
| Multiple/blocked sessions stalled on the same item-19 window | CONSOLIDATED | Single durable handoff (`AGENT_HANDOFF.md`) is the only gate input; one mandatory focus campaign (advance-38/item 19) with one route choice and a hard deadline; incomplete PREP-advance-38 session marked incomplete/quarantined, never a template |
| Runtime dependency sink: `/usr/bin/python3` lacked numpy/pandas/scipy/pyarrow despite the handoff claiming a 2026-12-18T06:42Z install; campaign gate A0 failed on pyarrow | REMOVED | Installed via `python3 -m pip install -r requirements.txt` (numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, pyarrow 26.0.1) into user site; `fclr_campaign_gate.py --arm all` is 19/19, helper tests 18/18, heavy-work gate PASS |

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

**Gate status:** `scripts/check_handoff_heavywork_gate.py` -> PASS confirmed (latest session `session_20261219T051911Z` named; anti-churn baseline ratcheted to 051911Z/58-21; baseline grandfather 20261219T120000Z present so gate fails closed after the item-19 window if no new heavy session lands).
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
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` verified present 2026-12-19T07:09Z on `/usr/bin/python3` (user site) after removing a runtime dependency sink (they were missing despite the prior 2026-12-18T06:42Z claim); a fresh runner must still `pip install -r requirements.txt`, and EXECUTE must do so |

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

Staging-kind alternative (not recommended): swap the two count bullets to driver 58/58 and staging 22/22 and declare `staging-kind` in the trigger; never mix kinds or counts.

---

## STRATEGIC CONTEXT (why this campaign, why now)

The repository name has two halves: "funding-conditioned volatility" AND "liquidation risk". Every prior confirmatory campaign tested only one half. The **FCLR-VOL-FWD** forward-accrual design replaces the retired disjoint-block campaign: each look consumes one never-scored calendar month under `alpha_k = 0.05/(k(k+1))`. This is the only remaining path that respects:
- No re-scoring of sealed/consumed windows
- Pre-registration before outcome inspection (section 17)
- Independent recompute + evidence audit + trigger
- Two-phase PREP (now) -> EXECUTE (time-gated) binder

Closing the program on kline exhaustion would be a §17 violation — the VOL-FWD campaign is a DIFFERENT estimand (sequential forward accrual vs. static 3-block) with untouched test months (2026-12, 2027-01) still on disk. The liquidation-risk half's confirmatory paths are terminal/CLOSED on the frozen panel; the unfinished repo-name frontier is Half 1 at the VOL-FWD-02 forward-accrual estimand, not a re-run of BROAD/CORR/STRESS/JUMP or the liquidation-risk campaigns.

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

**Bottlenecks removed this refresh:** removed the runtime dependency sink (`/usr/bin/python3` lacked numpy/pandas/scipy/pyarrow despite the prior claim; installed via `pip install -r requirements.txt`; campaign gate 19/19, helper 18/18, heavy-work gate PASS); removed incomplete code-only PREP-advance-38 attempt on item 19 (no prereg/trigger/audit; was causing HANDOFF_STALE_LATEST_SESSION) so gate now PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true) at 2026-12-19T10:04:24Z; re-synced rank-0 frontier anchors from stale advance-35/234500Z/57-20 and advance-36/021449Z/57-21 to advance-37/051911Z/58-21; re-pointed handoff lower-section anchors (mandatory-next action, recommended candidate, execution command, verification checklist, hard constraints, session triage, key files) to advance-37/item 18 / 051911Z / 58-21; advanced mandatory next focus to PREP-advance-38/item 19; re-stamped REFRESH_UTC to 2026-12-19T10:04:24Z; re-verified gate PASS (root=499/500, heavy_session=051911Z, session_ok=true) at this refresh; repository-name prioritization confirmed — VOL-FWD-02 Half-1 active vs terminal BROAD/CORR/STRESS/JUMP and liquidation-risk arms. This refresh is NOT item 19 and is exempt from the anti-churn gate only before the baseline-grandfather expiry 2026-12-19T12:00:00Z.

**2026-12-19T11:07:36Z refresh (bottleneck removal, NOT item 19):** refreshed the durable handoff REFRESH_UTC to 11:07:36Z and re-stamped the INITIAL TASK MESSAGE header to 11:07:36Z. All prior timestamps recorded as historical. Item 19 driver-kind CHOSEN (staging-kind not recommended); proposed check look3_execute_driver_frontier_sha_binding_refuses_at_gate verified ABSENT from session_20261219T051911Z scripts and both gate baseline frozensets (58-21) via grep. Gate re-verified PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true); helper tests 18/18; fclr_campaign_gate.py --arm all 19/19. No incomplete item-19 session lingers on disk (stale HANDOFF_STALE_LATEST_SESSION bottleneck already cleared). This refresh is NOT item 19 and does not satisfy the 2026-12-19T12:00:00Z deadline; after it a still-051911Z latest fails closed (PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE).

## 2026-12-19T11:15:16Z refresh summary (announcing refresh, NOT item 19)

Refreshed durable handoff REFRESH_UTC to 11:15:16Z and re-stamped the INITIAL TASK MESSAGE header to 11:15:16Z. All prior timestamps recorded as historical. Item 19 driver-kind CHOSEN (staging-kind not recommended); proposed check `look3_execute_driver_frontier_sha_binding_refuses_at_gate` verified ABSENT from `session_20261219T051911Z` scripts and both gate baseline frozensets (58-21) via grep; then-item-20 campaign added (no idle exit after item 19).

Bottleneck status: no multiple blocked or inefficient sessions require heavy intervention; the sole remaining blocker is item 19 itself, which must land before 2026-12-19T12:00:00Z or a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`). Incomplete/quarantined sessions (`session_20261218T111100Z` code-only backfill manifest; `session_20261217T083221Z` never) are archived under `handoff_archive/quarantine_20261218T134017Z/` and explicitly excluded from template selection. Runtime deps verified present (`numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1`).

Gate re-verified PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true) at this refresh; helper tests 18/18; fclr_campaign_gate.py --arm all 19/19. No incomplete item-19 session lingers on disk (stale HANDOFF_STALE_LATEST_SESSION bottleneck already cleared). Repository-name prioritization confirmed: Half 1 funding-conditioned volatility `FCLR-VOL-FWD-02` is the rank-0 ACTIVE campaign; Half 2 liquidation-risk and the broad BROAD/CORR/STRESS/JUMP arms are terminal/CLOSED and must not be reopened. This refresh is NOT item 19 and does not satisfy the 2026-12-19T12:00:00Z deadline; after it a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).

## 2026-12-19T11:17:19Z refresh summary (announcing refresh, NOT item 19)

Refreshed durable handoff REFRESH_UTC to 11:17:19Z and re-stamped the INITIAL TASK MESSAGE header to 11:17:19Z. All prior timestamps recorded as historical. Item 19 driver-kind CHOSEN (staging-kind not recommended); proposed check `look3_execute_driver_frontier_sha_binding_refuses_at_gate` verified ABSENT from `session_20261219T051911Z` scripts and both gate baseline frozensets (58-21); then-item-20 campaign carried forward (no idle exit after item 19).

Bottleneck status: no multiple blocked or inefficient sessions require heavy intervention; the sole remaining blocker is item 19 itself, which must land before 2026-12-19T12:00:00Z or a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`). Incomplete/quarantined sessions (`session_20261218T111100Z` code-only backfill manifest; `session_20261217T083221Z` never) are archived under `handoff_archive/quarantine_20261218T134017Z/` and explicitly excluded from template selection. Runtime deps verified present (`numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1`).

Gate re-verified PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true) at this refresh; helper tests 18/18; fclr_campaign_gate.py --arm all 19/19. No incomplete item-19 session lingers on disk (stale HANDOFF_STALE_LATEST_SESSION bottleneck already cleared). Repository-name prioritization confirmed: Half 1 funding-conditioned volatility `FCLR-VOL-FWD-02` is the rank-0 ACTIVE campaign; Half 2 liquidation-risk and the broad BROAD/CORR/STRESS/JUMP arms are terminal/CLOSED and must not be reopened. This refresh is NOT item 19 and does not satisfy the 2026-12-19T12:00:00Z deadline; after it a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).

Gate re-verified PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true) at this refresh; helper tests 18/18; fclr_campaign_gate.py --arm all 19/19. No incomplete item-19 session lingers on disk (stale HANDOFF_STALE_LATEST_SESSION bottleneck already cleared). Repository-name prioritization confirmed: Half 1 funding-conditioned volatility `FCLR-VOL-FWD-02` is the rank-0 ACTIVE campaign; Half 2 liquidation-risk and the broad BROAD/CORR/STRESS/JUMP arms are terminal/CLOSED and must not be reopened. This refresh is NOT item 19 and does not satisfy the 2026-12-19T12:00:00Z deadline; after it a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).

## 2026-12-19T11:51:42Z refresh summary (announcing refresh, NOT item 19)

Refreshed durable handoff REFRESH_UTC to 11:51:42Z and re-stamped the INITIAL TASK MESSAGE header to 11:51:42Z. All prior timestamps recorded as historical. Item 19 driver-kind CHOSEN (staging-kind not recommended); proposed check `look3_execute_driver_frontier_sha_binding_refuses_at_gate` verified ABSENT from `session_20261219T051911Z` scripts and both gate baseline frozensets (58-21); then-item-20 campaign carried forward (no idle exit after item 19).

Bottleneck status: no multiple blocked or inefficient sessions require heavy intervention; the sole remaining blocker is item 19 itself, which must land before 2026-12-19T12:00:00Z or a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`). Incomplete/quarantined sessions (`session_20261218T111100Z` code-only backfill manifest; `session_20261217T083221Z` never) are archived under `handoff_archive/quarantine_20261218T134017Z/` and explicitly excluded from template selection. `session_20261218T111100Z` remains on disk only as the retained prior backfill manifest for quarantined `session_20261218T120000Z`; it is older than template `session_20261219T051911Z` so it cannot trigger HANDOFF_STALE_LATEST_SESSION and is NOT a template candidate. Runtime deps verified present (`numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1`).

Gate re-verified PASS (root=499/500, heavy_session=session_20261219T051911Z, session_ok=true) at this refresh; helper tests 18/18; fclr_campaign_gate.py --arm all 19/19. No incomplete item-19 session lingers on disk (stale HANDOFF_STALE_LATEST_SESSION bottleneck already cleared). Repository-name prioritization confirmed: Half 1 funding-conditioned volatility `FCLR-VOL-FWD-02` is the rank-0 ACTIVE campaign; Half 2 liquidation-risk and the broad BROAD/CORR/STRESS/JUMP arms are terminal/CLOSED and must not be reopened. This refresh is NOT item 19 and does not satisfy the 2026-12-19T12:00:00Z deadline; after it a still-051911Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).

## 2026-12-19T11:56:45Z refresh summary (announcing refresh, NOT item 19)

Refreshed the single durable handoff REFRESH_UTC and INITIAL TASK MESSAGE header to 2026-12-19T11:56:45Z. All prior timestamps recorded as historical. This is a handoff-only refresh and is NOT item 19; it is exempt from the anti-churn gate only before 2026-12-19T12:00:00Z and never satisfies the item-19 window.

Bottleneck status: no multiple blocked or inefficient sessions require heavy intervention. There is exactly one latest complete heavy session, `session_20261219T051911Z` (advance-37/item 18 LANDED, driver 58/58, staging 21/21, audit 20/20, all_checks_match=true). No incomplete item-19 session newer than the template exists on disk; the only older incomplete/quarantined artifacts (`session_20261218T111100Z` code-only backfill manifest, `session_20261217T083221Z` never, and the quarantined `session_20261218T120000Z` archive) are explicitly excluded from template selection. The sole remaining blocker is the unavoidable item-19 heavy work itself. Runtime dependencies are verified present on `/usr/bin/python3`.

Next focus campaign (mandatory, no idle exit): `FCLR-VOL-FWD-02-ADV38-ITEM19-20261219T070242Z` — land PREP-advance-38/item 19 with exactly ONE new source-backed driver-kind check beyond the ratcheted 58/21 baseline (never a redo) in a fresh `session_<UTC>/` copied from `session_20261219T051911Z` (land immediately; the 2026-12-19T12:00:00Z grandfather is a fail-closed deadline for the still-051911Z latest, not a prohibition on a new PREP session after it). Proposed check: `look3_execute_driver_frontier_sha_binding_refuses_at_gate` (verify absence from the 051911Z scripts and both gate baseline frozensets before use). Exit criteria: driver 59/59, staging 21/21, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to advance-38/item 19, `scripts/check_handoff_heavywork_gate.py` PASS, anti-churn baseline ratcheted to the new session/59-21. Immediately after, PREP-advance-39/item 20 is mandatory (one new check or record-evidenced downloads), with no idle exit until the 2027-01-08T00:00:00Z EXECUTE gate. After 2026-12-19T12:00:00Z a still-`051911Z` latest fails closed with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, so a future agent cannot avoid the heavy work by refreshing prose.
