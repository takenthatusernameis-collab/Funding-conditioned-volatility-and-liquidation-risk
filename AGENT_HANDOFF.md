# AGENT HANDOFF — 2026-12-16T08:50:16Z

## Project Context
**Repository:** Funding-conditioned-volatility-and-liquidation-risk (FCLR) — lead pillar: funding-conditioned volatility.
**Focus:** Quantitative research on funding-rate-conditioned volatility forecasting and liquidation risk in perpetual futures markets (Hyperliquid, Binance, Bybit).

## Current Campaign State: FCLR-VOL-FWD-02
**Campaign ID:** FCLR-VOL-FWD-02-20261212T091813Z
**Latest Session:** session_20261216T073541Z (2026-12-16T07:35:41Z) — PREP advance-23 (baseline session, driver 44 checks + staging 12 checks, all green)

### Status: BLOCKED ON DATA COMPLETENESS (STRUCTURAL — future dates)
The forward cell panel for **2026-10-15 through 2027-01-07** is **incomplete**:
- **120 incomplete symbol-days** across 5 symbols: BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT
- **Missing data kinds:** `markPriceKlines`, `premiumIndexKlines`, `indexPriceKlines` for **December 2026 through January 2027** — these dates are **in the future** as of 2026-12-16; Binance Vision returns HTTP 404 (verified in backfill manifest: `downloaded_verified=0`, `failed_or_unverified=365`, all Dec/Jan cells FAILED/404)
- **Funding monthly complete:** False (2026-12 funding publishes later than daily cells; EXECUTE requires both)
- `panel_and_funding_complete: false`; `daily_panel_complete: false`; `funding_monthly_complete: false`

**This is a structural forward-looking campaign design constraint, not an engineering bug.** No download route can land cells that do not yet exist. Waiting is the only way to close the gap; idling is not.

### Staging Checks (ALL PASS)
All 18 staging checks in `fclr_volfwd_staging_check_20261216T073541Z.md` pass:
- Staged eval/recompute compile and pins match
- Unstaged eval fails closed / writes no JSON
- Prereg SHA asserts precede panel load
- CLI stage eval/recompute inplace matches pins
- Look-3 staging placeholders fail closed / refuse before 2027-02-08 boundary

### Execute Order (from staging check)
```
freeze EXECUTE prereg → stage eval (helper) → run eval → stage recompute
  with INVALID_EVAL_SHA=eval-json sha256 and EVAL_PY_SHA=staged-eval-py sha256
  → run recompute (all_checks_match=true)
```

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Next session:** PREP-advance-24 (zero-download deliverable route), session stamp after `20261216T073541Z`.

**Bottleneck removed:** The Dec 2026 / Jan 2027 kline gap is structural (future dates, HTTP 404). The `--downloads` route cannot land what does not exist, so the session must NOT wait or refresh-and-stop. Instead, advance heavy work on the **zero-download deliverable route (Section 2C)**: land one new section-2C check in the copied driver/staging `.py`, run the full self-test sequence, freeze the prereg, and keep the campaign moving. The repo name's lead pillar (funding-conditioned volatility) is advanced by this PREP work even while the forward test window matures.

**Precise next command (P0):**
```bash
python3 scripts/prepare_volfwd_session.py --utc <NEW_UTC> \
  --deliverable-check premium_check_cell_sha_bound \
  --deliverable-description "premium cell sha256 bound to on-disk Binance Vision cache files with upstream URL provenance (PREP-advance-24 zero-download section-2C item)"
```

**Then (mandatory, in order):**
1. Run backfill → frontier → premium → driver `--self-test` → staging `--self-test` → driver `--build-prereg --phase PREP`
2. **LAND the declared check implementation** in the copied driver/staging `.py` BEFORE its self-test (the helper rewires audit references only; it invents no rehearsal code). Anti-churn from advance-23 onward requires either `downloaded_verified > 0` (impossible here — 0 cells) **or** a new tested deliverable. `cli_staged_recompute_runs_all_checks_match_complete_panel` is already in the advance-23 baseline (driver 44 checks), so it CANNOT be reused as advance-24's deliverable — use a new check name. This session must choose the deliverable.
3. Rewrite `AGENT_HANDOFF.md` LAST (this file), including this INITIAL TASK MESSAGE updated for the session after next.
4. Run `python3 scripts/check_handoff_heavywork_gate.py` — must PASS.

**Do NOT:** wait for December/January publication, re-probe the same 404 endpoints, refresh-only the handoff prose, or run a trigger-check-only session. Those are verify-and-stop escape hatches the heavywork gate closes.

---

## Critical Blockers for Next Agent

### 1. DATA GAP — December 2026 / January 2027 Klines (STRUCTURAL)
The forward panel requires Binance klines for dates that **have not yet occurred** (as of 2026-12-16). `downloaded_verified=0`; all Dec/Jan cells return HTTP 404.

**VOL_FWD_GRANDFATHER_EXPIRES_20270208T000000Z** — PREP phase remains active until the look-3 execute gate date (2027-02-08). After that, EXECUTE-phase artifacts (eval/recompute outcome JSONs) are required. Do not backdate this marker to extend PREP past a post-expiry session.

**Resolution path (do not wait):**
- **Zero-download deliverable (Section 2C):** advance PREP with a new landed check; EXECUTE re-verifies `complete=true` once the data publishes (execute gate date is 2027-02-08 per look-3 boundary).
- Do NOT use `--downloads` this session — it would fail anti-churn by construction (zero cells land).

### 2. SCRIPT REGISTRY DRIFT (RESOLVED)
`prepare_volfwd_session.py` is present in `tests/test_tracka_hardening_117.py::SCRIPT_REGISTRY` and `research_state/tracka_script_scope_registry.json`; both hardening tests 117 and 118 pass.

---

## Repository Architecture

### Three Research Tracks
- **Track A:** Hyperliquid observed-liquidation gate (guarded, pre-registered, sealed)
- **Track B:** Modeled boundary-breach labels (synthetic, explicitly ≠ observed)
- **Track C:** Sealed volatility/forecast/robustness (this campaign lives here)

### Key Directories
```
src/                    # Core library (volatility, models, features, ingest, eval, analysis)
scripts/               # 200+ campaign scripts (auto-registered in tracka_script_scope_registry.json)
tests/                 # 200+ hardening/audit/campaign-gate tests
research_state/        # Immutable session artifacts (session_<UTC>/)
data_cache/            # Local Binance/Hyperliquid/Bybit caches
```

### Gated Workflow (non-negotiable)
1. **Pre-registration** → frozen PREREG before any outcome inspection
2. **Staging** → helper scripts rewrite driver/audit with pinned look-3 bindings
3. **Eval** → READY-only canonical mutation; blocked refuses
4. **Recompute** → independent verification with pinned eval SHA
5. **Audit** → evidence bundle index, blocker resolution, readiness matrix

---

## Immediate Next Actions (Priority Order)

### P0: Advance FCLR-VOL-FWD-02 PREP Session (zero-download deliverable)
```bash
python3 scripts/prepare_volfwd_session.py --utc <NEW_UTC> \
  --deliverable-check premium_check_cell_sha_bound \
  --deliverable-description "premium cell sha256 bound to on-disk Binance Vision cache files with upstream URL provenance (PREP-advance-24 zero-download section-2C item)"
```
1. Run backfill -> frontier -> premium -> driver `--self-test` -> staging `--self-test` -> driver `--build-prereg --phase PREP`
2. Land the `premium_check_cell_sha_bound` implementation in the copied driver `.py` BEFORE its self-test (the helper only rewired the audit references; it invents no rehearsal code). `cli_staged_recompute_runs_all_checks_match_complete_panel` is already in the advance-23 baseline — it cannot be reused as advance-24's deliverable.
3. Rewrite `AGENT_HANDOFF.md` LAST, then pass `scripts/check_handoff_heavywork_gate.py`

### P1: Verify Heavy Work Gate
```bash
python3 scripts/check_handoff_heavywork_gate.py
```
Must pass: durable handoff has markers, heavy session bundle has Phase-B/C artifacts, root md+json count under churn cap.

### P2: Campaign Resume / Scope Registry Drift Check
```bash
python3 scripts/check_tracka_scope_registry_drift.py
python3 scripts/campaign_resume.py --status
```

---

## Test Commands
```bash
# Fast gate tests (should all pass)
python3 -m pytest tests/test_tracka_hardening_117.py tests/test_tracka_hardening_118.py -v

# Campaign gates
python3 -m pytest tests/test_fclr_campaign_gate.py tests/test_active_campaign_gate.py -v

# Vol-forward specific
python3 -m pytest tests/test_fclr_fwd_vol_2025_disjoint_reconcile.py -v
```

## Key Files to Read for Context
1. `research_state/session_20261216T073541Z/fclr_volfwd_frontier_recompute_20261216T073541Z.md` — data gaps (120 incomplete symbol-days, all future)
2. `research_state/session_20261216T073541Z/fclr_volfwd_staging_check_20261216T073541Z.md` — staging status (18/18 pass)
3. `research_state/session_20261216T073541Z/fclr_volfwd_backfill_manifest_20261216T073541Z.json` — `downloaded_verified=0`, all Dec/Jan 404
4. `scripts/prepare_volfwd_session.py` — session advance helper (stdlib, deterministic)
5. `AGENT_HANDOFF.md` Section 2A/2C — route declaration rules

## Anti-Churn Rules (Enforced by Tests)
- Every script in `scripts/*.py` MUST be in `tracka_script_scope_registry.json` and `test_tracka_hardening_117.SCRIPT_REGISTRY`
- No hand-editing of copied audit trigger/prose — use `prepare_volfwd_session.py` flags
- Deliverable check name must NOT already exist in template (anti-redo)
- `--downloads` and deliverable flags are mutually exclusive (declare route up front)
- From advance-23 (session_20261216T073541Z) onward: a PREP session must show `downloaded_verified > 0` OR a new tested deliverable. `downloaded_verified=0` here, so a new deliverable is mandatory.

## Escalation
If data gap cannot be resolved (future dates), consider:
- Campaign scope reduction to completed windows only
- Structural closure via `fclr_final_structural_closure.py`
- Negative results preservation per `research_state/negative_results_report.md`

---
**Generated:** 2026-12-16T08:50:16Z | **Session:** handoff_initiative_20261216T085016Z
**Next agent must:** Execute heavy work (P0 zero-download PREP-advance-24), rewrite this handoff LAST, pass heavywork gate.
