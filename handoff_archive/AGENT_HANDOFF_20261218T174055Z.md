# AGENT HANDOFF — Single Durable Handoff for Next Agentic Session
REFRESH_UTC: 2026-12-18T17:38:58Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP_COMPLETE_EXECUTE_PENDING → **PREP-advance-30 COMPLETE (item 11 LANDED in session_20261218T164055Z), advance-31/item-12 NEXT**
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-18T17:36:48Z)

**Next mandatory action:** PREP-advance-30 is COMPLETE — `session_20261218T164055Z` landed exactly one new source-backed staging check, `look3_execute_preflight_repair_required_at_gate` (item 11), and its trigger fired `FORWARD_LOOK2_PREP_ADVANCE30_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`. The next mandatory action is **PREP-advance-31 / item 12** (one new source-backed staging-kind check, never a redo) from template `session_20261218T164055Z`.

**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-ADV31-ITEM12-20261218T164800Z` — land PREP advance-31 with exactly one new source-backed staging check `look3_execute_preflight_incomplete_frontier_refuses_at_gate` in a fresh `session_<UTC>/` copied from `session_20261218T164055Z`. Exit criteria: trigger names the new check with `new_deliverable_checks_passed=true`; driver 57/57; staging 16/16; audit 20/20 `all_checks_match=true`; new prereg sha; handoff rewritten LAST. A handoff-only/status/probe refresh is INVALID; the anti-churn baseline is 164055Z/57-15, so item 12 must be genuinely new.

**Recommended candidate:** `look3_execute_preflight_incomplete_frontier_refuses_at_gate` — staging-level look-3 EXECUTE preflight incomplete-frontier refusal: at `2027-02-08T00:00:00Z`, a complete-premium fixture with an incomplete frontier (`n_incomplete_symbol_days>0`) refuses `EXECUTE_READY` with `frontier_complete=false`; a complete frontier at the same gate returns `EXECUTE_READY=true`. This is absent from the 164055Z staging script (15 checks) and from both gate baseline frozensets (57 driver / 15 staging), so it passes anti-churn as a genuinely new item-12 check.

**Do NOT use the old handoff's recommended item 11** `look3_staging_refuses_before_20270208_boundary`: that name is an advance-18 item-8 check (baseline, already in the 164055Z staging script). Declaring it now would fail the prepare helper's baseline/redo refusal and would be a copy-forward, not new work. This was the bottleneck removed by this refresh.

**Route (choose ONE, mutually exclusive):**
1. `--downloads` — only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0` and every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) is still 404, so this route is expected to fail anti-churn unless publication actually lands.
2. `--deliverable-staging-check` — invent ONE new source-backed staging-kind check (the recommended item 12 above), absent from both gate baseline frozensets.

**Execution command (dry-run first):**
```bash
python3 scripts/prepare_volfwd_session.py --advance 31 --template-session session_20261218T164055Z --deliverable-staging-check look3_execute_preflight_incomplete_frontier_refuses_at_gate --deliverable-description "staging-level look-3 EXECUTE preflight incomplete-frontier refusal: at 2027-02-08T00:00:00Z a complete-premium fixture with an incomplete frontier refuses EXECUTE_READY with frontier_complete=false, then a complete frontier at the same gate returns EXECUTE_READY=true" --dry-run
```
If dry-run clean, remove `--dry-run` and run for real. Then land the item-12 check in the copied staging `.py` BEFORE its self-test (the helper only rewires audit references; it invents no rehearsal code), and run driver/staging/audit self-tests, build the PREP prereg, run the adapted audit/trigger, and **rewrite AGENT_HANDOFF.md LAST**, then pass `scripts/check_handoff_heavywork_gate.py`.

**Anti-Churn Guard (CRITICAL):**
- Gate baseline is now ratcheted to **`session_20261218T164055Z` / 57 driver / 15 staging** (items 8+9+10+11 in the frozensets; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` and `tests/test_vol_fwd_campaign_gate.py::test_vol_fwd_baseline_ratcheted_to_advance30` updated).
- Copy-forwarding the 57/15 set **will FAIL** as advance-31 (zero new work detected).
- Item 12 **must be invented at the advance-31 session**, absent from both gate baseline frozensets, and source-backed in the copied staging `.py` (JSON-only fake names fail).

**Deadline:** No hard PREP deadline. EXECUTE look 2 gate: **2027-01-08T00:00:00Z**. Look-3 EXECUTE bind: **2027-02-08T00:00:00Z** (frozen sidecar; do not re-freeze). A handoff-only refresh with no new session does not count and fails the gate once the baseline grandfather window closes.

---

## 🎯 EXECUTIVE SUMMARY

**All traditional 3-block kline frontiers are EXHAUSTED** (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The **only executable heavy work** is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**PREP-advance-30 (item 11) is COMPLETE** in `session_20261218T164055Z`: the check `look3_execute_preflight_repair_required_at_gate` was landed (staging 15/15), driver 57/57, audit 20/20 `all_checks_match=true` with `staging_deliverable_present_and_true` bound to item 11, prereg sha256 `a2385ea449a6fc610086ecd5f899fbe9afeb7e4ba2ae071bd77e5344bddcf548`, and the trigger fired `FORWARD_LOOK2_PREP_ADVANCE30_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`.

**Next session MUST execute PREP-advance-31 with item 12** (one new source-backed staging-kind check, never a redo). The `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` deadline was satisfied by advance-29/30 completion.

**Counts note (corrects stale handoff/frontier numbers):** the actual latest-session counts are **driver 57/57, staging 15/15, audit 20/20**. The audit check count is 20 (not 21) because `staging_deliverable_present_and_true` is a single key reassigned across advances; its current value is bound to item 11 and is true.

---

## 📊 CAMPAIGN STATUS (from `next_campaign_status.py` + `experiment_frontier.json`)

| Domain | Status |
|--------|--------|
| Binance 5-symbol (contiguous 3-block) | EXHAUSTED — no feasible run ≥127 days |
| Binance 5-symbol (disjoint 30-day blocks) | 0 feasible — 2024-01/02 infeasible (missing train history) |
| Mark+funding-only (B0/B1/C1) | 0 individually feasible months |
| Hyperliquid bulk (ironflow) | No untouched region ≥127 days (24d max) |
| Hyperliquid extended (candles+funding+liq events) | No untouched contiguous region |
| **FCLR-VOL-FWD-02 (rank-0)** | **ACTIVE — PREP-advance-30 COMPLETE (item 11 LANDED in session_20261218T164055Z), advance-31/item-12 NEXT** |

**Gate status:** `scripts/check_handoff_heavywork_gate.py` → PASS (latest heavy session `session_20261218T164055Z`, session_ok=True, root 499/500). Anti-churn baseline ratcheted to 164055Z/57-15; targeted ratchet tests PASS.
**Latest valid template for advance-31:** `session_20261218T164055Z` (advance-30, item 11 LANDED, all_checks_match=true).

---

## ⚡ MANDATORY NEXT ACTION: PREP-advance-31 / item 12

### Deadline
**No hard PREP deadline** (baseline grandfather satisfied). Continue PREP advances until the EXECUTE gate 2027-01-08T00:00:00Z.

### Route (choose ONE, mutually exclusive)
1. **`--downloads`** — if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`).
2. **`--deliverable-staging-check`** — invent **ONE NEW source-backed staging-kind check** (never a redo; must be absent from gate baseline frozensets 57/15).

### Recommended Item 12 Candidate
```
look3_execute_preflight_incomplete_frontier_refuses_at_gate
```
- Staging-level check proving the look-3 preflight refuses `EXECUTE_READY` at `2027-02-08T00:00:00Z` when the frontier is incomplete (`frontier_complete=false`) even with a clean 425-cell premium, and returns `EXECUTE_READY=true` once the frontier is complete at the same gate.
- Must be staging-kind (`--deliverable-staging-check` flag), not a redo of items 1-11.
- Absent from the 164055Z staging script (15 checks) and from both gate baseline frozensets (57/15).

### Execution Command (dry-run first)
```bash
python3 scripts/prepare_volfwd_session.py --advance 31 --template-session session_20261218T164055Z --deliverable-staging-check look3_execute_preflight_incomplete_frontier_refuses_at_gate --deliverable-description "staging-level look-3 EXECUTE preflight incomplete-frontier refusal: at 2027-02-08T00:00:00Z a complete-premium fixture with an incomplete frontier refuses EXECUTE_READY with frontier_complete=false, then a complete frontier at the same gate returns EXECUTE_READY=true" --dry-run
# If dry-run clean, remove --dry-run and run for real
```

### Verification Checklist for Advance-31 / Item 12
Before declaring advance-31 complete, verify:
- [ ] New `session_<UTC>/` created via `prepare_volfwd_session.py`
- [ ] Item 12 check **invented at session** (staging-kind, never a redo)
- [ ] Check present+true in the copied staging `.py` and named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` → **57/57** (baseline +0 driver; item 12 is staging-kind)
- [ ] Staging `--self-test` → **16/16** (baseline 15 + item 12)
- [ ] Evidence audit `--self-test` → **20/20** `all_checks_match=true`, with `staging_deliverable_present_and_true` bound to item 12
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable` + `new_deliverable_checks_passed=true`
- [ ] New PREP prereg sha captured; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session
- [ ] `experiment_frontier.json` synced to advance-31 (rank-0 headline, `next_focus_campaign` → item 13)
- [ ] `scripts/check_handoff_heavywork_gate.py` PASS; anti-churn baseline ratcheted to the new session/57-16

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
| **No stale session as template** | Latest valid = `session_20261218T164055Z` (advance-30); 124500Z advance-29 superseded |
| **No idle/verify-only session** | Must land exactly ONE new §2C check (item 12) OR record-evidenced downloads |
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` installed 2026-12-18T06:42Z; EXECUTE must `pip install -r requirements.txt` on fresh runner |

---

## 📋 SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| `session_20261218T164055Z` | **advance-30, LATEST (item 11 LANDED)** | ✅ YES |
| `session_20261218T124500Z` | advance-29 (item 10 LANDED) | ❌ Superseded |
| `session_20261218T055600Z` | advance-28 (item 9 LANDED) | ❌ Superseded |
| `session_20261217T230558Z` | advance-27 (item 8 LANDED) | ❌ Superseded |
| `session_20261217T181607Z` | advance-26 (item 7 LANDED) | ❌ Older |
| `session_20261217T083221Z` | Incomplete (no prereg/trigger/audit) | ❌ NEVER / quarantined |
| `session_20261218T111100Z` | Incomplete PREP attempt (code only; manifest used as prior for quarantined 120000Z) | ❌ NEVER / not a template |
| `session_20261217T071500Z` | Older advance | ❌ NEVER |

---

## ✅ VERIFICATION CHECKLIST FOR NEXT SESSION (advance-31 / item 12)

- [ ] New `session_<UTC>/` directory created via `prepare_volfwd_session.py`
- [ ] Item 12 check **invented at session** (staging-kind, never a redo)
- [ ] Check present+true in **both** driver source AND staging source (if driver-kind) or staging source (if staging-kind)
- [ ] Check named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` → **57/57** (staging-kind item leaves driver count unchanged)
- [ ] Staging `--self-test` → **16/16** (baseline 15 + item 12)
- [ ] Evidence audit `--self-test` → **20/20** `all_checks_match=true`, `staging_deliverable_present_and_true` for item 12
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable + new_deliverable_checks_passed=true`
- [ ] New PREP prereg sha; `prereg_binds_current_files` true
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session
- [ ] `experiment_frontier.json` synced to advance-31 (rank-0 headline, `next_focus_campaign` → item 13)
- [ ] Gate PASS; anti-churn baseline ratcheted to the new session/57-16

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
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 164055Z/57-15)
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing)
4. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; synced to advance-30)
5. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report)
6. `research_state/session_20261218T164055Z/` — **latest session (advance-30, item 11 LANDED)**

---

**This handoff is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.**

**Bottlenecks removed this refresh:** (a) the stale item-11 recommendation `look3_staging_refuses_before_20270208_boundary` was a redo of advance-18 item 8 and is now baseline — replaced by the genuinely new item-12 candidate; (b) the anti-churn baseline was ratcheted from 124500Z/57-14 to 164055Z/57-15 so advance-31 cannot copy-forward item 11; (c) the gate constant and `test_vol_fwd_baseline_ratcheted_to_advance30` were updated and targeted tests PASS; (d) `experiment_frontier.json` was synced to advance-30 with item 12 as the next focus; (e) `session_20261218T111100Z` was documented as an incomplete non-template (its manifest remains the prior for quarantined 120000Z, so it was not deleted).