# AGENT HANDOFF — refreshed 2026-12-18T06:43:22Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Active Campaign**: FCLR-VOL-FWD-02-20261212T091813Z (sequential forward accrual, look 2 = 2026-12 block)
**Current Phase**: PREP (advance-28 complete, advance-29 MANDATORY before 2026-12-21T00:00:00Z)
**Time Gate**: EXECUTE look 2 on/after 2027-01-08T00:00:00Z; look 3 EXECUTE on/after 2027-02-08T00:00:00Z (binds frozen sidecar fclr_volfwd_look3_prereg_20261214T080559Z.json, sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345 — DO NOT RE-FREEZE)
**Grandfather Expiry**: VOL_FWD_GRANDFATHER_EXPIRES_20261221T000000Z — after this timestamp an idle/handoff-only refresh FAILS the gate; a real PREP-advance-29 session with new deliverable or downloads is REQUIRED.

---

### CURRENT STATE (authoritative as of 2026-12-18T06:43:22Z)

| Item | Status |
|------|--------|
| **Latest valid template session** | `session_20261218T055600Z` (advance-28, item 9 LANDED) |
| **Driver checks** | 57/57 `all_checks_match=true` |
| **Staging checks** | 13/13 `all_checks_match=true` |
| **Audit checks** | 20/20 `all_checks_match=true` (incl. item 9 `look3_execute_staging_boundary_all_checks_match`) |
| **Prereg SHA256** | `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8` |
| **Backfill** | 975 sha-verified / 335 HEAD-probed remainder / 0 downloaded at probe |
| **Frontier** | Incomplete: 110 unpublished symbol-days + 5 funding-monthly missing (BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT 2026-12) |
| **Premium check** | 315 cells checked / 0 flagged / 110 missing (threshold 0.05, max median\|close\|=0.000603) |
| **Gate anti-churn baseline** | `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261218T055600Z` (57/13 driver/staging, items 8+9 in frozensets; tests 63/63 PASS) |
| **Dependencies** | numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 installed 2026-12-18T06:42Z (runtime dep sink removed) |
| **Root cap** | 499/500 (no root-level research_state/*.md|*.json) |

---

### MANDATORY NEXT ACTION: PREP-ADVANCE-29 (ITEM 10) BEFORE 2026-12-21T00:00:00Z

**You must run ONE of these two routes in a fresh `session_<UTC>/` directory:**

#### Route A — Downloads (if new December cells published on Binance Vision)
```bash
python3 scripts/prepare_volfwd_session.py --utc <NEW_UTC> --downloads \
  --downloads-description "remainder cells published since the template probe, each evidenced record-by-record in the backfill manifest"
```
Anti-churn: `downloaded_verified > 0` with record-level zip sha256 + data.binance.vision URL per record in the manifest.

#### Route B — Zero-download §2C Deliverable (RECOMMENDED if no new upstream cells)
```bash
python3 scripts/prepare_volfwd_session.py --utc <NEW_UTC> \
  --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match \
  --deliverable-description "staging-level look-3 EXECUTE full-pipeline rehearsal on a synthetic complete 2027-01 panel with complete-frontier and 425-cell premium gates live; staged look-3 eval/recompute reproduce the verdict; EXECUTE-adapted audit/trigger pass; date gate still refuses before 2027-02-08T00:00:00Z"
```
**Constraints**:
- Kind MUST be `staging` (NOT driver) — this is a staging-kind check
- Check name MUST be NEW (absent from both gate baseline frozensets: driver 57, staging 13)
- NEVER a redo of baseline-frozen work (items 1-9, advance-1..28)
- Land the implementation in the copied `fclr_volfwd_staging_check_<UTC>.py` BEFORE its self-test (the helper only rewires audit references; it invents no rehearsal code)

---

### EXECUTION SEQUENCE (after helper creates `session_<UTC>/`)

1. `pip install -r requirements.txt` (if imports missing)
2. **Backfill** → **Frontier recompute** → **Premium check** → **Driver --self-test** (57/57) → **Staging --self-test** (14/14 incl. item 10) → **Driver --build-prereg --phase PREP**
3. **Adapted evidence audit** (20/20 incl. `staging_deliverable_present_and_true` for item 10)
4. **Rewrite AGENT_HANDOFF.md LAST**, then pass `scripts/check_handoff_heavywork_gate.py`

---

### HARD PROHIBITIONS (gate-enforced, fail-closed)

- ❌ **Do NOT** re-score consumed windows: 2024-01/02 are train-infeasible traps; 2026-11 look 1 consumed (NOT_SUPPORTED)
- ❌ **Do NOT** re-freeze or hand-edit the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 e7859748...)
- ❌ **Do NOT** write root-level `research_state/*.md|*.json` (cap 500)
- ❌ **Do NOT** leave a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL)
- ❌ **Do NOT** select `session_20261217T083221Z` (incomplete/superseded) or `071500Z`/`181607Z`/`230558Z` (older advances) as template — **`session_20261218T055600Z` is the ONLY valid latest/template**
- ❌ **Zero-download PREP sessions** must land exactly ONE new §2C check (item 10 next; never a redo) OR record-evidenced downloads — no idle/verify-only session
- ❌ **Do NOT** compute December outcomes before the EXECUTE prereg freeze; do NOT evaluate a truncated December block

---

### SESSION TRIAGE (authoritative)

| Session | Status | Notes |
|---------|--------|-------|
| `session_20261218T055600Z` | **latest_valid_template** (advance-28) | Driver 57/57, Staging 13/13, Audit 20/20, item 9 LANDED |
| `session_20261217T230558Z` | prior_valid_template (advance-27) | Item 8 LANDED; superseded as latest |
| `session_20261217T181607Z` | older advance (advance-26) | Item 7 LANDED; now older |
| `session_20261217T083221Z` | incomplete/superseded | No prereg/trigger/audit — DO NOT USE |
| `session_20261217T071500Z` | older advance | DO NOT USE |

---

### GATE COMMANDS (verify before claiming done)

```bash
# Campaign gate (must be 19/19 PASS)
python3 scripts/fclr_campaign_gate.py --arm all

# Heavy-work handoff gate (must PASS)
python3 scripts/check_handoff_heavywork_gate.py

# Next campaign status (confirms active_heavy_work=true for vol_fwd)
python3 scripts/next_campaign_status.py --json
```

---

### TIMELINE ANCHORS

| Deadline | Event |
|----------|-------|
| **2026-12-21T00:00:00Z** | VOL_FWD_GRANDFATHER_EXPIRES — PREP-advance-29 with item 10 or downloads MUST land in a real session by this time |
| **2027-01-08T00:00:00Z** | EXECUTE look 2 gate opens (168h secondary maturity + Dec-2026 publication) |
| **2027-02-08T00:00:00Z** | EXECUTE look 3 gate opens (binds frozen sidecar, do NOT re-freeze) |

---

### REPOSITORY NAME PRIORITY

**"Funding-conditioned volatility" (lead pillar) + "liquidation risk"** — The VOL-FWD forward accrual campaign is the **only remaining confirmatory path on admissible free data** for the repository's lead pillar. All other frontiers (Track A/B/C, SIGNAL-EXISTENCE, CONTAGION, GAP-TRACKA, VOL-BACKFILL, VOL-OI, JOINT-STRESS, JOINT-TAIL-DEP) are either COMPLETED_VALIDATED (terminal verdicts), SUPERSEDED_TERMINAL, or blocked by the same frozen-data exhaustion. This VOL-FWD PREP/EXECUTE sequence is the mandatory heavy work that future agents **cannot avoid**.

---

**This handoff is the single durable artifact. No other root AGENT_HANDOFF_*.md or initial-task file exists. The gate reads this file alone.**