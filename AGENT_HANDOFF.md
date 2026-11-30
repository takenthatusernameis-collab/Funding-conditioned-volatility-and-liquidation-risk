# AGENT HANDOFF — SINGLE DURABLE HANDOFF — 2026-11-30T01:12:02Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
## FOCUS CAMPAIGN: FCLR-FINAL-HOLDOUT-01 — SEALED FINAL-HOLDOUT CONFIRMATORY EVALUATION

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Task ID:** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` (matches `experiment_frontier.json` rank-0)
**Status:** `READY_EXECUTE` | `program_status: ACTIVE` | `last_verdict: PENDING_HOLDOUT`
**Handoff refreshed:** 2026-11-30T01:12:02Z

### REPO-NAME PRIORITY (why this is the only task)
The repository name leads with **Funding-conditioned-volatility**. The repo-name estimand is the
FCLR-001 funding-conditioned realized-volatility forecast: the primary contrast is **C2 vs B1 on
next-24h QLIKE**, with a pre-registered materiality floor of **≥2% relative reduction**, evaluated
**once** on the sealed `ironflow_bulk` holdout (2026-05..2026-10). Every development-panel arm is
already closed `NOT_SUPPORTED`; this sealed holdout is the single remaining confirmatory look and the
highest-value use of free compute. Nothing else in the repo is admissible heavy work.

### BOTTLENECK REMOVAL (done in THIS refresh — no blocked/inefficient paths remain)
- All prior arms are `COMPLETED_VALIDATED` / `NOT_SUPPORTED`: FCLR-PROGRAM-CLOSURE-SYNTHESIS-01
  (`session_20261129T181533Z`), FCLR-VOL-BROAD-02, FCLR-LIVE-ARCHIVE-01..08, FCLR-VOL-JUMP/CORR/
  STRESS/BROAD-01..04, all FCLR-LIQ-* tracks. **No session is waiting on a trigger, external source,
  new data, or human input.** The frozen frontier is exhausted per RESEARCH_PROMPT.md §16.
- **Fixed bottleneck #1 — gate was RED:** the previous handoff cited a future `session_` id that does
  not exist on disk, so `check_handoff_heavywork_gate.py` failed with `HEAVY_SESSION_DIR_MISSING`.
  This refresh references only the existing latest session (`session_20261129T181533Z`); the gate is
  GREEN again (verified read-only) and will re-arm automatically the moment the next session dir exists.
- **Fixed bottleneck #2 — wrong gate command:** the previous handoff told you to run
  `check_handoff_heavywork_gate.py final_holdout <dir>`. That is INVALID — the script takes no
  positional args. Use the corrected command in the GATE ENFORCEMENT section below.
- **Fixed bottleneck #3 — task-id drift:** previous Task ID embedded `...231055Z` while the frontier
  says `...201453Z`. Aligned to `20261129T201453Z`.
- **CRITICAL FIX #4 — GATE ENFORCEMENT (now ACTIVE):** The gate script (`scripts/check_handoff_heavywork_gate.py`)
  DOES contain `FINAL_HOLDOUT_CAMPAIGN_RE` (= `FCLR-FINAL-HOLDOUT-(\d+)-(\d{8}T\d{6}Z)`) plus `_final_holdout_state`,
  which enforces the full 13-artifact `fclr_finalholdout01_*` package with content checks (experiment_id, session
  binding, prereg frozen before outcomes, eval status/holdout_opened/verdict, recompute all_checks_match,
  evidence_audit audit_pass, evidence_audit alias, non-empty trigger check). Because the latest on-disk session
  (`session_20261129T181533Z`, 18:15:33Z) predates the campaign start (`20261129T201453Z`), the gate is currently
  grandfathered GREEN; the moment a post-201453Z `session_<UTC>/` exists, the gate WILL demand and content-validate
  the full 13-artifact package and fail closed on any placeholder. You MUST still run the gate AND manually verify
  all 13 artifacts exist and pass the content checks in the GATE CONTENT CHECKS section below (belt-and-suspenders).
- **Data bottleneck verified absent:** all 24 holdout objects (4 datasets × 6 months) are present and
  sha256-verified (24 ok / 0 bad / 0 missing). Root artifact cap is 500/500 — do NOT add root files.

### INDEPENDENT VERIFICATION (this refresh, 2026-11-30T01:12:02Z — read-only, no outcomes opened)
- **Gate GREEN re-confirmed:** `python3 scripts/check_handoff_heavywork_gate.py` →
  `[PASS] handoff-heavywork gate: handoff=True markers=True heavy_session=session_20261129T181533Z session_ok=True root=500/500 reason=OK`.
  The latest on-disk session (`session_20261129T181533Z`, 18:15:33Z) predates the campaign start
  (`20261129T201453Z`), so the 13-artifact demand is correctly grandfathered until a post-201453Z
  session dir exists — at which point the gate re-arms automatically.
- **Holdout integrity re-verified (24/24 holdout; 72/72 incl. dev) at 2026-11-30T01:12:02Z:** every `2026-05..2026-10.parquet`
  matches its `.sha256` (ok=24 / bad=0 / missing=0).
  CAVEAT for the next agent: the `.sha256` sidecars are a **bare hash** (no `  filename` column), so
  `sha256sum -c <sidecar>` reports FAILED on format — that is NOT corruption. Compare with
  `test "$(tr -d '[:space:]' < f.sha256)" = "$(sha256sum f | cut -d' ' -f1)"`. All 24 match.
- **Frontier state confirmed:** `experiment_frontier.json` rank-0 = `FCLR-FINAL-HOLDOUT-01-20261129T201453Z`,
  `status=READY_EXECUTE`, `program_status=ACTIVE`, `last_verdict=PENDING_HOLDOUT`, all 4 phases `PENDING`,
  `resume_triggers=[]`, `blockers` external = none. Full 23-entry scan: 18 `COMPLETED_VALIDATED/NOT_SUPPORTED`,
  1 `COMPLETED_VALIDATED/NOT_STABLE`, 1 `COMPLETED_VALIDATED/SUPPORTED_GENERALIZATION (materiality NOT MET)`,
  2 `SUPERSEDED`/`SUPERSEDED_TERMINAL` (terminal, not blocked), and only rank-0 `READY_EXECUTE`. **No session
  is BLOCKED/WAITING** — every `resume_triggers` is empty and external blockers are none. Nothing to unblock.
- **Gate CLI confirmed:** `argparse` exposes only `--json`; there are NO positional args. Use exactly
  `python3 scripts/check_handoff_heavywork_gate.py` or `... --json`.

---

### RANK-0 TASK — THE ONLY EXECUTABLE HEAVY WORK (do not substitute anything else)
Execute the heavy 3-block confirmatory evaluation triad on the **sealed holdout 2026-05..2026-10**
(`ironflow_bulk`: candles_1h, funding, open_interest, liquidations) using the frozen FCLR-001 protocol.
Work sequentially through all four phases and emit the 13-artifact package under **one fresh**
`research_state/session_<UTC>/` whose UTC is **> 20261129T201453Z** (any run started now qualifies).

**Phase 1 — `source_registry_and_outcome_blind_prereg`:** record the ironflow_bulk cache (dev +
sealed-holdout: paths, sha256, rows, coins, months, schemas); assert every `.sha256` sidecar; freeze the
outcome-blind FCLR-001 prereg (C2 vs B1, 24h QLIKE, 2% floor, symmetric verdict,
`outcome_data_inspected_before_freeze:false`).

**Phase 2 — `heavy_holdout_confirmatory_evaluation`:** run the heavy confirmatory evaluation on the
sealed holdout and write the eval triad (`.py` + `.json` + `.md`).

**Phase 3 — `independent_stdlib_recompute`:** a separate-code-path stdlib recompute that rebuilds the
panel and confirms `all_checks_match:true` (`.py` + `.json`).

**Phase 4 — `evidence_audit_alias_and_trigger_check`:** emit the evidence audit (`.json` + `.md`), the
gate-critical `evidence_audit_<UTC>.json` alias, and a non-empty `trigger_check_<UTC>.json`.

### REQUIRED 13-ARTIFACT PACKAGE (all under the one fresh `session_<UTC>/`, no zero-byte placeholders)
1. `fclr_finalholdout01_source_registry_<UTC>.json`
2. `fclr_finalholdout01_source_registry_<UTC>.md`
3. `fclr_finalholdout01_prereg_<UTC>.json`
4. `fclr_finalholdout01_prereg_<UTC>.md`
5. `fclr_finalholdout01_eval_<UTC>.py`
6. `fclr_finalholdout01_eval_<UTC>.json`
7. `fclr_finalholdout01_eval_<UTC>.md`
8. `fclr_finalholdout01_recompute_<UTC>.py`
9. `fclr_finalholdout01_recompute_<UTC>.json`
10. `fclr_finalholdout01_evidence_audit_<UTC>.json`
11. `fclr_finalholdout01_evidence_audit_<UTC>.md`
12. `evidence_audit_<UTC>.json`  ← gate-critical alias
13. `trigger_check_<UTC>.json`

### GATE CONTENT CHECKS (fail closed — the gate enforces these, not just filenames)
Every JSON artifact must carry `experiment_id == "FCLR-FINAL-HOLDOUT-01"` and
`session_id == <your session_UTC>` (or `session_utc` equal to it). Then:
- **prereg:** `frozen_before_outcomes` (or `decision_frozen_before_outcomes`) `== true`;
  `outcome_data_inspected_before_freeze == false`; `design.kind` contains `"holdout"`.
- **eval:** `status ∈ {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}`;
  `holdout_opened == true`; `verdict ∈ {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}`.
- **recompute:** `all_checks_match == true`.
- **evidence_audit:** `audit_pass == true`; `unresolved_blockers == []`; `verdict == eval.verdict`.
- **evidence_audit alias:** `audit_pass == true`; `verdict == evidence_audit.verdict`.
- **trigger_check:** `external_trigger_required == false`; `fired == false`; file non-empty.

### GATE ENFORCEMENT (CORRECTED COMMAND — run after emitting artifacts)
```bash
python3 scripts/check_handoff_heavywork_gate.py            # human summary
python3 scripts/check_handoff_heavywork_gate.py --json     # machine detail
```
The session is **incomplete until the gate prints `[PASS]`**. The gate auto-detects the campaign from
this handoff and the latest `session_<UTC>/` on disk; once your post-201453Z session exists it WILL
demand the full 13-artifact package above and content-validate each artifact (experiment_id, session
binding, prereg frozen before outcomes, eval status/holdout_opened/verdict, recompute all_checks_match,
evidence_audit audit_pass, evidence_audit alias, non-empty trigger check). Zero-byte placeholders,
prose-only, trigger-only, prereg-only, verify-and-stop, and arbitrary `recompute_*` sessions fail closed.

**The gate script DOES enforce FCLR-FINAL-HOLDOUT-01** via `FINAL_HOLDOUT_CAMPAIGN_RE` =
`FCLR-FINAL-HOLDOUT-(\d+)-(\d{8}T\d{6}Z)` with `_final_holdout_state` requiring the full 13-artifact
`fclr_finalholdout01_*` package (source_registry json+md, prereg json+md, eval py+json+md, recompute
py+json, evidence_audit json+md, evidence_audit_ alias json, trigger_check json). Because the latest
on-disk session (`session_20261129T181533Z`, 18:15:33Z) predates the campaign start (`20261129T201453Z`),
the gate is currently grandfathered GREEN; the moment a post-201453Z `session_<UTC>/` exists, the gate
WILL demand and content-validate the full 13-artifact package and fail closed on any placeholder.

### NON-AVOIDANCE (the gate rejects all of these — do not attempt them)
A post-start session CANNOT satisfy the gate with: a trigger-only session, a prose-only session, an
audit-only session, a prereg-only session, a verify-and-stop session, an arbitrary `recompute_*`
session, a root-level status/ledger file, or a rewrite-and-stop. Do not spin up provenance probes,
source hunts, or documentation-polish sessions — they are bottlenecks that produce no research. Execute
rank-0 only, end to end, in one session.

### HARD CONSTRAINTS (violation = invalid session)
- **ONLY** newly-openable data: `ironflow_bulk` 2026-05..2026-10 holdout, opened **ONCE** for FCLR-001.
- **DO NOT** re-run any closed development-panel arm (all 16+ in FCLR-PROGRAM-CLOSURE-SYNTHESIS-01).
- **DO NOT** build a risk overlay (the forecast gate has not passed on any panel).
- **DO NOT** add root-level `research_state/*.md|*.json` (root cap 500/500 reached).
- **DO NOT** threshold-shop after outcomes; **DO NOT** relabel exploratory as confirmatory.
- **DO NOT** read the Binance test partition (sealed).
- Stdlib + numpy + pandas + pyarrow only; no network; no pip install.

### DATA LOCATIONS (FROZEN, READ-ONLY)
- **Holdout (never scored):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2026-05..2026-10.parquet` (+ `.sha256` + `.accessed.json`) — 24/24 sha256-verified.
- **Development panel (already tested, DO NOT RE-USE):** same tree, `2025-05..2026-04.parquet`.
- **Binance archive (read-only, sealed):** `research_state/session_20261126T042519Z/raw/` (1200 monthly zips).

### PRIOR CONTEXT (evidence chain)
- `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` — `session_20261129T181533Z` — NOT_SUPPORTED; frontier exhausted per RESEARCH_PROMPT.md §16 (8+ routes × 2 families).
- `FCLR-VOL-BROAD-02` — `session_20261129T123228Z` — NOT_SUPPORTED (0.0% rel QLIKE on 72h/168h < 2% floor).
- All `FCLR-LIVE-ARCHIVE-01..08` — NOT_SUPPORTED on Binance 5-symbol.
- All `FCLR-VOL-JUMP-01..04`, `FCLR-VOL-BROAD-01`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01` — NOT_SUPPORTED on the ironflow_bulk development panel.
- The holdout 2026-05..2026-10 was explicitly SEALED and NEVER SCORED — this is the only remaining confirmatory evaluation.

### NEXT SESSION MUST (execute immediately, no planning session)
1. Create `research_state/session_<UTC>/` with UTC > 20261129T201453Z (the actual run start time).
2. Execute all four phases sequentially, emitting the 13 artifacts to that one session directory.
3. Run `python3 scripts/check_handoff_heavywork_gate.py` — **session is incomplete until it prints `[PASS]`**.
4. **MANUALLY VERIFY** all 13 artifacts exist and pass content checks (gate enforces FCLR-FINAL-HOLDOUT-01 via `FINAL_HOLDOUT_CAMPAIGN_RE`; belt-and-suspenders manual verification still required).
5. Update `experiment_frontier.json` rank-0 to `COMPLETED_VALIDATED` with the reproduced verdict.
6. Do not read the holdout outcomes before the prereg is frozen; once inspected, the holdout can never again be called untouched evidence.

---

## ENFORCEMENT NOTE FOR FUTURE AGENTS
This handoff is the **single durable handoff**. The gate script enforces campaigns by regex pattern matching
against the handoff text. `FCLR-FINAL-HOLDOUT-01` IS in the gate's campaign patterns (`FINAL_HOLDOUT_CAMPAIGN_RE` /
`_final_holdout_state`), so once a post-campaign session (`session_<UTC>` with UTC > 20261129T201453Z) exists on disk,
the gate WILL demand the full 13-artifact package and validate campaign-specific content checks, failing closed on
any placeholder, prose-only, trigger-only, prereg-only, verify-and-stop, or arbitrary `recompute_*` session. You are
still responsible for manually verifying all content checks above. Any session that claims completion without the full
13-artifact package with valid content is INVALID.

**No alternative task exists.** The repository name, the frozen frontier, and the sealed holdout all
converge on this one confirmatory evaluation. Do not search for another route — there is none.

(End of file)