# AGENT HANDOFF — Single Durable Handoff for Next Agentic Session
REFRESH_UTC: 2026-12-18T18:46:29Z (re-verified vs live state: gate PASS, item 13 LANDED in session_20261218T183337Z, rank-0 FCLR-VOL-FWD-02 ACTIVE, no blocked sessions, anti-churn baseline 183337Z/57-17)
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP-advance-32 COMPLETE (item 13 LANDED in session_20261218T183337Z), advance-33/item-14 NEXT
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-18T18:44:34Z)

**Next mandatory action:** PREP-advance-32 is COMPLETE — `session_20261218T183337Z` landed exactly one new source-backed staging-kind check, `look3_execute_preflight_missing_premium_cells_flags_at_gate` (item 13), and its trigger fired `FORWARD_LOOK2_PREP_ADVANCE32_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`. The next mandatory action is **PREP-advance-33 / item 14** (one new source-backed check beyond the 57/17 baseline, never a redo) from template `session_20261218T183337Z`.

**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-ADV33-ITEM14-20261218T184434Z` — land PREP advance-33 with exactly one new source-backed check beyond the ratcheted 57/17 baseline in a fresh `session_<UTC>/` copied from `session_20261218T183337Z`. Exit criteria: trigger names the new check with `new_deliverable_checks_passed=true`; driver 57/57; staging 18/18; audit 20/20 `all_checks_match=true`; new prereg sha; handoff rewritten LAST. A handoff-only/status/probe refresh is INVALID; the anti-churn baseline is now ratcheted to `session_20261218T183337Z` / 57 driver / 17 staging, so item 14 must be genuinely new beyond it.

**Recommended candidate:** `look3_execute_preflight_funding_readiness_refuses_at_gate` — DRIVER-level (or staging-level) look-3 EXECUTE preflight that a complete-frontier fixture with clean 425-cell premium but `funding_monthly_complete=false` refuses `EXECUTE_READY` with `funding_readiness=false` at `2027-02-08T00:00:00Z`, and restoring complete funding returns `EXECUTE_READY=true`. This is absent from the 183337Z staging/driver scripts and from both gate baseline frozensets (57/17), so it passes anti-churn as a genuinely new item-14 check. (If new December upstream cells are published instead, use the `--downloads` route with record-evidenced zip sha256+URL per record.)

**Do NOT use the old handoff's recommended item 13** `look3_execute_preflight_missing_premium_cells_flags_at_gate`: that name is the advance-32 item-13 check (baseline, now in the 183337Z staging script and in the gate baseline frozenset). Declaring it now would fail the prepare helper's baseline/redo refusal and would be a copy-forward, not new work. This was the bottleneck removed by this refresh.

**Route (choose ONE, mutually exclusive):**
1. `--downloads` — only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0` and every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) is still 404, so this route is expected to fail anti-churn unless publication actually lands.
2. `--deliverable-staging-check` (or driver-kind equivalent) — invent ONE new source-backed check (the recommended item 14 above), absent from both gate baseline frozensets (57/17).

**Execution command (dry-run first):**
```bash
python3 scripts/prepare_volfwd_session.py --advance 33 --template-session session_20261218T183337Z --deliverable-staging-check look3_execute_preflight_funding_readiness_refuses_at_gate --deliverable-description "look-3 EXECUTE preflight: a complete-frontier fixture with clean 425-cell premium but funding_monthly_complete=false refuses EXECUTE_READY with funding_readiness=false at 2027-02-08T00:00:00Z; restoring complete funding returns EXECUTE_READY=true" --dry-run
```
If dry-run clean, remove `--dry-run` and run for real. Then land the item-14 check in the copied `.py` BEFORE its self-test (the helper only rewires audit references; it invents no rehearsal code), and run driver/staging/audit self-tests, build the PREP prereg, run the adapted audit/trigger, and **rewrite AGENT_HANDOFF.md LAST**, then pass `scripts/check_handoff_heavywork_gate.py`.

**Anti-Churn Guard (CRITICAL):**
- Gate baseline is now ratcheted to **`session_20261218T183337Z` / 57 driver / 17 staging** (items 8+9+10+11+12+13 in the frozensets; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` and `tests/test_vol_fwd_baseline_ratcheted_to_advance32` updated).
- Copy-forwarding the 57/17 set **will FAIL** as advance-33 (zero new work detected).
- Item 14 **must be invented at the advance-33 session**, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).

**Deadline:** No hard PREP deadline. EXECUTE look 2 gate: **2027-01-08T00:00:00Z**. Look-3 EXECUTE bind: **2027-02-08T00:00:00Z** (frozen sidecar; do not re-freeze). A handoff-only refresh with no new session does not count and fails the gate.

---

## 🎯 EXECUTIVE SUMMARY

**All traditional 3-block kline frontiers are EXHAUSTED** (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The **only executable heavy work** is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**PREP-advance-32 (item 13) is COMPLETE** in `session_20261218T183337Z`: the check `look3_execute_preflight_missing_premium_cells_flags_at_gate` was landed (staging 17/17), driver 57/57, audit 20/20 `all_checks_match=true` with `staging_deliverable_present_and_true` bound to item 13, prereg sha256 `7c2afb3c0a8ab1580376ea9c1ce8f31fc81612e114d73a2d0a4ef8e98855f3af`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE32_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`.

**Next session MUST execute PREP-advance-33 with item 14** (one new source-backed check beyond the 57/17 baseline, never a redo). The baseline grandfather window was satisfied by advance-29/30/31/32 completion; the ratcheted anti-churn baseline is advance-32 itself.

**Counts note:** the actual latest-session counts are **driver 57/57, staging 17/17, audit 20/20**. The audit check count is 20 because `staging_deliverable_present_and_true` is a single key reassigned across advances; its current value is bound to item 13 and is true.

---

## 📊 CAMPAIGN STATUS (from `next_campaign_status.py` + `experiment_frontier.json`)

| Domain | Status |
|--------|--------|
| Binance 5-symbol (contiguous 3-block) | EXHAUSTED — no feasible run ≥127 days |
| Binance 5-symbol (disjoint 30-day blocks) | 0 feasible — 2024-01/02 infeasible (missing train history) |
| Mark+funding-only (B0/B1/C1) | 0 individually feasible months |
| Hyperliquid bulk (ironflow) | No untouched region ≥127 days (24d max) |
| Hyperliquid extended (candles+funding+liq events) | No untouched contiguous region |
| **FCLR-VOL-FWD-02 (rank-0)** | **ACTIVE — PREP-advance-32 COMPLETE (item 13 LANDED in session_20261218T183337Z), advance-33/item-14 NEXT** |

**Gate status:** `scripts/check_handoff_heavywork_gate.py` → PASS (latest heavy session `session_20261218T183337Z`, session_ok=True, root 499/500). Anti-churn baseline ratcheted to 183337Z/57-17; targeted ratchet tests PASS.
**Latest valid template for advance-33:** `session_20261218T183337Z` (advance-32, item 13 LANDED, all_checks_match=true).

---

## ⚡ MANDATORY NEXT ACTION: PREP-advance-33 / item 14

### Deadline
**No hard PREP deadline** (baseline grandfather satisfied). Continue PREP advances until the EXECUTE gate 2027-01-08T00:00:00Z.

### Route (choose ONE, mutually exclusive)
1. **`--downloads`** — if new December cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`).
2. **`--deliverable-staging-check`** (or driver-kind equivalent) — invent **ONE NEW source-backed check** beyond the 57/17 baseline (never a redo; must be absent from gate baseline frozensets).

### Recommended Item 14 Candidate
```
look3_execute_preflight_funding_readiness_refuses_at_gate
```
- Preflight check proving a complete-frontier fixture with clean 425-cell premium but incomplete funding (`funding_monthly_complete=false`) refuses `EXECUTE_READY` with `funding_readiness=false` at `2027-02-08T00:00:00Z`, and restoring complete funding returns `EXECUTE_READY=true`.
- Must be source-backed in the copied staging/driver `.py`, absent from the 183337Z scripts and from both gate baseline frozensets (57/17).
- Staging-kind or driver-kind — declare the kind up front in the trigger JSON.

### Execution Command (dry-run first)
```bash
python3 scripts/prepare_volfwd_session.py --advance 33 --template-session session_20261218T183337Z --deliverable-staging-check look3_execute_preflight_funding_readiness_refuses_at_gate --deliverable-description "look-3 EXECUTE preflight: a complete-frontier fixture with clean 425-cell premium but funding_monthly_complete=false refuses EXECUTE_READY with funding_readiness=false at 2027-02-08T00:00:00Z; restoring complete funding returns EXECUTE_READY=true" --dry-run
# If dry-run clean, remove --dry-run and run for real
```

### Verification Checklist for Advance-33 / Item 14
Before declaring advance-33 complete, verify:
- [ ] New `session_<UTC>/` created via `prepare_volfwd_session.py`
- [ ] Item 14 check **invented at session** (never a redo of items 1-13)
- [ ] Check present+true in the copied staging `.py` (or driver `.py` if driver-kind) and named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` → **57/57** (staging-kind item leaves driver count unchanged)
- [ ] Staging `--self-test` → **18/18** (baseline 17 + item 14)
- [ ] Evidence audit `--self-test` → **20/20** `all_checks_match=true`, with `staging_deliverable_present_and_true` bound to item 14
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable` + `new_deliverable_checks_passed=true`
- [ ] New PREP prereg sha captured; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session
- [ ] `experiment_frontier.json` synced to advance-33 (rank-0 headline, `next_focus_campaign` → item 15)
- [ ] `scripts/check_handoff_heavywork_gate.py` PASS; anti-churn baseline ratcheted to the new session/57-18

---

## 🔒 FUTURE EXECUTE GATES (time-gated, do NOT attempt early)

| Look | Execute On/After | Prereg Binding |
|------|------------------|----------------|
| Look 2 (2026-12 block, k=2, α₂=0.05/6=0.00833) | **2027-01-08T00:00:00Z** | Current PREP prereg chain |
| Look 3 (2027-01 block, k=3, α₃=0.05/12) | **2027-02-08T00:00:00Z** | **FROZEN sidecar** `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`) — **DO NOT RE-FREEZE** |

---

## 🚫 HARD CONSTRAINTS (violation = gate FAIL)

| Constraint | Enforcement |
|------------|-------------|
| **No root-level `research_state/*.md|*.json`** | Root cap 499/500 — all artifacts under `session_<UTC>/` |
| **No handoff-only refresh as advance** | `check_handoff_heavywork_gate.py` requires new `session_<UTC>/` with deliverable/downloads |
| **No re-scoring consumed windows** | 2024-01/02 train-infeasible traps; 2026-11 look 1 consumed (NOT_SUPPORTED) |
| **No re-freezing look-3 sidecar** | Frozen 2026-12-14T080559Z — bind at EXECUTE, do not modify |
| **No stale session as template** | Latest valid = `session_20261218T183337Z` (advance-32); 174306Z advance-31 superseded |
| **No idle/verify-only session** | Must land exactly ONE new §2C check (item 14 next) OR record-evidenced downloads |
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` installed 2026-12-18T06:42Z; EXECUTE must `pip install -r requirements.txt` on fresh runner |

---

## 📋 SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| `session_20261218T183337Z` | **advance-32, LATEST (item 13 LANDED)** | ✅ YES |
| `session_20261218T174306Z` | advance-31 (item 12 LANDED) | ❌ Superseded |
| `session_20261218T164055Z` | advance-30 (item 11 LANDED) | ❌ Superseded |
| `session_20261218T124500Z` | advance-29 (item 10 LANDED) | ❌ Superseded |
| `session_20261218T055600Z` | advance-28 (item 9 LANDED) | ❌ Superseded |
| `session_20261217T230558Z` | advance-27 (item 8 LANDED) | ❌ Older |
| `session_20261217T181607Z` | advance-26 (item 7 LANDED) | ❌ Older |
| `session_20261217T083221Z` | Incomplete (no prereg/trigger/audit) | ❌ NEVER / quarantined |
| `session_20261218T111100Z` | Incomplete PREP attempt (code only; manifest used as prior for quarantined 120000Z) | ❌ NEVER / not a template |
| `session_20261217T071500Z` | Older advance | ❌ NEVER |

---

## ✅ VERIFICATION CHECKLIST FOR NEXT SESSION (advance-33 / item 14)

- [ ] New `session_<UTC>/` directory created via `prepare_volfwd_session.py`
- [ ] Item 14 check **invented at session** (never a redo of items 1-13)
- [ ] Check present+true in **both** driver source AND staging source (if driver-kind) or staging source (if staging-kind)
- [ ] Check named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` → **57/57** (staging-kind item leaves driver count unchanged)
- [ ] Staging `--self-test` → **18/18** (baseline 17 + item 14)
- [ ] Evidence audit `--self-test` → **20/20** `all_checks_match=true`, `staging_deliverable_present_and_true` for item 14
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable + new_deliverable_checks_passed=true`
- [ ] New PREP prereg sha; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session
- [ ] `experiment_frontier.json` synced to advance-33 (rank-0 headline, `next_focus_campaign` → item 15)
- [ ] Gate PASS; anti-churn baseline ratcheted to the new session/57-18

---

## 🧭 STRATEGIC CONTEXT (why this campaign, why now)

The repository name has **two halves**: "funding-conditioned volatility" AND "liquidation risk". Every prior confirmatory campaign tested **only one half**. The **FCLR-VOL-FWD** forward-accrual design replaces the retired disjoint-block campaign: each look consumes one never-scored calendar month under `α_k = 0.05/(k(k+1))`. This is the **only remaining path** that respects:
- No re-scoring of sealed/consumed windows
- Pre-registration before outcome inspection (§17)
- Independent recompute + evidence audit + trigger
- Two-phase PREP (now) → EXECUTE (time-gated) binder

**Closing the program on kline exhaustion would be a §17 violation** — the VOL-FWD campaign is a DIFFERENT estimand (sequential forward accrual vs. static 3-block) with untouched test months (2026-12, 2027-01) still on disk.

---

## 📌 KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/prepare_volfwd_session.py` — session factory (18/18 tests, fail-closed)
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 183337Z/57-17)
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing)
4. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; synced to advance-32)
5. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report)
6. `research_state/session_20261218T183337Z/` — **latest session (advance-32, item 13 LANDED)**

---

**This handoff is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.**

**Bottlenecks removed this refresh:** (a) the item-12 baseline `look3_execute_preflight_incomplete_frontier_refuses_at_gate` is now in the 174306Z staging script and the gate baseline frozenset; (b) item 13 `look3_execute_preflight_missing_premium_cells_flags_at_gate` was landed in advance-32 (session_20261218T183337Z) as a genuinely new staging-kind check beyond the 57/16 baseline, with `premium_verdict` extended to treat `n_missing_cells!=0` as an EXECUTE blocker (driver: `premium_verdict`), the check added to the staging self-test, and `_fake_staging_checks`/`_current_deliverable` extended so the adapted audit rehearsal verifies it present+true; (c) the anti-churn baseline was ratcheted from 174306Z/57-16 to 183337Z/57-17 so advance-33 cannot copy-forward item 13; (d) `experiment_frontier.json` must be synced to advance-32 with item 14 as the next focus; (e) the previous handoff was archived to `handoff_archive/AGENT_HANDOFF_20261218T182833Z.md`.
