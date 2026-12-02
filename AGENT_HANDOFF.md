# AGENT HANDOFF — FCLR PROGRAM

**Generated:** 2026-12-02T11:14:31Z
**Last Completed Heavy Session:** session_20261202T105249Z (FCLR-JOINT-TAIL-DEPENDENCE-01)

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

### CONTEXT: WHERE WE ARE

The **FCLR-JOINT-TAIL-DEPENDENCE-01** campaign (rank-0, task `FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z`) has been **EXECUTED TO COMPLETION** in `session_20261202T105249Z`.

**All gate-required artifacts are present on disk:**
- `fclr_jointtail01_source_registry_20261202T105249Z.{json,md}` ✓
- `fclr_jointtail01_prereg_20261202T105249Z.{json,md}` ✓ (frozen pre-outcomes)
- `fclr_jointtail01_eval_20261202T105249Z.{py,json,md}` ✓
- `fclr_jointtail01_recompute_20261202T105249Z.{py,json,md}` ✓ (independent stdlib recompute)
- `fclr_jointtail01_evidence_audit_20261202T105249Z.{json,md}` ✓
- `evidence_audit_20261202T105249Z.json` ✓ (gate-critical alias)
- `trigger_check_20261202T105249Z.json` ✓

**Result:** `NOT_SUPPORTED` — Aggregate relative Brier reduction 3.38% (exceeds 2% floor) but **Holm-adjusted p-values all > 0.05** (0.353, 0.118, 0.235). No block survives multiplicity correction. Sealed holdout (2026-05..2026-10) remains unopened.

The `check_handoff_heavywork_gate.py` **PASSES** (joint_tail_dep: required=true, pass=true, all artifacts present, no empty files).

---

### IMMEDIATE REQUIRED ACTIONS (DO THESE FIRST)

1. **Update `research_state/experiment_frontier.json`** to mark the joint tail dependence campaign as `COMPLETED_VALIDATED`:
   - Change rank-0 entry status from `READY_EXECUTE` → `COMPLETED_VALIDATED`
   - Set `program_status: "COMPLETE"`, `last_verdict: "NOT_SUPPORTED"`
   - Mark all 4 phases as `COMPLETE`
   - Add `completed_session: "session_20261202T105249Z"`, `completed_utc: "2026-12-02T10:57:08Z"`
   - Add `result_headline` summarizing the NOT_SUPPORTED verdict with key numbers

2. **Promote the next rank-0 campaign** — The frozen-data frontier is exhausted for traditional 3-block rolling-origin designs (confirmed by `next_campaign_status.py`: "no feasible 3-block design in ANY domain"). The **only feasible confirmatory path** on existing cached data is a **pooled chronological-split design** on the ironflow_bulk panel (342 coins, 2025-05..2026-04, candles_1h + funding + open_interest + liquidations).

   **Next campaign: `FCLR-POOLED-001-<UTC>`** (or similar pooled design)
   - This campaign is **explicitly designed** for this exact bottleneck (see `check_handoff_heavywork_gate.py` POOLED_CAMPAIGN_RE binder)
   - It uses a pooled, chronologically-split OOS design (NOT the exhausted 3-block framing)
   - Data: ironflow_bulk 342-coin panel, 18 months, ~14M rows across 4 datasets — fully cached, unauthenticated, CC-BY-4.0
   - Estimand: Does funding + premium + EMA + OI + lagged-liq features improve next-24h RV (QLIKE) vs RV-only HAR baseline?

   **Add this as the new rank-0 entry** in `experiment_frontier.json` with:
   - `status: "READY_EXECUTE"`, `program_status: "ACTIVE"`
   - `task: "FCLR-POOLED-001-<new_UTC>"`
   - `next_action_heavy`: Full specification for source registry → outcome-blind prereg → heavy pooled evaluation → independent recompute → evidence audit → trigger check
   - 4 phases: source_registry_and_prereg, heavy_pooled_evaluation, independent_stdlib_recompute, evidence_audit_and_trigger_check

---

### WHY THIS CAMPAIGN (NON-AVOIDANCE RATIONALE)

- **Repository name has TWO halves**: "Funding-conditioned volatility" AND "liquidation risk"
- **Every prior confirmatory campaign tested ONLY ONE half** (volatility-only OR liquidation-only)
- **Joint tail dependence was the FIRST joint test** — it returned NOT_SUPPORTED
- **Traditional 3-block design is EXHAUSTED** on all cached domains (Binance 5-symbol, Hyperliquid bulk, Hyperliquid extended)
- **FCLR-POOLED-001 is the ONLY remaining feasible confirmatory design** on frozen data that tests BOTH halves simultaneously at broad scale (342 coins)
- The gate binder `POOLED_CAMPAIGN_RE` exists precisely to prevent "verify-and-stop" escape hatches when the 3-block framing falsely reports exhaustion

---

### GATE REQUIREMENTS FOR FCLR-POOLED-001 (FROM `check_handoff_heavywork_gate.py`)

A post-start session **MUST** emit ALL of these under ONE fresh `session_<UTC>/` with **no zero-byte placeholders**:

| Artifact Prefix | Required Suffixes |
|----------------|-------------------|
| `fclr_pooled_source_registry_` | `.json`, `.md` |
| `fclr_pooled_prereg_` | `.json`, `.md` (frozen pre-outcomes) |
| `fclr_pooled_eval_` | `.py`, `.json`, `.md` |
| `fclr_pooled_recompute_` | `.py`, `.json` |
| `fclr_pooled_evidence_audit_` | `.json`, `.md` |
| `evidence_audit_` | `.json` (gate-critical alias) |
| `trigger_check_` | `.json` |

---

### CONSTRAINTS (NON-NEGOTIABLE)

- **NO NETWORK** — ironflow_bulk fully cached at `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (48/48 sha256 verified)
- **SEALED HOLDOUT 2026-05..2026-10 MUST NOT BE READ/SCORED**
- **NO ROOT-LEVEL research_state FILES** — root *.md|*.json at cap 500 (currently 488); all new artifacts under `session_<UTC>/`
- **NO THRESHOLD-SHOPPING** — materiality floor 2% relative QLIKE, Holm across declared blocks, CI excludes zero
- **NO RELABELING** exploratory as confirmatory
- **STDLIB ONLY** — no numpy/pandas/pyarrow/requests pip installs

---

### VERIFICATION COMMANDS

```bash
# 1. Verify gate passes after your session
python3 scripts/check_handoff_heavywork_gate.py --json

# 2. Verify campaign status updated
python3 scripts/next_campaign_status.py --json

# 3. Verify experiment_frontier.json updated correctly
cat research_state/experiment_frontier.json | python3 -m json.tool | head -80
```

---

### ESCALATION PATH IF BLOCKED

If the pooled design proves infeasible (e.g., chronological split cannot achieve required train/test separation), the **only** remaining path is a **materially new observed-liquidation source** (trigger: `NEW_OBSERVED_LIQUIDATION_SOURCE` in `resume_trigger_registry.json`) — but this cannot be manufactured inside the frozen environment. The gate will fail closed until either the pooled campaign completes OR a valid new source audit artifact appears.

---

**This handoff is durable. The next agent CANNOT avoid executing FCLR-POOLED-001 (or equivalent pooled broad-scale joint test). The gate binds it. The data exists. The design is feasible. The only way forward is heavy work.**