# AGENT HANDOFF — refreshed 2026-12-18T12:46:45Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Active Campaign**: FCLR-VOL-FWD-02-20261212T091813Z (sequential forward accrual, look 2 = 2026-12 block)
**Current Phase**: PREP-complete — PREP-advance-29 LANDED in `session_20261218T124500Z` (item 10, Route B zero-download §2C staging deliverable). Grandfather expiry VOL_FWD_GRANDFATHER_EXPIRES_20261221T000000Z is now SATISFIED by a real PREP-advance-29 session with a new tested deliverable and no December/January outcome read.
**Time Gate**: EXECUTE look 2 on/after 2027-01-08T00:00:00Z (168h secondary maturity + Dec-2026 publication); look 3 EXECUTE on/after 2027-02-08T00:00:00Z (binds frozen sidecar fclr_volfwd_look3_prereg_20261214T080559Z.json, sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345 — DO NOT RE-FREEZE).
**Next mandatory heavy work**: EXECUTE look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z — complete-frontier + complete-funding panel, 425-cell premium gate, driver --build-prereg --phase EXECUTE, stage eval → run eval → driver recompute_pins → stage+run recompute all_checks_match=true → adapted evidence audit + trigger + handoff rewrite. Future agents cannot defer this: after the grandfather window the gate requires the full EXECUTE set in one fresh session with no outcome artifacts in PREP and no zero-byte placeholders.

---

## ROUTE-A EXHAUSTION — BOTTLENACK REMOVED (2026-12-18T11:15Z probe; still valid)

Session `session_20261218T111100Z` ran Route A (`--downloads`) against Binance Vision public archive. Result: 320 of 1310 expected cells failed HEAD probe with HTTP 404 — every December 2026 markPriceKlines/premiumIndexKlines/indexPriceKlines cell and all five fundingRate-2026-12.zip cells (BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT 2026-12) are **NOT published** on data.binance.vision.

**Conclusion**: Route A downloads cannot produce `downloaded_verified > 0` this cycle; it is EXHAUSTED/INFEASIBLE. Do NOT re-run `--downloads` expecting new upstream cells until publication appears on data.binance.vision (expected for the EXECUTE look 2 gate on/after 2027-01-08). The only remaining mandatory path this cycle is **Route B — zero-download §2C deliverable (staging kind)**, which is now LANDED.

Session `session_20261218T110716Z` ran the plain route (scripts copied, no route declared, no self-test, no deliverable) — INCOMPLETE; do not use as template, do not re-run plain route. A session must declare a route up front (downloads or deliverable).

---

### BOTTLENECK REMOVAL — THIS REFRESH (2026-12-18T12:46Z)

**session_20261218T120000Z is INCOMPLETE/INEFFICIENT — superseded; NOT a valid template.** Driver self-test false ×3 (execute_adapted_audit_rehearsal, execute_look2_end_to_end_rehearsal, look3_execute_end_to_end_rehearsal) and it never finished the execution sequence (no prereg freeze, no trigger, no evidence audit). Retired from the template pool.

**runtime dependency sink removed**: numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 installed 2026-12-18T12:36Z (`fclr_campaign_gate.py --arm all` 19/19; campaign-gate A0 pyarrow failure eliminated). No dependency blocker remains.

**advance-29 LANDED**: `session_20261218T124500Z` created from template `session_20261218T055600Z` via `scripts/prepare_volfwd_session.py --utc 20261218T124500Z --template-session session_20261218T055600Z --advance 29 --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match` (staging kind). Heavy work landed in the copied staging `.py` before its self-test:
- backfill → frontier recompute → premium check (320/425 cells checked, 0 flagged, 105 missing = unpublished December tail)
- driver --self-test 57/57 `all_checks_match=true`
- staging --self-test 14/14 `all_checks_match=true` incl. item 10 `look3_execute_staging_pipeline_e2e_all_checks_match`
- driver --build-prereg --phase PREP (prereg sha `5fd8f2e46abe5baeeae2ba6d453e6a967ef32ce3fec3d74f2bb9d87455a95383`, FROZEN_PRE_OUTCOMES)
- adapted evidence audit 20/20 `all_checks_match=true` incl. `staging_deliverable_present_and_true` for item 10
- AGENT_HANDOFF.md rewritten LAST (this file)

The new staging check implements the look-3 EXECUTE full-pipeline rehearsal on a synthetic complete 2027-01 panel with complete-frontier and 425-cell premium gates live; staged look-3 eval/recompute reproduce the verdict; EXECUTE-adapted audit/trigger pass; date gate refuses before 2027-02-08T00:00:00Z. Synthetic fixture only; no December or January outcome computed or read. This satisfies the anti-churn new-tested-deliverable requirement (downloaded_verified=0, so a new backed check is mandatory).

---

### CURRENT STATE (authoritative as of 2026-12-18T12:46:45Z)

| Item | Status |
|------|--------|
| **Latest valid template session** | `session_20261218T124500Z` (advance-29, item 10 LANDED) |
| **Driver checks** | 57/57 `all_checks_match=true` |
| **Staging checks** | 14/14 `all_checks_match=true` (incl. item 10) |
| **Audit checks** | 20/20 `all_checks_match=true` (incl. `staging_deliverable_present_and_true`) |
| **Prereg SHA256** | `5fd8f2e46abe5baeeae2ba6d453e6a967ef32ce3fec3d74f2bb9d87455a95383` |
| **Backfill** | 990 sha-verified + 0 downloaded / 320 HEAD-probed remainder (ALL 404 — December cells not published; Route A exhausted) |
| **Frontier** | Incomplete: 105 unpublished symbol-days + 5 funding-monthly missing (BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT 2026-12); completes only at EXECUTE |
| **Premium check** | 320 cells checked / 0 flagged / 105 missing (threshold 0.05, max median\|close\|=0.000603) |
| **Gate anti-churn baseline** | `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261218T055600Z` (driver 57, staging 13 baseline checks all present+true; new backed check `look3_execute_staging_pipeline_e2e_all_checks_match` landed) |
| **Dependencies** | numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 installed 2026-12-18T12:36Z (runtime dep sink removed) |
| **Root cap** | 499/500 (no root-level research_state/*.md|*.json added this session) |

---

## NEXT FOCUS CAMPAIGN — EXECUTE LOOK 2 (HEAVY, NOT AVOIDABLE)

**FCLR-VOL-FWD-02 EXECUTE look 2** — on/after `2027-01-08T00:00:00Z`. One fresh `session_<UTC>/`; Route B (zero-download) unless December 2026 cells publish on Binance Vision (Route A). Requirements:
- backfill manifest → frontier recompute (`panel_and_funding_complete=true`) → premium check (0 flagged, 425 cells) → driver --build-prereg --phase EXECUTE → stage eval → run eval → driver recompute_pins (post-eval) → stage+run recompute all_checks_match=true → adapted evidence audit → trigger check → rewrite AGENT_HANDOFF.md LAST → pass `scripts/check_handoff_heavywork_gate.py`.
- Pre-sign: no outcome evaluation in PREP; the forward block (2026-11-25..2027-02-07) matures at the 2027-01-08 gate. Do NOT compute December outcomes before the EXECUTE prereg freeze; do NOT evaluate a truncated December block.
- After EXECUTE look 2, look 3 EXECUTE opens on/after `2027-02-08T00:00:00Z` bound to the frozen look-3 sidecar (do NOT re-freeze).

---

### HARD PROHIBITIONS (gate-enforced, fail-closed)

- ❌ **Do NOT** re-score consumed windows: 2024-01/02 are train-infeasible traps; 2026-11 look 1 consumed (NOT_SUPPORTED)
- ❌ **Do NOT** re-freeze or hand-edit the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 e7859748...)
- ❌ **Do NOT** write root-level `research_state/*.md|*.json` (cap 500)
- ❌ **Do NOT** leave a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL)
- ❌ **Do NOT** select `session_20261217T083221Z` (incomplete/superseded) or `071500Z`/`181607Z`/`230558Z` (older advances) as template — **`session_20261218T055600Z` is the copy template; `session_20261218T124500Z` is the latest valid/template**
- ❌ **Do NOT** select `session_20261218T120000Z` (incomplete/inefficient; retired) as template
- ❌ **Zero-download PREP sessions** must land exactly ONE new §2C check (item 10 done; never a redo) OR record-evidenced downloads — no idle/verify-only session
- ❌ **Do NOT** compute December outcomes before the EXECUTE prereg freeze; do NOT evaluate a truncated December block
- ❌ **Do NOT** re-run Route A `--downloads`: December 2026 cells return 404 on Binance Vision; downloads route is exhausted for this cycle

---

### SESSION TRIAGE (authoritative)

| Session | Status | Notes |
|---------|--------|-------|
| `session_20261218T124500Z` | **latest_valid_template** (advance-29) | Driver 57/57, Staging 14/14 (item 10 LANDED), Audit 20/20, prereg frozen PREP; grandfather expiry satisfied |
| `session_20261218T055600Z` | copy template (advance-28) | Driver 57/57, Staging 13/13, Audit 20/20 (template only; `backfill_verified_vs_latest_prior`/`prereg_binds_current_flags` false as expected for a template) |
| `session_20261218T120000Z` | incomplete/inefficient — superseded | Driver self-test false ×3; item 10 NOT landed; retired from template pool |
| `session_20261218T111100Z` | Route A run, downloads exhausted | Do NOT use as template |
| `session_20261218T110716Z` | incomplete plain route | Do NOT use |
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
| **2026-12-21T00:00:00Z** | VOL_FWD_GRANDFATHER_EXPIRES — SATISFIED by advance-29 landed in `session_20261218T124500Z` |
| **2027-01-08T00:00:00Z** | EXECUTE look 2 gate opens (next mandatory heavy session) |
| **2027-02-08T00:00:00Z** | EXECUTE look 3 gate opens (binds frozen sidecar, do NOT re-freeze) |

---

### REPOSITORY NAME PRIORITY

**"Funding-conditioned volatility" (lead pillar) + "liquidation risk"** — The VOL-FWD forward accrual campaign is the **only remaining confirmatory path on admissible free data** for the repository's lead pillar. All other frontiers (Track A/B/C, SIGNAL-EXISTENCE, CONTAGION, GAP-TRACKA, VOL-BACKFILL, VOL-OI, JOINT-STRESS, JOINT-TAIL-DEP) are either COMPLETED_VALIDATED (terminal verdicts), SUPERSEDED_TERMINAL, or blocked by the same frozen-data exhaustion. This VOL-FWD PREP/EXECUTE sequence is the mandatory heavy work that future agents **cannot avoid**. PREP-advance-29 (item 10) is now landed; the campaign now advances to the heavy EXECUTE look 2 session on/after 2027-01-08T00:00:00Z.

---

**This handoff is the single durable artifact. No other root AGENT_HANDOFF_*.md or initial-task file exists. The gate reads this file alone.**
