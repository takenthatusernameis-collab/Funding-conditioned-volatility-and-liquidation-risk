# AGENT HANDOFF — refreshed 2026-12-18T12:31:46Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Active Campaign**: FCLR-VOL-FWD-02-20261212T091813Z (sequential forward accrual, look 2 = 2026-12 block)
**Current Phase**: PREP (advance-28 complete, advance-29 MANDATORY before 2026-12-21T00:00:00Z)
**Time Gate**: EXECUTE look 2 on/after 2027-01-08T00:00:00Z; look 3 EXECUTE on/after 2027-02-08T00:00:00Z (binds frozen sidecar fclr_volfwd_look3_prereg_20261214T080559Z.json, sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345 — DO NOT RE-FREEZE)
**Grandfather Expiry**: VOL_FWD_GRANDFATHER_EXPIRES_20261221T000000Z — after this timestamp an idle/handoff-only refresh FAILS the gate; a real PREP-advance-29 session with new deliverable or downloads is REQUIRED.

---

## ROUTE-A EXHAUSTION — BOTTLENACK REMOVED (2026-12-18T11:15Z probe)

Session `session_20261218T111100Z` ran Route A (`--downloads`) against Binance Vision public archive. Result: 320 of 1310 expected cells failed HEAD probe with HTTP 404 — every December 2026 markPriceKlines/premiumIndexKlines/indexPriceKlines cell and all five fundingRate-2026-12.zip cells (BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT 2026-12) are **NOT published** on data.binance.vision.

**Conclusion**: Route A downloads cannot produce `downloaded_verified > 0` this cycle; it is EXHAUSTED/INFEASIBLE. Do NOT re-run `--downloads` expecting new upstream cells. The only remaining mandatory path is **Route B — zero-download §2C deliverable (staging kind)**.

Session `session_20261218T110716Z` ran the plain route (scripts copied, no route declared, no self-test, no deliverable) — INCOMPLETE; do not use as template, do not re-run plain route. A session must declare a route up front (downloads or deliverable).

---

### BOTTLENECK REMOVAL — THIS REFRESH (2026-12-18T12:27Z)

**session_20261218T120000Z is INCOMPLETE/INEFFICIENT — NOT a valid template and NOT a completed advance-29.**
- Driver self-test `fclr_volfwd_execute_driver_check_20261218T120000Z.json`: `all_checks_match=false` — 3 checks false (`execute_adapted_audit_rehearsal_all_checks_match`, `execute_look2_end_to_end_rehearsal_all_checks_match`, `look3_execute_end_to_end_rehearsal_all_checks_match`).
- Missing mandatory artifacts: `trigger_check_*.json`, `evidence_audit_*.json/.md`, `fclr_volfwd_prereg_*.json/.md` (only the copied stage `.py`s, backfill manifest, frontier, premium, driver check and staging check exist).
- It did copy the staging check `look3_execute_staging_pipeline_e2e_all_checks_match` (item 10 candidate) into `fclr_volfwd_staging_check_20261218T120000Z.json` (14/14, `all_checks_match=true`), but the session never finished the execution sequence (no prereg freeze, no trigger, no evidence audit), so item 10 is NOT landed and this session must NOT be selected as latest or as the helper template.

**Bottlenecks removed so significant progress can continue:**
- Route A downloads is EXHAUSTED (December 2026 cells return HTTP 404 on data.binance.vision) — do NOT re-run `--downloads`; the only mandatory path is Route B zero-download §2C staging-kind deliverable.
- The stale/incomplete 120000Z session is retired from the template pool; the latest valid/template remains `session_20261218T055600Z` (advance-28). Re-run `scripts/prepare_volfwd_session.py` from template `session_20261218T055600Z` to create the advance-29 session.
- Runtime dependency sink removed (numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 installed; `fclr_campaign_gate.py --arm all` 19/19; helper 18/18) — no dependency blocker remains.

---

### CURRENT STATE (authoritative as of 2026-12-18T11:42:19Z)

| Item | Status |
|------|--------|
| **Latest valid template session** | `session_20261218T055600Z` (advance-28, item 9 LANDED) |
| **Driver checks** | 57/57 `all_checks_match=true` |
| **Staging checks** | 13/13 `all_checks_match=true` |
| **Audit checks** | 20/20 `all_checks_match=true` (incl. item 9 `look3_execute_staging_boundary_all_checks_match`) |
| **Prereg SHA256** | `6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8` |
| **Backfill** | 975 sha-verified + 15 downloaded+verified at probe / 320 HEAD-probed remainder (ALL 404 — December cells not published; Route A exhausted) |
| **Frontier** | Incomplete: 105 unpublished symbol-days + 5 funding-monthly missing (BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT 2026-12) |
| **Premium check** | 320 cells checked / 0 flagged / 105 missing (threshold 0.05, max median\|close\|=0.000603) |
| **Gate anti-churn baseline** | `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261218T055600Z` (57/13 driver/staging, items 8+9 in frozensets; tests 63/63 PASS) |
| **Dependencies** | numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 installed 2026-12-18T06:42Z (runtime dep sink removed) |
| **Root cap** | 499/500 (no root-level research_state/*.md|*.json) |

---

## MANDATORY NEXT ACTION: PREP-ADVANCE-29 (ITEM 10) BEFORE 2026-12-21T00:00:00Z — ROUTE B ONLY

Run ONE route in a fresh `session_<UTC>/` directory. Route A is exhausted (see above); use Route B.

#### Route B — Zero-download §2C Deliverable (staging kind, MANDATORY path)

```bash
python3 scripts/prepare_volfwd_session.py --utc <NEW_UTC> \
  --deliverable-staging-check <NEW_CHECK_NAME> \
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
- ❌ **Do NOT** re-run Route A `--downloads`: December 2026 cells return 404 on Binance Vision; downloads route is exhausted for this cycle

---

### SESSION TRIAGE (authoritative)

| Session | Status | Notes |
|---------|--------|-------|
| `session_20261218T055600Z` | **latest_valid_template** (advance-28) | Driver 57/57, Staging 13/13, Audit 20/20, item 9 LANDED |
| `session_20261218T111100Z` | Route A run, downloads exhausted (all 320 remainder 404), item 10 NOT landed | Do NOT use as template; Route A infeasible this cycle |
| `session_20261218T110716Z` | incomplete plain route (scripts only, no route declared, no self-test) | Do NOT use; plain/undeclared route prohibited |
| `session_20261218T120000Z` | incomplete/inefficient copy-forward (driver self-test false ×3; missing trigger_check + evidence_audit + prereg; item 10 NOT landed) | Do NOT use as template; retired from template pool |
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
| **2026-12-21T00:00:00Z** | VOL_FWD_GRANDFATHER_EXPIRES — PREP-advance-29 with item 10 MUST land in a real session by this time |
| **2027-01-08T00:00:00Z** | EXECUTE look 2 gate opens (168h secondary maturity + Dec-2026 publication) |
| **2027-02-08T00:00:00Z** | EXECUTE look 3 gate opens (binds frozen sidecar, do NOT re-freeze) |

---

### REPOSITORY NAME PRIORITY

**"Funding-conditioned volatility" (lead pillar) + "liquidation risk"** — The VOL-FWD forward accrual campaign is the **only remaining confirmatory path on admissible free data** for the repository's lead pillar. All other frontiers (Track A/B/C, SIGNAL-EXISTENCE, CONTAGION, GAP-TRACKA, VOL-BACKFILL, VOL-OI, JOINT-STRESS, JOINT-TAIL-DEP) are either COMPLETED_VALIDATED (terminal verdicts), SUPERSEDED_TERMINAL, or blocked by the same frozen-data exhaustion. This VOL-FWD PREP/EXECUTE sequence is the mandatory heavy work that future agents **cannot avoid**. Route B zero-download §2C item 10 is the next unit of that work and is due before 2026-12-21T00:00:00Z.

---

**This handoff is the single durable artifact. No other root AGENT_HANDOFF_*.md or initial-task file exists. The gate reads this file alone.**
