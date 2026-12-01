# AGENT HANDOFF — 2026-12-01T12:06:58Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**EXECUTE FCLR-LIQ-CONTAGION-001 — THE SOLE REMAINING REPO-NAME FRONTIER**

The repository name leads with "Funding-conditioned-volatility-and-liquidation-risk". Half 1 (funding-conditioned volatility) is EXHAUSTED: 16+ confirmatory routes × 2 source families (ironflow_bulk/Hyperliquid + Binance public archive) all returned NOT_SUPPORTED. Half 2 (liquidation risk) has one remaining frontier: **cross-coin liquidation contagion on the 1.74M observed-liquidation event panel** (FCLR-LIQ-CONTAGION-001).

### CURRENT STATE (machine-verified by `scripts/next_campaign_status.py` and `scripts/check_handoff_heavywork_gate.py`)

| Metric | Value |
|--------|-------|
| Rank-0 Campaign | FCLR-LIQ-CONTAGION-001-20261201T022133Z |
| Campaign Status | READY_EXECUTE / ACTIVE |
| Data Domain | 1.74M observed-liquidation events, 164 coins, 2025-05..2026-04 development panel (reusable per §14) |
| Frozen Panel | `research_state/fclr_liq_combined_panel_20261115T181405Z.parquet` |
| Build Report | `research_state/fclr_liq_combined_panel_build_report_20261115T181405Z.json` |
| Binance 5-symbol frontier | EXHAUSTED (no feasible 3-block design) |
| Hyperliquid bulk frontier | EXHAUSTED (no untouched region ≥127 days) |
| Hyperliquid extended frontier | EXHAUSTED (no untouched region ≥127 days) |
| Contagion campaign executed? | **NO** (active_heavy_work = true) |

### MANDATORY DELIVERABLES — 13 ARTIFACTS UNDER ONE FRESH `session_<UTC>/`

The handoff gate (`scripts/check_handoff_heavywork_gate.py`) **FAILS CLOSED** unless the next session produces ALL of the following under a single `research_state/session_<UTC>/` directory with **UTC > 20261201T022133Z**:

| # | Artifact Prefix | Required Suffixes | Description |
|---|-----------------|-------------------|-------------|
| 1 | `fclr_liq_contagion01_prereg_` | `.json`, `.md` | Outcome-blind prereg FREEZE before any outcome computed |
| 2 | `fclr_liq_contagion01_eval_` | `.py`, `.json`, `.md` | Heavy contagion evaluation triad (hourly aggregation, 15×15 lead-lag matrix, 210-pair Granger causality, 1000+ permutations, funding-conditioned splits, temporal stability) |
| 3 | `fclr_liq_contagion01_recompute_` | `.py`, `.json` | Independent stdlib recompute (separate code path) |
| 4 | `fclr_liq_contagion01_evidence_audit_` | `.json`, `.md` | Contagion evidence audit |
| 5 | `evidence_audit_` | `.json` | Gate-critical evidence_audit_ alias (exact filename) |
| 6 | `trigger_check_` | `.json` | Non-empty trigger check |

**Total: 13 files. Zero-byte placeholders FAIL CLOSED.**

### PROTOCOL (non-negotiable)

1. **Source Registry**: Record the frozen panel provenance (panel path, build report, sha256, coin list, date range) in the prereg.
2. **Prereg Freeze**: Write `fclr_liq_contagion01_prereg_<UTC>.json/.md` with `frozen_before_outcomes: true`, `pre_registered_before_outcomes: true`. Hash-bind to the source registry. Design: 3-block walk-forward with 168h purge/embargo, testing whether cross-coin liquidation network features forecast boundary-breach/liquidation risk beyond own-coin history.
3. **Heavy Evaluation**: Implement the full contagion evaluation in `fclr_liq_contagion01_eval_<UTC>.py` producing `.json` (metrics, verdict) and `.md` (narrative). Stdlib only (no numpy/pandas/pyarrow/requests; no pip install).
4. **Independent Recompute**: Separate script `fclr_liq_contagion01_recompute_<UTC>.py` that rebuilds from the frozen panel and reproduces the evaluation. Output `.json` with `all_checks_match: true`.
5. **Evidence Audit**: `fclr_liq_contagion01_evidence_audit_<UTC>.json/.md` + gate alias `evidence_audit_<UTC>.json`.
6. **Trigger Check**: `trigger_check_<UTC>.json` (non-empty).
7. **All artifacts under `research_state/session_<UTC>/`** where `<UTC>` > 20261201T022133Z. **NO root-level research_state files** (root *.md|*.json at cap 500).

### HARD CONSTRAINTS (violation = gate failure)

- ❌ Do NOT re-run any closed volatility arm (all FCLR-VOL-* NOT_SUPPORTED)
- ❌ Do NOT re-open sealed holdouts (2026-05..2026-10 ironflow_bulk holdout stays sealed)
- ❌ Do NOT add root-level research_state files (root *.md|*.json at cap 500)
- ❌ Do NOT threshold-shop after outcomes
- ❌ Do NOT relabel exploratory as confirmatory
- ❌ Do NOT use network, external data, or pip install
- ❌ Do NOT produce zero-byte placeholders
- ❌ Do NOT skip the independent stdlib recompute
- ❌ Do NOT skip the gate-critical evidence_audit_ alias

### VERIFICATION

Before declaring completion, run:
```bash
python3 scripts/check_handoff_heavywork_gate.py --json
```
Must exit 0 with all CONTAGION_REQUIRED artifacts present in the latest session.

### NEXT FOCUS CAMPAIGN (if CONTAGION-001 returns NOT_SUPPORTED)

If the contagion campaign returns NOT_SUPPORTED, the **next mandatory campaign** is **FCLR-LIQ-CONTAGION-002** (robustness reconciliation on the SAME frozen panel), which requires:
- Outcome-blind robustness prereg freeze
- Heavy reconciliation evaluation triad (per-edge variance-explained / materiality, Bonferroni vs BH-FDR vs permutation-empirical edge-set robustness ladder, tercile-and-stability reconciliation, bootstrap edge-set stability)
- Independent stdlib recompute
- Evidence audit + gate alias + trigger check
- 13 artifacts under fresh `session_<UTC>/`

This is **machine-enforced by the gate** — future agents cannot avoid it.

---

**HANDOFF REFRESHED**: 2026-12-01T12:06:58Z
**LAST COMPLETED HEAVY SESSION**: session_20261201T020000Z (FCLR-VOL-OI-01, NOT_SUPPORTED)
**RANK-0 CAMPAIGN START**: 20261201T022133Z
**NEXT SESSION MUST HAVE UTC >**: 20261201T022133Z