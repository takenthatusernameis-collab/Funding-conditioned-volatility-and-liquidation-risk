# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261218T045254Z; updated 2026-12-18T04:52:54Z)

## REPOSITORY: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-18T04:52:54Z

**TASK_ID: VOL_FWD_EXECUTE_LOOK2_DUE_20270108T000000Z**
**REFRESH_UTC: 20261218T045254Z**
**BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z** (anti-churn marker only; NOT the EXECUTE deadline)

### MANDATORY NEXT ACTION — NO AVOIDANCE, NO IDLE EXIT

The next agentic work session **MUST** execute the following in ONE fresh session on/after **2027-01-08T00:00:00Z** (not before — the date gate refuses early execution and would invalidate the prereg):

1. **Backfill to 1310/1310 complete** → `frontier complete=true` (daily + funding) → premium 0-flagged / 425 over complete panel
2. **Driver `--preflight`** → `EXECUTE_READY` at 2027-01-08T00:00:00Z (date gate enforced in source)
3. **Driver `--build-prereg --phase EXECUTE`** → refuses unless frontier complete + premium complete-clear
4. **Stage eval → Run eval → Driver recompute_pins (post-eval) → Stage+run recompute** → `all_checks_match=true`
5. **Adapted EXECUTE evidence audit + evidence_audit_ alias** → both `all_checks_match=true`
6. **Look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding frozen sidecar (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`)
7. **Rewrite AGENT_HANDOFF.md LAST** naming the new EXECUTE session as latest/template

### WHY THIS CANNOT BE AVOIDED (GATE-ENFORCED)

- After **2027-01-08T00:00:00Z**, the latest PREP session (`230558Z`) is PREP-only → gate requires the **full EXECUTE artifact set**; any refresh leaving it as latest **FAILS CLOSED** until an EXECUTE session lands.
- Before 2027-01-08, starting EXECUTE early is **REFUSED by the date gate** and would invalidate the prereg/168h maturation. The correct action is to **wait**, not force early execution.
- All locally cached 3-block and Hyperliquid frontiers are **EXHAUSTED** → rank-0 `FCLR-VOL-FWD-02` is the **only remaining executable heavy work** and must not be declared closed.
- After **2026-12-21T00:00:00Z**, an idle/handoff-only refresh with latest still `181607Z` fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`; the `230558Z` new-deliverable path (`look3_execute_preflight_boundary_all_checks_match`) keeps PREP valid through that grandfather and until the EXECUTE boundary.

### REPO NAME PRIORITIZATION (SOURCE OF TRUTH)

- **Half 1 — Funding-conditioned volatility: RANK-0 ACTIVE.** `FCLR-VOL-FWD-02-20261212T091813Z` (forward look 2, 2026-12, k=2, α₂≈0.00833). Repo name leads with "Funding-conditioned-volatility" → Half 1 is the only active frontier.
- **Half 2 — Liquidation risk: EXHAUSTED/NEGATIVE for confirmatory purposes.** `FCLR-LIQ-CONTAGION-001` NOT_SUPPORTED; `FCLR-GAP-TRACKA-03` calibration `DEPLOY_WITH_RECALIBRATION`; `FCLR-LIQ-RISK-PROGRAM-CLOSURE-02` COMPLETE. Do not reopen liquidation work without a new admissible source or data release.
- **Closed Half-1 sub-estimands (DO NOT REOPEN):** `FCLR-VOL-BROAD-01`/`CORR-01`/`STRESS-01`/`JUMP-01` — all NOT_SUPPORTED at broad scale. Closed by program decision, not blocked.

### PRIORITIZATION BY REPO NAME (two halves)

- **Half 1 — Funding-conditioned volatility: RANK-0 ACTIVE.** `FCLR-VOL-FWD-02-20261212T091813Z`, forward look 2 (2026-12, k=2, α₂≈0.00833). Repo name leads with "Funding-conditioned-volatility", so Half 1 is the only active frontier. Half 1 deliverable chain: PREP → EXECUTE look 2 → look-3 EXECUTE.
- **Half 2 — Liquidation risk: EXHAUSTED/NEGATIVE for confirmatory purposes.** `FCLR-LIQ-CONTAGION-001` NOT_SUPPORTED; `FCLR-GAP-TRACKA-03` calibration `DEPLOY_WITH_RECALIBRATION`; `FCLR-LIQ-RISK-PROGRAM-CLOSURE-02` COMPLETE; `FCLR-LIQ-XSEC`/FORWARD `EXPLORATORY_NULL`. Do not reopen liquidation work unless a new admissible source or data release appears; the active repo-name frontier is Half 1.

### CLOSED HALF-1 SUB-ESTIMANDS — DO NOT REOPEN (prevents wasted reruns)

- `FCLR-VOL-BROAD-01` (342-coin mean log-RV QLIKE): **NOT_SUPPORTED** (1.93% relative QLIKE, below the frozen 2% floor).
- `FCLR-VOL-CORR-01` (funding-extreme correction-time / correction-hazard): **NOT_SUPPORTED** at broad scale.
- `FCLR-VOL-STRESS-01` (realized-volatility tail/stress exceedance): **NOT_SUPPORTED** at broad scale.
- `FCLR-VOL-JUMP-01` (signed jump / semivariance-asymmetry tail): **NOT_SUPPORTED** at broad scale.
- `FCLR-LIQ-XSEC-BROAD` / `FCLR-LIQ-XSEC` / FORWARD: exploratory/null, not confirmatory.
Do not rerun any of these; they are closed at broad scale. The only active Half 1 item is `FCLR-VOL-FWD-02` EXECUTE look 2.

### REAL GATE STATE (machine-enforced, read-only) — GATE IS GREEN

`scripts/check_handoff_heavywork_gate.py` → **PASS** (reason_code OK, failures=[]).
- `session_ok=True`, `root=499/500`, `handoff=True`, `markers=True`.
- Driver check `research_state/session_20261217T230558Z/fclr_volfwd_execute_driver_check_20261217T230558Z.json`: `all_checks_match=true` (57/57 true, including all baseline leakage/integration checks genuinely fixed in source, not stubbed).
- Staging check: `all_checks_match=true` (12/12).
- Evidence audit `fclr_volfwd_evidence_audit_20261217T230558Z.json`: `all_checks_match=true`.
- Evidence audit alias `evidence_audit_20261217T230558Z.json`: `all_checks_match=true` (gate loads `evidence_audit_` prefix).
- Backfill: `downloaded_verified=0`, `expected_files=1310`, `skipped_present_verified=975`, `failed_or_unverified=335`. Frontier incomplete only in unpublished tail; funding missing for `BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT:2026-12`.
- Premium: 315 cells checked, 0 flagged (PREP); 425 required at EXECUTE.
- Prereg: frozen `sha256 e7afd7b45292ecb05473d7eeaf070637b3a81ac31426d1264a05a6e79efb2289` (230558Z JSON), phase PREP, `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`, frozen_utc `2026-12-18T01:10:26Z`.
- Look-3 sidecar: `fclr_volfwd_look3_prereg_20261214T080559Z.json`, sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, EXECUTE gated `2027-02-08T00:00:00Z`.
- Gate-code baseline: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = session_20261217T181607Z` (advance-26) — anti-churn satisfied via new tested deliverable `look3_execute_preflight_boundary_all_checks_match` (source-backed, named in trigger JSON, `new_deliverable_checks_passed=true`); no ratchet required because new-deliverable path passes.
- Campaign gate `fclr_campaign_gate.py --arm all`: **19/19 PASS** (pyarrow 26.0.1 installed; A0 unblocked).
- `next_campaign_status`: rank-0 `FCLR-VOL-FWD-02` ACTIVE; local cached 3-block frontier exhausted (0 mutually non-overlapping >=127d blocks); Hyperliquid bulk + extended frontiers exhausted; executable heavy work REMAINS (rank-0 ACTIVE).

### PHASE BOUNDARY / NO-OPERATION WINDOW — PREP COMPLETE, EXECUTE ARMED

PREP is complete: gate GREEN, all driver/staging/audit checks pass, prereg frozen, look-3 sidecar frozen. The PREP→EXECUTE phase boundary is `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`. On/after `2027-01-08T00:00:00Z`, the full EXECUTE set is owed. Before that boundary the gate refuses EXECUTE and the correct action is to wait, not to force an early evaluation (the 2026-12 test block is not fully mature; scoring early would invalidate the prereg). The anti-churn baseline grandfather `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` (~3 days from this refresh) is only the anti-churn exemption for the 181607Z baseline session; after it, an idle/handoff-only refresh with latest still `181607Z` fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`. The latest session is `230558Z`, which is a post-baseline PREP-advance with the new deliverable `look3_execute_preflight_boundary_all_checks_match`, so PREP remains valid through the 2026-12-21 grandfather and until the 2027-01-08 EXECUTE boundary. No new PREP-advance is required in that window; do not manufacture busywork or duplicate PREP.

### NEXT HEAVY ACTION (MANDATORY — NO IDLE EXIT)

EXECUTE forward look 2 in ONE fresh session on/after `2027-01-08T00:00:00Z`:
```
1. Backfill to 1310/1310 -> frontier complete=true (daily+funding) -> premium 0-flagged/425 over complete panel
2. driver --preflight EXECUTE_READY at 2027-01-08T00:00:00Z (date gate enforced)
3. driver --build-prereg --phase EXECUTE (refuses unless frontier complete + premium complete-clear)
4. stage eval -> run eval -> driver recompute_pins (post-eval) -> stage+run recompute all_checks_match=true
5. adapted EXECUTE evidence audit (all_checks_match=true) + evidence_audit_ alias (all_checks_match=true)
6. look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding frozen sidecar (sha256 e7859748...)
7. rewrite AGENT_HANDOFF.md LAST, naming the new EXECUTE session as latest/template
```

### NEXT FOCUS CAMPAIGN (MANDATORY — ARMED; EXECUTES ON 2027-01-08)

- **Campaign:** `FCLR-VOL-FWD-02-20261212T091813Z` EXECUTE look 2 (post-2027-01-08). Half 1 (funding-conditioned volatility) is the only active half; Half 2 (liquidation risk) and the closed Half-1 sub-estimands BROAD-01/CORR-01/STRESS-01/JUMP-01 are closed/negative. This is the next focus.
- **Deliverable:** EXECUTE forward look 2 in ONE fresh session on/after `2027-01-08T00:00:00Z` (full artifact set, `all_checks_match=true`), then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding the frozen sidecar (sha256 `e7859748...`).
- **Why it cannot be avoided:** after `2027-01-08T00:00:00Z` the latest `230558Z` session is PREP-only, so the gate requires the full EXECUTE artifact set; any refresh that leaves it as latest fails closed until an EXECUTE session lands. Before that date, starting EXECUTE early is refused by the date gate and would invalidate the prereg, so the correct action is to wait. The locally cached 3-block and Hyperliquid frontiers are EXHAUSTED, so the rank-0 vol_fwd campaign is the remaining executable heavy work and must not be declared closed. After `2026-12-21T00:00:00Z`, an idle/handoff-only refresh with latest still `181607Z` also fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`; the `230558Z` new-deliverable path is what keeps PREP valid until the EXECUTE boundary.

### GATE ENFORCEMENT

- `scripts/check_handoff_heavywork_gate.py` — vol_fwd two-phase binder; ANTI-CHURN BASELINE IN CODE STILL `session_20261217T181607Z` (advance-26); PREP→EXECUTE boundary `20270108T000000Z`; baseline grandfather `20261221T000000Z`. Current result PASS.
- `scripts/fclr_campaign_gate.py --arm all` (Arm A+B+F definition of done) — current result **19/19 PASS**.
- `scripts/next_campaign_status.py` — vol_fwd_campaign_status; rank-0 `FCLR-VOL-FWD-02` ACTIVE, frontiers exhausted.

### KEY SCRIPTS

- `scripts/prepare_volfwd_session.py` — fail-closed copy-forward helper (17/17 tests); `--downloads` or `--deliverable-check/--deliverable-staging-check` + description; refuses a check name already present in the template (anti-redo). `--dry-run` validates template before real run.
- `scripts/fclr_volfwd_execute_driver_<session>.py` — driver self-test incl. item 8 (`look3_execute_preflight_boundary_all_checks_match`, true) and all 57 baseline checks (all true in source).
- `scripts/fclr_volfwd_staging_check_<session>.py` — staging dress rehearsal (12/12 pass).
- `scripts/check_handoff_heavywork_gate.py` — machine-enforced single-durable-handoff/heavy-work gate (read-only, no outcome reads).
- `scripts/fclr_campaign_gate.py --arm all` — Arm A+B+F definition of done; 19/19 PASS.
- `scripts/next_campaign_status.py` — vol_fwd_campaign_status; rank-0 ACTIVE, frontiers exhausted.

### BOTTLENECKS REMOVED / TRIAGE (do not re-introduce)

- **Dependency bottleneck removed 2026-12-17T21:10Z:** `pyarrow` installed (26.0.1; already in `requirements.txt`); `fclr_campaign_gate.py --arm all` 19/19 PASS. Fresh runner must still `pip install -r requirements.txt` (driver preflight enforces).
- **Gate RED → GREEN (this refresh):** stale handoff prose claimed FAIL (`AUDIT_NOT_MATCHED`, `DRIVER_CHECK_NOT_MATCHED`, `AUDIT_ALIAS_NOT_MATCHED`, `PREP_BASELINE_CHECKS_MISSING`) but the actual gate run is PASS. All 8 baseline driver checks are genuinely fixed in source; evidence audit + alias both `all_checks_match=true`. Stale-prose gate FAIL eliminated.
- **Frontier bottleneck (structural, not a blocker for rank-0):** cached 3-block frontier exhausted; Hyperliquid bulk/extended exhausted. rank-0 `FCLR-VOL-FWD-02` is a different estimand and MUST still be executed; do not declare exhaustion.
- **Session triage codified:** `230558Z` latest/template; `181607Z` advance-26 prior; `165239Z` advance-25 prior; `091916Z` advance-24 history; `083221Z` incomplete (no prereg/trigger/audit), superseded; `071500Z` older advance, superseded. Only latest/template selectable.
- **Advance-26 item 7 landed:** driver self-test 56/56 incl. `look3_execute_end_to_end_rehearsal_all_checks_match`; staging 12/12; audit 20/20 `all_checks_match=true`; PREP prereg frozen `e8388bea...`.
- **Advance-27 item 8 landed:** `look3_execute_preflight_boundary_all_checks_match` true; staging 12/12; PREP prereg frozen `e7afd7b4...` (JSON sha `e7afd7b45292ecb05473d7eeaf070637b3a81ac31426d1264a05a6e79efb2289`; md sha `a3406654a3d63301ef987879f538d6536719e24e156bcc1dc9edd5d77c2e7e1e`). Advance-27 exceeds 56/12 baseline; item 8 is the new check (not a redo).

### BOTTLENECK TRIAGE (2026-12-18T03:59:10Z)

- Active work: exactly ONE — rank-0 `FCLR-VOL-FWD-02`. Immediate: EXECUTE forward look 2 in ONE fresh session on/after `2027-01-08T00:00:00Z` (full artifact set). Half 2 liquidation risk and closed Half-1 sub-estimands (BROAD-01/CORR-01/STRESS-01/JUMP-01) are closed/negative by program decision, not blocked; do not reopen without new admissible source or data release. No other frontier item ACTIVE/BLOCKED/IN_PROGRESS.
- Removed and not to be re-introduced: pyarrow A0 dependency; campaign gate 19/19; stale-prose gate FAIL (gate now GREEN). NOT removed: the EXECUTE-phase heavy work itself.
- Structural ceiling (not a blocker): research_state root is 499/500 md+json; all new artifacts under fresh `research_state/session_<UTC>/` (or archive), never root-level `research_state/*.md|*.json`.
- No idle/verify-only exit: before `2027-01-08T00:00:00Z`, PREP is complete and a non-advance handoff refresh is valid only if it does not claim EXECUTE completion; after `2027-01-08`, every refresh must land the EXECUTE session or the gate fails closed.
- The 2027-01-08 date gate is a scientific guardrail (168h targets unmatured), not a bottleneck to remove; removing it would invalidate the prereg and the forward-accrual design. The correct next action is to wait for it, then execute in one fresh session.

### FORBIDDEN (gate FAIL)

- Claiming gate PASS while `check_handoff_heavywork_gate.py` reports FAIL (stale-prose gate FAIL).
- Idle/handoff-only/status-print/probe-only refresh after `2026-12-21T00:00:00Z` with latest still `181607Z` — INVALID (baseline grandfather expiry). A refresh with latest `230558Z` is a valid non-advance PREP refresh before `2027-01-08T00:00:00Z` only if it does not claim EXECUTE completion; after `2027-01-08` it must land the EXECUTE session or the gate fails.
- Starting EXECUTE look 2 before `2027-01-08T00:00:00Z` — REFUSED by the date gate; would invalidate the prereg and the 168h maturation. Wait; do not force early execution.
- Re-running any closed Half-1 sub-estimand (`FCLR-VOL-BROAD-01`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01`) or a closed Half 2 liquidation campaign — CLOSED; do not reopen without a new admissible source or data release.
- Re-scoring consumed windows (2024-01/02 train-infeasible traps; 2026-11 look 1 consumed; 2026-12 look 2 consumed as PREP history).
- Re-freezing or hand-editing the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`).
- Writing root-level `research_state/*.md|*.json` (cap 499/500).
- Leaving a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL).
- No verify-and-stop: the gate reads `AGENT_HANDOFF.md` alone plus on-disk artifacts; declaring the frontier "exhausted" or "verified green" in prose without the complete artifact bundle fails closed.

### ANTI-AVOIDANCE CAMPAIGN (future agents cannot dodge heavy work) — enforced by `scripts/check_handoff_heavywork_gate.py`

- **No trigger-only sessions:** every post-start session must emit the full vol_fwd prep/execute artifact set (backfill manifest, frontier recompute, prereg freeze, premium check, driver self-test, staging dress rehearsal, evidence audit + alias, trigger check) — not just a `trigger_check_` JSON.
- **No prose-only sessions:** stale handoff prose claiming gate FAIL or "verified green" while artifacts disagree is a gate FAIL. The gate reads artifacts, not prose.
- **No copy-forward / zero-download dodge:** after `2026-12-21T00:00:00Z` baseline-grandfather expiry, an idle/handoff-only refresh fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`. A PREP session must show `downloaded_verified > 0` with per-record SHA-verified evidence OR a new source-backed driver/staging check named in the trigger JSON with `new_deliverable_checks_passed=true`.
- **No stubbing:** all baseline checks must be genuinely fixed in source, not set to `true` in JSON only. Gate re-run checks source-backed consistency.
- **No half-2 or closed-sub-estimand reopen:** Half 2 (liquidation risk) is EXHAUSTED/NEGATIVE/closed by program decision, and Half-1 sub-estimands BROAD-01/CORR-01/STRESS-01/JUMP-01 are closed NOT_SUPPORTED at broad scale. Do not reopen without a new admissible source or data release.
- **The only executable heavy work:** rank-0 `FCLR-VOL-FWD-02` EXECUTE (post-2027-01-08). Before `2027-01-08T00:00:00Z`, PREP is complete and no new PREP-advance is required; a non-advance handoff refresh is valid only if it does not claim EXECUTE completion. After `2027-01-08`, every refresh must land the EXECUTE session or the gate fails closed. Then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding the frozen sidecar (`sha256 e7859748...`).

### GRANDFATHER EXPIRY (TWO MARKERS — DO NOT CONFUSE)

- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — PREP→EXECUTE phase boundary. Before it, PREP session owes the PREP set (no eval/recompute outcomes); after it, the full EXECUTE set is owed.
- `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` — anti-churn baseline exemption ends. Before it, baseline session exempt from downloads/new-deliverable test; after it, idle/handoff-only refresh fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`.

### SESSION TRIAGE

- `session_20261217T230558Z` — advance-27, latest/template, PREP complete, gate GREEN, ready for EXECUTE look 2.
- `session_20261217T181607Z` — advance-26, prior template, gate-code baseline still references this session.
- `session_20261217T165239Z` — advance-25, prior template, superseded.
- `session_20261217T091916Z` — advance-24 history.
- `session_20261217T083221Z` — incomplete (no prereg/trigger/audit), superseded; do not select.
- `session_20261217T071500Z` — older advance, superseded; do not select.
- Rule: only the latest/template is selectable; any newer on-disk session must be recorded and checked in the handoff, or the gate fails `HANDOFF_STALE_LATEST_SESSION`.

### DEPENDENCIES

`numpy 2.5.5`, `pandas 3.1.2`, `scipy 1.18.1`, `pyarrow 26.0.1` (installed; already in `requirements.txt`), `requests`, `pytest`. EXECUTE must still `pip install -r requirements.txt` on a fresh runner (driver preflight enforces).

### SINGLE DURABLE HANDOFF / ARCHIVE

`AGENT_HANDOFF.md` at repo root is the sole active durable handoff; the gate reads this file alone. Archival copies under `handoff_archive/` are history (some marked `.superseded`/`.obsolete`). No other root `AGENT_HANDOFF_*.md` or root initial-task file is authoritative.

### REFRESH LOG (TIMESTAMPED)

- 2026-12-18T04:04:37Z — Handoff refreshed for next agentic work session. PREP complete through advance-27 (`session_20261217T230558Z`, item 8 `look3_execute_preflight_boundary_all_checks_match` LANDED); driver 57/57 true, staging 12/12 true, audit `all_checks_match=true`; prereg frozen `sha256 e7afd7b4...`; gate GREEN (`check_handoff_heavywork_gate.py` PASS; `fclr_campaign_gate.py --arm all` 19/19); root 499/500. Baseline grandfather expires `2026-12-21T00:00:00Z`; latest `230558Z` (advance-27, item 8 landed) keeps PREP valid through grandfather and until EXECUTE boundary `2027-01-08T00:00:00Z`. NEXT FOCUS CAMPAIGN: `FCLR-VOL-FWD-02-20261212T091813Z` EXECUTE look 2 — mandatory, armed, executes on/after `2027-01-08T00:00:00Z` (backfill to 1310/1310, driver preflight EXECUTE_READY, build-prereg phase EXECUTE, stage+run eval, recompute pins, adapted EXECUTE evidence audit + alias `all_checks_match=true`), then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding frozen sidecar sha256 `e7859748...`. Prioritization by repo name: Half 1 `FCLR-VOL-FWD-02` RANK-0 ACTIVE (repo name leads with "Funding-conditioned-volatility"); Half 2 liquidation risk and closed Half-1 sub-estimands closed/NEGATIVE, do not reopen. Bottlenecks removed (pyarrow A0, campaign gate 19/19, stale-prose gate FAIL); no idle/verify-only exit permitted — after `2027-01-08T00:00:00Z` every refresh must land the EXECUTE session or the gate fails closed.
- 2026-12-18T03:59:10Z — Handoff refreshed for next agentic work session. PREP complete through advance-27 (`session_20261217T230558Z`, item 8 `look3_execute_preflight_boundary_all_checks_match` LANDED); driver 57/57 true, staging 12/12 true, audit `all_checks_match=true`; prereg frozen `sha256 e7afd7b4...`; gate GREEN (`check_handoff_heavywork_gate.py` PASS; `fclr_campaign_gate.py --arm all` 19/19); root 499/500. Baseline grandfather expires `2026-12-21T00:00:00Z`; latest `230558Z` (advance-27, item 8 landed) keeps PREP valid through grandfather and until EXECUTE boundary `2027-01-08T00:00:00Z`. NEXT FOCUS CAMPAIGN: `FCLR-VOL-FWD-02-20261212T091813Z` EXECUTE look 2 — mandatory, armed, executes on/after `2027-01-08T00:00:00Z` (backfill to 1310/1310, driver preflight EXECUTE_READY, build-prereg phase EXECUTE, stage+run eval, recompute pins, adapted EXECUTE evidence audit + alias `all_checks_match=true`), then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding frozen sidecar sha256 `e7859748...`. Prioritization by repo name: Half 1 `FCLR-VOL-FWD-02` RANK-0 ACTIVE (repo name leads with "Funding-conditioned-volatility"); Half 2 liquidation risk and closed Half-1 sub-estimands closed/NEGATIVE, do not reopen. Bottlenecks removed (pyarrow A0, campaign gate 19/19, stale-prose gate FAIL); no idle/verify-only exit permitted — after `2027-01-08T00:00:00Z` every refresh must land the EXECUTE session or the gate fails closed.
- 2026-12-17T22:00:34Z — experiment_frontier.json refreshed; advance-26/item 7 landed; next_focus_campaign advanced to item 8; pyarrow A0 unblocked; campaign gate 19/19; frontier headline synced to AGENT_HANDOFF.md; no new heavy session; latest/template `session_20261217T181607Z`.
- 2026-12-18T04:06:34Z — Handoff refreshed for next agentic work session. PREP complete through advance-27 (`session_20261217T230558Z`, item 8 `look3_execute_preflight_boundary_all_checks_match` LANDED); driver 57/57 true, staging 12/12 true, audit `all_checks_match=true`; prereg frozen `sha256 e7afd7b4...`; gate GREEN (`check_handoff_heavywork_gate.py` PASS; `fclr_campaign_gate.py --arm all` 19/19); root 499/500. Baseline grandfather expires `2026-12-21T00:00:00Z`; latest `230558Z` (advance-27, item 8 landed) keeps PREP valid through grandfather and until EXECUTE boundary `2027-01-08T00:00:00Z`. NEXT FOCUS CAMPAIGN: `FCLR-VOL-FWD-02-20261212T091813Z` EXECUTE look 2 — mandatory, armed, executes on/after `2027-01-08T00:00:00Z` (backfill to 1310/1310, driver preflight EXECUTE_READY, build-prereg phase EXECUTE, stage+run eval, recompute pins, adapted EXECUTE evidence audit + alias `all_checks_match=true`), then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding frozen sidecar sha256 `e7859748...`. Prioritization by repo name: Half 1 `FCLR-VOL-FWD-02` RANK-0 ACTIVE (repo name leads with "Funding-conditioned-volatility"); Half 2 liquidation risk and closed Half-1 sub-estimands closed/NEGATIVE, do not reopen. Bottlenecks removed (pyarrow A0, campaign gate 19/19, stale-prose gate FAIL); no idle/verify-only exit permitted — after `2027-01-08T00:00:00Z` every refresh must land the EXECUTE session or the gate fails closed.
- 2026-12-18T04:50:07Z — Handoff refreshed for next agentic work session. No state change since 04:06:34Z refresh; gate remains GREEN (`check_handoff_heavywork_gate.py` PASS; `fclr_campaign_gate.py --arm all` 19/19); PREP complete through advance-27 (`session_20261217T230558Z`, item 8 LANDED); driver 57/57 true, staging 12/12 true, audit `all_checks_match=true`; prereg frozen `sha256 e7afd7b4...`; root 499/500. Baseline grandfather expires `2026-12-21T00:00:00Z` (anti-churn marker; latest `230558Z` keeps PREP valid through grandfather). NEXT FOCUS CAMPAIGN: `FCLR-VOL-FWD-02-20261212T091813Z` EXECUTE look 2 — mandatory, armed, executes in ONE fresh session on/after `2027-01-08T00:00:00Z`: 1) Backfill to 1310/1310 -> frontier complete=true (daily+funding) -> premium 0-flagged/425 over complete panel; 2) driver `--preflight` -> `EXECUTE_READY` at 2027-01-08T00:00:00Z (date gate enforced in source); 3) driver `--build-prereg --phase EXECUTE` (refuses unless frontier complete + premium complete-clear); 4) Stage eval -> Run eval -> Driver recompute_pins (post-eval) -> Stage+run recompute -> `all_checks_match=true`; 5) Adapted EXECUTE evidence audit + evidence_audit_ alias -> both `all_checks_match=true`; 6) Look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding frozen sidecar (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`); 7. Rewrite AGENT_HANDOFF.md LAST naming the new EXECUTE session as latest/template. Prioritization by repo name: Half 1 `FCLR-VOL-FWD-02` RANK-0 ACTIVE (repo name leads with "Funding-conditioned-volatility"); Half 2 liquidation risk and closed Half-1 sub-estimands BROAD-01/CORR-01/STRESS-01/JUMP-01 closed/NEGATIVE, do not reopen without new admissible source or data release. Bottlenecks already removed (pyarrow A0, campaign gate 19/19, stale-prose gate FAIL→GREEN); no idle/verify-only exit — after `2027-01-08T00:00:00Z` every refresh must land the EXECUTE session or the gate fails closed; before `2027-01-08` starting EXECUTE early is REFUSED by the date gate, so the correct action is to wait.
- 2026-12-18T04:52:54Z — Handoff refreshed for next agentic work session. No state change since 04:50:07Z refresh; gate remains GREEN (`check_handoff_heavywork_gate.py` PASS; `fclr_campaign_gate.py --arm all` 19/19); PREP complete through advance-27 (`session_20261217T230558Z`, item 8 LANDED); driver 57/57 true, staging 12/12 true, audit `all_checks_match=true`; prereg frozen `sha256 e7afd7b4...`; root 499/500. Baseline grandfather expires `2026-12-21T00:00:00Z`; latest `230558Z` keeps PREP valid through grandfather until EXECUTE boundary `2027-01-08T00:00:00Z`. NEXT FOCUS CAMPAIGN: `FCLR-VOL-FWD-02-20261212T091813Z` EXECUTE look 2 — mandatory, armed, executes in ONE fresh session on/after `2027-01-08T00:00:00Z` (backfill to 1310/1310, driver preflight EXECUTE_READY, build-prereg phase EXECUTE, stage+run eval, recompute pins, adapted EXECUTE evidence audit + alias `all_checks_match=true`), then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding frozen sidecar sha256 `e7859748...`. Prioritization by repo name: Half 1 `FCLR-VOL-FWD-02` RANK-0 ACTIVE; Half 2 liquidation risk and closed Half-1 sub-estimands closed/NEGATIVE. Bottlenecks removed (pyarrow A0, campaign gate 19/19, stale-prose gate FAIL→GREEN); no idle/verify-only exit — after `2027-01-08T00:00:00Z` every refresh must land the EXECUTE session or the gate fails closed.