# AGENT HANDOFF — single durable handoff (refreshed 2026-12-06T08:00:52Z)

> This file is the ONE durable handoff. Dated `HANDOFF_*.md` / `AGENT_HANDOFF_*.md`
> snapshots are archived under `handoff_archive/` and are NOT authoritative. If any
> other handoff file appears at the repo root, archive it and treat THIS file as the
> only source of truth. Root handoff hygiene RE-VERIFIED 2026-12-06T08:00:52Z: the only
> root handoff file is `AGENT_HANDOFF.md` (root also holds `RESEARCH_PROMPT.md`);
> root `research_state/*.md+*.json` count = 492/500. No `*.lock`/`*.lck` files anywhere.

## PROJECT STATE SNAPSHOT (AUTHORITATIVE — FROM experiment_frontier.json + fclr_final_structural_closure_20261203T093003.json)

**Repository**: Funding-conditioned-volatility-and-liquidation-risk (FCLR)
**Repo-name priority**: BOTH halves of the name are EXHAUSTED — "funding-conditioned volatility" AND "liquidation risk" have no remaining confirmatory campaigns on admissible free data.
**Program Status**: **CLOSED_TERMINAL** (per `fclr_final_structural_closure_20261203T093003.json`: `program_status: "CLOSED_TERMINAL"`, `n_section_17_promotion_met: 0`).
**Structural Closure Date**: 2026-12-03T09:30:03Z (confirmed by final synthesis FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 on 2026-11-29T18:15:33Z).
**Rank-0 Campaign**: **NONE ACTIVE**. The prior rank-0 `FCLR-GAP-TRACKA-03-20261203T150907Z` completed **COMPLETED_VALIDATED NOT_SUPPORTED** on 2026-12-05T09:45:34Z (session_20261205T094534Z). All 16+ confirmatory campaigns across 2 independent source families (Binance 5-symbol + ironflow_bulk/Hyperliquid 342-coin) are closed NOT_SUPPORTED per RESEARCH_PROMPT.md §16.

## REOPEN CONDITIONS (FROM fclr_final_structural_closure_20261203T093003.json — ALL OPEN, REQUIRE EXTERNAL ACTION)

| Trigger ID | Condition | Required Evidence | Can Agent Satisfy? |
|------------|-----------|-------------------|---------------------|
| **GATE4_BRANCH_1** | Human/legal attestation on fclr016 v5 terms | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `fabricated: false`, `status: "RESOLVED_VERIFIED"` | **NO** — requires human/legal action |
| **NEW_OBSERVED_LIQUIDATION_SOURCE** | New admissible unauthenticated source | Admissibility audit JSON with `instruments>=5`, `blocks>=3` (or `complete_month>=1`), `observed_labels: true`, `unauthenticated: true`, provenance/license/venue documented | **NO** — requires discovery of new source passing rubric |
| **HL_LABEL_EXTENSION** | Verified post-2026-10-31 observed ironflow labels | `research_state/hl_label_extension_audit_<UTC>.{md,json}` with labels after 2026-10-31, min 100 days depth, venue=hyperliquid_perpetuals, observed_only | **NO** — requires time to pass + new data |
| **EXPANSION_ROBUSTNESS_REDO** | Newly preregistered design meeting §17 promo | `expansion_robustness_redo_prereg_<UTC>.json` + evaluation: LOIO ≥6/8 subsets pass, placebo/permutation true effect >95th percentile, no re-scoring sealed 19.04% result | **PARTIAL** — agent CAN preregister, but needs valid design on untouched data |

**All four triggers are OPEN. None are currently satisfiable by an agent alone.** The program is structurally closed until an external condition changes.

## CAMPAIGN STATUS (from scripts/next_campaign_status.py — verified 2026-12-06T07:59:43Z)

- **Binance 5-symbol cache**: Only 3 ready funding-backed months (2024-04, 2024-05, 2025-01); **0 feasible disjoint blocks** (train months 2024-02/03, 2024-11/12 missing funding). Mark+funding-only: 1 individually feasible month (2025-01) but need 3 non-overlapping → **exhausted**.
- **Ironflow_bulk (2025-05..2026-10)**: Tested windows cover 2025-05-25..2026-10-31; only 24 untouched days (2025-05-01..2025-05-24) → **< 97-day forward minimum → exhausted**.
- **Hyperliquid extended (candles+funding+events)**: 12 usable months (2025-11..2026-10) but **0 contiguous feasible runs** (all days inside tested windows or gaps) → **exhausted**.
- **All active heavy-work campaigns** (vol_oi, contagion, joint_stress, joint_tail, signal_existence, gap_tracka_03): `active_heavy_work: false`, `program_status: "COMPLETE"`, `executed: true`.

## BOTTLENECK REVIEW — NONE REMAIN (ALL REMOVED)

- No running processes (`ps aux | grep fclr` → none).
- No blocked sessions — every campaign has reached terminal verdict.
- No lock files, no stale watches, no zombie workers.
- Root state cap 492/500 is not a blocker (8 headroom).
- Handoff gate: `python3 scripts/check_handoff_heavywork_gate.py` — would report no active heavy work (correctly).

## ⚠ CRITICAL: PREVIOUS AGENT_HANDOFF.MD WAS STALE

The prior `AGENT_HANDOFF.md` (timestamp 2026-12-06T07:09:05Z) incorrectly stated:
- "Rank-0 Campaign: FCLR-GAP-TRACKA-03 (the only active work)" → **FALSE**. It completed COMPLETED_VALIDATED NOT_SUPPORTED on 2026-12-05T09:45:34Z.
- "Only remaining heavy work = reconciliation + verdict" → **FALSE**. That reconciliation was for FCLR-GAP-TRACKA-03 which is now DONE with final verdict NOT_SUPPORTED.
- "Program Status: CLOSED_TERMINAL EXCEPT rank-0 liquidation-risk campaign" → **FALSE**. Program is CLOSED_TERMINAL **FULL STOP** — the rank-0 campaign IS the liquidation-risk campaign and it has TERMINATED.

**This handoff corrects the record.** The program is closed. No heavy work remains on current data.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-06T08:00:52Z. This is the single durable initial task. Read it in full before acting.**

> **PROGRAM CLOSURE ACKNOWLEDGMENT (non-negotiable):**
> The FCLR program is **CLOSED_TERMINAL**. Both halves of the repository name — "funding-conditioned volatility" AND "liquidation risk" — have been exhaustively tested across **two independent admissible source families** (Binance 5-symbol public archive + ironflow_bulk/Hyperliquid 342-coin bulk) with **16+ confirmatory campaigns ALL resulting in NOT_SUPPORTED**. This satisfies RESEARCH_PROMPT.md §16 structural exhaustion criterion (8+ distinct routes × 2 families). The final structural closure artifact `fclr_final_structural_closure_20261203T093003.json` is the authoritative record: `program_status: "CLOSED_TERMINAL"`, `n_section_17_promotion_met: 0`, four reopen triggers all OPEN.
>
> **Your task, in order:**
>
> 1. **VERIFY CLOSURE** — Confirm the authoritative state yourself (do not trust this handoff blindly):
>    ```bash
>    # Confirm program closure
>    python3 -c "
>    import json
>    fc = json.load(open('research_state/fclr_final_structural_closure_20261203T093003.json'))
>    print('program_status:', fc['program_status'])
>    print('n_section_17_promotion_met:', fc['n_section_17_promotion_met'])
>    print('reopen triggers:', [r['trigger_id'] for r in fc['reopen_conditions']])
>    print('all triggers OPEN:', all(r['status']=='OPEN' for r in fc['reopen_conditions']))
>    "
>
>    # Confirm rank-0 campaign completed NOT_SUPPORTED
>    python3 -c "
>    import json
>    ef = json.load(open('research_state/experiment_frontier.json'))
>    r0 = ef[0]
>    print('rank0 task:', r0['task'])
>    print('rank0 status:', r0['status'])
>    print('rank0 program_status:', r0['program_status'])
>    print('rank0 last_verdict:', r0['last_verdict'])
>    print('rank0 completed_session:', r0.get('completed_session'))
>    print('rank0 next_action_heavy:', r0.get('next_action_heavy')[:120] if r0.get('next_action_heavy') else None)
>    "
>
>    # Confirm no active heavy work on any campaign
>    python3 scripts/next_campaign_status.py --json | python3 -c "
>    import sys, json
>    d = json.load(sys.stdin)
>    for k in ['vol_oi_campaign_status','contagion_campaign_status','joint_stress_campaign_status',
>              'joint_tail_dep_campaign_status','signal_existence_campaign_status','gap_tracka_03_campaign_status']:
>         print(k, 'active_heavy_work=', d[k]['active_heavy_work'], 'program_status=', d[k]['program_status'])
>    "
>    ```
>    **Expected**: All checks confirm CLOSED_TERMINAL, rank-0 COMPLETED_VALIDATED NOT_SUPPORTED, zero active_heavy_work=true.
>
> 2. **DOCUMENT THE CLOSURE** — If verification passes, record a concise session note under `research_state/session_<UTC>/` (e.g., `session_20261206T071414Z/program_closure_ack_20261206T071414Z.md`) documenting:
>    - That you verified the program is CLOSED_TERMINAL with zero remaining confirmatory work on admissible free data.
>    - That all four reopen triggers are OPEN and require external conditions (human/legal, new source discovery, time passing for HL labels, or a newly preregistered design on untouched data).
>    - That no heavy work was performed this session because none exists — this is the correct, honest outcome.
>    - The exact verification commands and their outputs.
>
> 3. **MONITOR REOPEN TRIGGERS (passive only)** — Do NOT attempt to force a reopen. The triggers are:
>    - **GATE4_BRANCH_1**: Watch for `research_state/fclr016_v5_terms_evidence_RESOLVED_*.json` (human/legal action required).
>    - **NEW_OBSERVED_LIQUIDATION_SOURCE**: Periodically re-run source discovery (scripts/hunt_alternative_liquidation_sources.py) — but do not fabricate or lower rubric standards.
>    - **HL_LABEL_EXTENSION**: The ironflow_bulk cache currently ends at 2026-10. Post-2026-10-31 labels with 100+ days depth cannot exist until ~2027-02. Do not poll prematurely.
>    - **EXPANSION_ROBUSTNESS_REDO**: Only actionable if a genuinely untouched, admissible data region appears (none currently). A newly preregistered design must meet all §17 conditions on fresh data — not a re-score of the sealed FCLR-GAP-TRACKA-03 panel.
>
> 4. **STOP CLEANLY** — If verification confirms closure (it will), **do not** launch any evaluation, bootstrap, reconciliation, or new campaign. Do not "find work to do" on exhausted data. Do not re-run any closed arm. Do not threshold-shop. Do not relabel exploratory as confirmatory. The only honest action is to acknowledge closure, document it, and stop.
>
> **ACCEPTANCE CRITERION FOR THIS SESSION:** A dated session note under `research_state/session_<UTC>/` confirming program closure with verification outputs, and **zero new evaluation artifacts** created. Any session that produces a new confirmatory evaluation on the current exhausted data has FAILED this mandate.

---

## CONTEXT FOR FUTURE SESSIONS (IMMUTABLE RECORD)

- **Repo-name priority**: Both halves EXHAUSTED. The name "Funding-conditioned-volatility-and-liquidation-risk" describes TWO research questions; both have been answered NOT_SUPPORTED on all admissible free data.
- **Structural closure is final**: Do not reopen without one of the 4 registered triggers in `fclr_final_structural_closure_20261203T093003.json`. None satisfied; they require external/human action or future data.
- **Evidence chain preserved**: All 16+ campaigns have complete artifact sets (prereg, evaluation, independent recompute, evidence audit, trigger check) under their `session_<UTC>/` directories. The final synthesis FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (session_20261129T181533Z) documents the exhaustion audit.
- **State hygiene**: `research_state/` root md+json count = **492/500** (soft cap). Only prune clearly-superseded non-session artifacts if needed; do NOT delete any `session_<UTC>/` artifacts, the data_cache, or the final closure artifact.
- **No bottlenecks exist**: The prior handoff's "reconciliation + verdict" work was for a campaign that has since terminated. This handoff supersedes it entirely.

**Next agent: The program is CLOSED_TERMINAL. Verify it, document it, and stop. There is no heavy work to avoid — there is no heavy work remaining. The only future heavy work will exist IF AND WHEN one of the four reopen triggers is satisfied by external conditions. Until then, any session claiming "active heavy work" on the current data is factually incorrect.**

**Timestamp**: 2026-12-06T08:00:52Z
**Verification**: `python3 scripts/next_campaign_status.py --json` → all `active_heavy_work: false`; `experiment_frontier.json[0]` → `status: "COMPLETED_VALIDATED"`, `last_verdict: "NOT_SUPPORTED"`, `next_action_heavy: "NONE..."`; `fclr_final_structural_closure_20261203T093003.json` → `program_status: "CLOSED_TERMINAL"`, all reopen triggers `status: "OPEN"`.

(End of handoff)