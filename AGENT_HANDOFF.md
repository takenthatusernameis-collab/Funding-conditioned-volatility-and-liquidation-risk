# AGENT_HANDOFF.md — Single Durable Handoff for Next Agentic Session
**Timestamp:** 2026-12-18T15:41:54Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Campaign:** FCLR-VOL-FWD-02 (forward volatility accrual — the ONLY active rank-0 campaign)
**Phase:** PREP_COMPLETE_EXECUTE_PENDING → **MANDATORY PREP-advance-29/item-10 BEFORE 2026-12-21T00:00:00Z**

---

## 🎯 EXECUTIVE SUMMARY

**All traditional 3-block kline frontiers are EXHAUSTED** (Binance 5-symbol, Hyperliquid bulk, extended Hyperliquid). The **only executable heavy work** is the **FCLR-VOL-FWD-02** forward-volatility accrual campaign (rank-0, status `READY_EXECUTE`, program `ACTIVE`).

**Next session MUST execute PREP-advance-29 with item 10 before 2026-12-21T00:00:00Z** (VOL_FWD_BASELINE_GRANDFATHER_EXPIRES). A handoff-only refresh **does not count** — a real `session_<UTC>/` directory with a NEW deliverable or record-evidenced downloads is required.

---

## 📊 CAMPAIGN STATUS (from `next_campaign_status.py` + `experiment_frontier.json`)

| Domain | Status |
|--------|--------|
| Binance 5-symbol (contiguous 3-block) | EXHAUSTED — no feasible run ≥127 days |
| Binance 5-symbol (disjoint 30-day blocks) | 0 feasible — 2024-01/02 infeasible (missing train history) |
| Mark+funding-only (B0/B1/C1) | 0 individually feasible months |
| Hyperliquid bulk (ironflow) | No untouched region ≥127 days (24d max) |
| Hyperliquid extended (candles+funding+liq events) | No untouched contiguous region |
| **FCLR-VOL-FWD-02 (rank-0)** | **ACTIVE — PREP-advance-28 COMPLETE (item 9 LANDED), advance-29 MANDATORY** |

**Gate status:** `fclr_campaign_gate.py --arm all` → **19/19 PASS**
**Heavy session template:** `session_20261218T055600Z` (advance-28, latest valid)

---

## ⚡ MANDATORY NEXT ACTION: PREP-advance-29 / item 10

### Deadline
**2026-12-21T00:00:00Z** (hard gate — `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z`)

### Route (choose ONE, mutually exclusive)
1. **`--downloads`** — if new December daily cells published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`)
2. **`--deliverable-staging-check`** — invent **ONE NEW source-backed staging-kind check** (never a redo; must be absent from gate baseline frozensets)

### Recommended Item 10 Candidate
```
look3_execute_staging_pipeline_e2e_all_checks_match
```
- Staging-level look-3 EXECUTE full-pipeline rehearsal on synthetic complete 2027-01 panel
- Complete-frontier + 425-cell premium gates live
- Staged look-3 eval/recompute reproduce verdict
- EXECUTE-adapted audit/trigger pass
- Date gate still refuses before 2027-02-08T00:00:00Z
- **Must be staging-kind** (`--deliverable-staging-check` flag), not a redo of items 1-9

### Execution Command (dry-run first)
```bash
python3 scripts/prepare_volfwd_session.py --advance 29 --template-session session_20261218T055600Z --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match --dry-run
# If dry-run clean, remove --dry-run and run for real
```

### Anti-Churn Guard
- Gate baseline ratcheted to **session_20261218T055600Z (advance-28, items 8+9 in frozensets, 57/13 baseline checks)**
- Copy-forwarding the 57/13 set **will FAIL** as advance-29 (zero new work detected)
- Item 10 **must be invented at the advance-29 session**, absent from both gate baseline frozensets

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
| **No stale session as template** | Latest valid = `session_20261218T055600Z`; 083221Z incomplete, 181607Z/071500Z older |
| **No idle/verify-only session** | Must land exactly ONE new §2C check (item 10) OR record-evidenced downloads |
| **Runtime deps** | `numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1` installed 2026-12-18T06:42Z; EXECUTE must `pip install -r requirements.txt` on fresh runner |

---

## 📋 SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| `session_20261218T055600Z` | **advance-28, LATEST** | ✅ YES |
| `session_20261217T230558Z` | advance-27 (item 8 LANDED) | ❌ Superseded |
| `session_20261217T181607Z` | advance-26 (item 7 LANDED) | ❌ Older |
| `session_20261217T083221Z` | Incomplete (no prereg/trigger/audit) | ❌ NEVER |
| `session_20261217T071500Z` | Older advance | ❌ NEVER |

---

## ✅ VERIFICATION CHECKLIST FOR NEXT SESSION

Before declaring advance-29 complete, verify:
- [ ] New `session_<UTC>/` directory created via `prepare_volfwd_session.py`
- [ ] Item 10 check **invented at session** (staging-kind, never a redo)
- [ ] Check present+true in **both** driver source AND staging source
- [ ] Check named in `trigger_check_<UTC>.json` with `new_deliverable_checks_passed=true`
- [ ] Driver `--self-test` → **57→58 checks** (baseline +1)
- [ ] Staging `--self-test` → **13→14 checks** (baseline +1)
- [ ] Evidence audit `--self-test` → **20→21 checks** (baseline +1, includes `staging_deliverable_present_and_true` for item 10)
- [ ] `trigger_check_<UTC>.json` carries `new_tested_deliverable + new_deliverable_checks_passed=true`
- [ ] `AGENT_HANDOFF.md` rewritten **LAST** naming the new session
- [ ] `experiment_frontier.json` synced to advance-29 (rank-0 headline, `next_focus_campaign` → item 11)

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
6. `session_20261218T055600Z/` — latest template (advance-28, item 9 LANDED)

---

**This handoff is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.**