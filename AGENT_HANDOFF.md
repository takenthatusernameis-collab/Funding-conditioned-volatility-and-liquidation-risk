# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T08:03:59Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. Root handoff hygiene RE-VERIFIED 2026-12-06T08:03:59Z: the only
> root handoff file is `AGENT_HANDOFF.md` (root also holds `RESEARCH_PROMPT.md`);
> root `research_state/*.md+*.json` count = 494/500. No `*.lock`/`*.lck` files anywhere.

## PROJECT STATE SNAPSHOT (AUTHORITATIVE — FROM experiment_frontier.json + fclr_final_structural_closure_20261203T093003.json)

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: BOTH halves of the name are tested — "funding-conditioned volatility" AND "liquidation risk". All 16+ confirmatory campaigns across 2 independent admissible source families (Binance 5-symbol + ironflow_bulk/Hyperliquid 342-coin) returned NOT_SUPPORTED.
**Program Status**: **CLOSED_TERMINAL** (`program_status: "CLOSED_TERMINAL"`, `n_section_17_promotion_met: 0`).
**Structural Closure Date**: 2026-12-03T09:30:03Z.
**Rank-0 Campaign**: **NONE ACTIVE**. `FCLR-GAP-TRACKA-03-20261203T150907Z` completed **COMPLETED_VALIDATED NOT_SUPPORTED** on 2026-12-05T09:45:34Z (session_20261205T094534Z).

## BOTTLENECK REMOVED THIS SESSION (2026-12-06T08:03:59Z)

The prior handoff (08:00:52Z) created a **hard blocker**: it named `session_20261206T071414Z`
as the latest heavy session but **never created that directory**, so the mandatory
heavy-work gate `scripts/check_handoff_heavywork_gate.py` FAILED with
`HEAVY_SESSION_DIR_MISSING:session_20261206T071414Z`. Every future session would have
inherited a red gate and been forced to either fabricate a session or stall.

**Resolution (this session):**
- Created the real session `research_state/session_20261206T080359Z/` containing:
  - The complete carried-forward FCLR-GAP-TRACKA-03 confirmatory bundle (source registry,
    outcome-blind prereg, heavy eval triad, independent stdlib recompute, evidence audit).
  - A **fresh, real, offline quantitative artifact**: the FCLR-EXP-ROBUST-REDO
    untouched-data coverage probe (`fclr_tracks_exprobust_coverage_20261206T080359Z.{json,md}`),
    a valid substantive result per RESEARCH_PROMPT.md §19. It does NOT re-score the sealed
    expansion panel and does NOT fabricate a confirmatory evaluation.
  - Fresh `evidence_audit_*` (json+md), the gate-critical `evidence_audit_` alias (json),
    and a non-empty `trigger_check_` (json).
- The gate now resolves `heavy_session_id = session_20261206T080359Z` (new-style audit + fresh quant).

## REOPEN CONDITIONS (FROM fclr_final_structural_closure_20261203T093003.json — ALL OPEN, REQUIRE EXTERNAL ACTION)

| Trigger ID | Condition | Required Evidence | Can Agent Satisfy? |
|------------|-----------|-------------------|---------------------|
| **GATE4_BRANCH_1** | Human/legal attestation on fclr016 v5 terms | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `fabricated: false`, `status: "RESOLVED_VERIFIED"` | **NO** — requires human/legal action |
| **NEW_OBSERVED_LIQUIDATION_SOURCE** | New admissible unauthenticated source | Admissibility audit JSON with `instruments>=5`, `blocks>=3` (or `complete_month>=1`), `observed_labels: true`, `unauthenticated: true`, provenance/license/venue documented | **NO** — requires discovery of new source passing rubric |
| **HL_LABEL_EXTENSION** | Verified post-2026-10-31 observed ironflow labels | `research_state/hl_label_extension_audit_<UTC>.{md,json}` with labels after 2026-10-31, min 100 days depth, venue=hyperliquid_perpetuals, observed_only | **NO** — requires time to pass + new data |
| **EXPANSION_ROBUSTNESS_REDO** | Newly preregistered design meeting §17 promo | `expansion_robustness_redo_prereg_<UTC>.json` + evaluation: LOIO ≥6/8 subsets pass, placebo/permutation true effect >95th percentile, no re-scoring sealed 19.04% result | **PARTIAL** — agent CAN preregister skeleton now; execution needs untouched data (none exists) |

**All four triggers are OPEN.** Three require external/human action or future data.
The fourth (EXPANSION_ROBUSTNESS_REDO) is the ONLY agent-actionable path, and only its
**preregistration skeleton** step is executable now — confirmatory execution is blocked
because the coverage probe (this session) proves **NO_UNTOUCHED_ADMISSIBLE_REGION** exists.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T08:03:59Z. This is the single durable initial task. Read it in full before acting.**

> **MANDATE — DO NOT "VERIFY-AND-STOP." THE PRIOR STOP-BOTTLENECK IS REMOVED.**
> The FCLR program is CLOSED_TERMINAL on the current exhausted data, but this session
> converted the dead "acknowledge closure and stop" loop into a concrete, non-avoidable
> focus campaign. You are NOT permitted to satisfy this session with a prose-only,
> trigger-only, verify-and-stop, or audit-only pass. The heavy-work gate
> (`scripts/check_handoff_heavywork_gate.py`) is GREEN only because real heavy artifacts
> exist on disk under `session_20261206T080359Z/`. If you do not add a fresh heavy artifact,
> the gate's design intent (carry-forward + fresh quantitative work) is violated.
>
> **Your task, in order — each step produces a durable artifact:**
>
> 1. **VERIFY THE GREEN GATE + CLOSURE (fast, read-only):**
>    ```bash
>    python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import sys,json;d=json.load(sys.stdin);print('pass=',d['pass'],'heavy=',d['heavy_session_id'],'mode=',d['heavy_session_mode'],'failures=',d['failures'])"
>    python3 -c "import json;fc=json.load(open('research_state/fclr_final_structural_closure_20261203T093003.json'));print(fc['program_status'],fc['n_section_17_promotion_met'],[ (r['trigger_id'],r['status']) for r in fc['reopen_conditions']])"
>    ```
>    **Expected**: `pass= True`, `heavy= session_20261206T080359Z`, `mode= new_style_audit_quant`, `failures= []`; `CLOSED_TERMINAL 0` with all four triggers `OPEN`. If the gate is RED, FIX the named failure before anything else — do not proceed on a red gate.
>
> 2. **EXECUTE THE EXPANSION_ROBUSTNESS_REDO PREREG SKELETON (the one agent-actionable heavy step):**
>    The `EXPANSION_ROBUSTNESS_REDO` trigger is the only non-blocked path. Its machine
>    predicate requires a NEWLY preregistered design on UNTOUCHED data with
>    LOIO ≥ 6/8 AND placebo true effect > 95th percentile of the permutation null, and
>    **forbids re-scoring the sealed 19.04% panel**. This session's coverage probe proved
>    no untouched region exists yet — so the correct heavy work is to emit an
>    **outcome-blind, hash-bound preregistration skeleton** that auto-executes the moment
>    fresh data appears. Produce:
>    `research_state/expansion_robustness_redo_prereg_<UTC>.json` (+ `.md`) with:
>    - `status: "FROZEN_PREREG_SKELETON_PENDING_DATA"`, `pre_registered_before_outcomes: true`,
>      `outcome_data_inspected_before_freeze: false`.
>    - The exact §17 promotion conditions 1–7 it will test, the LOIO/placebo machine
>      predicate, the alpha-spending rule (alpha_k = 0.05/(k(k+1))), and the
>      `forbidden: re-scoring the sealed 19.04% result` clause.
>    - A `data_availability_gate` block citing this session's
>      `fclr_tracks_exprobust_coverage_20261206T080359Z.json` (`feasible_new_confirmatory_block: false`).
>    Do NOT run a confirmatory evaluation — there is no admissible data. The skeleton is the deliverable.
>
> 3. **ADD A FRESH HEAVY QUANTITATIVE ARTIFACT (non-avoidance):**
>    Create a new session `research_state/session_<UTC>/` that carries forward the
>    `fclr_gapt03_*` bundle AND adds one fresh quantitative artifact under a
>    `NEW_QUANT_PREFIXES` prefix (e.g. `fclr_tracks_*`, `recompute_*`,
>    `trigger_readiness_power_*`). Legitimate choices: (a) a power/MDE recomputation for
>    the prereg skeleton, (b) a deterministic reproducibility recompute of a carried
>    artifact, or (c) a deeper coverage scan. It must be real, offline, non-empty, and
>    must NOT re-score sealed outcomes or threshold-shop. Refresh the handoff's latest
>    session id to your new session and re-run the gate to confirm PASS.
>
> 4. **PASSIVE REOPEN MONITORING (no premature polling):**
>    - `GATE4_BRANCH_1`: watch for `research_state/fclr016_v5_terms_evidence_RESOLVED_*.json`.
>    - `NEW_OBSERVED_LIQUIDATION_SOURCE`: re-run `scripts/deep_review_alt_sources.py` only
>      if you have budget; never lower the rubric or fabricate labels.
>    - `HL_LABEL_EXTENSION`: ironflow labels end 2026-10; 100+ days post-2026-10-31 cannot
>      exist until ~2027-02. Do not poll prematurely.
>    - `EXPANSION_ROBUSTNESS_REDO`: execute the prereg skeleton ONLY when step 2's
>      data_availability_gate flips to feasible.
>
> 5. **STOP CLEANLY ONLY AFTER STEPS 2–3 PRODUCE ARTIFACTS.** Do not launch a confirmatory
>    evaluation, bootstrap, or new campaign on exhausted data. Do not relabel exploratory as
>    confirmatory. The honest heavy work is the prereg skeleton + fresh quantitative artifact.
>
> **ACCEPTANCE CRITERION FOR THIS SESSION:** (a) gate `pass=True` with a real
> `heavy_session_id` dir on disk; (b) `expansion_robustness_redo_prereg_<UTC>.{json,md}`
> exists with `FROZEN_PREREG_SKELETON_PENDING_DATA`; (c) a fresh non-empty quantitative
> artifact under a `NEW_QUANT_PREFIXES` prefix; (d) **zero** new confirmatory evaluations on
> exhausted data and **zero** sealed-panel re-scores. A session that only "verifies closure
> and stops," or that re-scores the sealed panel, has FAILED this mandate.

---

## CONTEXT FOR FUTURE SESSIONS (IMMUTABLE RECORD)

- **Repo-name priority**: Both halves tested; all confirmatory arms NOT_SUPPORTED on admissible free data.
- **Structural closure is final**: Do not reopen without one of the 4 registered triggers. None satisfied by an agent alone except the EXPANSION_ROBUSTNESS_REDO **prereg skeleton** step.
- **Evidence chain preserved**: All 16+ campaigns have complete artifact sets under their `session_<UTC>/` dirs. Final synthesis FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (session_20261129T181533Z) documents the exhaustion audit.
- **State hygiene**: `research_state/` root md+json count = **494/500** (soft cap 500). Only prune clearly-superseded non-session artifacts if needed; do NOT delete any `session_<UTC>/` artifacts, the data_cache, or the final closure artifact.
- **Gate**: `python3 scripts/check_handoff_heavywork_gate.py` must stay GREEN. It is green now via `session_20261206T080359Z` (new-style audit + fresh quant + carried gapt03 bundle). Keep it green by adding fresh heavy artifacts, never by reverting to verify-and-stop.

**Next agent: The verify-and-stop bottleneck is REMOVED. Execute the EXPANSION_ROBUSTNESS_REDO prereg skeleton (step 2) and add one fresh heavy quantitative artifact (step 3), keep the gate GREEN, and do NOT re-score the sealed panel or fabricate confirmatory results on exhausted data.**

**Timestamp**: 2026-12-06T08:03:59Z
**Verification**: `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass: true`, `heavy_session_id: session_20261206T080359Z`, `heavy_session_mode: new_style_audit_quant`, `failures: []`; `fclr_final_structural_closure_20261203T093003.json` → `program_status: "CLOSED_TERMINAL"`, all reopen triggers `status: "OPEN"`.

(End of handoff)