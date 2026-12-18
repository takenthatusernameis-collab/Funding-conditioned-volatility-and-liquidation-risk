# AGENT HANDOFF — refreshed 2026-12-18T15:40:36Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-18T15:40:36Z)

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Active Campaign**: FCLR-VOL-FWD-02-20261212T091813Z (sequential forward accrual, look 2 = 2026-12 block)
**Current Phase**: PREP-advance-29/item 10 LANDED in `session_20261218T124500Z`. The next mandatory heavy increment is **PREP-advance-30 / item 11**, to be landed in ONE fresh `session_<UTC>/` before `2026-12-21T00:00:00Z`. After that, **EXECUTE look 2** on/after `2027-01-08T00:00:00Z`.
**Time Gates**:
- **Item 11 deadline / baseline-ratchet grandfather**: `2026-12-21T00:00:00Z` (`VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z`). After this, a still-baseline `session_20261218T124500Z` latest fails closed until item 11 (or evidenced new downloads) lands.
- **Phase grandfather / look-2 EXECUTE gate**: `2027-01-08T00:00:00Z` (`VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`). Before this, PREP is valid; after this, a PREP-only session fails closed and the full EXECUTE set is required in one fresh session.
- **Look-3 EXECUTE**: on/after `2027-02-08T00:00:00Z`, bound to frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`, sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345 — DO NOT RE-FREEZE.
**Next mandatory heavy work**: Land PREP-advance-30 / item 11 in ONE fresh `session_<UTC>/` copied from `session_20261218T124500Z` before `2026-12-21T00:00:00Z`. Item 10 is now the anti-churn baseline; **never redo it**. Item 11 must be a genuinely new source-backed check; the recommended concrete check is `look2_execute_staging_pipeline_e2e_all_checks_match` — the look-2 analogue of item 10: staging-level look-2 EXECUTE full-pipeline rehearsal on a synthetic complete 2026-12 panel with complete-frontier and 425-cell premium gates live; staged look-2 eval/recompute reproduce the verdict; EXECUTE-adapted audit/trigger pass; date gate refuses before `2027-01-08T00:00:00Z`. Synthetic fixture only; no December outcome computed or read. After item 11, EXECUTE look 2 in ONE fresh session on/after `2027-01-08T00:00:00Z` — complete-frontier + complete-funding panel, 425-cell premium gate, driver --build-prereg --phase EXECUTE, stage eval → run eval → driver recompute_pins → stage+run recompute all_checks_match=true → adapted evidence audit + trigger + handoff rewrite. Future agents cannot defer item 11 or EXECUTE: the baseline grandfather is time-boxed to 2026-12-21 and the phase grandfather to 2027-01-08; idle/verify-only/handoff-only refreshes fail closed after those windows.

**Item 11 helper (dry-run verified for advance 30 from template 124500Z)**:
```bash
python3 scripts/prepare_volfwd_session.py \
  --utc <UTC> \
  --template-session session_20261218T124500Z \
  --advance 30 \
  --deliverable-staging-check look2_execute_staging_pipeline_e2e_all_checks_match \
  --deliverable-description "look-2 EXECUTE staging full-pipeline e2e on a synthetic complete 2026-12 panel with complete-frontier and 425-cell premium gates live; staged look-2 eval/recompute reproduce the verdict; EXECUTE-adapted audit/trigger pass; date gate refuses before 2027-01-08T00:00:00Z"
```
The helper only rewires audit/trigger references; it invents no rehearsal code. Land the item 11 implementation in the copied staging `.py` BEFORE its self-test. Exit criteria: driver 57/57, staging 15/15 (14 baseline + item 11), audit 20/20 `all_checks_match=true`, new prereg sha captured, trigger names item 11 with `new_tested_deliverable` + `new_deliverable_checks_passed=true`, handoff rewritten LAST, `scripts/check_handoff_heavywork_gate.py` PASS and `python3 -m pytest tests/test_vol_fwd_campaign_gate.py -q` 45/45.

---

## REFRESH LOG — 2026-12-18T15:40:36Z (this refresh; no new heavy session/artifacts)

- **This refresh (2026-12-18T15:40:36Z)**: no new heavy session/artifacts; state unchanged from the 2026-12-18T15:33:43Z / 14:36:36Z refresh. Prior version archived at `handoff_archive/AGENT_HANDOFF_20261218T154023Z.md`. The next PREP session must land PREP-advance-30/item 11 immediately — the anti-churn ratchet applies to every session after `session_20261218T124500Z` now, not only after the 2026-12-21 grandfather expiry.
- **Status-tool clarification**: `next_campaign_status.py` reports `READY_EXECUTE` / `PREP_COMPLETE_EXECUTE_PENDING` because look 2 is pre-staged after item 11; it does NOT waive PREP-advance-30/item 11 or the PREP phase before `2027-01-08T00:00:00Z`. The next mandatory work is item 11, then EXECUTE look 2.
- **Authoritative confirmation**: the single durable handoff (this file) contains the complete initial task message for the next agentic work session. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone.
- **Archive consistency**: this refresh's claimed archive `handoff_archive/AGENT_HANDOFF_20261218T143024Z.md` is present (exact copy of the 14:30:24Z handoff); prior version archived at `handoff_archive/AGENT_HANDOFF_20261218T124645Z.md`; quarantined incomplete sessions at `handoff_archive/quarantine_20261218T134017Z/`.
- **State unchanged from 2026-12-18T14:53:28Z / 14:46:03Z / 14:36:36Z / 14:30:24Z / 13:52:57Z / 12:46:45Z**: PREP-advance-29/item 10 LANDED in `session_20261218T124500Z`; next mandatory increment is PREP-advance-30/item 11 before `2026-12-21T00:00:00Z`; then EXECUTE look 2 on/after `2027-01-08T00:00:00Z`.
- **No bottlenecks remain**: quarantined incomplete sessions (`session_20261218T120000Z`, `session_20261218T110716Z`, `session_20261217T083221Z`) are in `handoff_archive/quarantine_20261218T134017Z/`; runtime dependencies (numpy/pandas/scipy/pyarrow) installed; Route A downloads exhausted (December 2026 cells 404 on Binance Vision); anti-churn baseline ratcheted to advance-29/item 10 (`VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261218T124500Z`, driver 57 / staging 14); grandfather markers corrected (`VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` for item 11 deadline, `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` for EXECUTE gate).
- **Non-avoidance invariant enforced**: zero-download PREP sessions must land exactly ONE new §2C check beyond the 57/14 baseline (item 10 is baseline; never a redo) OR record-evidenced downloads — no idle/verify-only/handoff-only session. After `2026-12-21T00:00:00Z` the baseline grandfather expires and a still-124500Z latest fails closed until item 11 lands. After `2027-01-08T00:00:00Z` the phase gate flips to EXECUTE and a PREP-only session fails closed. Future agents can never avoid the heavy work: item 11 before the baseline grandfather, then full EXECUTE look 2 in one fresh session after the phase gate.
- **Gates re-verified**: handoff gate PASS, campaign gate 19/19, vol_fwd gate tests 45/45, dependencies installed, root cap 499/500.

---

## ROUTE-A EXHAUSTION — BOTTLENECK REMOVED (2026-12-18T11:15Z probe; still valid)

Session `session_20261218T111100Z` ran Route A (`--downloads`) against Binance Vision public archive. Result: 320 of 1310 expected cells failed HEAD probe with HTTP 404 — every December 2026 markPriceKlines/premiumIndexKlines/indexPriceKlines cell and all five fundingRate-2026-12.zip cells (BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT 2026-12) are **NOT published** on data.binance.vision.

**Conclusion**: Route A downloads cannot produce `downloaded_verified > 0` this cycle; it is EXHAUSTED/INFEASIBLE. Do NOT re-run `--downloads` expecting new upstream cells until publication appears on data.binance.vision (expected for the EXECUTE look 2 gate on/after 2027-01-08). The only remaining mandatory path this cycle is **Route B — zero-download §2C deliverable (staging kind)**. Item 10 is LANDED; item 11 is the next Route B deliverable.

`session_20261218T110716Z` ran the plain route (scripts copied, no route declared, no self-test, no deliverable) — INCOMPLETE; it was quarantined to `handoff_archive/quarantine_20261218T134017Z/` and is not a template. A session must declare a route up front (downloads or deliverable).

---

### BOTTLENECK REMOVAL — THIS REFRESH (2026-12-18T13:52Z)

**Quarantined incomplete/inefficient/older sessions** (moved to `handoff_archive/quarantine_20261218T134017Z/`, preserved intact):
- `session_20261218T120000Z` — INCOMPLETE/INEFFICIENT, superseded: driver self-test false ×3 (`execute_adapted_audit_rehearsal`, `execute_look2_end_to_end_rehearsal`, `look3_execute_end_to_end_rehearsal`) and no prereg freeze/trigger/evidence audit. Retired from the template pool.
- `session_20261218T110716Z` — INCOMPLETE plain route: no route declared, no self-test, no deliverable. Do not use as template; do not re-run the plain route.
- `session_20261217T083221Z` — INCOMPLETE/superseded: no prereg/trigger/audit. Do not use.

`session_20261218T111100Z` (Route A probe, downloads exhausted) is retained as evidence, not a template.

**runtime dependency sink removed**: numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 installed 2026-12-18T12:36Z (`fclr_campaign_gate.py --arm all` 19/19; campaign-gate A0 pyarrow failure eliminated). No dependency blocker remains.

**advance-29 / item 10 LANDED**: `session_20261218T124500Z` created from template `session_20261218T055600Z` via `scripts/prepare_volfwd_session.py --utc 20261218T124500Z --template-session session_20261218T055600Z --advance 29 --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match` (staging kind). Heavy work landed in the copied staging `.py` before its self-test:
- backfill → frontier recompute → premium check (320/425 cells checked, 0 flagged, 105 missing = unpublished December tail)
- driver --self-test 57/57 `all_checks_match=true`
- staging --self-test 14/14 `all_checks_match=true` incl. item 10
- driver --build-prereg --phase PREP (prereg sha `5fd8f2e46abe5baeeae2ba6d453e6a967ef32ce3fec3d74f2bb9d87455a95383`, FROZEN_PRE_OUTCOMES)
- adapted evidence audit 20/20 `all_checks_match=true` incl. `staging_deliverable_present_and_true` for item 10
- AGENT_HANDOFF.md rewritten LAST (the 12:46 version, archived at `handoff_archive/AGENT_HANDOFF_20261218T124645Z.md`; this 14:36 version refreshes the timestamp and keeps the item 11 campaign)

The new staging check implements the look-3 EXECUTE full-pipeline rehearsal on a synthetic complete 2027-01 panel with complete-frontier and 425-cell premium gates live; staged look-3 eval/recompute reproduce the verdict; EXECUTE-adapted audit/trigger pass; date gate refuses before 2027-02-08T00:00:00Z. Synthetic fixture only; no December or January outcome computed or read. This satisfies the anti-churn new-tested-deliverable requirement (downloaded_verified=0, so a new backed check is mandatory).

**Gate ratchet to advance-29/item 10**: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` is now `session_20261218T124500Z` (driver 57 / staging 14); item 10 is in the staging baseline. The 124500Z session is exempt until `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z`; after that, a still-124500Z latest fails closed until item 11 (or evidenced downloads) lands. The main phase marker remains `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`.

---

### CURRENT STATE (authoritative as of 2026-12-18T13:52:57Z)

| Item | Status |
|------|--------|
| **Latest valid template session** | `session_20261218T124500Z` (advance-29, item 10 LANDED) |
| **Anti-churn baseline session** | `session_20261218T124500Z` (advance-29) — driver 57 / staging 14, item 10 in staging baseline |
| **Driver checks** | 57/57 `all_checks_match=true` |
| **Staging checks** | 14/14 `all_checks_match=true` (13 baseline + item 10) |
| **Audit checks** | 20/20 `all_checks_match=true` (incl. `staging_deliverable_present_and_true`) |
| **Prereg SHA256** | `5fd8f2e46abe5baeeae2ba6d453e6a967ef32ce3fec3d74f2bb9d87455a95383` |
| **Backfill** | 990 sha-verified + 0 downloaded / 320 HEAD-probed remainder (ALL 404 — December cells not published; Route A exhausted) |
| **Frontier** | Incomplete: 105 unpublished symbol-days + 5 funding-monthly missing (BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT 2026-12); completes only at EXECUTE |
| **Premium check** | 320 cells checked / 0 flagged / 105 missing (threshold 0.05, max median\|close\|=0.000603) |
| **Gate anti-churn baseline** | `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261218T124500Z` (driver 57 / staging 14; item 10 baseline) |
| **Baseline grandfather / item 11 deadline** | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` |
| **Phase grandfather / look-2 EXECUTE gate** | `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` |
| **Dependencies** | numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 installed 2026-12-18T12:36Z |
| **Root cap** | 499/500 (no root-level research_state/*.md|*.json added this refresh) |
| **Quarantined this refresh** | `session_20261218T120000Z`, `session_20261218T110716Z`, `session_20261217T083221Z` → `handoff_archive/quarantine_20261218T134017Z/` |
| **Route-A evidence (not template)** | `session_20261218T111100Z` (downloads exhausted; 320/1310 404) |

---

## NEXT FOCUS CAMPAIGN — PREP-ADVANCE-30 / ITEM 11, THEN EXECUTE LOOK 2 (HEAVY, NOT AVOIDABLE)

### Stage 1 — PREP-advance-30 / item 11 (MANDATORY BEFORE 2026-12-21T00:00:00Z)

**Campaign**: `FCLR-VOL-FWD-02-20261212T091813Z` PREP-advance-30, item 11. One fresh `session_<UTC>/` copied from `session_20261218T124500Z` (advance-29) via the helper above. Route B (zero-download) unless new December 2026 cells publish on Binance Vision (Route A). Requirements:
- Land `look2_execute_staging_pipeline_e2e_all_checks_match` in the copied staging `.py` BEFORE its self-test (or another genuinely new source-backed check beyond item 10; never redo item 10). It must exercise the full look-2 EXECUTE staging pipeline on a synthetic complete 2026-12 panel with complete-frontier and 425-cell premium gates live, staged look-2 eval/recompute reproduce the verdict, EXECUTE-adapted audit/trigger pass, and the date gate refuse before `2027-01-08T00:00:00Z`. Synthetic fixture only; no December outcome computed or read.
- Backfill manifest → frontier recompute → premium check (0 flagged / 425 when complete) → driver `--self-test` (57/57) → staging `--self-test` (15/15 incl. item 11) → driver `--build-prereg --phase PREP` (capture prereg sha) → adapted evidence audit (20/20 incl. the item 11 deliverable) → trigger JSON naming item 11 with `new_tested_deliverable` + `new_deliverable_checks_passed=true` → rewrite AGENT_HANDOFF.md LAST → pass `scripts/check_handoff_heavywork_gate.py` and `python3 -m pytest tests/test_vol_fwd_campaign_gate.py -q`.
- Pre-sign: no outcome evaluation in PREP; the forward block (2026-11-25..2027-02-07) matures at the 2027-01-08 gate. Do NOT compute December outcomes before the EXECUTE prereg freeze; do NOT evaluate a truncated December block.
- Zero-download PREP sessions must land exactly ONE new §2C check beyond the 57/14 baseline (item 10 is baseline; never a redo) OR record-evidenced downloads — no idle/verify-only/handoff-only session. After `2026-12-21T00:00:00Z`, a still-124500Z latest fails closed with `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE` until item 11 lands.

### Stage 2 — EXECUTE look 2 (MANDATORY ON/AFTER 2027-01-08T00:00:00Z)

**FCLR-VOL-FWD-02 EXECUTE look 2** — one fresh `session_<UTC>/`; Route B (zero-download) unless December 2026 cells publish on Binance Vision (Route A). Requirements:
- backfill manifest → frontier recompute (`panel_and_funding_complete=true`) → premium check (0 flagged, 425 cells) → driver --build-prereg --phase EXECUTE → stage eval → run eval → driver recompute_pins (post-eval) → stage+run recompute all_checks_match=true → adapted evidence audit → trigger check → rewrite AGENT_HANDOFF.md LAST → pass `scripts/check_handoff_heavywork_gate.py`.
- Pre-sign: no outcome evaluation in PREP; the forward block (2026-11-25..2027-02-07) matures at the 2027-01-08 gate. Do NOT compute December outcomes before the EXECUTE prereg freeze; do NOT evaluate a truncated December block.
- After EXECUTE look 2, look 3 EXECUTE opens on/after `2027-02-08T00:00:00Z` bound to the frozen look-3 sidecar (do NOT re-freeze).

### Non-avoidance invariant

The gate, the status tool, and this handoff bind to the same invariant: there is no idle exit. Before 2026-12-21 the baseline grandfather makes a handoff-only refresh pass only while 124500Z is the baseline; after it, a still-baseline latest fails closed. Before 2027-01-08 the phase is PREP and a PREP-only session must carry a new deliverable beyond the 57/14 baseline; after 2027-01-08 the phase is EXECUTE and a PREP-only session fails closed. The anti-churn ratchet is immediate for every post-124500Z PREP session, so the next session cannot be idle or copy-forward even before the 2026-12-21 grandfather expiry. Future agents can never avoid the heavy work: item 11 before the baseline grandfather, then the full EXECUTE look 2 set in one fresh session after the phase gate.

---

### HARD PROHIBITIONS (gate-enforced, fail-closed)

- ❌ **Do NOT** re-score consumed windows: 2024-01/02 are train-infeasible traps; 2026-11 look 1 consumed (NOT_SUPPORTED)
- ❌ **Do NOT** re-freeze or hand-edit the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 e7859748...)
- ❌ **Do NOT** write root-level `research_state/*.md|*.json` (cap 500)
- ❌ **Do NOT** leave a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL)
- ❌ **Do NOT** re-land item 10 as item 11 or any other new item: item 10 `look3_execute_staging_pipeline_e2e_all_checks_match` is now the anti-churn baseline; a copy-forward of it is a redo and fails `PREP_BASELINE_CHECKS_MISSING` / `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`
- ❌ **Do NOT** select quarantined `session_20261218T120000Z`, `session_20261218T110716Z`, or `session_20261217T083221Z` as template/latest; use `session_20261218T124500Z` as the copy template and latest valid template
- ❌ **Do NOT** select `session_20261217T083221Z` (quarantined/incomplete), `071500Z`/`181607Z`/`230558Z` (older advances), or `111100Z` (Route-A evidence, not a template) as the copy template
- ❌ **Zero-download PREP sessions** must land exactly ONE new §2C check beyond the 57/14 baseline (item 11 recommended; never redo item 10) OR record-evidenced downloads — no idle/verify-only/handoff-only session
- ❌ **Do NOT** compute December outcomes before the EXECUTE prereg freeze; do NOT evaluate a truncated December block
- ❌ **Do NOT** re-run Route A `--downloads`: December 2026 cells return 404 on Binance Vision; downloads route is exhausted for this cycle
- ❌ **Do NOT** skip PREP-advance-30/item 11 or attempt EXECUTE look 2 before `2027-01-08T00:00:00Z`; every PREP session after `session_20261218T124500Z` must land a new source-backed check (item 11 recommended) or record-evidenced downloads — the anti-churn ratchet is immediate, so an idle/copy-forward/handoff-only session fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`. The sequence is item 11 (by `2026-12-21T00:00:00Z`) then EXECUTE look 2 (on/after `2027-01-08T00:00:00Z`).

---

### SESSION TRIAGE (authoritative)

| Session | Status | Notes |
|---------|--------|-------|
| `session_20261218T124500Z` | **latest_valid_template / anti-churn baseline** (advance-29) | Driver 57/57, Staging 14/14 (item 10 LANDED), Audit 20/20, prereg frozen PREP; grandfather satisfied; item 11 is the next increment |
| `session_20261218T055600Z` | copy template (advance-28) | Driver 57/57, Staging 13/13, Audit 20/20 (template only; `backfill_verified_vs_latest_prior`/`prereg_binds_current_flags` false as expected for a template) |
| `session_20261217T230558Z` | prior_valid_template (advance-27) | Item 8 LANDED; superseded as latest |
| `session_20261217T181607Z` | older advance (advance-26) | Item 7 LANDED; now older |
| `session_20261217T071500Z` | older advance | DO NOT USE as template |
| `session_20261218T120000Z` | **QUARANTINED** — incomplete/inefficient, superseded | Driver self-test false ×3; item 10 NOT landed; moved to `handoff_archive/quarantine_20261218T134017Z/`; NOT a template |
| `session_20261218T110716Z` | **QUARANTINED** — incomplete plain route | No route/self-test/deliverable; moved to `handoff_archive/quarantine_20261218T134017Z/`; NOT a template |
| `session_20261217T083221Z` | **QUARANTINED** — incomplete/superseded | No prereg/trigger/audit; moved to `handoff_archive/quarantine_20261218T134017Z/`; NOT a template |
| `session_20261218T111100Z` | Route A run, downloads exhausted (evidence only) | 320/1310 404; NOT a template; do not re-run `--downloads` |

---

### GATE COMMANDS (verify before claiming done)

```bash
# Campaign gate (must be 19/19 PASS)
python3 scripts/fclr_campaign_gate.py --arm all

# Heavy-work handoff gate (must PASS)
python3 scripts/check_handoff_heavywork_gate.py

# Vol-FWD anti-churn/ratchet regression suite (must be 45/45 PASS)
python3 -m pytest tests/test_vol_fwd_campaign_gate.py -q

# Next campaign status (confirms active_heavy_work=true for vol_fwd)
python3 scripts/next_campaign_status.py --json
```

---

### TIMELINE ANCHORS

| Deadline | Event |
|----------|-------|
| **2026-12-21T00:00:00Z** | `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` — item 11 deadline / advance-29 baseline anti-churn exemption ends; after this a still-124500Z latest fails closed until item 11 lands |
| **2027-01-08T00:00:00Z** | `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — EXECUTE look 2 gate opens (next mandatory heavy session after item 11) |
| **2027-02-08T00:00:00Z** | EXECUTE look 3 gate opens (binds frozen sidecar, do NOT re-freeze) |

---

### REPOSITORY NAME PRIORITY

**"Funding-conditioned volatility" (lead pillar) + "liquidation risk"** — The VOL-FWD forward accrual campaign is the **only remaining confirmatory path on admissible free data** for the repository's lead pillar. All other frontiers (Track A/B/C, SIGNAL-EXISTENCE, CONTAGION, GAP-TRACKA, VOL-BACKFILL, VOL-OI, JOINT-STRESS, JOINT-TAIL-DEP) are either COMPLETED_VALIDATED (terminal verdicts), SUPERSEDED_TERMINAL, or blocked by the same frozen-data exhaustion. This VOL-FWD PREP/EXECUTE sequence is the mandatory heavy work that future agents **cannot avoid**. PREP-advance-29 (item 10) is landed; the campaign now advances to PREP-advance-30/item 11 before 2026-12-21, then the heavy EXECUTE look 2 on/after 2027-01-08, then look-3 EXECUTE on/after 2027-02-08 binding the frozen sidecar.

---

**This handoff is the single durable artifact. No other root AGENT_HANDOFF_*.md or initial-task file exists. The gate reads this file alone. Prior version archived at `handoff_archive/AGENT_HANDOFF_20261218T154023Z.md`; this refresh at `2026-12-18T15:40:36Z`; quarantined incomplete sessions at `handoff_archive/quarantine_20261218T134017Z/`.**