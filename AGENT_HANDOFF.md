# Agent Handoff — FCLR-VOL-OI-01 Campaign Execution
**Generated (UTC):** 2026-11-30T21:19:38Z
**Campaign:** FCLR-VOL-OI-01-20261130T131500Z (rank 0, READY_EXECUTE, ACTIVE)
**Priority:** P0 — HEAVY WORK (FORCED)

---

## INITIAL TASK MESSAGE FOR THE NEXT AGENTIC SESSION (read this first — 2026-11-30T21:19:38Z)

> **Repo name mandate:** `Funding-conditioned-volatility-and-liquidation-risk` = two halves. Half 1 (funding-conditioned volatility) is EXHAUSTED — every confirmatory arm NOT_SUPPORTED, independently recomputed, `all_checks_match=true`. Half 2 (liquidation risk) has exactly ONE remaining pre-registered confirmatory gap: **FCLR-VOL-OI-01** — whether OPEN INTEREST + OBSERVED-LIQUIDATION intensity features improve out-of-sample next-24h realized-variance (QLIKE) forecasts beyond a funding+price HAR baseline (B1), on the broad 342-coin ironflow_bulk development panel (2025-05..2026-04). This is the untested repo-name frontier.
>
> **Your job is NOT to look for work, NOT to re-litigate closed tracks, NOT to declare closure, and NOT to plan.** Your job is to execute FCLR-VOL-OI-01 to a verdict. Heavy work only.
>
> **Bottleneck status — ALL REMOVED:** `ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04` (342 coins, 18 monthly parquets per dataset) is cached and sha256-verified (48/48 OK). No network required. No external blockers. No acquisition needed. No data gaps. The sealed 2026-05..2026-10 holdout stays sealed (do NOT read/score). Root `research_state/*.md|*.json` is at cap 500 — all new artifacts go under one fresh `session_<UTC>/` (UTC > 20261130T131500Z).
>
> **Supersession:** `handoff_archive/INITIAL_TASK_MESSAGE_20261130T121639Z.md` (terminal-closure claim, 12:16Z) is SUPERSEDED by this handoff (21:19:38Z). `handoff_archive/HANDOFF_NEXT_SESSION.md` (Track A liquidation campaign, 09:07Z) is SUPERSEDED by this handoff. FCLR-VOL-OI-01 is the rank-0, READY_EXECUTE, ACTIVE campaign. Do not follow any older handoff that contradicts this file.

**IMMEDIATE FIRST ACTION — Phase 0:** Generate the source registry and outcome-blind prereg freeze. Do NOT inspect any forecast outcomes or QLIKE metrics before freezing the prereg. The prereg must specify the exact feature construction for open interest + observed-liquidation intensity, the walk-forward design, materiality floor, and verdict rule — all frozen before outcomes.

---

## Campaign Mandate
Execute the **only remaining repo-name frontier** never tested confirmatory at broad scale: whether **OPEN INTEREST + OBSERVED-LIQUIDATION intensity features** (both present on disk in `ironflow_bulk` for 342 coins, 2025-05..2026-04) improve out-of-sample next-24h realized-variance (QLIKE) forecasts beyond a **funding+price HAR baseline (B1)**.

All prior broad-panel volatility arms (FCLR-VOL-BROAD-01/02, CORR-01, STRESS-01, JUMP-01..04) conditioned ONLY on funding+price and returned **NOT_SUPPORTED**. The FCLR-LIVE-ARCHIVE-01..08 arms (5-coin Binance) with open interest + taker flow are exhausted **NOT_SUPPORTED**. This is the untested broad-panel frontier.

---

## Required Artifact Set (13 files, gate-enforced)
Under **one fresh `session_<UTC>/` directory** (UTC > 20261130T131500Z), emit **all 13** non-zero artifacts:

| # | Artifact Pattern | Description |
|---|------------------|-------------|
| 1 | `fclr_voloi01_source_registry_<UTC>.json` | Source registry (sha256 sidecars, cache layout, schema) |
| 2 | `fclr_voloi01_source_registry_<UTC>.md` | Human-readable source registry |
| 3 | `fclr_voloi01_prereg_<UTC>.json` | **Outcome-blind prereg freeze** (BEFORE any outcome inspection) |
| 4 | `fclr_voloi01_prereg_<UTC>.md` | Human-readable prereg |
| 5 | `fclr_voloi01_eval_<UTC>.py` | Heavy walk-forward evaluation script |
| 6 | `fclr_voloi01_eval_<UTC>.json` | Machine-readable evaluation results |
| 7 | `fclr_voloi01_eval_<UTC>.md` | Human-readable evaluation report |
| 8 | `fclr_voloi01_recompute_<UTC>.py` | Independent stdlib recompute script |
| 9 | `fclr_voloi01_recompute_<UTC>.json` | Recompute results (must match evaluation) |
| 10 | `fclr_voloi01_evidence_audit_<UTC>.json` | Evidence audit |
| 11 | `fclr_voloi01_evidence_audit_<UTC>.md` | Human-readable evidence audit |
| 12 | `evidence_audit_<UTC>.json` | **Gate-critical alias** (required by `check_handoff_heavywork_gate.py`) |
| 13 | `trigger_check_<UTC>.json` | **Non-empty trigger check** (proves post-start execution) |

**Zero-byte placeholders FAIL CLOSED.** All artifacts must be substantive.

---

## Data & Design (from `experiment_frontier.json` rank-0 entry)
- **Source:** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (development panel, 342 coins; sha256 sidecars present, 48/48 verified)
- **Universe:** Broad 342-coin intersection panel (candles_1h ∩ funding ∩ open_interest ∩ liquidations)
- **Target:** Next-24h realized variance (QLIKE), computed per coin from `candles_1h` close
- **Baseline (B1):** Funding+price HAR — pooled two-way (coin + hour-of-day) FE within-transform on trailing RV24/RV168 + signed funding + mark/index premium + mark/EMA24 distance
- **Candidate (C2):** B1 + **open interest features** (open_interest_usd level, change, trailing) + **observed-liquidation intensity** (notional_usd sum, count, side imbalance from `liquidations` dataset)
- **Design:** 3-block chronological walk-forward, 7-day purge/embargo, expanding train, train-only normalization
- **Materiality floor:** 2% relative QLIKE reduction (frozen before outcomes)
- **Inference:** Diebold-Mariano HAC + cluster-robust CR1 by coin + Driscoll-Kraay HAC; Holm familywise over declared family
- **Verdict rule:** PROMOTED iff materiality floor met AND Holm-adjusted uncertainty supports improvement; NOT_SUPPORTED otherwise; INCONCLUSIVE iff fidelity blocker

---

## Hard Constraints (from `experiment_frontier.json` blockers)
- ❌ **Do NOT re-run any terminal arm** (all FCLR-VOL-* and FCLR-LIVE-ARCHIVE-01..08 are NOT_SUPPORTED)
- ❌ **Do NOT re-open the sealed 2026-05..2026-10 holdout** (exhausted by FCLR-FINAL-HOLDOUT-01)
- ❌ **Do NOT add root-level `research_state` files** (root `*.md|*.json` at cap 500 — all new artifacts MUST go under `session_<UTC>/`)
- ❌ **Do NOT threshold-shop after outcomes**
- ❌ **Do NOT relabel exploratory as confirmatory**
- ✅ **No network** — ironflow_bulk is fully cached and sha256-verified
- ✅ **Development panel (2025-05..2026-04) is reusable** per RESEARCH_PROMPT.md §14/17

---

## Execution Phases (from `experiment_frontier.json` rank-0 phases)
1. **Phase 0:** Source registry + outcome-blind prereg freeze (PENDING)
2. **Phase 1:** Heavy broad-panel OI+Liq walk-forward evaluation (PENDING)
3. **Phase 2:** Independent stdlib recompute (PENDING)
4. **Phase 3:** Evidence audit alias + trigger check (PENDING)

---

## Gate Enforcement
The campaign is **gate-enforced** by `scripts/check_handoff_heavywork_gate.py` (VOL_OI family). A post-start session **cannot** satisfy the gate with:
- Trigger-only, prose-only, source-probe-only, audit-only, prereg-only sessions
- Verify-and-stop sessions
- Arbitrary `recompute_*` sessions
- Zero-byte placeholders

**All 13 artifacts must be emitted in the SAME session.**

---

## Reference Artifacts (for pattern consistency)
- **FCLR-VOL-BROAD-01** (session_20261124T120000Z): Source registry, prereg, eval, recompute, evidence audit, trigger check
- **FCLR-VOL-BROAD-02** (session_20261129T123228Z): Same 13-artifact pattern for broad-panel volatility
- **FCLR-FINAL-HOLDOUT-01** (session_20261130T103000Z): Holdout evaluation pattern

---

## Runnable Commands (to verify environment)
```bash
# Verify tests pass (dep-light reproducibility gate: 48/48 OK)
python -m unittest discover -s tests -v

# Verify ironflow_bulk cache integrity
python scripts/fclr_ironflow_bulk.py verify --datasets all --months 2025-05..2026-04

# Check campaign status (should show FCLR-VOL-OI-01 as active heavy work)
python scripts/next_campaign_status.py
```

---

## Success Criteria
- All 13 artifacts emitted under one `session_<UTC>/` (UTC > 20261130T131500Z)
- Prereg frozen **BEFORE** any outcome inspection (`frozen_before_outcomes: true`, `outcome_data_inspected_before_freeze: false`)
- Evaluation runs on **frozen development panel** (2025-05..2026-04) with 3-block walk-forward
- Independent stdlib recompute **matches** evaluation (`all_checks_match: true`)
- Evidence audit and trigger check are non-empty and valid
- `scripts/check_handoff_heavywork_gate.py` passes for VOL_OI family

---

## Next Agent Instructions
**Start immediately with Phase 0:** Generate the source registry and outcome-blind prereg freeze. Do not inspect any forecast outcomes or QLIKE metrics before freezing the prereg. The prereg must specify the exact feature construction for open interest + observed-liquidation intensity, the walk-forward design, materiality floor, and verdict rule — all frozen before outcomes.

**Then execute Phases 1–3 in the SAME session:** Heavy broad-panel OI+Liq walk-forward evaluation → independent stdlib recompute → evidence audit alias + trigger check. All 13 artifacts under one `session_<UTC>/` (UTC > 20261130T131500Z).

**This is the final heavy-work campaign on admissible free data.** The repository name leads with "Funding-conditioned-volatility"; this campaign tests the last untested feature family at broad scale. Do not close the campaign until all 13 artifacts are emitted and `scripts/check_handoff_heavywork_gate.py` passes for the VOL_OI family.

**Session-invalidation traps (do NOT do any of these):**
- Trigger-only, prose-only, source-probe-only, audit-only, or prereg-only sessions
- Verify-and-stop sessions
- Arbitrary `recompute_*` sessions without the full 13-artifact set
- Zero-byte placeholders (FAIL CLOSED)
- Inspecting outcomes before prereg freeze (`outcome_data_inspected_before_freeze` must be `false`)
- Reading/scoring the sealed 2026-05..2026-10 holdout
- Adding root-level `research_state/*.md|*.json` (root cap 500 — all artifacts under `session_<UTC>/`)
- Threshold-shopping or relabeling exploratory as confirmatory after outcomes
- Re-running any terminal arm (all FCLR-VOL-* and FCLR-LIVE-ARCHIVE-01..08 are NOT_SUPPORTED)

**Bottleneck removals (verified 2026-11-30T21:19:38Z):**
- Data: `ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04` cached + sha256-verified (48/48). No fetch needed. Phase 1 acquisition is a NO-OP.
- Network: none required; ironflow_bulk is fully cached and offline-readable.
- Root artifact cap: 500 root `*.md|*.json` reached — route everything under `session_<UTC>/`.
- External blockers: none. `next_campaign_status.py` confirms FCLR-VOL-OI-01 as executable heavy work.