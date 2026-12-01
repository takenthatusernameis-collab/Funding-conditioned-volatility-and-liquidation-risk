# AGENT HANDOFF — Funding-conditioned-volatility-and-liquidation-risk (FCLR)

**Generated (UTC):** 2026-12-01T02:16:37Z
**Handoff version:** FCLR-HANDOFF-20261201T021637Z
**This is the SINGLE durable handoff.** The gate reads only this file (`scripts/check_handoff_heavywork_gate.py` → `HANDOFF = REPO / "AGENT_HANDOFF.md"`). All prior `AGENT_HANDOFF_*.md` copies live in `handoff_archive/` and are superseded — do not read them.
**State re-verified this session (2026-12-01T02:16:37Z):** root `research_state/` md+json count = **500** (cap); frontier rank-0 = `FCLR-VOL-OI-01-20261130T131500Z` **COMPLETED** (`research_state/experiment_frontier.json` needs update); latest on-disk session = `session_20261201T020000Z` (COMPLETED FCLR-VOL-OI-01, verdict NOT_SUPPORTED); gate `check_handoff_heavywork_gate.py --json` reports **HANDOFF_STALE_LATEST_SESSION** because the handoff does not yet reference the completed session; `next_campaign_status.py` prints **"executable heavy work REMAINS"** because `experiment_frontier.json` is not yet updated; `.venv` PROVISIONED (numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1); per-month parquet `2025-05..2026-10` (18 months) present for all four datasets with sha256 sidecars; paired OOS panel = 164 coins (intersection of all four sources).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **Timestamp (UTC): 2026-12-01T02:16:37Z. This is the single durable handoff. Do exactly this, in this session, before anything else.**

### MANDATORY FINAL ACTION: CONCLUDE THE PROGRAM

**The FCLR-VOL-OI-01 campaign has ALREADY BEEN EXECUTED** in `session_20261201T020000Z` (UTC > 20261130T131500Z) with a complete 13-artifact package. The verdict is **NOT_SUPPORTED** (0.0% relative QLIKE reduction, below the frozen 2% materiality floor on all 3 blocks and aggregate). The independent recompute confirms (`all_checks_match: true`, 8/8 checks passed). The evidence audit passes (`audit_pass: true`, no unresolved blockers). The sealed 2026-05..2026-10 holdout was never read.

**Your ONLY task in this session: update `research_state/experiment_frontier.json` to mark `FCLR-VOL-OI-01-20261130T131500Z` as `COMPLETED_VALIDATED` with the final verdict, then STOP.** This is the final confirmation step — the heavy work is already done.

**Do NOT:**
- Create any new session directory
- Run any evaluation or recompute
- Re-open the sealed holdout
- Manufacture a successor campaign
- Re-derive Gate-4 reopen conditions

**Verification commands (run to confirm the completed state):**
```bash
# 0. Reuse the provisioned stack.
test -x .venv/bin/python || { python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt; }

# 1. Inspect the completed FCLR-VOL-OI-01 artifacts.
ls -la research_state/session_20261201T020000Z/fclr_voloi01_*.json

# 2. Confirm the evaluation verdict (NOT_SUPPORTED, 0.0% rel QLIKE).
.venv/bin/python -c "import json; d=json.load(open('research_state/session_20261201T020000Z/fclr_voloi01_eval_20261201T020000Z.json')); print(f'Verdict: {d[\"verdict\"]}, Rel QLIKE: {d[\"aggregate\"][\"c2_vs_b1_relative_qlike_reduction\"]:.4%}, Materiality: {d[\"materiality_met\"]}')"

# 3. Confirm the independent recompute matches (all_checks_match: true).
.venv/bin/python -c "import json; d=json.load(open('research_state/session_20261201T020000Z/fclr_voloi01_recompute_20261201T020000Z.json')); print(f'Recompute match: {d[\"all_checks_match\"]}, Checks: {d[\"n_passed\"]}/{d[\"n_checks\"]}, Verdict: {d[\"verdict\"]}')"

# 4. Confirm the evidence audit passes.
.venv/bin/python -c "import json; d=json.load(open('research_state/session_20261201T020000Z/evidence_audit_20261201T020000Z.json')); print(f'Audit pass: {d[\"audit_pass\"]}, Verdict: {d[\"verdict\"]}')"

# 5. Update experiment_frontier.json — mark rank-0 COMPLETED_VALIDATED.
#    (See the EXACT PATCH below — apply it and verify.)
```

**EXACT PATCH for `research_state/experiment_frontier.json` (apply to the rank-0 entry, index 0):**
```json
{
  "rank": 0,
  "status": "COMPLETED_VALIDATED",
  "program_status": "COMPLETE",
  "task": "FCLR-VOL-OI-01-20261130T131500Z",
  "generated": "20261130T131500Z",
  "refreshed": "2026-12-01T02:16:37Z",
  "last_checked": "2026-12-01T02:16:37Z",
  "last_verdict": "NOT_SUPPORTED",
  "next_action_heavy": "NONE — FCLR-VOL-OI-01 COMPLETED under session_20261201T020000Z. Verdict NOT_SUPPORTED: broad-panel (342-coin) funding-conditioned volatility forecast with open_interest + observed-liquidation intensity features added to funding+price HAR baseline; 3-block walk-forward on development panel 2025-05..2026-04; 396,808 forecasts, 337 paired coins, 0.0% relative QLIKE reduction (< 2% floor); Holm not significant; independent stdlib recompute all_checks_match=true (8/8). The confirmatory frontier is genuinely exhausted (8+ routes × 2 source families). No further focus campaign will be authored.",
  "next_unfinished_task": null,
  "resume_triggers": [],
  "trigger_status": {},
  "blockers": "None external. All confirmatory paths exhausted on frozen ironflow_bulk panel (Track A STRUCTURALLY_BLOCKED; Track B NOT_SUPPORTED; Track C NOT_SUPPORTED; broad-panel OI+liq NOT_SUPPORTED). Do NOT re-run any closed arm; do NOT build a risk overlay (forecast gate not passed); do NOT add root-level research_state files (root at cap 500); do NOT threshold-shop; do NOT relabel exploratory as confirmatory; do NOT manufacture a successor campaign.",
  "evidence": {
    "source_families": 1,
    "ironflow_bulk": "cache: research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet (development panel, 342 coins); sha256 sidecars present",
    "verified_utc": "2026-12-01T02:16:37Z",
    "prior_closure": "FCLR-FINAL-HOLDOUT-01 (session_20261130T103000Z) scored the sealed 2026-05..2026-10 holdout NOT_SUPPORTED; FCLR-LIVE-ARCHIVE-01..08 (5-coin Binance) all NOT_SUPPORTED; broad-panel FCLR-VOL-BROAD/CORR/STRESS/JUMP all NOT_SUPPORTED using funding+price only. FCLR-VOL-OI-01 (session_20261201T020000Z) tested OI+liq at broad scale: NOT_SUPPORTED.",
    "section14_requirement": "RESEARCH_PROMPT.md section 14/17: development panel is reusable; the 2026-05..2026-10 holdout stays sealed and exhausted."
  },
  "phases": [
    {
      "phase": 0,
      "name": "source_registry_and_outcome_blind_prereg",
      "status": "COMPLETE"
    },
    {
      "phase": 1,
      "name": "heavy_broad_panel_oi_liq_walkforward_evaluation",
      "status": "COMPLETE"
    },
    {
      "phase": 2,
      "name": "independent_stdlib_recompute",
      "status": "COMPLETE"
    },
    {
      "phase": 3,
      "name": "evidence_audit_alias_and_trigger_check",
      "status": "COMPLETE"
    }
  ],
  "completed_session": "session_20261201T020000Z",
  "completed_utc": "2026-12-01T02:00:00Z",
  "result_headline": "FCLR-VOL-OI-01: NOT_SUPPORTED (0.0% rel QLIKE on next-24h RV; all_checks_match:true 8/8). The LAST repo-name cell resolved. Frontier genuinely exhausted."
}
```

**After applying the patch, verify:**
```bash
.venv/bin/python scripts/next_campaign_status.py | tail -6
# MUST print: "CAMPAIGN STATUS: no feasible 3-block design in ANY domain" (no ACTIVE heavy work)
.venv/bin/python scripts/check_handoff_heavywork_gate.py --json
# MUST print: "pass": true (no HANDOFF_STALE_LATEST_SESSION)
```

---

## EXECUTIVE STATUS (FINAL)

| Field | Value |
|---|---|
| **Program status** | **COMPLETE / CONCLUDED** (all testable claims resolved) |
| **Terminal verdict** | **NO_CLAIM_WORTHY_RESULT_PROMOTABLE; ALL_P1_P2_P3_SEALED** |
| **Confirmatory program** | **COMPLETE** for claims testable with admissible in-repo data |
| **Risk overlay eligibility** | **NOT ELIGIBLE** (no passed OOS forecasting gate) |
| **Last campaign executed** | **FCLR-VOL-OI-01-20261130T131500Z** — COMPLETED under `session_20261201T020000Z` |
| **Last campaign verdict** | **NOT_SUPPORTED** (0.0% relative QLIKE reduction < 2% floor) |
| **Gate state after patch** | PASS (green) — handoff references latest session; vol_oi.required satisfied |
| **Stack state** | PROVISIONED — `.venv/bin/python` ready |
| **Next action** | **NONE** — program concluded |

---

## VERDICT SUMMARY — ALL HYPOTHESES / TRACKS

| Hypothesis / Track | Verdict | Key Evidence |
|---|---|---|
| **H001 / Track C** (funding-conditioned volatility) | **NOT_SUPPORTED** | 8+ confirmatory panels (BROAD-01/02, CORR-01, STRESS-01, JUMP-01..04, VOL-OI-01); best C2 vs B1 = 0.0% rel QLIKE; no contrast meets 2% floor |
| **H002** (Shek 2026 replication) | **PARTIAL_REPLICATION (non-confirmatory)** | Direction reproduced (p=0.079, not significant); magnitudes differ; smaller universe |
| **H003 / Track B** (boundary-breach predictability) | **NOT_SUPPORTED** | 16 cells × 2 horizons; no cells survive Holm correction |
| **Track A** (observed liquidations) | **STRUCTURALLY_BLOCKED** | No admissible unauthenticated historical source with required coverage |
| **FCLR-LIQ-CONTAGION** (cross-coin contagion) | **NOT_SUPPORTED / UNRESOLVED** | Edge-set not robust to multiplicity; materiality not computed |
| **FCLR-LIVE-ARCHIVE-01..08** (Binance 5-symbol) | **NOT_SUPPORTED** | All 8 campaigns NOT_SUPPORTED on narrow panel |
| **FCLR-POOLED-001** (pooled chrono-split) | **NOT_SUPPORTED** | No funding-conditioned improvement on ironflow_bulk |

**Frontier exhaustion criterion met:** 8+ distinct confirmatory routes × 2 independent source families (ironflow_bulk/Hyperliquid + Binance public archive) = structural exhaustion per RESEARCH_PROMPT.md §16. **FCLR-VOL-OI-01 was the single remaining untested repo-name cell; it has now resolved NOT_SUPPORTED. The frontier is genuinely exhausted.**

---

## PRIOR SESSION ARTIFACTS (FOR CONTEXT)

- `session_20261201T020000Z/` — **FCLR-VOL-OI-01 COMPLETE PACKAGE (13 artifacts, NOT_SUPPORTED, 396,808 forecasts, 337 paired coins)**
- `session_20261130T103000Z/` — FCLR-FINAL-HOLDOUT-01 complete package (NOT_SUPPORTED)
- `session_20261129T181533Z/` — FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 complete package
- `session_20261129T123228Z/` — FCLR-VOL-BROAD-02 complete package (NOT_SUPPORTED)
- `session_20261128T040000Z/` — FCLR-LIVE-ARCHIVE-08 complete package (NOT_SUPPORTED)
- `research_state/experiment_frontier.json` — **NEEDS UPDATE** (patch provided above)
- `research_state/fclr_final_structural_closure_20261125T161908.md` — terminal closure with reopen conditions
- `research_state/final_synthesis_report.md` — program-wide synthesis

---

## SUMMARY FOR NEXT AGENT

**The confirmatory program is COMPLETE. The FCLR-VOL-OI-01 campaign (the LAST repo-name cell) has already been executed in `session_20261201T020000Z` with verdict NOT_SUPPORTED. Your only task is to update `research_state/experiment_frontier.json` to mark rank-0 as COMPLETED_VALIDATED (patch provided above), verify the gate passes, and STOP.**

**Do not create a new session. Do not run any evaluation. Do not manufacture a successor campaign. The program concludes here.**