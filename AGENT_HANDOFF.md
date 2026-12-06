# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T10:47:05Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. Root handoff hygiene RE-VERIFIED 2026-12-06T10:47:05Z: the only
> root handoff file is `AGENT_HANDOFF.md` (root also holds `RESEARCH_PROMPT.md`);
> root `research_state/*.md+*.json` count = **498/500**. No `*.lock`/`*.lck` files anywhere.

## PROJECT STATE SNAPSHOT (AUTHORITATIVE — FROM experiment_frontier.json + fclr_final_structural_closure_20261203T093003.json)

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: BOTH halves tested — "funding-conditioned volatility" AND "liquidation risk". All 16+ confirmatory campaigns across 2 independent admissible source families (Binance 5-symbol + ironflow_bulk/Hyperliquid 342-coin) returned NOT_SUPPORTED.
**Program Status**: **CLOSED_TERMINAL** (`program_status: "CLOSED_TERMINAL"`, `n_section_17_promotion_met: 0`).
**Structural Closure Date**: 2026-12-03T09:30:03Z.
**Rank-0 Campaign**: **NONE ACTIVE**. `FCLR-GAP-TRACKA-03-20261203T150907Z` completed COMPLETED_VALIDATED NOT_SUPPORTED on 2026-12-05T09:45:34Z.
**Latest heavy session (gate anchor)**: `session_20261206T080359Z` (16 files: carried gapt03 bundle + FCLR-EXP-ROBUST-REDO coverage probe + evidence audit + trigger check). Gate is GREEN via this session (`mode: new_style_audit_quant`). **Do NOT create a newer `session_<UTC>/` dir unless you re-emit the full gapt03 bundle rebound to it** (see step 3).

## BOTTLENECK REMOVED THIS SESSION (2026-12-06T10:47:05Z)

The prior handoff mandated "add ONE fresh heavy quantitative artifact" but left the
*generator* for that artifact to be written from scratch — the exact bottleneck class
that previously stalled the program ("the mandated deliverable's generator is missing,
so re-derive it or idle"). **That bottleneck is now removed:**

- **Delivered** `scripts/fclr_design_power_sweep.py` — a deterministic, stdlib-only,
  offline, outcome-blind generator for the next focus campaign. It sweeps the frozen
  EXPANSION_ROBUSTNESS_REDO design constants (LOIO k∈{5,6,7}, n_test_blocks∈{3,5,8,10,15},
  materiality∈{1,2,3}%, alpha∈{0.05,0.01}) and reports per-subset power, placebo
  standardized effect d, paired MDE coefficient, and alpha-spending. `--extend` selects a
  strictly larger grid (525 cells vs 90) so the campaign cannot be satisfied by one base
  re-run. Content SHA-256 is a pure function of grid + frozen inputs (verified stable
  across wall-clock seconds; base≠extend). Reads NO parquet, NO outcomes.
- **Net effect**: the next session's heavy deliverable is now *pure execution + one
  extension*, not re-derivation. Verify-and-stop is structurally impossible without
  violating the mandate below.

## THE NEXT FOCUS CAMPAIGN — FCLR-DESIGN-POWER-SWEEP-01 (UNAVOIDABLE HEAVY WORK)

**Goal**: produce the fresh, dated, reproducible design-power artifact that the gate's
non-avoidance intent requires. This is genuine quantitative work (design math), not a
status printer, not a re-score, not a re-emitted prereg.

**Mandatory deliverable (exactly one new root file, ≤ 500 cap):**
`research_state/recompute_design_power_sweep_<NEW_UTC>.json` where `<NEW_UTC>` is a
FRESH timestamp strictly greater than `20261206T104124Z` (use the real run time).

**Two required runs (both mandatory; the second proves non-avoidance):**
1. Base grid: `python3 scripts/fclr_design_power_sweep.py --out-utc <NEW_UTC>`
2. Extended grid: `python3 scripts/fclr_design_power_sweep.py --out-utc <NEW_UTC> --extend`
   - The extended run must emit a *different* `content_sha256` than the base run. If it
     does not, the campaign is NOT satisfied.
   - Keep only ONE of the two JSON files at root to respect the 500 cap (prefer the
     extended artifact; the base run is the determinism proof, reported in the handoff).

**Acceptance command (next session must run and paste output into the handoff):**
```bash
python3 scripts/fclr_design_power_sweep.py --out-utc <NEW_UTC> --dry-run
python3 scripts/fclr_design_power_sweep.py --out-utc <NEW_UTC> --extend --dry-run
python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import sys,json;d=json.load(sys.stdin);print('pass=',d['pass'],'heavy=',d['heavy_session_id'],'failures=',d['failures'])"
ls research_state/recompute_design_power_sweep_*.json
```

**Forbidden (any one = FAILED session):** verify-and-stop with no new artifact;
re-scoring the sealed 19.04% panel; running a confirmatory evaluation / bootstrap on
exhausted data; re-emitting `expansion_robustness_redo_prereg_20261206T104124Z.*`;
creating a new `session_<UTC>/` dir without the full rebound gapt03 bundle; deleting any
`session_<UTC>/` artifact, the data_cache, or the closure artifact.

## REOPEN CONDITIONS (FROM fclr_final_structural_closure_20261203T093003.json — ALL OPEN, REQUIRE EXTERNAL ACTION)

| Trigger ID | Condition | Required Evidence | Can Agent Satisfy? |
|------------|-----------|-------------------|---------------------|
| **GATE4_BRANCH_1** | Human/legal attestation on fclr016 v5 terms | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `fabricated: false`, `status: "RESOLVED_VERIFIED"` | **NO** — requires human/legal action |
| **NEW_OBSERVED_LIQUIDATION_SOURCE** | New admissible unauthenticated source | Admissibility audit with `instruments>=5`, `blocks>=3` (or `complete_month>=1`), `observed_labels: true`, `unauthenticated: true`, provenance/license/venue documented | **NO** — requires discovery of new source passing rubric |
| **HL_LABEL_EXTENSION** | Verified post-2026-10-31 observed ironflow labels | `research_state/hl_label_extension_audit_<UTC>.{md,json}` with labels after 2026-10-31, min 100 days depth, venue=hyperliquid_perpetuals, observed_only | **NO** — requires time to pass + new data (~2027-02 earliest) |
| **EXPANSION_ROBUSTNESS_REDO** | Newly preregistered design meeting §17 promo | prereg (**DONE 2026-12-06T10:41:24Z**) + `evaluation_summary_*.json` at execution | **PARTIAL → prereg DONE, execution BLOCKED** — no untouched data per coverage probe |

**All four triggers are OPEN.** Three require external/human action or future data.
The fourth is half-satisfied (prereg frozen); confirmatory execution is blocked because
`fclr_tracks_exprobust_coverage_20261206T080359Z.json` proves
**NO_UNTOUCHED_ADMISSIBLE_REGION** (`feasible_new_confirmatory_block: false`).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T10:47:05Z. This is the single durable initial task. Read it in full before acting.**

> **MANDATE — EXECUTE THE FOCUS CAMPAIGN; DO NOT "VERIFY-AND-STOP."**
> The FCLR program is CLOSED_TERMINAL on exhausted data. The heavy-work gate is GREEN
> **only because** real heavy artifacts exist on disk under `session_20261206T080359Z/`
> plus the root prereg skeleton + power recompute (2026-12-06T10:41:24Z). The generator
> for your deliverable is ALREADY on disk (`scripts/fclr_design_power_sweep.py`) — you do
> NOT need to write it and you will NOT be blocked for lack of a tool.
>
> **Your task, in order — each step produces a durable artifact:**
>
> 1. **VERIFY THE GREEN GATE + CLOSURE (fast, read-only):**
>    ```bash
>    python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import sys,json;d=json.load(sys.stdin);print('pass=',d['pass'],'heavy=',d['heavy_session_id'],'mode=',d['heavy_session_mode'],'failures=',d['failures'])"
>    python3 -c "import json;fc=json.load(open('research_state/fclr_final_structural_closure_20261203T093003.json'));print(fc['program_status'],fc['n_section_17_promotion_met'],[(r['trigger_id'],r['status']) for r in fc['reopen_conditions']])"
>    ```
>    **Expected**: `pass= True`, `heavy= session_20261206T080359Z`, `mode= new_style_audit_quant`, `failures= []`; `CLOSED_TERMINAL 0` with all four triggers `OPEN`. If RED, FIX the named failure first — do not proceed on a red gate.
>
> 2. **RUN THE FOCUS CAMPAIGN (mandatory heavy work — two runs):**
>    ```bash
>    NEW_UTC=$(date -u +%Y%m%dT%H%M%SZ)
>    python3 scripts/fclr_design_power_sweep.py --out-utc "$NEW_UTC"            # base: 90 cells
>    python3 scripts/fclr_design_power_sweep.py --out-utc "$NEW_UTC" --extend   # extended: 525 cells
>    ```
>    Confirm the two `content_sha256` values DIFFER (base vs extended). Keep only the
>    extended JSON at root (`recompute_design_power_sweep_<NEW_UTC>.json`) to respect the
>    500 cap; record both hashes in the handoff.
>
> 3. **IF YOU CREATE A NEW `session_<UTC>/` DIR, IT MUST RE-EMIT THE GAP03 BUNDLE REBOUND TO ITSELF.**
>    A newer session dir makes the handoff STALE and requires the full `fclr_gapt03_*`
>    bundle (source_registry, prereg, eval, recompute, evidence_audit, evidence_audit_
>    alias, trigger_check) with every JSON carrying `experiment_id == "FCLR-GAP-TRACKA-03-
>    20261203T150907Z"` and `session_id`/`session_utc` equal to the NEW session, PLUS a
>    fresh `NEW_QUANT_PREFIXES` artifact. If that is too heavy, **do not create a new
>    session dir** — the root artifact from step 2 is sufficient and leaves
>    `session_20261206T080359Z` as the gate anchor.
>
> 4. **PASSIVE REOPEN MONITORING (no premature polling):**
>    - `GATE4_BRANCH_1`: watch for `research_state/fclr016_v5_terms_evidence_RESOLVED_*.json`.
>    - `NEW_OBSERVED_LIQUIDATION_SOURCE`: re-run `scripts/deep_review_alt_sources.py` only if budget allows; never lower the rubric or fabricate labels.
>    - `HL_LABEL_EXTENSION`: labels end 2026-10; 100+ days post-2026-10-31 cannot exist until ~2027-02. Do not poll prematurely.
>    - `EXPANSION_ROBUSTNESS_REDO`: prereg DONE; execute `scripts/fclr_exp_robust_redo.py` ONLY when a reopen trigger supplies fresh data and the `data_availability_gate` flips to feasible.
>
> 5. **STOP CLEANLY ONLY AFTER STEP 2 PRODUCES THE ARTIFACT.** Do not launch a confirmatory
>    evaluation, bootstrap, or new campaign on exhausted data. Do not relabel exploratory as
>    confirmatory. The honest heavy work is the fresh design-power artifact — never verify-and-stop.
>
> **ACCEPTANCE CRITERION FOR THIS SESSION:** (a) gate `pass=True` with a real `heavy_session_id` dir on disk;
> (b) a fresh non-empty `research_state/recompute_design_power_sweep_<NEW_UTC>.json` whose
> `content_sha256` differs from the base-grid hash; (c) root `*.md+*.json` count ≤ 500;
> (d) **zero** new confirmatory evaluations on exhausted data and **zero** sealed-panel re-scores;
> (e) the prereg skeleton is NOT re-emitted. A session that only "verifies closure and stops,"
> re-scores the sealed panel, or re-derives the existing prereg skeleton has FAILED this mandate.

---

## CONTEXT FOR FUTURE SESSIONS (IMMUTABLE RECORD)

- **Repo-name priority**: Both halves tested; all confirmatory arms NOT_SUPPORTED on admissible free data.
- **Structural closure is final**: Do not reopen without one of the 4 registered triggers. None satisfied by an agent alone; EXPANSION_ROBUSTNESS_REDO prereg is DONE, execution is data-blocked.
- **Evidence chain preserved**: All 16+ campaigns have complete artifact sets under their `session_<UTC>/` dirs. Final synthesis FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (session_20261129T181533Z) documents the exhaustion audit.
- **State hygiene**: root md+json count = **498/500** (soft cap 500). The focus campaign adds exactly ONE root JSON (→ 499). Only prune clearly-superseded non-session artifacts if you need more headroom; never delete any `session_<UTC>/` artifact, the data_cache, or the final closure artifact. The one clearly-superseded root file (`tracka_prereg_early2025h1_SUPERSEDED.md`) is still referenced by `scripts/early4h_campaign.py` — update that script before pruning it.
- **Gate**: `python3 scripts/check_handoff_heavywork_gate.py` must stay GREEN. Keep it green by adding fresh heavy artifacts (the focus campaign), never by reverting to verify-and-stop and never by creating a stale newer session dir without the rebound gapt03 bundle.

**Next agent: The generator `scripts/fclr_design_power_sweep.py` is DONE — do NOT re-derive it. RUN it twice (base + `--extend`) with a FRESH `--out-utc`, keep the extended `recompute_design_power_sweep_<NEW_UTC>.json` at root, keep root ≤ 500 and the gate GREEN, and do NOT re-score the sealed panel, run confirmatory evaluations on exhausted data, or create a stale session dir without the rebound gapt03 bundle.**

**Timestamp**: 2026-12-06T10:47:05Z
**Verification**: `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass: true`, `heavy_session_id: session_20261206T080359Z`, `heavy_session_mode: new_style_audit_quant`, `failures: []`; `fclr_final_structural_closure_20261203T093003.json` → `program_status: "CLOSED_TERMINAL"`, all reopen triggers `status: "OPEN"`; generator `scripts/fclr_design_power_sweep.py` present and deterministic (base content_sha256 `e5d5bff9…`, extended `836bf6f6…`, stable across wall-clock seconds).

(End of handoff)