# HANDOFF: Next Agentic Work Session
**Timestamp:** 2026-12-16T11:49:30Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Session ID:** session_20261216T114930Z

---

## 🎯 PRIMARY OBJECTIVE (MANDATORY)
**Execute FCLR-VOL-FWD-02 Forward Look 2** — the single highest-priority deliverable for this repository.

### Campaign Context
- **Campaign ID:** `FCLR-VOL-FWD-02-20261212T091813Z`
- **Phase:** PREP complete (frozen prereg `fclr_volfwd_prereg_20261216T073541Z.json`)
- **Next Required Action:** EXECUTE forward look 2 in **ONE fresh session on/after 2027-01-08**
- **Trigger:** `FORWARD_LOOK2_PREP_ADVANCE23_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`
- **Prep Verdict:** `PREP_ADVANCE23_COMPLETE_NO_OUTCOME_COMPUTED`

### Execution Protocol (from `trigger_check_20261216T073541Z.json`)
```
deps preflight → backfill remainder → frontier daily+funding complete →
premium 0-flagged over 425 (--repair-flagged if flagged, then re-check) →
driver --build-prereg EXECUTE → stage eval → run eval →
driver recompute_pins → stage+run recompute all_checks_match=true →
audit+trigger+frontier+handoff
```

### Prereg Key Bindings (FROZEN, DO NOT MODIFY)
| Binding | Value |
|---------|-------|
| `backfill_manifest_json_sha256` | `0901c30df995771261ab1df972eaf1675fb38f57ee1b9d52347c8af8206183c9` |
| `frontier_recompute_json_sha256` | `f40e42d57b5f2207139830b484cbe8aa65d24f5cb9d3090d06f02df6ec298b67` |
| `execute_driver_check_json_sha256` | `85797d5e19ff8f312a22b25af126bc68c401ee6f60543365cf4c118fbbe03c29` |
| `premium_check_json_sha256` | `904c9f3ecf8d17e4f5d1744341c99550e019521079bcc869457f435b3e539d85` |
| `staging_check_json_sha256` | `ccdbb463d9e4287f5a0dde626554578988a8d60698c3332db5c1338b9614ec5f` |
| **Symbols** | `BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT` |
| **Forward Cell** | train: 2026-10-25..2026-11-23, embargo: 2026-11-24..2026-11-30, test: 2026-12-01..2026-12-31, panel_end: 2027-01-07 |

### Primary Contrast (Single Test, Sequential α=0.00833...)
- **C2 vs B1 paired QLIKE at 24h** — only primary test for this look
- **Verdict criteria:** `rel_reduction_pct ≥ 2%` AND `bootstrap 95% CI upper < 0` AND `Holm adj p < 0.008333...`
- **Status ceiling:** `FORWARD_LOOK_2_PILOT_COMPLETE` (never FORECAST_GATE_PASSED from this look alone)

---

## 🚫 BLOCKERS & BOTTLENECKS (RESOLVE FIRST)
1. **Date Gate:** Execution **cannot start before 2027-01-08**. If current date < 2027-01-08, the session must PREP only (verify panel completeness, re-run premium check, stage eval artifacts) and exit.
2. **Panel Completeness:** Funding missing for Dec 2026 on all 5 symbols (`funding_missing=['BTCUSDT:2026-12', 'ETHUSDT:2026-12', 'BNBUSDT:2026-12', 'SOLUSDT:2026-12', 'XRPUSDT:2026-12']`). Must backfill before EXECUTE.
3. **Premium QC:** Re-run median\|close\|≤0.05 check over complete panel after backfill; any flagged cell → quarantine + re-download with provenance.
4. **Sealed Holdout:** 2026-05..2026-10 remains SEALED — never read or scored.

---

## 📋 SECONDARY CAMPAIGNS (DO NOT START UNTIL PRIMARY COMPLETE)
| Campaign | Status | Gate |
|----------|--------|------|
| `FCLR-LIQ-RISK-RECALIBRATION-07` | Prereg frozen, needs train-only recalibration layer | `RISK_07_REQUIRED` gate-bound |
| `FCLR-NEXT-CAMPAIGN` (3 cells) | LIQ-010-CONFIRM ✓, EXP-ROBUST-REDO ✓, FWD-VOL-2025-CROSS → NOT_REPLICATED | All 3 cells need terminal verdict + checks |
| Track A Hardening | 50+ tests passing | Adversarial rubric 093-097 |
| Track C Panel Window | Gap repair manifest active | Deep audit orchestrator |

---

## 🔧 TOOLING & ENTRY POINTS
```bash
# Main execute driver (ENTRY POINT FOR PRIMARY OBJECTIVE)
python scripts/fclr_volfwd_execute_driver.py --help

# Premium value-check (REQUIRED before eval)
python scripts/fclr_volfwd_premium_check.py --help

# Backfill & frontier
python scripts/fclr_volfwd_backfill.py --help
python scripts/fclr_volfwd_frontier_recompute.py --help

# Staging & evaluation
python scripts/fclr_volfwd_staging_check.py --help
python scripts/fclr_volfwd_eval.py --help

# Recompute pins (final verification)
python scripts/fclr_volfwd_recompute.py --help
```

---

## 📁 KEY ARTIFACT LOCATIONS
| Artifact | Path |
|----------|------|
| Frozen Prereg (LOOK 2) | `research_state/session_20261216T073541Z/fclr_volfwd_prereg_20261216T073541Z.json` |
| Trigger Check | `research_state/session_20261216T073541Z/trigger_check_20261216T073541Z.json` |
| Backfill Manifest | `research_state/tracka_vol_forward_panel_build_report_2026-11-14T02:33:29Z.json` |
| Frontie Recompute | `research_state/session_20261216T073541Z/fclr_volfwd_frontier_recompute_20261216T073541Z.json` |
| Premium Check | `research_state/session_20261216T073541Z/fclr_volfwd_premium_check_20261216T073541Z.json` |

---

## ✅ DEFINITION OF DONE FOR THIS SESSION
**If date ≥ 2027-01-08:**
- [ ] Run `fclr_volfwd_execute_driver --build-prereg EXECUTE` (consumes frozen prereg)
- [ ] Backfill Dec 2026 funding for all 5 symbols
- [ ] Complete frontier daily+funding
- [ ] Premium check: 0 flagged over 425 cells (or repair + re-check)
- [ ] Stage eval → run eval → recompute pins → all_checks_match=true
- [ ] Audit + trigger + frontier + handoff artifacts written to `research_state/session_<STAMP>Z/`

**If date < 2027-01-08:**
- [ ] Verify panel completeness (backfill remainder probe)
- [ ] Re-run premium check on current panel
- [ ] Stage eval artifacts (dry-run)
- [ ] Write PREP-advance note with SHA bindings
- [ ] Exit cleanly — **do not compute any 2026-12 or 2027-01 outcomes**

---

## ⚠️ CRITICAL RULES (VIOLATION = FAIL CLOSED)
1. **Never inspect 2026-12 or 2027-01 outcomes before EXECUTE freeze**
2. **Never modify frozen prereg SHA bindings** — they are the contract
3. **Never promote look 2 beyond `FORWARD_LOOK_2_PILOT_COMPLETE`** regardless of result
4. **Never use fit_sealed for headline numbers** — corrected arm only (train-only standardization + smearing)
5. **All gates fail closed** — missing checks, non-terminal verdict, unfrozen prereg = automatic FAIL

---

## 🎯 NEXT AGENT: START HERE
```bash
cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk

# 1. Check current date vs gate
date -u

# 2. Read the frozen prereg (your contract)
cat research_state/session_20261216T073541Z/fclr_volfwd_prereg_20261216T073541Z.json

# 3. Read trigger check (your marching orders)
cat research_state/session_20261216T073541Z/trigger_check_20261216T073541Z.json

# 4. If date ≥ 2027-01-08 → RUN EXECUTE DRIVER
#    If date < 2027-01-08 → RUN PREP-ONLY VERIFICATION
```

**This handoff is durable. The next agent MUST execute the primary objective above. No exceptions, no scope creep, no "exploratory" sessions that consume the gate.**