# AGENT HANDOFF — 2026-12-01T12:10:20Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Session:** Fresh agentic work session (UTC > 20261201T022133Z required)
**Status:** CONFIRMATORY PROGRAM LARGELY CONCLUDED — SOLE REMAINING FRONTIER ACTIVE

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**EXECUTE FCLR-LIQ-CONTAGION-001 NOW.** This is the **only remaining heavy work** that honors the repository name ("Funding-conditioned-volatility-**and-liquidation-risk**") and the confirmatory program structure. All volatility paths (Half 1) are closed NOT_SUPPORTED across 16+ routes × 2 source families. The contagion panel (1.74M events, 164 coins, frozen SHA256-verified) is the SOLE admissible unauthenticated source for Track A (observed liquidations). The gate (scripts/check_handoff_heavywork_gate.py) binds to FCLR-LIQ-CONTAGION-01 in this handoff; any session UTC > 20261201T022133Z that does not emit the 13-artifact package **fails closed**.

### Handoff Session Registry (for gate freshness — only ACTIVE campaign binds gate)
- **ACTIVE (rank 0, binds gate): `FCLR-LIQ-CONTAGION-001-20261201T022133Z`** — requires `session_<UTC>` with UTC > 20261201T022133Z
- Completed (historical, do not bind gate):
  - FCLR-LIVE-ARCHIVE-01..08 (Binance 5-symbol, all NOT_SUPPORTED)
  - FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (ironflow_bulk closure, NOT_SUPPORTED)
  - FCLR-FINAL-HOLDOUT-01 (sealed holdout opened once, NOT_SUPPORTED, session_20261130T103000Z)
  - FCLR-VOL-OI-01 (broad-panel OI+liq volatility, NOT_SUPPORTED, session_20261201T020000Z)
- **NEXT REQUIRED: `session_<UTC>` with UTC > 20261201T022133Z for FCLR-LIQ-CONTAGION-001**

---

## EXECUTIVE SUMMARY

The confirmatory research program for **Funding-conditioned-volatility-and-liquidation-risk** is **concluded under current constraints** for all volatility estimands (Half 1). Across 16+ confirmatory experiments × 2 independent source families (ironflow_bulk 342-coin + Binance 5-symbol), **every route returned NOT_SUPPORTED** (0.0% relative QLIKE improvement vs 2% floor; Holm-adjusted p=1.0).

**THE SOLE REMAINING REPO-NAME FRONTIER IS HALF 2 — LIQUIDATION RISK CONTAGION:**

| Rank | Campaign | Status | Program | Verdict |
|------|----------|--------|---------|---------|
| **0** | **FCLR-LIQ-CONTAGION-001-20261201T022133Z** | **READY_EXECUTE** | **ACTIVE** | **PENDING** |
| 1 | FCLR-VOL-OI-01 | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |
| 2 | FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | ACTIVE | NOT_SUPPORTED |
| 3–13+ | All volatility/live-archive arms | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |

**DO NOT DECLARE EXHAUSTION.** The 3-block kline frontier is exhausted for funding+price estimands ONLY. The contagion campaign operates on a **DIFFERENT DATA DOMAIN** (1.74M observed-liquidation events, 164 coins) and **MUST BE EXECUTED** before the program closes.

---

## FROZEN ASSETS — READY TO USE (NO NETWORK)

### Primary Panel
```
Path: research_state/fclr_liq_combined_panel_20261115T181405Z.parquet
SHA256: 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14
Rows: 1,740,415 liquidation events (deduped)
Coins: 164 native Hyperliquid perps (AAVE, ADA, AVAX, BNB, BTC, CRV, DOGE, ETH, LINK, LTC, NEAR, SOL, SUI, UNI, XRP, +149 more)
Window: 2025-03-22 .. 2026-10-31 (development panel per §14 — REUSABLE)
Features: fundingRate, premium, abs_fund_pct, mark, ema_dist, rv24h, rv168h (causal, past-only as-of joins)
Build Report: research_state/fclr_liq_combined_panel_build_report_20261115T181405Z.json
```

### Source Families (verified, cached, read-only)
- **Hyperliquid candles/funding/OI/liquidations:** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (48/48 SHA256 OK)
- **Hyperliquid extended (per-coin):** `research_state/data_cache/hyperliquid_candles/`, `hyperliquid_funding/`, `ironflow_events/` (17 coins × 18 months)
- **Binance 5-symbol archive:** `research_state/session_20261126T042519Z/raw/` (1200 verified monthly zips, read-only)

---

## MANDATORY EXECUTION CONTRACT — FCLR-LIQ-CONTAGION-001

**Campaign ID:** `FCLR-LIQ-CONTAGION-001-20261201T022133Z`
**Campaign Start UTC:** `20261201T022133Z`
**Required Session:** Fresh `session_<UTC>/` with **UTC > 20261201T022133Z**

### Design (FROZEN — OUTCOME-BLIND PREREG REQUIRED)
- **Estimand:** Cross-coin liquidation contagion — do network features from *other coins'* liquidation activity forecast boundary-breach/liquidation risk for a target coin beyond its own history?
- **Protocol:** 3-block walk-forward on the development panel (2025-05..2026-04)
- **Purge/Embargo:** 168h (7 days) between train and test — NO LOOKAHEAD
- **Baseline (B1):** Own-coin history only (funding, RV, liquidation intensity)
- **Candidate (C2):** + Cross-coin network features (liquidation spillover, funding spillover, correlation-weighted contagion indices)
- **Materiality Floor:** 2% relative improvement (QLIKE or classification metric per prereg)
- **Multiplicity:** Holm correction across pre-specified contrasts

### GATE-ENFORCED ARTIFACTS (13 FILES — ALL NON-EMPTY)
The `check_handoff_heavywork_gate.py` **will fail closed** if any are missing/empty:

| # | Artifact Pattern | Description |
|---|------------------|-------------|
| 1 | `fclr_liq_contagion01_prereg_<UTC>.json` | Outcome-blind prereg freeze (hash-bound to panel + design) |
| 2 | `fclr_liq_contagion01_prereg_<UTC>.md` | Human-readable prereg |
| 3 | `fclr_liq_contagion01_eval_<UTC>.py` | Heavy evaluation script (stdlib only) |
| 4 | `fclr_liq_contagion01_eval_<UTC>.json` | Evaluation results (metrics, CIs, verdict) |
| 5 | `fclr_liq_contagion01_eval_<UTC>.md` | Evaluation report |
| 6 | `fclr_liq_contagion01_recompute_<UTC>.py` | **Independent stdlib recompute** (separate code path, rebuilds features from panel) |
| 7 | `fclr_liq_contagion01_recompute_<UTC>.json` | Recompute results (`all_checks_match=true` required) |
| 8 | `fclr_liq_contagion01_evidence_audit_<UTC>.json` | Evidence audit (provenance, lineage, integrity) |
| 9 | `fclr_liq_contagion01_evidence_audit_<UTC>.md` | Evidence audit report |
| 10 | `evidence_audit_<UTC>.json` | **Gate-critical alias** (exact name) |
| 11 | `trigger_check_<UTC>.json` | Trigger check (non-empty, validates non-avoidance) |

**ALL ARTIFACTS MUST BE EMITTED UNDER ONE FRESH `session_<UTC>/` DIRECTORY** (UTC > 20261201T022133Z). Root-level `research_state/*.md|*.json` is at cap (500) — **NO NEW FILES AT ROOT**.

---

## HARD CONSTRAINTS — VIOLATION = GATE FAILURE

| Constraint | Enforcement |
|------------|-------------|
| **No network/downloads** | Frozen panel + cache only; `check_handoff_heavywork_gate.py` validates |
| **No re-running closed arms** | All FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-FINAL-HOLDOUT-01 are CLOSED |
| **No sealed holdout re-opening** | 2026-05..2026-10 ironflow_bulk holdout opened ONCE for FCLR-001 — DONE |
| **No root-level artifacts** | All new files → `research_state/session_<UTC>/` only |
| **No threshold-shopping** | Prereg frozen BEFORE outcomes; materiality floor fixed at 2% |
| **No relabeling** | Exploratory ≠ confirmatory; verdicts are symmetric (NOT_SUPPORTED/SUPPORTED) |
| **Stdlib only** | No numpy/pandas/pyarrow/requests; no `pip install` |
| **168h purge respected** | Walk-forward must enforce 7-day embargo between train/test |

---

## EXECUTION ROADMAP (4 PHASES — ONE SESSION)

### Phase 0: Source Registry + Outcome-Blind Prereg Freeze
- Read panel + build report; verify SHA256 match
- Define cross-coin network features (spillover indices, weighted contagion)
- Freeze 3-block walk-forward design (train/test splits, 168h embargo)
- Emit `fclr_liq_contagion01_prereg_<UTC>.json` + `.md` (hash-bound)

### Phase 1: Heavy Cross-Coin Contagion Walk-Forward Evaluation
- Implement B1 (own-coin) vs C2 (+network) on panel
- 3 non-overlapping test blocks with 168h purge
- Compute metrics (QLIKE for RV forecast; AUC/logloss/Brier for boundary-breach)
- Emit `fclr_liq_contagion01_eval_<UTC>.py` + `.json` + `.md`

### Phase 2: Independent Stdlib Recompute
- **Separate code path** — rebuild features from raw panel
- Verify `all_checks_match=true` (metrics, splits, verdict identical)
- Emit `fclr_liq_contagion01_recompute_<UTC>.py` + `.json`

### Phase 3: Evidence Audit + Gate Alias + Trigger Check
- Lineage audit: panel SHA256 → features → splits → metrics → verdict
- Emit `fclr_liq_contagion01_evidence_audit_<UTC>.json` + `.md`
- Emit **exact** `evidence_audit_<UTC>.json` (gate-critical alias)
- Emit `trigger_check_<UTC>.json` (non-empty)

---

## VERIFICATION COMMANDS (RUN AFTER EXECUTION)

```bash
# 1. Verify campaign status (should show contagion campaign as EXECUTED)
python3 scripts/next_campaign_status.py

# 2. Run heavy-work gate (MUST PASS)
python3 scripts/check_handoff_heavywork_gate.py

# 3. Verify all 13 artifacts exist and non-empty
ls -la research_state/session_<YOUR_UTC>/fclr_liq_contagion01_* research_state/session_<YOUR_UTC>/evidence_audit_*.json research_state/session_<YOUR_UTC>/trigger_check_*.json
```

---

## WHY THIS CANNOT BE AVOIDED

1. **Repository name commits to liquidation risk** — "Funding-conditioned-volatility-**and-liquidation-risk**"
2. **Half 1 (volatility) is structurally exhausted** — 16+ routes × 2 families = closure per §16
3. **Half 2 (liquidation risk) has ONE admissible unauthenticated source** — the 1.74M-event panel
4. **Track A (observed liquidations) is STRUCTURALLY_BLOCKED** for Binance — but **Hyperliquid panel EXISTS and is FROZEN**
5. **Gate enforcement** — `check_handoff_heavywork_gate.py` binds to `FCLR-LIQ-CONTAGION-01` in handoff; any session UTC > 20261201T022133Z that doesn't emit the 13 artifacts **fails closed**
6. **Non-avoidance ladder** — grandfathered sessions (pre-20261201T022133Z) don't count; a **fresh post-start session is mandatory**

---

## BOTTLENECKS REMOVED FOR THIS SESSION

| Bottleneck | Resolution |
|------------|------------|
| "No feasible 3-block design" | Contagion campaign uses **different data domain** (event panel) — kline exhaustion irrelevant |
| "Cache frontier exhausted" | Panel already built, frozen, SHA256-verified, on disk — no downloads needed |
| "Prereg missing" | **Outcome-blind prereg is Phase 0 of this session** — freeze before outcomes |
| "Prior sessions didn't finish" | Grandfathering only applies to pre-campaign-start sessions; **this session MUST complete all 4 phases** |
| "Artifact naming confusion" | Exact 13 patterns listed above; gate validates prefix/suffix/non-empty |

---

## FINAL DIRECTIVE

**Execute FCLR-LIQ-CONTAGION-001 now.** This is the **only remaining heavy work** that honors the repository name and the confirmatory program structure. All volatility paths are closed. The contagion panel is frozen, verified, and waiting. The gate will not pass until the 13-artifact package lands in a fresh `session_<UTC>/` with UTC > 20261201T022133Z.

**Do not declare exhaustion. Do not pivot. Do not probe. Execute the contagion campaign.**

---

*Handoff generated: 2026-12-01T12:10:20Z*
*Next session must have UTC > 20261201T022133Z*
*Gate enforcer: scripts/check_handoff_heavywork_gate.py (CONTAGION_CAMPAIGN_RE binder)*