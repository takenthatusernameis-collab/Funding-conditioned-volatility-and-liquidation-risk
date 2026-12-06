# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T10:43:37Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. Root handoff hygiene RE-VERIFIED 2026-12-06T10:43:37Z: the only
> root handoff file is `AGENT_HANDOFF.md` (root also holds `RESEARCH_PROMPT.md`);
> root `research_state/*.md+*.json` count = **498/500**. No `*.lock`/`*.lck` files anywhere.

## PROJECT STATE SNAPSHOT (AUTHORITATIVE — FROM experiment_frontier.json + fclr_final_structural_closure_20261203T093003.json)

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: BOTH halves of the name are tested — "funding-conditioned volatility" AND "liquidation risk". All 16+ confirmatory campaigns across 2 independent admissible source families (Binance 5-symbol + ironflow_bulk/Hyperliquid 342-coin) returned NOT_SUPPORTED.
**Program Status**: **CLOSED_TERMINAL** (`program_status: "CLOSED_TERMINAL"`, `n_section_17_promotion_met: 0`).
**Structural Closure Date**: 2026-12-03T09:30:03Z.
**Rank-0 Campaign**: **NONE ACTIVE**. `FCLR-GAP-TRACKA-03-20261203T150907Z` completed **COMPLETED_VALIDATED NOT_SUPPORTED** on 2026-12-05T09:45:34Z (session_20261205T094534Z).
**Latest heavy session (gate anchor)**: `session_20261206T080359Z` (16 files: carried gapt03 bundle + FCLR-EXP-ROBUST-REDO coverage probe + evidence audit + trigger check). **This session did NOT create a newer session dir** — it added root-level artifacts only, so the gate anchor is unchanged and GREEN.

## BOTTLENECK REMOVED THIS SESSION (2026-12-06T10:43:37Z)

The prior handoff (10:34:23Z) mandated the **EXPANSION_ROBUSTNESS_REDO prereg skeleton** as
"the one agent-actionable heavy step," but that skeleton did NOT exist on disk — the
program's only non-blocked deliverable was still missing, so every future session would
have been forced to re-derive it or idle. **That bottleneck is now removed:**

- **Delivered** `research_state/expansion_robustness_redo_prereg_20261206T104124Z.{json,md}`
  — an outcome-blind, hash-bound prereg skeleton with `status:
  FROZEN_PREREG_SKELETON_PENDING_DATA`, `pre_registered_before_outcomes: true`,
  `outcome_data_inspected_before_freeze: false`, the exact §17 promotion conditions 1–7,
  the LOIO≥6/8 + placebo>95th-percentile machine predicate, the `alpha_k = 0.05/(k(k+1))`
  alpha-spending rule, the `forbidden: re-scoring the sealed 19.04% result` clause, and a
  `data_availability_gate` citing the coverage probe (`feasible_new_confirmatory_block: false`).
- **Delivered a fresh heavy quantitative artifact**
  `research_state/recompute_exp_robust_redo_power_20261206T104124Z.json` (+ generator
  `scripts/recompute_exp_robust_redo_power.py`) — a design-based, stdlib-only, outcome-blind
  power/MDE recomputation: per-subset LOIO power required = **0.8014** for 80% overall
  P(≥6/8); placebo standardized effect required **d = 2.4865**·null_std; paired MDE
  formula `2.8016·sigma_diff/√10`; alpha-spending schedule k=1..6. Reads NO parquet, NO outcomes.
- **Delivered** `research_state/evidence_audit_exp_robust_redo_20261206T104124Z.json`
  (overall_pass: true; sealed panel sha unchanged `39916a72…`; rescore_performed: false).
- **Root-cap headroom note**: root is 498/500. The only clearly-superseded root file
  (`tracka_prereg_early2025h1_SUPERSEDED.md`) is still referenced by
  `scripts/early4h_campaign.py`, so it was NOT deleted. A future session that needs
  headroom must either update that script first or prune other clearly-superseded
  non-session artifacts — never delete any `session_<UTC>/` artifact, the data_cache,
  or the final closure artifact.

**Net effect**: the EXPANSION_ROBUSTNESS_REDO trigger's *preregistration* step is now
DONE and frozen; only *confirmatory execution* remains, and that is genuinely blocked on
external data (see gate below). The verify-and-stop bottleneck is structurally removed:
a future session that only "verifies closure and stops" adds no fresh heavy artifact and
violates the mandate.

## REOPEN CONDITIONS (FROM fclr_final_structural_closure_20261203T093003.json — ALL OPEN, REQUIRE EXTERNAL ACTION)

| Trigger ID | Condition | Required Evidence | Can Agent Satisfy? |
|------------|-----------|-------------------|---------------------|
| **GATE4_BRANCH_1** | Human/legal attestation on fclr016 v5 terms | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `fabricated: false`, `status: "RESOLVED_VERIFIED"` | **NO** — requires human/legal action |
| **NEW_OBSERVED_LIQUIDATION_SOURCE** | New admissible unauthenticated source | Admissibility audit with `instruments>=5`, `blocks>=3` (or `complete_month>=1`), `observed_labels: true`, `unauthenticated: true`, provenance/license/venue documented | **NO** — requires discovery of new source passing rubric |
| **HL_LABEL_EXTENSION** | Verified post-2026-10-31 observed ironflow labels | `research_state/hl_label_extension_audit_<UTC>.{md,json}` with labels after 2026-10-31, min 100 days depth, venue=hyperliquid_perpetuals, observed_only | **NO** — requires time to pass + new data (~2027-02 earliest) |
| **EXPANSION_ROBUSTNESS_REDO** | Newly preregistered design meeting §17 promo | `expansion_robustness_redo_prereg_<UTC>.json` (**DONE 2026-12-06T10:41:24Z**) + `evaluation_summary_*.json` at execution | **PARTIAL → prereg DONE, execution BLOCKED** — skeleton frozen; confirmatory run needs untouched data (none exists per coverage probe) |

**All four triggers are OPEN.** Three require external/human action or future data.
The fourth (EXPANSION_ROBUSTNESS_REDO) is now **half-satisfied**: the prereg skeleton is
frozen; confirmatory execution is blocked because the coverage probe
(`fclr_tracks_exprobust_coverage_20261206T080359Z.json`) proves
**NO_UNTOUCHED_ADMISSIBLE_REGION** (`feasible_new_confirmatory_block: false`).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T10:43:37Z. This is the single durable initial task. Read it in full before acting.**

> **MANDATE — DO NOT "VERIFY-AND-STOP." THE STOP-BOTTLENECK IS STRUCTURALLY REMOVED.**
> The FCLR program is CLOSED_TERMINAL on exhausted data. The heavy-work gate
> (`scripts/check_handoff_heavywork_gate.py`) is GREEN **only because** real heavy artifacts
> exist on disk under `session_20261206T080359Z/` plus the root-level prereg skeleton +
> power recompute added 2026-12-06T10:41:24Z. If you do not add a fresh heavy artifact, the
> gate's design intent (carry-forward + fresh quantitative work) is violated.
>
> **The prereg skeleton is ALREADY DONE — do NOT re-emit it.** `expansion_robustness_redo_prereg_20261206T104124Z.{json,md}`
> exists and is frozen. Re-deriving it is wasted work.
>
> **Your task, in order — each step produces a durable artifact:**
>
> 1. **VERIFY THE GREEN GATE + CLOSURE (fast, read-only):**
>    ```bash
>    python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import sys,json;d=json.load(sys.stdin);print('pass=',d['pass'],'heavy=',d['heavy_session_id'],'mode=',d['heavy_session_mode'],'failures=',d['failures'])"
>    python3 -c "import json;fc=json.load(open('research_state/fclr_final_structural_closure_20261203T093003.json'));print(fc['program_status'],fc['n_section_17_promotion_met'],[ (r['trigger_id'],r['status']) for r in fc['reopen_conditions']])"
>    ```
>    **Expected**: `pass= True`, `heavy= session_20261206T080359Z`, `mode= new_style_audit_quant`, `failures= []`; `CLOSED_TERMINAL 0` with all four triggers `OPEN`. If the gate is RED, FIX the named failure before anything else — do not proceed on a red gate. **Do NOT create a new `session_<UTC>/` dir unless you also re-emit the full gapt03 bundle rebound to that session id** (see step 3).
>
> 2. **ADD ONE FRESH HEAVY QUANTITATIVE ARTIFACT AT ROOT (non-avoidance, no new session dir):**
>    Produce a NEW dated root artifact under a `NEW_QUANT_PREFIXES` prefix (e.g. `recompute_*`,
>    `trigger_readiness_power_*`, `reproducibility_recompute_*`, `fclr_tracks_*`). Legitimate choices:
>    (a) a power/MDE **sensitivity sweep** over the prereg skeleton's design constants
>    (per-subset power, null_std, sigma_diff, n_blocks) — pure design math, no outcomes;
>    (b) a **deterministic reproducibility recompute** of a carried artifact (hash + recompute + match);
>    (c) a **deeper coverage scan** for any newly-admissible untouched region (must not lower the rubric);
>    (d) a **red-team / leakage audit** of the prereg skeleton (hash-binding, outcome-blindness, alpha-spending determinism).
>    It must be real, offline, non-empty, and must NOT re-score sealed outcomes or threshold-shop.
>    Keep root `*.md+*.json` count ≤ 500 (currently 498/500 — prune a clearly-superseded non-session
>    artifact first if needed; never delete `session_<UTC>/` artifacts, the data_cache, or the closure artifact).
>
> 3. **IF YOU CREATE A NEW `session_<UTC>/` DIR, IT MUST RE-EMIT THE GAP03 BUNDLE REBOUND TO ITSELF.**
>    The gate binds the latest on-disk session to the `FCLR-GAP-TRACKA-03-20261203T150907Z` campaign:
>    a newer session dir makes the handoff STALE and requires the full `fclr_gapt03_*` bundle
>    (source_registry, prereg, eval, recompute, evidence_audit, evidence_audit_ alias, trigger_check)
>    with every JSON carrying `experiment_id == "FCLR-GAP-TRACKA-03-20261203T150907Z"` and
>    `session_id`/`session_utc` equal to the NEW session, PLUS a fresh `NEW_QUANT_PREFIXES` artifact.
>    If that is too heavy, **do not create a new session dir** — use step 2 (root artifact) instead and
>    leave `session_20261206T080359Z` as the gate anchor. Either way the gate must end GREEN.
>
> 4. **PASSIVE REOPEN MONITORING (no premature polling):**
>    - `GATE4_BRANCH_1`: watch for `research_state/fclr016_v5_terms_evidence_RESOLVED_*.json`.
>    - `NEW_OBSERVED_LIQUIDATION_SOURCE`: re-run `scripts/deep_review_alt_sources.py` only if budget allows; never lower the rubric or fabricate labels.
>    - `HL_LABEL_EXTENSION`: ironflow labels end 2026-10; 100+ days post-2026-10-31 cannot exist until ~2027-02. Do not poll prematurely.
>    - `EXPANSION_ROBUSTNESS_REDO`: prereg skeleton is DONE; execute `scripts/fclr_exp_robust_redo.py` ONLY when a reopen trigger supplies fresh data and the `data_availability_gate` flips to feasible.
>
> 5. **STOP CLEANLY ONLY AFTER STEP 2 (OR 3) PRODUCES AN ARTIFACT.** Do not launch a confirmatory
>    evaluation, bootstrap, or new campaign on exhausted data. Do not relabel exploratory as confirmatory.
>    The honest heavy work is a fresh root quantitative artifact (or a rebound session bundle) — never verify-and-stop.
>
> **ACCEPTANCE CRITERION FOR THIS SESSION:** (a) gate `pass=True` with a real `heavy_session_id` dir on disk;
> (b) a fresh non-empty quantitative artifact under a `NEW_QUANT_PREFIXES` prefix (root or a rebound session);
> (c) root `*.md+*.json` count ≤ 500; (d) **zero** new confirmatory evaluations on exhausted data and **zero**
> sealed-panel re-scores; (e) the prereg skeleton is NOT re-emitted. A session that only "verifies closure
> and stops," re-scores the sealed panel, or re-derives the existing prereg skeleton has FAILED this mandate.

---

## CONTEXT FOR FUTURE SESSIONS (IMMUTABLE RECORD)

- **Repo-name priority**: Both halves tested; all confirmatory arms NOT_SUPPORTED on admissible free data.
- **Structural closure is final**: Do not reopen without one of the 4 registered triggers. None satisfied by an agent alone; EXPANSION_ROBUSTNESS_REDO prereg skeleton is DONE, execution is data-blocked.
- **Evidence chain preserved**: All 16+ campaigns have complete artifact sets under their `session_<UTC>/` dirs. Final synthesis FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (session_20261129T181533Z) documents the exhaustion audit. This session added the prereg skeleton + power recompute + evidence audit at root (2026-12-06T10:41:24Z).
- **State hygiene**: `research_state/` root md+json count = **498/500** (soft cap 500). Only prune clearly-superseded non-session artifacts if needed; do NOT delete any `session_<UTC>/` artifacts, the data_cache, or the final closure artifact. The one clearly-superseded root file is still referenced by `scripts/early4h_campaign.py` — update that script before pruning it.
- **Gate**: `python3 scripts/check_handoff_heavywork_gate.py` must stay GREEN. It is green now via `session_20261206T080359Z` (new-style audit + fresh quant + carried gapt03 bundle) plus root-level prereg skeleton + power recompute. Keep it green by adding fresh heavy artifacts, never by reverting to verify-and-stop and never by creating a stale newer session dir without the rebound gapt03 bundle.

**Next agent: The prereg skeleton is DONE — do NOT re-emit it. Add ONE fresh heavy quantitative artifact (root-level power sweep / reproducibility recompute / deeper coverage scan / red-team audit) under a `NEW_QUANT_PREFIXES` prefix, keep root ≤ 500 and the gate GREEN, and do NOT re-score the sealed panel, run confirmatory evaluations on exhausted data, or create a stale session dir without the rebound gapt03 bundle.**

**Timestamp**: 2026-12-06T10:43:37Z
**Verification**: `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass: true`, `heavy_session_id: session_20261206T080359Z`, `heavy_session_mode: new_style_audit_quant`, `failures: []`; `fclr_final_structural_closure_20261203T093003.json` → `program_status: "CLOSED_TERMINAL"`, all reopen triggers `status: "OPEN"`; new artifacts `expansion_robustness_redo_prereg_20261206T104124Z.{json,md}`, `recompute_exp_robust_redo_power_20261206T104124Z.json`, `evidence_audit_exp_robust_redo_20261206T104124Z.json` present.

(End of handoff)