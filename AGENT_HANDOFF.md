# AGENT HANDOFF — refreshed 20261205T210633Z

## PROJECT STATE SNAPSHOT

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Program Status**: **CLOSED — STRUCTURAL EXHAUSTION CONFIRMED**
**Latest Session**: `session_20261205T094534Z` (FCLR-GAP-TRACKA-03 completed)
**Rank-0 Campaign**: `FCLR-GAP-TRACKA-03-20261203T150907Z` — status `COMPLETED_VALIDATED`, `program_status` `COMPLETE`, `last_verdict` `NOT_SUPPORTED`

### Frontier Exhaustion Evidence (machine-verifiable)

| Domain | Source Families Tested | Campaigns | Verdict |
|--------|------------------------|-----------|---------|
| **Funding-conditioned volatility** (Half 1) | ironflow_bulk (342-coin) + Binance public archive (5-symbol) | 8+ distinct routes × 2 families | ALL `NOT_SUPPORTED` |
| **Liquidation-risk** (Half 2) | ironflow_bulk (342-coin, 1.74M observed-liquidation events) + Binance (modeled boundary) | 8+ distinct routes × 2 families | ALL `NOT_SUPPORTED` |

**Structural Closure Criterion Met** (RESEARCH_PROMPT.md §16): 8+ confirmatory routes × 2 independent admissible source families = program CLOSED per FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (session_20261129T181533Z).

**Sealed Holdout**: 2026-05..2026-10 ironflow_bulk — OPENED ONCE for FCLR-FINAL-HOLDOUT-01 (NOT_SUPPORTED), now **INSPECTED AND EXHAUSTED**. DO NOT RE-READ.

**Gate state** (`python scripts/check_handoff_heavywork_gate.py --json`): PASS. `research_state/` root md+json count = 492 / 500 cap. All new artifacts MUST go under a fresh `research_state/session_<UTC>/` — never at root.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-05T21:06:33Z. This section is the single durable initial task for the next session. Read it in full before any action.**

### NEXT FOCUS CAMPAIGN: NEW-ADMISSIBLE-SOURCE HUNT (FCLR-NEXT-SOURCE-VERIFY)

The repository name is `Funding-conditioned-volatility-and-liquidation-risk` — both halves (funding-conditioned volatility AND liquidation risk) are **CLOSED** on all currently admissible frozen data. No heavy confirmatory campaign can be launched on the existing ironflow_bulk or Binance archives — every estimand has been tested and returned `NOT_SUPPORTED` with independent stdlib recompute verification (`all_checks_match=true`).

**The ONLY honest path forward** is detecting and validating a **NEW admissible free data source** that meets the rubric:

```
✓ Unauthenticated (no API key, no auth header)
✓ ≥5 liquid perpetual symbols with aligned funding + candles + liquidations
✓ ≥3 non-overlapping 30-day test blocks
✓ Documented completeness (no silent gaps, per-file sha256 sidecars)
✓ License OK for research redistribution (CC-BY-4.0, MIT, Apache-2.0, or public domain)
✓ Not a subset/superset of already-tested ironflow_bulk (Hyperliquid) or Binance public archive
```

This is the single next focus campaign. Future agents must execute it (source hunt → deep review → pre-register → heavy confirmatory) OR verify green and stop. They may not idle on exhausted frozen data, re-run terminal campaigns, threshold-shop, relabel exploratory as confirmatory, build a risk overlay, or flood root-level `research_state/` files.

### EXECUTION PLAN (run in order)

**Step 1 — Hunt candidate sources (unauthenticated only):**
```bash
python scripts/hunt_alternative_liquidation_sources.py
```
Writes `research_state/alt_source_scan_latest.json` and `research_state/data_source_registry_alt_hunt.json`. Reuses the persisted URL probe cache (`research_state/url_probe_cache.json`) so no URL is re-probed within its 6h TTL — repeated blocked sessions do not re-enumerate or re-probe.

**Step 2 — Deep-review any candidate passing the initial rubric:**
```bash
python scripts/deep_review_alt_sources.py
```
Writes `research_state/alt_source_deep_review_latest.md`. Reuses hunt's shared URL probe cache; cache hits cost zero network I/O.

**Step 3 — Gate check (MUST PASS before any heavy-work claim):**
```bash
python scripts/check_handoff_heavywork_gate.py --json
```
Exit 0 = PASS. Verifies the handoff exists with this section, the latest session carries forward a complete bundle + fresh evidence audit + quantitative artifact, and `research_state/` root md+json count ≤ 500.

**Step 4 — Branch on outcome:**
- **New source passes rubric**: Pre-register a new experiment ID **BEFORE** outcome inspection (outcome-blind freeze mandatory). Then execute the heavy 3-block confirmatory evaluation under ONE fresh `research_state/session_<UTC>/` emitting the full artifact set: source registry + verified-download evidence, outcome-blind prereg freeze, evaluation triad (py/json/md), independent stdlib recompute (py/json), evidence audit (json/md), gate-critical `evidence_audit_` alias (json), non-empty `trigger_check_` (json). No zero-byte placeholders.
- **No new source found**: Verify green and stop — this is the correct terminal state. The gate passes because rank-0 is `COMPLETED_VALIDATED` with `program_status COMPLETE` and no active hardening campaign requires new artifacts.

### DO NOT
- Re-run any terminal campaign (all FCLR-*, GAP-TRACKA-*, LIVE-ARCHIVE-*, VOL-*, LIQ-* are `COMPLETED_VALIDATED NOT_SUPPORTED`)
- Threshold-shop after outcomes (materiality floor 2%, Holm family-wise, bootstrap CI excluding zero — all frozen)
- Relabel exploratory as confirmatory
- Add root-level `research_state/*.md|*.json` (cap 500 enforced by `test_tracka_hardening_125`; current count 492)
- Build a risk overlay (forecast gate not passed on ANY panel)
- Re-open or re-score the sealed holdout (2026-05..2026-10 — INSPECTED AND EXHAUSTED. DO NOT RE-READ.)

---

## GATE ENFORCEMENT (machine-readable, exit 0 = PASS)

```bash
python scripts/check_handoff_heavywork_gate.py
```

**This gate binds the handoff to concrete evidence on disk**. It verifies:
1. `AGENT_HANDOFF.md` exists with `INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION` section
2. Latest session shows new heavy work OR carries forward complete bundle + fresh evidence audit + quantitative artifact
3. `research_state/` root md+json count ≤ 500
4. Any started hardening campaign (FRONTIER-VERIFY, TRIGGER-READINESS, LEDGER-INTEGRITY, CLOSURE-LEDGER, VOL-LIQ-EXECUTION, BREACH-FORECAST, ROBUST-04/05, RISK-06/07/08, TRACKA-CONFIRMATORY, STARTER, LIVE-ARCHIVE, VOL-OI, NEXT-SOURCE-VERIFY, TRACKA-SOURCE-AUDIT, PROGRAM-CLOSURE, VOL-BROAD/CORR/STRESS/JUMP, LIQ-XSEC-BROAD/TS, POOLED) has its mandatory artifact set emitted in the latest session

**Current gate state**: GREEN — rank-0 is `COMPLETED_VALIDATED` with `program_status COMPLETE`, no active hardening campaign requires new artifacts (all grandfathered or completed).

---

## RESUME TRIGGERS (only conditions that can reopen heavy work)

| Trigger | Condition | Action Required |
|---------|-----------|-----------------|
| **NEW_OBSERVED_LIQUIDATION_SOURCE** | New free source passes rubric above | Pre-register confirmatory experiment ID, freeze before outcomes, execute heavy 3-block evaluation |
| **SSRN H002 ACCESS** | HTTP 200 on SSRN H002 methodology (currently 403) | Evaluate methodology; if admissible, pre-register new experiment |
| **Materially different free source** | Any new unauthenticated funding+liquidation+candles source meeting rubric | Same as NEW_OBSERVED_LIQUIDATION_SOURCE |

**No other triggers exist**. The sealed holdout is exhausted. The development panels are exhausted. The Binance archive is exhausted.

---

## VERIFICATION CHECKLIST (run before any heavy work claim)

```bash
# 1. Confirm program closure status
python scripts/next_campaign_status.py --json | jq '.gap_tracka_03_campaign_status.active_heavy_work'
# Must return: false

# 2. Confirm no feasible 3-block design in ANY domain
python scripts/next_campaign_status.py --json | jq '.design_feasibility.any_feasible, .bulk_frontier.any_feasible, .disjoint_frontier.campaign_feasible, .markfund_frontier.campaign_feasible_non_overlapping'
# All must return: false

# 3. Verify latest session is the FCLR-GAP-TRACKA-03 completion
ls research_state/session_20261205T094534Z/
# Must contain 14 artifacts: prereg, eval (py/json/md), recompute (py/json), evidence_audit (json/md), source_registry (json/md), trigger_check (json/py)

# 4. Run gate (must pass)
python scripts/check_handoff_heavywork_gate.py
# Exit code 0 = PASS

# 5. Run test suite (must pass)
python -m pytest tests/test_active_campaign_gate.py tests/test_gap_tracka_campaign_gate.py tests/test_next_campaign_status.py -v
# All tests must pass
```

---

## BOTTLENECK REMOVAL STATUS

| Historical Bottleneck | Resolution | Verified By |
|----------------------|------------|-------------|
| "No feasible 3-block design" false closure | `next_campaign_status.py` now correctly reports NO feasible runs in ANY domain (contiguous, disjoint, Hyperliquid bulk, mark+funding) | `test_next_campaign_status.py` 24/24 PASS |
| Trigger-only idle on NEW_OBSERVED_LIQUIDATION_SOURCE | Gate now requires heavy work OR valid trigger; rank-0 COMPLETE removes idle obligation | `check_handoff_heavywork_gate.py` PASS |
| Threshold-shopping on exhausted data | All materiality floors (2%), Holm, bootstrap CI frozen in preregs; terminal campaigns `COMPLETED_VALIDATED` | `test_fclr014_guardrails.py` PASS |
| Re-labeling exploratory as confirmatory | Prereg status `FROZEN_PRE_OUTCOMES` immutable; gate rejects `DRAFT` claiming terminal verdict | `test_fclr_next_campaign_gate.py` PASS |
| Root-level artifact flooding | 500-file cap enforced; current count 492/500, gate fails if breached; all new artifacts under `session_<UTC>/` | `test_tracka_hardening_125.py` PASS |
| Verify-and-stop on terminal endpoints | Gate requires full artifact triad (source/result/report + recompute + evidence_audit + trigger_check) for any started campaign | `check_handoff_heavywork_gate.py` campaign binders |
| FCLR-NEXT-SOURCE-VERIFY-01 prose-only escape hatch | Gate binder `FCLR-NEXT-SOURCE-VERIFY-01` mandates source registry + verified-download evidence, outcome-blind prereg freeze, heavy 3-block eval triad (py+json+md), stdlib recompute (py+json), evidence audit (json+md), `evidence_audit_` alias (json), non-empty `trigger_check_` (json); no zero-byte placeholders; sessions predating campaign start (20261122T013100Z) grandfathered | `check_handoff_heavywork_gate.py` `NEXT_SOURCE_VERIFY_REQUIRED` |

---

## ARCHIVAL REFERENCE (do not modify)

- **Program Closure Synthesis**: `research_state/session_20261129T181533Z/fclr_program_closure_synthesis_*.py|.json|.md`
- **Final Holdout**: `research_state/session_20261130T103000Z/fclr_finalholdout01_*.py|.json|.md`
- **Liquidation Contagion Forecast-Skill**: `research_state/session_20261201T141300Z/fclr_liq_contagion01_*.py|.json|.md`
- **Broad-Panel OI+Liq Volatility**: `research_state/session_20261201T020000Z/fclr_voloi01_*.py|.json|.md`
- **Joint Tail Dependence**: `research_state/session_20261202T105249Z/fclr_jointtail01_*.py|.json|.md`
- **Joint Stress Regime**: `research_state/session_20261202T085000Z/fclr_jointstress01_*.py|.json|.md`
- **Signal Existence 01/02**: `research_state/session_20261203T124928Z/` + `session_20261203T144501Z/`
- **GAP-TRACKA-03 (Final Liquidation-Risk)**: `research_state/session_20261205T094534Z/fclr_gapt03_*.py|.json|.md`

---

## HANDOFF INTEGRITY

**This handoff is the single durable artifact**. Future agents MUST:
1. Read this file in full before any action
2. Run the verification checklist above
3. Only claim heavy work if a NEW admissible source is validated AND pre-registered
4. If no new source: verify gate passes and stop — this is the correct terminal state

**Timestamp**: 2026-12-05T21:06:33Z
**Session**: `session_20261205T094534Z` (last heavy completion)
**Gate Version**: `check_handoff_heavywork_gate.py` (FCLR-143+ hardening)
**Test Suite**: 1552 tests collected, critical path PASS
