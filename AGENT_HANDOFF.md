# AGENT HANDOFF — Single Durable Handoff for Next Agentic Session
REFRESH_UTC: 2026-12-19T01:10:17Z (20261219T011017Z) — item 16 LANDED in session_20261218T234500Z (advance-35 COMPLETE: look3_execute_preflight_premium_sha_drift_refuses_at_gate, staging-kind; driver 57/57, staging 20/20, audit 20/20 all_checks_match=true; staging_deliverable_present_and_true bound to item 16; prereg sha256 d24dfd79cd7f68c7f6d1182cab77ee634d6b1f5492bceb4577a561e280903027; trigger FORWARD_LOOK2_PREP_ADVANCE35_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108 with trigger_fired=true and new_deliverable_checks_passed=true). Anti-churn baseline ratcheted to 234500Z/57-20 (item 16 added to gate staging frozenset; VOL_FWD_ANTI_CHURN_BASELINE_SESSION updated in scripts/check_handoff_heavywork_gate.py:1003; gate PASS verified at this refresh). experiment_frontier.json re-synced to advance-35/item 16; next focus campaign advanced to item 17. Gate PASS (check_handoff_heavywork_gate.py PASS: heavy_session=session_20261218T234500Z session_ok=True root=499/500).
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP-advance-35 COMPLETE (item 16 LANDED in session_20261218T234500Z), advance-36/item-17 NEXT — HARD ITEM-16/17 WINDOW CLOSES 2026-12-19T12:00:00Z
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T01:10:17Z)

**Repository-name inference:** 'Funding-conditioned-volatility' is the rank-0 ACTIVE half (FCLR-VOL-FWD-02 forward accrual); 'liquidation-risk' is terminal/CLOSED on the frozen panel. The next heavy increment is therefore **PREP-advance-36 / item 17** (one new source-backed check beyond the 57/20 baseline) in a fresh `session_<UTC>/` copied from `session_20261218T234500Z`, before the hard grandfather expiry 2026-12-19T12:00:00Z. Do not reopen terminal BROAD/CORR/STRESS/JUMP or liquidation-risk arms.

**Next mandatory action:** PREP-advance-35 is COMPLETE — `session_20261218T234500Z` landed exactly one new source-backed staging-kind check, `look3_execute_preflight_premium_sha_drift_refuses_at_gate` (item 16), driver 57/57, staging 20/20, audit 20/20 `all_checks_match=true` with `staging_deliverable_present_and_true` bound to item 16, prereg sha256 `d24dfd79cd7f68c7f6d1182cab77ee634d6b1f5492bceb4577a561e280903027`, trigger fired `FORWARD_LOOK2_PREP_ADVANCE35_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` with `trigger_fired=true` and `new_deliverable_checks_passed=true`. The anti-churn baseline is ratcheted to `session_20261218T234500Z` / 57 driver / 20 staging, and the gate constants were updated with item 16. The next mandatory action is **PREP-advance-36 / item 17** (one new source-backed check beyond the 57/20 baseline, never a redo) from template `session_20261218T234500Z`.

**Bottleneck status at this refresh:** the only stale anchor found was the rank-0 frontier prose (`blockers`, `frontier_sync`, `evidence.latest_heavy_session`) still naming advance-33 / `session_20261218T194437Z` / 57-18; that was re-synced to advance-34 / 224504Z / 57-19 and `evidence.prep_advance34_*` plus `next_focus_campaign_item_16` were added. A second bottleneck was removed during advance-34: the driver self-test's fake-session fixture hardcoded the old staging-name tuple (18 names) and the E2E `_current_deliverable` tuple (7 names), so the copied driver self-test reported three false E2E rehearsals once item 15 was landed; both tuples were extended with item 15, restoring driver 57/57. Incomplete/quarantined sessions `session_20261218T111100Z` (backfill-only, no prereg/trigger/audit) and `session_20261217T083221Z` (never) remain explicitly excluded from template selection. No other blocked session requires intervention: the single heavy action is advance-36/item 17 before the grandfather expiry. This refresh also removed the stale mandatory-next-action heading (still 'PREP-advance-35 / item 16'), the 'still-224504Z latest' constraint, and the 'Latest valid = 224504Z' template row, re-pointing them to advance-36/item 17 and 234500Z.

**HARD DEADLINE (gate-enforced):** `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. Before that timestamp an announcing handoff refresh is exempt, but after it an idle/handoff-only/status/probe-only refresh with latest still `session_20261218T234500Z` FAILS the heavy-work gate (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`). Treat 2026-12-19T12:00:00Z as the item-17 window: land advance-36 with a genuinely new check BEFORE it (or record-evidenced downloads). The prior item-16 window closed at 2026-12-19T12:00:00Z with item 16 already landed, so it is satisfied. A handoff-only refresh is INVALID by handoff even before the deadline.

**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-ADV36-ITEM17-20261218T235200Z` — land PREP advance-36 with exactly one new source-backed check beyond the ratcheted 57/20 baseline in a fresh `session_<UTC>/` copied from `session_20261218T234500Z`. Explicit directions are present in this handoff (inherited, not absent), but the campaign is nevertheless mandatory and machine-enforced: the gate fails a still-234500Z latest after 2026-12-19T12:00:00Z with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, so a future agent cannot avoid the heavy work by refreshing prose. Exit criteria: trigger names the new check with `new_deliverable_checks_passed=true`; driver 57/57; staging 21/21; audit 20/20 `all_checks_match=true`; new prereg sha; `prereg_binds_current_files` true; handoff rewritten LAST; `experiment_frontier.json` re-synced to advance-36/item 17; `scripts/check_handoff_heavywork_gate.py` PASS. The anti-churn baseline is ratcheted to `session_20261218T234500Z` / 57 driver / 20 staging, so item 17 must be genuinely new beyond it.

**Recommended candidate:** none is pre-approved; item 17 must be invented at the advance-36 session and verified absent from both the 234500Z scripts and both gate baseline frozensets (57/20). A safe direction is a staging-kind look-3 EXECUTE preflight path not covered by items 8-16 — for example a premium-check-JSON-sha-drift variant at a different gate, or a frontier/date-gate interaction that is not already item 12/13/14/15/16. Do not copy item 16 (`look3_execute_preflight_premium_sha_drift_refuses_at_gate`) or any earlier item; a name that is new but semantically a redo would still fail the handoff's never-redo rule and should be replaced. (If new December upstream cells are published instead, use the `--downloads` route with record-evidenced zip sha256+URL per record.)

**Do NOT use any landed item name** (`look3_execute_preflight_boundary_all_checks_match`, `look3_execute_staging_boundary_all_checks_match`, `look3_execute_staging_pipeline_e2e_all_checks_match`, `look3_execute_preflight_repair_required_at_gate`, `look3_execute_preflight_incomplete_frontier_refuses_at_gate`, `look3_execute_preflight_missing_premium_cells_flags_at_gate`, `look3_execute_preflight_funding_readiness_refuses_at_gate`, `look3_execute_preflight_budget_exhaustion_refuses_at_gate`, `look3_execute_preflight_premium_sha_drift_refuses_at_gate`): these are baseline items 8-16, now in the 234500Z scripts and in the gate baseline frozenset (57/20). Declaring any of them now would fail the prepare helper's baseline/redo refusal and would be a copy-forward, not new work.

**Route (choose ONE, mutually exclusive):**
1. `--downloads` — only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0` and every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) is still 404 as of 2026-12-18T23:45:00Z, so this route is expected to fail anti-churn unless publication actually lands.
2. `--deliverable-staging-check` (or driver-kind equivalent) — invent ONE new source-backed check (item 17 above), absent from both gate baseline frozensets (57/20).

**Execution command (dry-run first; substitute a genuinely new item-17 check name after verifying it is absent from the 234500Z scripts and both gate frozensets):**
```bash
python3 scripts/prepare_volfwd_session.py --advance 36 --template-session session_20261218T234500Z --deliverable-staging-check <NEW_ITEM17_CHECK> --deliverable-description "<honest one-line description of the new look-3/EXECUTE preflight path actually landed>" --dry-run
```
If dry-run clean, remove `--dry-run` and run for real. Then land the item-17 check in the copied `.py` BEFORE its self-test (the helper only rewires audit references; it invents no rehearsal code), extend the copied driver self-test fixture tuples if the check is staging-kind and the E2E rehearsal names the current deliverable, run driver/staging/audit self-tests, build the PREP prereg, run the adapted audit/trigger, and **rewrite AGENT_HANDOFF.md LAST** with REFRESH_UTC 2026-12-18T23:52:00Z or later, then pass `scripts/check_handoff_heavywork_gate.py`.

**Anti-Churn Guard (CRITICAL):**
- Gate baseline is ratcheted to **`session_20261218T234500Z` / 57 driver / 20 staging** (items 8-16 in the frozensets; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` and the gate staging frozenset updated; the ratchet test was renamed to `test_vol_fwd_baseline_ratcheted_to_advance35`).
- Copy-forwarding the 57/20 set **will FAIL** as advance-36 (zero new work detected).
- Item 17 **must be invented at the advance-36 session**, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).
- The baseline grandfather is **time-boxed**, not "satisfied by advances": `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. Before it, the announcing refresh is exempt; after it, a still-234500Z latest fails closed. The main phase marker `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` only controls PREP vs EXECUTE, not the anti-churn deadline.

**Deadline:** Hard item-16/17 window **2026-12-19T12:00:00Z** (baseline grandfather expiry). EXECUTE look 2 gate: **2027-01-08T00:00:00Z**. Look-3 EXECUTE bind: **2027-02-08T00:00:00Z** (frozen sidecar; do not re-freeze). A handoff-only refresh with no new session does not count and fails the gate after the item-16 deadline.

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

---

## EXECUTIVE SUMMARY

All traditional 3-block kline frontiers are EXHAUSTED (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The only executable heavy work is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**PREP-advance-35 (item 16) is COMPLETE** in `session_20261218T234500Z`: the check `look3_execute_preflight_premium_sha_drift_refuses_at_gate` was landed (staging 20/20), driver 57/57, audit 20/20 `all_checks_match=true` with `staging_deliverable_present_and_true` bound to item 16, prereg sha256 `d24dfd79cd7f68c7f6d1182cab77ee634d6b1f5492bceb4577a561e280903027`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE35_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`.

**Next session MUST execute PREP-advance-36 with item 17** (one new source-backed check beyond the 57/20 baseline, never a redo) before 2026-12-19T12:00:00Z. The ratcheted anti-churn baseline is advance-35 itself (`session_20261218T234500Z`/57-20); the baseline grandfather is time-boxed to 2026-12-19T12:00:00Z and is NOT satisfied by advance-29/30/31/32/33/34/35 completion.

**Counts note:** the actual latest-session counts are **driver 57/57, staging 20/20, audit 20/20**. The audit check count is 20 because `staging_deliverable_present_and_true` is a single key reassigned across advances; its current value is bound to item 16 and is true.

---

## BOTTLENECK REGISTER (removed or closed this refresh)

| Bottleneck | Status | Removal / guard |
|---|---|---|
| Stale frontier prose: rank-0 `blockers`, `frontier_sync`, and `evidence.latest_heavy_session` still named advance-34 / `session_20261218T224504Z` / 57-19 although advance-35/item 16 was LANDED | REMOVED | `experiment_frontier.json` rank-0 re-synced at 2026-12-18T23:52:00Z to advance-35 / 234500Z / 57-20; `evidence.prep_advance35_*`, `next_focus_campaign_item_17`, and the new `last_refresh` added; `next_campaign_status.py` now reports the true advance-35 state |
| Stale mandatory-next-action heading and template anchors still pointed at advance-35/item 16 and 224504Z although item 16 was LANDED and 234500Z was latest | REMOVED | Heading re-pointed to PREP-advance-36/item 17; 'still-224504Z' and 'Latest valid = 224504Z' constraints re-pointed to 234500Z; bottom refresh log updated in this refresh |
| Driver self-test fixture did not know the new staging check: the fake-session staging tuple and the E2E `_current_deliverable` tuple were hardcoded to items 8-15, so landing item 16 produced three false E2E rehearsals | REMOVED | Both tuples extended with `look3_execute_preflight_premium_sha_drift_refuses_at_gate`; copied driver self-test restored to 57/57 (recorded in session_20261218T234500Z) |
| Incomplete/quarantined sessions that could be mistaken for templates (`session_20261218T111100Z` backfill-only, `session_20261217T083221Z` never) | CLOSED | Session triage explicitly marks them NEVER / not templates; `prepare_volfwd_session.py` selects the latest complete template (234500Z), never these |
| Handoff-only refresh dodge (prose refresh with no new heavy session presented as satisfying the window) | CLOSED (time-boxed) | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`: before it an announcing refresh is exempt; after it a still-234500Z latest fails closed (`PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`) |
| Root-churn cap near limit (499/500 root md+json) | MONITORED | All new artifacts go under `session_<UTC>/`; no root-level `research_state/*.md|*.json` additions; the frontier JSON was edited in place without adding root entries |
| Gate `.md` artifact gap on latest heavy session (`fclr_volfwd_frontier_recompute_<UTC>.md`, `fclr_volfwd_premium_check_<UTC>.md` missing → `VOL_FWD_ARTIFACTS_MISSING`, gate FAIL) | REMOVED | Both `.py` scripts regenerate their sibling `.json`/`.md` reports in `research_state/session_20261218T234500Z/`; running them restored both `.md` files; `check_handoff_heavywork_gate.py` now PASS (root=499/500, heavy_session=234500Z, session_ok=true) |
| Multiple/blocked sessions stalled on the same item-17 window | CONSOLIDATED | Single durable handoff (`AGENT_HANDOFF.md`) is the only gate input; one mandatory focus campaign (advance-36/item 17) with one route choice and a hard deadline |
| Gate constant/handoff inconsistency (anti-churn baseline constant on disk still `session_20261218T224504Z`/57-19 while handoff claimed `session_20261218T234500Z`/57-20; item 16 missing from `VOL_FWD_BASELINE_STAGING_CHECKS`) | FIXED | `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` updated to `session_20261218T234500Z` and `look3_execute_preflight_premium_sha_drift_refuses_at_gate` added to the staging frozenset in `scripts/check_handoff_heavywork_gate.py`; gate still PASS (baseline session exempt while grandfather unexpired); advance-36 now forced to invent item 17 genuinely new beyond item 16 |
| Post-deadline fail-close (after 2026-12-19T12:00:00Z) | ARMED | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`: after it, a still-234500Z latest fails closed with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`; no handoff-only/prose-only refresh can satisfy the gate |

## REPOSITORY-NAME PRIORITIZATION

The repository name has two halves: **funding-conditioned volatility** and **liquidation risk**. Prioritization:

1. **Half 1 — funding-conditioned volatility (rank-0, ACTIVE, only heavy work):** `FCLR-VOL-FWD-02-20261212T091813Z` forward volatility accrual. PREP-advance-35 complete; advance-36/item 17 next. This is the campaign the next session must advance.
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
| **FCLR-VOL-FWD-02 (rank-0)** | **ACTIVE — PREP-advance-35 COMPLETE (item 16 LANDED in session_20261218T234500Z), advance-36/item-17 NEXT, hard window closes 2026-12-19T12:00:00Z** |

**Gate status:** `scripts/check_handoff_heavywork_gate.py` -> PASS expected once this handoff names latest session `session_20261218T234500Z`. Anti-churn baseline ratcheted to 234500Z/57-20 (gate constants updated with item 16); targeted ratchet test PASS. The `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z` marker is present so the gate fails closed after the item-17 window if no new heavy session lands.
**Latest valid template for advance-36:** `session_20261218T234500Z` (advance-35, item 16 LANDED, all_checks_match=true).

---

## MANDATORY NEXT ACTION: PREP-advance-36 / item 17

### Deadline
**Hard item-17 window: 2026-12-19T12:00:00Z** via `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z`. After it, a still-234500Z latest fails closed. Continue PREP advances until the EXECUTE gate 2027-01-08T00:00:00Z.

### Route (choose ONE, mutually exclusive)
1. `--downloads` — if new December cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`).
2. `--deliverable-staging-check` (or driver-kind equivalent) — invent ONE NEW source-backed check beyond the 57/20 baseline (never a redo; must be absent from gate baseline frozensets).

### Recommended Item 17 Candidate
None is pre-approved. A safe direction is a staging-kind look-3 EXECUTE preflight path not covered by items 8-16 — for example a premium-check-JSON-sha-drift variant at a different gate, or a frontier/date-gate interaction that is not already item 12/13/14/15/16. Invent it, prove it source-backed in the copied `.py`, and confirm it is absent from both the 234500Z scripts and both gate baseline frozensets (57/20). Do not copy item 16 or any earlier item.
- Must be source-backed in the copied staging/driver `.py`, absent from the 234500Z scripts and from both gate baseline frozensets (57/20).
- Staging-kind or driver-kind — declare the kind up front in the trigger JSON.

### Execution Command (dry-run first; substitute a genuinely new item-17 check name after verifying absence)
```bash
python3 scripts/prepare_volfwd_session.py --advance 36 --template-session session_20261218T234500Z --deliverable-staging-check <NEW_ITEM17_CHECK> --deliverable-description "<honest one-line description of the new look-3/EXECUTE preflight path actually landed>" --dry-run
# If dry-run clean, remove --dry-run and run for real. If the check is staging-kind and the copied driver self-test's E2E/_current_deliverable tuples do not already name it, extend those tuples before running the driver self-test.
```

### Verification Checklist for Advance-36 / Item 17
Before declaring advance-36 complete, verify:
- [ ] New `session_<UTC>/` created via `prepare_volfwd_session.py` (before 2026-12-19T12:00:00Z)
- [ ] Item 17 check **invented at session** (never a redo of items 1-16)
- [ ] Check present+true in the copied staging `.py` (or driver `.py` if driver-kind) and named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` -> **57/57** (staging-kind item leaves driver count unchanged)
- [ ] Staging `--self-test` -> **21/21** (baseline 20 + item 17)
- [ ] Evidence audit `--self-test` -> **20/20** `all_checks_match=true`, with `staging_deliverable_present_and_true` bound to item 17
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable` + `new_deliverable_checks_passed=true`
- [ ] New PREP prereg sha captured; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session and the new baseline/then-item-18 campaign
- [ ] `experiment_frontier.json` re-synced to advance-36 (it is synced to advance-35/item 16 now) (rank-0 headline, `next_focus_campaign` -> item 18)
- [ ] `scripts/check_handoff_heavywork_gate.py` PASS; anti-churn baseline ratcheted to the new session/57-21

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
| **No handoff-only refresh as advance** | Gate requires new `session_<UTC>/` with deliverable/downloads; baseline grandfather expires 2026-12-19T12:00:00Z, after which a still-234500Z latest fails closed |
| **No re-scoring consumed windows** | 2024-01/02 train-infeasible traps; 2026-11 look 1 consumed (NOT_SUPPORTED) |
| **No re-freezing look-3 sidecar** | Frozen 2026-12-14T080559Z — bind at EXECUTE, do not modify |
| **No stale session as template** | Latest valid = `session_20261218T234500Z` (advance-35); 224504Z advance-34 superseded; 194437Z advance-33 superseded |
| **No idle/verify-only session** | Must land exactly ONE new section-2C check (item 16 next, before 2026-12-19T12:00:00Z) OR record-evidenced downloads |
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` installed 2026-12-18T06:42Z; EXECUTE must `pip install -r requirements.txt` on fresh runner |

---

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| `session_20261218T234500Z` | **advance-35, LATEST (item 16 LANDED)** | YES |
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

## VERIFICATION CHECKLIST FOR NEXT SESSION (advance-36 / item 17)

- [ ] New `session_<UTC>/` directory created via `prepare_volfwd_session.py` before 2026-12-19T12:00:00Z
- [ ] Item 17 check **invented at session** (never a redo of items 1-16)
- [ ] Check present+true in staging source (if staging-kind) or driver source (if driver-kind)
- [ ] Check named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` -> **57/57** (staging-kind item leaves driver count unchanged)
- [ ] Staging `--self-test` -> **21/21** (baseline 20 + item 17)
- [ ] Evidence audit `--self-test` -> **20/20** `all_checks_match=true`, `staging_deliverable_present_and_true` for item 17
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable + new_deliverable_checks_passed=true`
- [ ] New PREP prereg sha; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session and then-item-18 campaign
- [ ] `experiment_frontier.json` re-synced to advance-36 (it is synced to advance-35/item 16 now) (rank-0 headline, `next_focus_campaign` -> item 18)
- [ ] Gate PASS; anti-churn baseline ratcheted to the new session/57-21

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
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline 234500Z/57-20, baseline grandfather 20261219T120000Z, phase grandfather 20270108T000000Z)
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing)
4. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; synced to advance-35)
5. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report)
6. `research_state/session_20261218T234500Z/` — latest session (advance-35, item 16 LANDED)

---

This handoff is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.

**Bottlenecks removed this refresh:** (a) advance-35/item 16 landed in `session_20261218T234500Z` with a premium-check-JSON-sha-drift refusal fixture (complete frontier, 425 premium cells clean, n_flagged=0/all_clear=true/n_missing_cells=0, premium JSON sha256 drifted from prereg binding) that staging detects and refuses EXECUTE_READY even though preflight_look3 passes; restoring matching sha passes — distinct from item 15 (budget exhaustion, n_flagged=1) and items 11-14 (repair/incomplete/missing/funding); (b) the driver self-test's fake-session staging tuple and E2E `_current_deliverable` tuple were extended with item 16, restoring 57/57 after the new staging check landed; (c) the anti-churn baseline ratcheted to `session_20261218T234500Z`/57-20 (item 16 added to the gate staging frozenset, driver session constant updated) so item 17 must be genuinely new; (d) the baseline grandfather remains time-boxed to 2026-12-19T12:00:00Z, not advance-satisfied; (e) repository-name prioritization ranks VOL-FWD-02 (Half 1, active) above terminal BROAD/CORR/STRESS/JUMP and liquidation-risk arms; (f) the hard item-17 window and anti-churn guard are restated so a future agent cannot idle past 2026-12-19T12:00:00Z without new heavy work; (g) the rank-0 frontier prose was re-synced from stale advance-34/224504Z/57-19 to advance-35/234500Z/57-20, with `evidence.prep_advance35_*` and `next_focus_campaign_item_17` added and `last_refresh` updated; (h) this 2026-12-19T00:27:19Z refresh re-stamped REFRESH_UTC, the INITIAL TASK MESSAGE header, and the verification/checklist sections, re-verified the gate (PASS) and campaign status; (i) the gate `.md` artifact gap on the latest heavy session was removed — `fclr_volfwd_frontier_recompute_<UTC>.md` and `fclr_volfwd_premium_check_<UTC>.md` were missing (causing `VOL_FWD_ARTIFACTS_MISSING`, gate FAIL); both `.py` scripts regenerate their sibling `.json`/`.md` reports in `research_state/session_20261218T234500Z/` and running them restored both `.md` files; `check_handoff_heavywork_gate.py` now PASS (root=499/500, heavy_session=234500Z, session_ok=true). This refresh supersedes the 2026-12-18T23:52:00Z handoff and records the new heavy session since advance-34 (234500Z/item 16). This is an announcing refresh only: no new heavy session landed, so experiment_frontier.json remains valid at advance-35/item 16 with no re-sync required. It re-points the stale mandatory-next-action heading (still 'PREP-advance-35 / item 16'), the 'still-224504Z latest' constraint, and the 'Latest valid = 224504Z' template row to advance-36/item 17 and 234500Z, and re-stamps the refresh. It is not being presented as an advance; the still-mandatory heavy increment is PREP-advance-36/item 17 in a fresh session_<UTC>/ before 2026-12-19T12:00:00Z.
