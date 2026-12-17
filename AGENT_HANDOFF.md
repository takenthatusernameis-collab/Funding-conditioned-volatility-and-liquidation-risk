# AGENT HANDOFF — 2026-12-17T11:46:11Z
## FCLR-VOL-FWD-02 FORWARD LOOK 2 EXECUTE — THE ONLY REMAINING HEAVY WORK

**REPOSITORY**: `Funding-conditioned-volatility-and-liquidation-risk`
**ACTIVE RANK-0 CAMPAIGN**: `FCLR-VOL-FWD-02-20261212T091813Z`
**PHASE**: `PREP_COMPLETE_EXECUTE_PENDING` (time-gated until **2027-01-08**)
**LAST VERDICT**: `LOOK_1_NOT_SUPPORTED` (FCLR-VOL-FWD-01, session_20261212T085247Z)

---

### ⚠️ CRITICAL CONTEXT — READ BEFORE ACTING

**ALL 3-BLOCK KLINE FRONTIERS ARE EXHAUSTED** — The next_campaign_status tool confirms:
- Binance 5-symbol (contiguous + disjoint + mark+funding-only): **NO FEASIBLE BLOCKS**
- Hyperliquid bulk (ironflow candles+funding+OI+liq): **NO UNTOUCHED REGION ≥127d**
- Extended Hyperliquid (candles+funding+observed-liq events): **NO UNTOUCHED CONTIGUOUS REGION**

**THE ONLY EXECUTABLE HEAVY WORK IS THE RANK-0 FCLR-VOL-FWD-02 EXECUTE PHASE**.
Do NOT declare campaign exhaustion. Do NOT search for new 3-block designs. The forward-volatility sequential accrual campaign (RESEARCH_PROMPT.md §17) is the active program.

---

### 📋 CAMPAIGN STATE — VERIFIED BY GATES

| Gate | Status | Checks |
|------|--------|--------|
| `fclr_campaign_gate.py --arm all` | **PASS** | 19/19 (Arms A, B, F, F_vol) |
| `fclr_next_campaign_gate.py` | **PASS** | 12/12 (LIQ-010-CONFIRM, EXP-ROBUST-REDO, FWD-VOL-2025-CROSS) |
| `check_handoff_heavywork_gate.py` | **PASS** | vol_fwd two-phase binder (PREP✓, EXECUTE gated 2027-01-08) |

**PREP PHASES COMPLETE** (session_20261212T110244Z → session_20261217T091916Z):
- PREP (session_20261212T110244Z): 1310 expected cells, 840 verified + 60 downloaded (Dec-08..11), 410 future 404
- PREP-advance through PREP-advance-23: remainder-only probes, sha-verified, Dec-14/15 + funding-2026-12 404
- **PREP-advance-9 (session_20261214T080559Z)**: **LOOK-3 PREREG FROZEN** in sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`) — **MUST NOT BE RE-FROZEN**; EXECUTE binds it
- Driver self-test: **39/39** (incl. 4 staging-CLI rehearsal checks + funding-split readiness + premium repair + look-3 scaffold + generic prereg-chain preservation)
- Staging helper: **12/12** (incl. 3 CLI in-place checks)
- Gate anti-churn baseline: **ratcheted to advance-23** (`session_20261216T073541Z`, driver 44 checks incl. `vol_forward_panel_report_sha_match`, staging 12 checks) — per `scripts/check_handoff_heavywork_gate.py` constants `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` / `VOL_FWD_BASELINE_DRIVER_CHECKS` / `VOL_FWD_BASELINE_STAGING_CHECKS`
- Section 2C hardening backlog: items 9–17 remain (items 1–8 landed advances 11–14)

---

### 🎯 NEXT SESSION MISSION: EXECUTE FORWARD LOOK 2 (2026-12 BLOCK)

**Time gate**: EXECUTE only on/after **2027-01-08** (fundingRate-2026-12 monthly published + 168h secondary maturity)

**Required session creation** — USE THE MECHANISED PREPARER, NEVER HAND-COPY:
```bash
python3 scripts/prepare_volfwd_session.py \
  --deliverable-check \
  --deliverable-staging-check \
  --deliverable-description "FCLR-VOL-FWD-02 EXECUTE: forward look 2 on 2026-12 block (k=2, alpha_2=0.05/6=0.00833...), binds frozen look-3 prereg sidecar, zero-download PREP complete through advance-13"
```

This creates a fresh `session_<UTC>/` directory with:
- Driver script: `fclr_volfwd_execute_driver_<UTC>.py` (downloads-route rewired, §2C items 2–5 rewired)
- Helper tests: 16/16 helper self-tests + 20/20 CLI pass-path/staging rehearsal checks
- Look-3 scaffold prereg: **already frozen** in sidecar (do NOT re-freeze)
- Audit trigger: copy-forward + zero-download rewiring mechanised

**On a fresh runner, FIRST COMMAND MUST BE**:
```bash
pip install -r requirements.txt
# Driver --preflight refuses until deps present AND frontier panel_and_funding_complete=true
```

**Then run the driver**:
```bash
python3 session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --preflight
python3 session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --execute
```

---

### 🔒 NON-NEGOTIABLE RULES (VIOLATION = GATE FAILURE)

| Rule | Enforcement |
|------|-------------|
| **Never hand-copy session scripts** | `prepare_volfwd_session.py` is the ONLY valid session creator (tested in `tests/test_prepare_volfwd_session.py`) |
| **Never re-freeze look-3 prereg** | Sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` is FROZEN; EXECUTE binds it via `--look3-prereg-sidecar` |
| **Never re-probe dead discovery endpoints** | Dec-12/13/14/15 markPriceKlines + fundingRate-2026-12 are 404; retry at EXECUTE only |
| **Never write root-level `research_state/*.md|*.json`** | Cap 500, 2 slots left — use `session_<UTC>/` only |
| **Never leave session dir unnamed in AGENT_HANDOFF.md** | Stale-handoff gate FAILs (observed pre-refresh: HANDOFF_STALE_LATEST_SESSION) |
| **Never hand-rewrite audit trigger / section 2C prose** | Zero-download PREP rewiring is mechanised in `prepare_volfwd_session.py` |
| **EXECUTE must produce full artifact set** | `fclr_volfwd_eval_*.json` + `fclr_volfwd_prereg_*.json` + `fclr_volfwd_recompute_*.json` + `fclr_volfwd_audit_*.json` + trigger |

---

### 📊 EVIDENCE ANCHORS (FOR RECOMPUTE / AUDIT)

| Artifact | Location | Key Hash |
|----------|----------|----------|
| Look-1 eval (NOT_SUPPORTED) | `session_20261212T085247Z/fclr_volfwd_eval_*.json` | recompute `all_checks_match=true` (149) |
| Look-3 prereg FROZEN sidecar | `fclr_volfwd_look3_prereg_20261214T080559Z.json` | sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345` |
| PREP prereg (advance-13) | `session_20261215T013443Z/prereg sha256` | `227c823d9d1b0f4ebd28290343dadc1cd0917db92d9188e5cca94966a3debbcd` |
| Driver baseline (advance-18) | `scripts/check_handoff_heavywork_gate.py` | driver 39 / staging 12 checks |
| Premium repair incident | `session_20261212T085247Z/fclr_volfwd_premium_repair_20261212T085247Z.json` | 35 cells quarantined + re-downloaded verified |

---

### ⏰ IF TIME GATE NOT YET PASSED (BEFORE 2027-01-08)

**Bottleneck**: EXECUTE is time-gated until **2027-01-08** (fundingRate-2026-12 monthly published + 168h secondary maturity). Current UTC is **2026-12-17T11:46:11Z** — the gate has NOT passed. Driver `--preflight` will refuse with `frontier_complete=false`. **Do NOT attempt EXECUTE.**

**Permitted activity while gated**:
1. Stage the EXECUTE session directory with `scripts/prepare_volfwd_session.py` (zero-download section-2C deliverable route, `--deliverable-check` + `--deliverable-staging-check` + `--deliverable-description`, from the latest PREP template `session_20261217T091916Z`). The helper rewires the audit trigger/prose fail-closed; it invents no rehearsal code.
2. Land the declared section-2C check implementation in the copied driver/staging `.py` before its self-test.
3. Wait. The campaign is **PREP_COMPLETE_EXECUTE_PENDING** — no further PREP work exists. No downloads, no re-probes of dead endpoints, no new campaign designs.

**Root churn cap**: 499/500 (`research_state/*.md|*.json`). One slot left. Do NOT write root-level files — use `session_<UTC>/` only.

---

### 🚫 WHAT FUTURE AGENTS MUST NEVER DO

1. **Declare "no feasible design" / "campaign exhausted"** — The rank-0 FCLR-VOL-FWD-02 is ACTIVE and MANDATORY
2. **Search for new Binance/Hyperliquid 3-block windows** — All frontiers exhausted, documented in `next_campaign_status.py` TESTED_WINDOWS / BULK_TESTED_WINDOWS
3. **Re-score consumed windows** — 2024-01/02 are train-infeasible traps (no 2023-11/12 data); 2024-03/04/05, 2025-01 are in TESTED_WINDOWS (FCLR-VOL-BACKFILL-01)
4. **Re-open sealed holdouts** — 2026-05..2026-10 holdout opened once (FCLR-FINAL-HOLDOUT-01), now inspected
5. **Threshold-shop or relabel exploratory as confirmatory** — Program closure synthesis (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01) forbids this
6. **Create new campaigns without gate approval** — Resume conditions: new admissible source passing rubric OR SSRN H002 access (permanently blocked HTTP 403)

---

### ✅ VERIFICATION CHECKLIST FOR NEXT SESSION

Before reporting progress, the next session MUST verify:
- [ ] `python3 scripts/fclr_campaign_gate.py --arm all` → 19/19 PASS
- [ ] `python3 scripts/fclr_next_campaign_gate.py` → 12/12 PASS
- [ ] `python3 scripts/check_handoff_heavywork_gate.py` → vol_fwd binder PASS
- [ ] `python3 scripts/next_campaign_status.py` → shows `active_heavy_work: true` for vol_fwd
- [ ] Session directory created via `prepare_volfwd_session.py` (not hand-copied)
- [ ] `pip install -r requirements.txt` executed on fresh runner
- [ ] Driver `--preflight` passes (deps + frontier complete)
- [ ] Driver `--execute` produces full artifact set with terminal verdict
- [ ] Independent recompute `all_checks_match=true` emitted
- [ ] Evidence audit + trigger check PASS

---

**HANDOFF AUTHORITY**: This message is the durable contract for the next agentic work session. It supersedes all prior informal context. The gates are the source of truth — if they pass, the campaign state described here is accurate. If they fail, the failure reason IS the next task.

**INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION**: This file IS the initial task message. The next session MUST read this file first, run the three verification gates, then execute the FCLR-VOL-FWD-02 EXECUTE mission.

**LATEST SESSION NAMED IN HANDOFF**: session_20261217T091916Z (PREP session — vol_fwd backfill manifest, frontier recompute, prereg, premium check, execute driver + checks, staging check, evidence audit, trigger check; NO fclr_volfwd_eval_* outcome artifacts — EXECUTE still time-gated until 2027-01-08)

**VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z** — grandfather window for PREP phase ends 2027-01-08 (fundingRate-2026-12 monthly + 168h maturity); post-expiry sessions owe full EXECUTE artifact set

**VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z** — anti-churn baseline (driver 39, staging 12, advance-18) grandfathered until EXECUTE phase

**TIMESTAMP**: 2026-12-17T11:46:11Z
**NEXT SESSION MUST BEGIN WITH**: Reading this file, running the three gates above, then executing the mission.