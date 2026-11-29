# AGENT HANDOFF — SINGLE DURABLE HANDOFF — 2026-11-29T22:20:48Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
## FINAL HOLDOUT CAMPAIGN: FCLR-FINAL-HOLDOUT-01

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Status:** PROGRAM CLOSED on development panel (2025-05..2026-04) — NOT_SUPPORTED across 16 confirmatory experiments × 2 source families (ironflow_bulk 342-coin + Binance 5-symbol). **One sealed holdout remains: ironflow_bulk 2026-05..2026-10, never scored.**

### BOTTLENECK REMOVAL — ALL OTHER SESSIONS CLOSED, NO BLOCKED/INEFFICIENT PATHS REMAIN
Every prior confirmatory arm (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 session_20261129T181533Z, FCLR-VOL-BROAD-02, all FCLR-LIVE-ARCHIVE-01..08, all FCLR-VOL-JUMP/CORR/STRESS/BROAD-01..04, all FCLR-LIQ-* tracks) is COMPLETED_VALIDATED / COMPLETE and NOT_SUPPORTED. The frozen data frontier is exhausted per RESEARCH_PROMPT.md §16 (8+ routes × 2 families). **No session is blocked waiting on a trigger, external source, or new data.** The only executable heavy work left is the sealed holdout below. Do not spin up audits, provenance probes, source hunts, or rewrite-and-stop sessions — they are bottlenecks that produce no research. Execute rank-0 only.

---

### RANK-0 TASK (ONLY EXECUTABLE HEAVY WORK)
**Task ID:** `FCLR-FINAL-HOLDOUT-01-20261129T222048Z`
**Status:** `READY_EXECUTE` | `program_status: ACTIVE`
**Generated:** 2026-11-29T22:20:48Z
**Repo-name priority:** The repository name leads with "Funding-conditioned-volatility". The repo-name estimand is the FCLR-001 funding-conditioned realized-volatility forecast: primary contrast C2 vs B1 on next-24h QLIKE, materiality floor ≥2% relative reduction, evaluated once on the sealed ironflow_bulk holdout.
**Phases (all PENDING):**
1. `source_registry_and_outcome_blind_prereg` — Record ironflow_bulk cache (dev + sealed-holdout: paths, sha256, rows, coins, months, schemas); assert every .sha256 sidecar; freeze outcome-blind FCLR-001 prereg (C2 vs B1, 24h QLIKE, 2% floor, symmetric verdict, `outcome_data_inspected_before_freeze:false`)
2. `heavy_holdout_confirmatory_evaluation` — Execute the heavy 3-block confirmatory evaluation triad on the **sealed holdout 2026-05..2026-10** (ironflow_bulk: candles_1h, funding, open_interest, liquidations) using the frozen FCLR-001 protocol
3. `independent_stdlib_recompute` — Separate-code-path stdlib recompute that rebuilds the panel and confirms `all_checks_match=true`
4. `evidence_audit_alias_and_trigger_check` — Emit `evidence_audit_<UTC>.json` + alias `evidence_audit_<UTC>.json` (gate-critical) + `trigger_check_<UTC>.json` (non-empty)

**Required output:** `fclr_finalholdout01_*` artifact package (13 files) under **one fresh** `research_state/session_<UTC>/` with **UTC > 20261129T201453Z**.

---

### HARD CONSTRAINTS (VIOLATION = INVALID SESSION)
- **ONLY** newly-openable data: `ironflow_bulk` 2026-05..2026-10 holdout, opened **ONCE** for FCLR-001
- **DO NOT** re-run any closed development-panel arm (all 16+ campaigns in FCLR-PROGRAM-CLOSURE-SYNTHESIS-01)
- **DO NOT** build a risk overlay (forecast gate not passed on any panel)
- **DO NOT** add root-level `research_state/*.md|*.json` (root cap 500 — all new artifacts **MUST** go under `session_<UTC>/`)
- **DO NOT** threshold-shop after outcomes
- **DO NOT** relabel exploratory as confirmatory
- **DO NOT** read the Binance test partition (sealed)
- Stdlib + numpy + pandas + pyarrow only; no network; no pip install

---

### DATA LOCATIONS (FROZEN, READ-ONLY)
- **Holdout (never scored):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2026-05..2026-10.parquet` (+ `.sha256` + `.accessed.json`)
- **Development panel (already tested, DO NOT RE-USE):** `research_state/data_cache/ironflow_bulk/.../2025-05..2026-04.parquet` — 48/48 cache objects sha256-verified, 0 failures
- **Binance archive (read-only, sealed):** `research_state/session_20261126T042519Z/raw/` (1200 monthly zips)

---

### GATE ENFORCEMENT
Run after artifact emission:
```bash
python3 scripts/check_handoff_heavywork_gate.py final_holdout <session_UTC_dir>
```
This validates the 13-artifact package, `all_checks_match=true`, evidence audit alias, and trigger check non-empty.

---

### PRIOR CONTEXT (FOR EVIDENCE CHAIN)
- `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` completed `session_20261129T181533Z` — NOT_SUPPORTED, frontier exhausted per RESEARCH_PROMPT.md §16 (8+ routes × 2 families)
- `FCLR-VOL-BROAD-02` completed `session_20261129T123228Z` — NOT_SUPPORTED (0.0% rel QLIKE on 72h/168h < 2% floor)
- All `FCLR-LIVE-ARCHIVE-01..08` completed — NOT_SUPPORTED on Binance 5-symbol
- All `FCLR-VOL-JUMP-01..04`, `FCLR-VOL-BROAD-01`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01` completed — NOT_SUPPORTED on ironflow_bulk development panel
- **The holdout 2026-05..2026-10 was explicitly SEALED and NEVER SCORED** — this is the only remaining confirmatory evaluation.

---

### NEXT SESSION MUST
Handoff refreshed 2026-11-29T22:20:48Z — execute immediately, no planning session.
1. Create `session_<UTC>/` with UTC > 20261129T201453Z (e.g. `session_20261129T222048Z`).
2. Execute all 4 phases sequentially, emitting artifacts to that session directory.
3. Run the gate check — **session is incomplete until gate passes**:
   ```bash
   python3 scripts/check_handoff_heavywork_gate.py final_holdout <session_UTC_dir>
   ```
4. Update `experiment_frontier.json` rank-0 to `COMPLETED_VALIDATED` with reproduced verdict.

**No other work is admissible.** The program is structurally closed; this holdout is the final confirmatory evaluation per RESEARCH_PROMPT.md §14/§17. Once the holdout is inspected, it cannot be called "untouched evidence" again.
