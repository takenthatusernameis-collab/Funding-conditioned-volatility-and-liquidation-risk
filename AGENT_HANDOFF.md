# AGENT HANDOFF — Single Durable Handoff for Next Agentic Session
REFRESH_UTC: 2026-12-18T15:42:52Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02-20261212T091813Z (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP_COMPLETE_EXECUTE_PENDING → **PREP-advance-29 COMPLETE (item 10 LANDED in session_20261218T124500Z), advance-30/item-11 NEXT**
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Next mandatory action:** PREP-advance-30 / item 11 (one new source-backed staging-kind check, never a redo) from template `session_20261218T124500Z` (advance-29, item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` LANDED). Recommended candidate: `look3_staging_refuses_before_20270208_boundary`. Zero-download route: declare `--deliverable-staging-check` + `--deliverable-description` up front. Command:

```bash
python3 scripts/prepare_volfwd_session.py --advance 30 --template-session session_20261218T124500Z --deliverable-staging-check look3_staging_refuses_before_20270208_boundary --deliverable-description "staging-level look-3 EXECUTE date-gate boundary check: refuses --preflight before 2027-02-08, passes at it with complete-frontier and 425-cell premium gates live" --dry-run
```

Then land the check, run driver/staging/audit self-tests (driver 58→59, staging 14→15, audit 21→22), rewrite AGENT_HANDOFF.md LAST, and pass `scripts/check_handoff_heavywork_gate.py`.

Deadline: EXECUTE gate 2027-01-08T00:00:00Z (VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z). No handoff-only refresh counts.

---

## 🎯 EXECUTIVE SUMMARY

**All traditional 3-block kline frontiers are EXHAUSTED** (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The **only executable heavy work** is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**PREP-advance-29 (item 10) is ALREADY COMPLETE** in `session_20261218T124500Z` — the check `look3_execute_staging_pipeline_e2e_all_checks_match` was landed, all audits pass, trigger fired `FORWARD_LOOK2_PREP_ADVANCE29_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`. The handoff and frontier were not updated; this refresh corrects them.

**Next session MUST execute PREP-advance-30 with item 11** (one new source-backed staging-kind check, never a redo). The VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z deadline has been satisfied by advance-29 completion.

---

## 📊 CAMPAIGN STATUS (from `next_campaign_status.py` + `experiment_frontier.json` — **updated to reflect advance-29 completion**)

| Domain | Status |
|--------|--------|
| Binance 5-symbol (contiguous 3-block) | EXHAUSTED — no feasible run ≥127 days |
| Binance 5-symbol (disjoint 30-day blocks) | 0 feasible — 2024-01/02 infeasible (missing train history) |
| Mark+funding-only (B0/B1/C1) | 0 individually feasible months |
| Hyperliquid bulk (ironflow) | No untouched region ≥127 days (24d max) |
| Hyperliquid extended (candles+funding+liq events) | No untouched contiguous region |
| **FCLR-VOL-FWD-02 (rank-0)** | **ACTIVE — PREP-advance-29 COMPLETE (item 10 LANDED in session_20261218T124500Z), advance-30 NEXT** |

**Gate status:** `fclr_campaign_gate.py --arm all` → **19/19 PASS**
**Latest valid template for advance-30:** `session_20261218T124500Z` (advance-29, item 10 LANDED, all_checks_match=true)

---

## ⚡ MANDATORY NEXT ACTION: PREP-advance-30 / item 11

### Deadline
**No hard deadline** (VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z satisfied by advance-29). Continue PREP advances until EXECUTE gate date 2027-01-08T00:00:00Z.

### Route (choose ONE, mutually exclusive)
1. **`--downloads`** — if new December daily cells published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`)
2. **`--deliverable-staging-check`** — invent **ONE NEW source-backed staging-kind check** (never a redo; must be absent from gate baseline frozensets)

### Recommended Item 11 Candidate
```
look3_staging_refuses_before_20270208_boundary
```
- Staging-level check proving the synthetic complete look-3 bundle refuses `--preflight` before 2027-02-08T00:00:00Z and passes EXECUTE_READY at it, with complete-frontier and 425-cell premium gates live
- Must be staging-kind (`--deliverable-staging-check` flag), not a redo of items 1-10
- Absent from both gate baseline frozensets (ratcheted to session_20261218T124500Z / 58/14 baseline)

### Execution Command (dry-run first)
```bash
python3 scripts/prepare_volfwd_session.py --advance 30 --template-session session_20261218T124500Z --deliverable-staging-check look3_staging_refuses_before_20270208_boundary --deliverable-description "staging-level look-3 EXECUTE date-gate boundary check: refuses --preflight before 2027-02-08, passes at it with complete-frontier and 425-cell premium gates live" --dry-run
# If dry-run clean, remove --dry-run and run for real
```

### Anti-Churn Guard
- Gate baseline ratcheted to **session_20261218T124500Z (advance-29, items 8+9+10 in frozensets, 58/14 baseline checks)**
- Copy-forwarding the 58/14 set **will FAIL** as advance-30 (zero new work detected)
- Item 11 **must be invented at the advance-30 session**, absent from both gate baseline frozensets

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
| **No stale session as template** | Latest valid = `session_20261218T124500Z` (advance-29); 055600Z advance-28 superseded |
| **No idle/verify-only session** | Must land exactly ONE new §2C check (item 11) OR record-evidenced downloads |
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` installed 2026-12-18T06:42Z; EXECUTE must `pip install -r requirements.txt` on fresh runner |

---

## 📋 SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| `session_20261218T124500Z` | **advance-29, LATEST (item 10 LANDED)** | ✅ YES |
| `session_20261218T055600Z` | advance-28 (item 9 LANDED) | ❌ Superseded |
| `session_20261217T230558Z` | advance-27 (item 8 LANDED) | ❌ Superseded |
| `session_20261217T181607Z` | advance-26 (item 7 LANDED) | ❌ Older |
| `session_20261217T083221Z` | Incomplete (no prereg/trigger/audit) | ❌ NEVER |
| `session_20261217T071500Z` | Older advance | ❌ NEVER |

---

## ✅ VERIFICATION CHECKLIST FOR NEXT SESSION (advance-30 / item 11)

Before declaring advance-30 complete, verify:
- [ ] New `session_<UTC>/` directory created via `prepare_volfwd_session.py`
- [ ] Item 11 check **invented at session** (staging-kind, never a redo)
- [ ] Check present+true in **both** driver source AND staging source
- [ ] Check named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` → **58→59 checks** (baseline +1)
- [ ] Staging `--self-test` → **14→15 checks** (baseline +1)
- [ ] Evidence audit `--self-test` → **21→22 checks** (baseline +1, includes `staging_deliverable_present_and_true` for item 11)
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable + new_deliverable_checks_passed=true`
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session
- [ ] `experiment_frontier.json` synced to advance-30 (rank-0 headline, `next_focus_campaign` → item 12)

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
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work gate (vol_fwd two-phase binder)
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing)
4. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth)
5. `scripts/fclr_campaign_gate.py` — definition-of-done gate (19/19 PASS currently)
6. `research_state/session_20261218T124500Z/` — **latest template (advance-29, item 10 LANDED)**

---

**This handoff is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.**