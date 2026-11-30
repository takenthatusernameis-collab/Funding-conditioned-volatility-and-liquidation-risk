# AGENT HANDOFF — Funding-conditioned-volatility-and-liquidation-risk (FCLR)

**Generated (UTC):** 2026-11-30T21:26:19Z
**Handoff version:** FCLR-HANDOFF-20261130T212619Z
**Prior handoff superseded:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (session_20261129T181533Z) + FCLR-FINAL-HOLDOUT-01 (session_20261130T103000Z)

---

## EXECUTIVE STATUS

| Field | Value |
|---|---|
| **Program status** | CLOSED_TERMINAL (fclr_final_structural_closure_20261125T161908.md) |
| **Terminal verdict** | NO_CLAIM_WORTHY_RESULT_PROMOTABLE; ALL_P1_P2_P3_SEALED |
| **Confirmatory program** | COMPLETE / CONCLUDED for claims testable with admissible in-repo data |
| **Risk overlay eligibility** | NOT ELIGIBLE (no passed OOS forecasting gate) |
| **Active rank-0 campaign** | **FCLR-VOL-OI-01-20261130T131500Z** — READY_EXECUTE |
| **Last heavy session** | session_20261130T103000Z (FCLR-FINAL-HOLDOUT-01: NOT_SUPPORTED, 0.0% rel QLIKE) |

---

## REPOSITORY-NAME FRONTIER (THE ONLY REMAINING HEAVY WORK)

**Repository name:** `Funding-conditioned-volatility-and-liquidation-risk`

Every broad-panel funding-conditioned volatility arm on the **342-coin ironflow_bulk panel** (FCLR-VOL-BROAD-01/02, CORR-01, STRESS-01, JUMP-01..04) conditioned **ONLY on funding + price** and returned **NOT_SUPPORTED**.

The one repo-name frontier **never tested confirmatory at broad scale**:

> **Does OPEN INTEREST + OBSERVED-LIQUIDATION intensity features (both present on disk in ironflow_bulk for 342 coins, 2025-05..2026-04) improve out-of-sample next-24h realized-variance (QLIKE) forecasts beyond a funding+price HAR baseline?**

This is **FCLR-VOL-OI-01** — rank-0, status `READY_EXECUTE`, `program_status: ACTIVE`.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

### MANDATORY EXECUTION: FCLR-VOL-OI-01

**You must execute the FCLR-VOL-OI-01 campaign in this session.** This is not optional. The handoff-heavywork gate (`scripts/check_handoff_heavywork_gate.py`) enforces it via the `VOL_OI_CAMPAIGN_RE` binder.

**Required artifact set (13 files) under one fresh `research_state/session_<UTC>/` (UTC > 20261130T131500Z):**

| Phase | Artifact prefixes (all non-empty, no zero-byte placeholders) |
|---|---|
| 0. Source registry | `fclr_voloi01_source_registry_` **`.json` + `.md`** |
| 0. Outcome-blind prereg freeze | `fclr_voloi01_prereg_` **`.json` + `.md`** (frozen BEFORE outcomes; `outcome_data_inspected_before_freeze: false`) |
| 1. Heavy evaluation triad | `fclr_voloi01_eval_` **`.py` + `.json` + `.md`** (3-block chronological walk-forward, 7-day purge/embargo, 342-coin ironflow_bulk development panel 2025-05..2026-04) |
| 2. Independent stdlib recompute | `fclr_voloi01_recompute_` **`.py` + `.json`** (separate code path, rebuilds from source registry) |
| 3. Evidence audit + gate alias | `fclr_voloi01_evidence_audit_` **`.json` + `.md`** + `evidence_audit_<UTC>.json` (gate-critical alias) |
| 3. Trigger check | `trigger_check_<UTC>.json` (non-empty) |

**Gate enforcement:** `scripts/check_handoff_heavywork_gate.py` will FAIL (exit 1) if any artifact is missing, zero-byte, or if the session does not contain this exact campaign's artifact set. Sessions predating 20261130T131500Z are grandfathered; **this session is NOT grandfathered**.

---

## DATA ON DISK (NO NETWORK, NO DOWNLOADS)

| Dataset | Path | Coverage | Verification |
|---|---|---|---|
| `candles_1h` | `research_state/data_cache/ironflow_bulk/candles_1h/2025-05..2026-04.parquet` | 342 coins | sha256 sidecars present |
| `funding` | `research_state/data_cache/ironflow_bulk/funding/2025-05..2026-04.parquet` | 342 coins | sha256 sidecars present |
| `open_interest` | `research_state/data_cache/ironflow_bulk/open_interest/2025-05..2026-04.parquet` | 342 coins | sha256 sidecars present |
| `liquidations` | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` | 342 coins | sha256 sidecars present |

**Development panel:** 2025-05..2026-04 (18 months, reusable per RESEARCH_PROMPT.md §14)
**Holdout (SEALED, EXHAUSTED):** 2026-05..2026-10 — opened ONCE for FCLR-001 in session_20261130T103000Z, verdict NOT_SUPPORTED. **DO NOT RE-READ, DO NOT RE-SCORE.**

---

## BLOCKED / EXHAUSTED — DO NOT RE-RUN

| Campaign | Verdict | Status |
|---|---|---|
| FCLR-VOL-BROAD-01/02 (mean log-RV QLIKE, 72h/168h) | NOT_SUPPORTED | CLOSED |
| FCLR-VOL-CORR-01 (correction-time/hazard) | NOT_SUPPORTED | CLOSED |
| FCLR-VOL-STRESS-01 (tail-exceedance) | NOT_SUPPORTED | CLOSED |
| FCLR-VOL-JUMP-01..04 (signed-jump magnitude/direction) | NOT_SUPPORTED | CLOSED |
| FCLR-LIVE-ARCHIVE-01..08 (Binance 5-symbol archive) | NOT_SUPPORTED | CLOSED |
| FCLR-FINAL-HOLDOUT-01 (ironflow_bulk 2026-05..2026-10 holdout) | NOT_SUPPORTED | CLOSED |
| FCLR-LIQ-CONTAGION-001/002 (cross-coin contagion) | NOT_SUPPORTED / UNRESOLVED | CLOSED |
| FCLR-POOLED-001 (pooled chrono-split) | NOT_SUPPORTED | CLOSED |
| Track A (observed liquidation labels) | STRUCTURALLY_BLOCKED | NO ADMISSIBLE SOURCE |

**Frontier exhaustion criterion met:** 8+ distinct confirmatory routes × 2 independent source families (ironflow_bulk/Hyperliquid + Binance public archive) = structural exhaustion per RESEARCH_PROMPT.md §16.

---

## GATE 4 REOPEN CONDITIONS (MACHINE-CHECKABLE — DO NOT ACT UNTIL SATISFIED)

| Condition | Priority | Required Evidence | Status |
|---|---|---|---|
| `GATE4_BRANCH_1` | 1 | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `{"fabricated": false, "status": "RESOLVED_VERIFIED"}` | OPEN (human/legal attestation required) |
| `NEW_OBSERVED_LIQUIDATION_SOURCE` | 2 | `research_state/<source>_admissibility_audit_<UTC>.{md,json}` with `blocks>=3`, `complete_month>=1`, `instruments>=5`, `observed_labels: true`, `status: "ADMISSIBLE"`, `unauthenticated: true` | OPEN |
| `HL_LABEL_EXTENSION` | 3 | `research_state/hl_label_extension_audit_<UTC>.{md,json}` — verified post-2026-10-31 observed ironflow labels, min 100 days | OPEN |
| `EXPANSION_ROBUSTNESS_REDO` | 4 | `research_state/expansion_robustness_redo_prereg_<UTC>.json` + evaluation — LOIO ≥6/8 subsets pass, placebo/permutation true effect >95th percentile | OPEN (conditional, non-priority) |

**No agent action can satisfy these.** They require external data, legal review, or new preregistered designs.

---

## HARD CONSTRAINTS (VIOLATION = GATE FAILURE)

1. **No network / no downloads** — all data is cached and sha256-verified
2. **No paid / credentialed / manual data access**
3. **No workflow / scheduler / poller additions**
4. **No fabricated provenance or outcomes**
5. **No threshold shopping or sealed-holdout reuse** — the 2026-05..2026-10 holdout is EXHAUSTED
6. **Root research_state/ md+json count ≤ 500** — all new artifacts MUST go under `session_<UTC>/`
7. **Stdlib only** — no numpy/pandas/pyarrow/requests; no pip install
8. **No relabeling exploratory as confirmatory**
9. **Frozen prereg must precede outcomes** — `outcome_data_inspected_before_freeze: false` in prereg JSON

---

## VERIFICATION COMMANDS (RUN BEFORE CLAIMING COMPLETION)

```bash
# 1. Campaign status (must show executable heavy work REMAINS for FCLR-VOL-OI-01)
python3 scripts/next_campaign_status.py

# 2. Handoff heavywork gate (must PASS / exit 0)
python3 scripts/check_handoff_heavywork_gate.py --json

# 3. Unit test suite (dep-light reproducibility gate: 48/48 OK)
python -m unittest tests.test_volatility_features_splits tests.test_synthetic_boundary_labels tests.test_trackc_panel_admissibility_audit tests.test_trackc_gap_repair_manifest tests.test_trackc_funding_schema_audit tests.test_trackc_panel_window_planner.TestPanelWindowPlanner.test_contiguous_sequences tests.test_trackc_panel_window_planner.TestPanelWindowPlanner.test_cli_smoke tests.test_trackc_panel_deep_audit_orchestrator tests.test_trackc_provenance_lineage -v
```

---

## PRIOR SESSION ARTIFACTS (FOR CONTEXT)

- `session_20261130T103000Z/` — FCLR-FINAL-HOLDOUT-01 complete package (13 artifacts, NOT_SUPPORTED)
- `session_20261129T181533Z/` — FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 complete package
- `session_20261129T123228Z/` — FCLR-VOL-BROAD-02 complete package
- `session_20261128T040000Z/` — FCLR-LIVE-ARCHIVE-08 complete package
- `research_state/experiment_frontier.json` — current frontier with FCLR-VOL-OI-01 at rank-0
- `research_state/fclr_final_structural_closure_20261125T161908.md` — terminal closure with reopen conditions
- `research_state/final_synthesis_report.md` — program-wide synthesis

---

## SUMMARY FOR NEXT AGENT

**The confirmatory program is terminal. The ONLY remaining heavy work is FCLR-VOL-OI-01 — testing whether open interest + observed-liquidation features improve broad-panel (342-coin) funding-conditioned volatility forecasts on the development panel.**

You must emit the full 13-artifact VOL_OI package under a fresh `session_<UTC>/` (UTC > 20261130T131500Z). The gate will reject any session that does not. All other paths are closed, exhausted, or blocked on external conditions no agent can satisfy.

**Do not idle. Do not run audits only. Do not re-run terminal endpoints. Execute FCLR-VOL-OI-01.**