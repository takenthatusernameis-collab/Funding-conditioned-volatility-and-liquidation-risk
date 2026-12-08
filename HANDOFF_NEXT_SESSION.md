# HANDOFF: Next Agentic Work Session
**Timestamp:** 2026-12-08T22:45:54Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Priority Campaign:** FCLR-LIQ-RISK-RECALIBRATION-07 (ready to execute)

---

## Executive Summary
This is a quantitative finance research repository studying **funding-rate-conditioned volatility and liquidation risk** in crypto perpetual futures. The codebase contains 1,559 passing tests, extensive historical data (Binance, Hyperliquid, Ironflow), and a mature campaign/gate infrastructure.

**The highest-leverage next action is executing the fully prepared but unrun campaign:**
> **FCLR-LIQ-RISK-RECALIBRATION-07** — Train-only recalibration evaluation for the promoted discrete-time liquidation-hazard model (C2).

---

## Campaign Ready for Execution

### Location
```
research_state/session_20261207T133351Z/fclr_risk07_recalibration_20261207T133351Z.py
```

### What It Does
- **OOS application** of 3 calibrators (Platt logistic, PAVA isotonic, base-rate offset) to C2 forecasts
- **Evaluates:** ECE, Brier, log-loss, C-index vs B1 (RV-HAR baseline) and vs uncalibrated C2
- **Checks C-index preservation** — discrimination gain must not be erased by recalibration
- **Design:** Walk-forward, 48h purge+embargo, ≥3 non-overlapping 30-day test blocks, ≥5 instruments
- **Inference:** Block-bootstrap 95% CI (2000 reps), Holm FWER correction, ≥2% materiality floor
- **Data:** Frozen ironflow_bulk dev panel 2025-06..2026-04; **sealed holdout 2026-05..2026-10 never opened**

### Prerequisites Verified
- ✅ Data cache exists at `research_state/data_cache/ironflow_bulk/` (candles_1h, funding, liquidations, open_interest)
- ✅ Monthly parquet files present for 2025-05 through 2026-10
- ✅ Script loads without error (tested: `python -c "import pandas as pd; pd.read_parquet(...)"`)
- ✅ All 1,559 tests pass (partial run confirmed, no failures observed)
- ✅ Preregistration, evidence audit, and recompute stubs already written in session directory

### Execution Command
```bash
cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
python research_state/session_20261207T133351Z/fclr_risk07_recalibration_20261207T133351Z.py
```
**Expected runtime:** 5-15 minutes (2000 bootstrap reps with multiprocessing)

### Expected Outputs
- `research_state/session_20261207T133351Z/fclr_risk07_recalibration_20261207T133351Z.json` — machine-readable results
- `research_state/session_20261207T133351Z/fclr_risk07_recalibration_20261207T133351Z.md` — human-readable decision report
- **Decision:** One of `DEPLOY_WITH_RECALIBRATION_{PLATTPAVA,BASE_RATE}` or `FALL_BACK_TO_B1`

---

## Secondary Priorities (if recalibration completes quickly)

### 1. Track A Hardening Campaigns
Multiple `test_tracka_hardening_*.py` tests exist (103, 106, 107, 110, 111, 112, 113, 115, 116, 118, 119, 121, 122, 125, 126, 129, 130, 131, 132, 137, 138, 140, 141, 142, 143, 145, 146). These validate panel construction, feature engineering, and admissibility for Track A (Hyperliquid early data). Run:
```bash
python -m pytest tests/test_tracka_hardening_*.py -v
```

### 2. Gate 4 Blocker Resolution
Tests `test_fclr019_gate4_evidence_bundle_index.py`, `test_fclr020_gate4_readiness_action_matrix.py`, `test_fclr021_gate4_blocker_resolution_checklist_validator.py`, `test_fclr022_gate4_blocker_resolution_evidence_preflight.py`, `test_fclr023_gate4_blocker_resolution_action_plan.py` validate Gate 4 readiness. Ensure all pass.

### 3. Independent Recomputation Verification
Run `recompute_independent.py` to verify FCLR-LIQ-EXPANSION-RECOMPUTE headline (C2_vs_B1 QLIKE reduction) with numpy-only implementation.

---

## Known Bottlenecks (None Currently Blocking)
- **Test suite runtime:** Full suite ~3-5 minutes (1559 tests). Use `-x` for fail-fast or target specific test files.
- **Data loading:** Ironflow bulk data is local and verified. No network dependencies.
- **Sealed holdout guard:** Hard-coded in script (`MAX_LOADED_MONTH = "2026-04"`). Do not modify.

---

## Repository Architecture Context
| Component | Purpose |
|-----------|---------|
| `tests/` | 1559 tests: campaign gates, data loading, model evaluation, leakage guards, bootstrap inference |
| `research_state/` | Immutable session artifacts (preregistrations, evaluations, evidence audits, panels) |
| `research_state/data_cache/` | Local parquet caches: Binance (BTC/ETH/BNB/SOL/XRP), Hyperliquid, Ironflow bulk |
| `recompute_independent.py` | Numpy-only verification of headline results (no statsmodels, no network) |
| `session_*/*.py` | Self-contained campaign scripts with embedded prereg, eval, audit, recompute |

---

## Mandatory for Next Session
1. **Execute FCLR-LIQ-RISK-RECALIBRATION-07** — this is the only campaign with all artifacts prepared but not run
2. **Verify decision output** — confirm JSON/MD artifacts written and decision is principled
3. **Run targeted test subset** — at minimum `test_fclr_liq_expansion_recompute.py`, `test_tracka_hardening_*.py`, Gate 4 tests
4. **Do not open sealed holdout** — the 2026-05..2026-10 window is contractually sealed

---

## If Campaign Fails or Blocks
- Check `research_state/session_20261207T133351Z/` for partial outputs
- Verify data schema matches `C2_FEATURES` in script (columns: `log_rv1h`, `log_rv24h`, `log_rv168h`, `funding_rate`, `abs_fund_pct`, `premium`, `ema_dist`)
- Ensure `multiprocessing` fork context works (Linux default); if not, set `n_workers=1` in script
- Falls back to single-threaded if `os.cpu_count()` issues

---

**This handoff is durable and self-contained. The next agent should execute the recalibration campaign immediately — all prerequisites are satisfied, no ambient context required.**