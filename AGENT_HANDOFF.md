# AGENT HANDOFF — 2026-12-16T08:33:37Z

## Project Context
**Repository:** Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Focus:** Quantitative research on funding-rate-conditioned volatility forecasting and liquidation risk in perpetual futures markets (Hyperliquid, Binance, Bybit).

## Current Campaign State: FCLR-VOL-FWD-02
**Campaign ID:** FCLR-VOL-FWD-02-20261212T091813Z
**Latest Session:** session_20261215T204942Z (2026-12-15T20:50:51Z)

### Status: BLOCKED ON DATA COMPLETENESS
The forward cell panel for **2026-10-15 through 2027-01-07** is **incomplete**:
- **120 incomplete symbol-days** across 5 symbols: BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT
- **Missing data kinds:** `markPriceKlines`, `premiumIndexKlines`, `indexPriceKlines` for **December 2026 through January 2027**
- **Funding monthly complete:** False (monthly funding publishes later than daily cells; EXECUTE requires both)

### Staging Checks (ALL PASS)
All 18 staging checks in `fclr_volfwd_staging_check_20261215T204942Z.md` pass:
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

## Critical Blockers for Next Agent

### 1. DATA GAP — December 2026 / January 2027 Klines
The forward panel requires Binance klines for dates that **have not yet occurred** (as of 2026-12-16). This is a structural forward-looking campaign design constraint.

**Options for next agent:**
- **Wait for data publication** (not actionable in current session)
- **Switch to downloads route** (`--downloads` flag on `prepare_volfwd_session.py`) to fetch remainder cells as they publish
- **Declare a zero-download deliverable** (`--deliverable-check` + implementation) per AGENT_HANDOFF.md Section 2C

### 2. SCRIPT REGISTRY DRIFT (RESOLVED)
Fixed `prepare_volfwd_session.py` missing from:
- `tests/test_tracka_hardening_117.py::SCRIPT_REGISTRY` ✅
- `research_state/tracka_script_scope_registry.json` ✅
- Both hardening tests 117 and 118 now pass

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

## Immediate Next Actions (Priority Order)

### P0: Advance FCLR-VOL-FWD-02 PREP Session
```bash
# Option A: Downloads route (if new cells published)
python3 scripts/prepare_volfwd_session.py --utc <NEW_UTC> --downloads \
  --downloads-description "remainder cells published since template probe"

# Option B: Zero-download deliverable (Section 2C item)
python3 scripts/prepare_volfwd_session.py --utc <NEW_UTC> \
  --deliverable-check cli_staged_recompute_runs_all_checks_match_complete_panel \
  --deliverable-description "complete-panel staged-recompute execution rehearsal"
```

**Then (manual, required):**
1. Run backfill → frontier → premium → driver self-test → staging self-test → driver `--build-prereg --phase PREP`
2. For zero-download: LAND the declared check implementation in copied driver/staging `.py` BEFORE self-tests
3. Rewrite AGENT_HANDOFF.md LAST, then pass `scripts/check_handoff_heavywork_gate.py`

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
1. `research_state/session_20261215T204942Z/fclr_volfwd_frontier_recompute_20261215T204942Z.md` — data gaps
2. `research_state/session_20261215T204942Z/fclr_volfwd_staging_check_20261215T204942Z.md` — staging status
3. `scripts/prepare_volfwd_session.py` — session advance helper (stdlib, deterministic)
4. `AGENT_HANDOFF.md` Section 2A/2C — route declaration rules

## Anti-Churn Rules (Enforced by Tests)
- Every script in `scripts/*.py` MUST be in `tracka_script_scope_registry.json` and `test_tracka_hardening_117.SCRIPT_REGISTRY`
- No hand-editing of copied audit trigger/prose — use `prepare_volfwd_session.py` flags
- Deliverable check name must NOT already exist in template (anti-redo)
- `--downloads` and deliverable flags are mutually exclusive (declare route up front)

## Escalation
If data gap cannot be resolved (future dates), consider:
- Campaign scope reduction to completed windows only
- Structural closure via `fclr_final_structural_closure.py`
- Negative results preservation per `research_state/negative_results_report.md`

---
**Generated:** 2026-12-16T08:33:37Z | **Session:** handoff_initiative_20261216T083337Z
**Next agent must:** Execute heavy work (P0), rewrite this handoff LAST, pass heavywork gate.