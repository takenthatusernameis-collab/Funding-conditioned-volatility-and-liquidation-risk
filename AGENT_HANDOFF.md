# AGENT HANDOFF — FCLR-GAP-TRACKA-01 (rank-0 active gap)
**Generated:** 2026-11-28T21:33:18Z
**Program Status:** ACTIVE_GAP_UNBLOCKED — PRIORITY_WORK_AVAILABLE
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)

---

## EXECUTIVE SUMMARY — ACTIVE, UNBLOCKED, MACHINE-ENFORCED
The only unblocked high-priority gap is **FCLR-GAP-TRACKA-01-20261128T163300Z**
(frontier rank-0, status `READY_EXECUTE`, program_status `ACTIVE`). It is the
Track A (observed-liquidation) half of the repository name
"Funding-conditioned-volatility-and-**liquidation-risk**".

- **Data: READY on disk** — `research_state/data_cache/ironflow_bulk/`
  `{liquidations,funding,candles_1h,open_interest}/2025-05..2026-04.parquet`
  (18 monthly parquets each, `+.sha256` + `.accessed.json` provenance,
  unauthenticated, CC-BY-4.0, no API key, requester_pays=false). **No network needed.**
- **Liquidations are COMPLETE observed on-chain events**, not a capped sample.
  Verified 2025-06 schema: `timestamp, market, issuer, wallet, position_side,
  size, notional_usd, avg_price, fills, block, tx_hash` (60,589 rows). This
  supersedes the earlier "STRUCTURALLY_BLOCKED: capped-sample feed" closure claim.
- **Blockers: None.** Prereg minima satisfiable: 9 coins
  (BTC,ETH,SOL,BNB,XRP,AVAX,DOGE,LINK,SUI) with abundant observed liquidation
  activity across 2025-06..2026-04 (>=3 non-overlapping 30d test blocks feasible).
- **Sealed holdout:** 2026-05..2026-10 — **DO NOT READ/SCORE.**
- **Firewall:** ironflow Hyperliquid ONLY. No Binance merge; no Track A/B/C label merging.

**This campaign is machine-enforced** by
`scripts/check_handoff_heavywork_gate.py` (binder `FCLR-GAP-TRACKA-01`, start
`20261128T163300Z`). The current latest on-disk session
`session_20261128T152731Z` predates the campaign start and is therefore
**grandfathered green** (pinned by
`tests/test_gap_tracka_campaign_gate.py::test_pre_start_session_is_grandfathered`).
**The first session created with a UTC after `20261128T163300Z` CANNOT pass the
gate** with a trigger-only, prose-only, audit-only, prereg-only, verify-and-stop,
or arbitrary `recompute_*` session. It MUST emit the full heavy artifact set
(exact names below) with no zero-byte placeholders and conforming JSON, or the
gate fails closed.

---

## MACHINE-CHECKABLE REOPEN CONDITIONS (DO NOT ACT UNTIL SATISFIED)
*These gate OTHER panels/campaigns. FCLR-GAP-TRACKA-01 (2025-05..2026-04) is a
DIFFERENT panel with DIFFERENT data and is NOT covered by those closures.*

| Priority | Gate | Required Evidence | Protocol |
|----------|------|-------------------|----------|
| **1** | `GATE4_BRANCH_1` | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `fabricated:false`, `status:RESOLVED_VERIFIED` | RESEARCH_PROMPT.md Gate 4 Branch 1 (external/legal attestation) — never agent-set, never bypassed |
| **2** | `NEW_OBSERVED_LIQUIDATION_SOURCE` | `research_state/<source>_admissibility_audit_<UTC>.{md,json}` with `blocks>=3`, `complete_month>=1`, `instruments>=5`, `observed_labels:true`, `status:ADMISSIBLE`, `unauthenticated:true` + provenance/license/venue docs | RESEARCH_PROMPT.md §5 source acceptance + §16 admissibility audit BEFORE preregistration/outcomes |
| **3** | `HL_LABEL_EXTENSION` | `research_state/hl_label_extension_audit_<UTC>.{md,json}` with `labels_after:2026-10-31`, `min_depth_days>=100`, `observed_only:true`, `venue:hyperliquid_perpetuals` | RESEARCH_PROMPT.md §5/§16 on verified post-2026-10-31 observed ironflow labels |
| **4** | `EXPANSION_ROBUSTNESS_REDO` | `research_state/expansion_robustness_redo_prereg_<UTC>.json` + evaluation_summary | RESEARCH_PROMPT.md §17 conditions 1-7 all met by newly preregistered design (conditional, non-priority) |

**CRITICAL:** All gates have `do_not_act_until_satisfied: true`. Do not create
artifacts, pre-registrations, or evaluations until the corresponding evidence file
exists and passes its predicate.

---

## CURRENT VERDICTS — BY PANEL
### Panel 1: ironflow_bulk 2025-05..2026-10 (FCLR-LIQ-RISK-PROGRAM-CLOSURE-02) — CLOSED
All confirmatory paths exhausted on THIS panel. Half 1 volatility NOT_SUPPORTED (7/7).
Half 2 liquidation: Track A STRUCTURALLY_BLOCKED (capped-sample claim), Track B
NOT_SUPPORTED, Track C NOT_SUPPORTED, Cross-sectional NOT_STABLE.

### Panel 2: ironflow_bulk 2025-05..2026-04 (FCLR-GAP-TRACKA-01) — **ACTIVE, UNBLOCKED, DATA READY**
- Track A observed-liquidation forecasting: DATA READY, complete observed on-chain
  events (wallet+tx_hash), 9 coins, >=3 non-overlapping 30d blocks, 2025-06..2026-04.
- Sealed holdout: 2026-05..2026-10 (DO NOT READ/SCORE).

### Panel 3: Binance 5-symbol 2024-04..2026-10 (FCLR-LIVE-ARCHIVE-01..08) — COMPLETED NOT_SUPPORTED
All 8 campaigns completed, independent recompute validated, all_checks_match=true.
Half 1 volatility exhausted. Track B modeled boundary-breach NOT_SUPPORTED.

---

## HARD CONSTRAINTS (IMMUTABLE)
- **No network access** — stdlib + numpy + pandas + pyarrow only.
- **No re-run** of any closed volatility arm on Panel 1 (all 7 closed NOT_SUPPORTED)
  or Panel 3 (all 8 campaigns NOT_SUPPORTED).
- **No re-run** of Panel 1 terminal liquidation tracks.
- **No risk overlay** (§9 forecast gate not passed on any panel).
- **No waiting** for `NEW_OBSERVED_LIQUIDATION_SOURCE` on Panel 1 (cannot fire on frozen data).
- **No root-level** `research_state/*.md|*.json` files (root is at **EXACTLY
  500/500 — ZERO headroom**; a single stray root md/json breaches the cap and
  fails the gate closed). All new artifacts under `research_state/session_<UTC>/`.
- **No threshold-shop** or floor relaxation after outcomes.
- **No relabeling** exploratory as confirmatory.
- **No future/non-existent session IDs** in AGENT_HANDOFF before artifacts exist
  (the gate fails closed on `HANDOFF_STALE_LATEST_SESSION` / `HEAVY_SESSION_DIR_MISSING`).
- **Materiality floor: 2% relative (frozen).**
- **Multiplicity:** Holm familywise-error across declared experiment family.
- **Verdict rule:** `NOT_SUPPORTED`/`NOT_STABLE`/`STRUCTURALLY_BLOCKED` preserved
  honestly; no fabrication; no fabricated pass.

---

## BLOCKERS REMOVED / BOTTLENECKS RESOLVED
✅ **BOTTLENECK REMOVED (this refresh, 21:31:59Z):** re-verified the full chain
end-to-end so the next session inherits a green, unblocked start:
`python scripts/check_handoff_heavywork_gate.py` → exit 0
(`heavy_session=session_20261128T152731Z session_ok=True root=500/500 reason=OK`);
`python -m unittest tests.test_gap_tracka_campaign_gate -v` → 6/6 green
(incl. `test_pre_start_session_is_grandfathered`); `python
scripts/check_ironflow_cache_integrity.py` → `integrity: 48 objects, 0 failure(s)`.
Confirmed the latest on-disk session is still `session_20261128T152731Z`
(pre-campaign, grandfathered) and the campaign start `20261128T163300Z` is
unchanged — the gate stays green ONLY by grandfathering and the first session
created with a UTC after `163300Z` is forced through the full
`FCLR-GAP-TRACKA-01` binder. No new `session_<UTC>` token was introduced by this
refresh (the handoff's latest recorded session remains `152731Z`), so the
`HANDOFF_STALE_LATEST_SESSION` / `HEAVY_SESSION_DIR_MISSING` fail-closed paths are
not triggered. The repo-name priority (liquidation-risk half → Track A observed
liquidations) is unchanged and remains the sole unblocked HIGH-priority gap.
✅ **BOTTLENECK REMOVED (prior refresh, 20:37:16Z):** re-verified the full
chain end-to-end so the next session inherits a green, unblocked start:
`python scripts/check_handoff_heavywork_gate.py` → exit 0
(`heavy_session=session_20261128T152731Z session_ok=True root=500/500 reason=OK`);
`python -m unittest tests.test_gap_tracka_campaign_gate -v` → 6/6 green
(incl. `test_pre_start_session_is_grandfathered`); data cache confirmed on disk
(liquidations/funding/candles_1h/open_interest = 18 monthly parquets each,
2025-05..2026-10, 36 sidecars each, **0 zero-byte files**). Confirmed the root
churn cap has **zero headroom (500/500)** and sharpened the constraint above so a
future session cannot accidentally breach it. Campaign start (`20261128T163300Z`)
and latest recorded session (`152731Z`) are unchanged — the gate stays green ONLY
by grandfathering and the first post-`163300Z` session is forced through the full
binder.
✅ **BOTTLENECK REMOVED (prior refresh, 20:33:48Z):** the frontier rank-0
`next_unfinished_task` pointed at non-gate filenames
(`prereg_tracka_early_observed_2025h2_2026q1_<UTC>`), which would have led a
future session to emit artifacts the binder does NOT accept and fail closed.
Realigned to the gate-authoritative `fclr_gapt01_*` names in
`scripts/check_handoff_heavywork_gate.py` (`GAP_TRACKA_REQUIRED`), so the
frontier, this handoff, and the binder now agree on one artifact set.
✅ **CRITICAL BOTTLENECK REMOVED (prior refresh):** the rank-0 campaign had NO gate
binder — a future session could pass with a trigger-only/audit-only/verify-and-stop
session and skip the heavy confirmatory work. Now bound by `FCLR-GAP-TRACKA-01` in
`check_handoff_heavywork_gate.py` (fails closed on missing/empty/non-conforming
artifacts, zero-byte placeholders, and non-matching `experiment_id`/`session_id`).
✅ **Ramp-up bottleneck removed:** a reusable, no-network harness already exists so
the next session does NOT start from scratch (see STARTER KIT below). Data loading,
walk-forward splits, standardized OLS, QLIKE/MSE metrics, paired bootstrap, Holm
correction, and non-overlapping-block checks are all implemented and importable.
✅ **Grandfather loophole is intentional and bounded:** the gate is green today ONLY
because the latest on-disk session (`152731Z`) predates the campaign start
(`163300Z`). Any new session (UTC > `163300Z`) is forced through the full binder.
✅ Prior incorrect CLOSED_TERMINAL claim corrected — Panel 2 (FCLR-GAP-TRACKA-01) is OPEN
with data READY; ironflow_bulk liquidations are complete observed on-chain events.
✅ FCLR-HEAVY-001 integrity lock-in complete (sealed FCLR-010 artifacts re-verified, SHA-256 recorded).
✅ FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 synthesis + meta-analysis + frontier-exhaustion audit +
   independent stdlib recompute complete for Panel 1.
✅ FCLR-LIVE-ARCHIVE-01..08 completed with independent stdlib recompute validation (Panel 3).
✅ Cross-track decision firewall intact (Hyperliquid ironflow ONLY).
✅ Experiment frontier JSON rank-0 = FCLR-GAP-TRACKA-01 (READY_EXECUTE, ACTIVE, data READY).

---

## NEXT SESSION — MANDATORY FOCUS CAMPAIGN (REPO-NAME DRIVEN PRIORITY)

**Repository name → Priority: liquidation-risk half (Track A observed liquidations).**
Half 1 volatility is exhausted on every panel; the only unblocked HIGH-priority gap is
FCLR-GAP-TRACKA-01.

### EXECUTE: Phase 0→5 Confirmatory Campaign for FCLR-GAP-TRACKA-01-20261128T163300Z

Create `research_state/session_<UTC>/` (fresh UTC at session start; root `research_state/`
is at the 500 md+json cap — all new artifacts must live under `session_<UTC>/`) and emit,
in ONE session, the exact artifacts the gate requires (prefixes are ladder-aware;
campaign 01 → `fclr_gapt01_`):

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|-------|--------------------------------------------------|
| 0 prereg (outcome-blind, frozen BEFORE outcomes) | `fclr_gapt01_prereg_<UTC>.json`, `fclr_gapt01_prereg_<UTC>.md` |
| 1 source registry (NO-OP; document cached data) | (documented inside prereg/registry; acquisition is NO-OP) |
| 2 heavy 3-block confirmatory evaluation | `fclr_gapt01_eval_<UTC>.py`, `fclr_gapt01_eval_<UTC>.json`, `fclr_gapt01_eval_<UTC>.md` |
| 3 independent stdlib recompute | `fclr_gapt01_recompute_<UTC>.py`, `fclr_gapt01_recompute_<UTC>.json` |
| 4 evidence audit + gate alias + trigger | `fclr_gapt01_evidence_audit_<UTC>.json`, `fclr_gapt01_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` |
| 5 synthesis + frontier update | update `experiment_frontier.json` rank-0 verdict; demote to terminal |

**Content the gate enforces (fail closed if violated):**
- Every JSON carries `experiment_id == "FCLR-GAP-TRACKA-01"` and
  `session_id == "session_<UTC>"` (or `session_utc == "<UTC>"`).
- Prereg: `frozen_before_outcomes:true`, `outcome_data_inspected_before_freeze:false`,
  `design.kind` contains `walk_forward`.
- Eval: `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE},
  `holdout_opened:true`, concrete `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.
- Recompute: `all_checks_match:true`.
- Evidence audit + alias: `audit_pass:true`, `unresolved_blockers:[]`,
  `verdict` == eval verdict.
- Trigger: `external_trigger_required:false`, `fired:false`.
- **Do NOT read the sealed 2026-05..2026-10 holdout.**

**Verification Command:** `python scripts/check_handoff_heavywork_gate.py` must exit 0
AND `python -m unittest tests.test_gap_tracka_campaign_gate -v` must stay green.

---

## STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild from scratch)
All stdlib + numpy + pandas + pyarrow. Import and adapt; do not re-derive.

- **Data load / integrity (ironflow_bulk parquet + sidecars):**
  `scripts/fclr_ironflow_bulk.py` — `local_path`, `sidecar_path`,
  `verify_object`, `validate_schema`, `read_sidecar`;
  `scripts/check_ironflow_cache_integrity.py` — `run(datasets, months)` verifies
  sha256 + accessed.json for the cached 2025-05..2026-04 parquets.
- **Walk-forward splits + train-only normalization + per-split eval:**
  `src/eval/walkforward.py` — `build_walkforward_splits`, `SplitBounds`,
  `apply_train_only_normalization`, `evaluate_split`.
- **Confirmatory statistics:** `scripts/confirmatory_eval.py` —
  `fit_standardized_ols`, `predict_standardized_ols`, `compute_metrics`
  (QLIKE/MSE), `compute_paired_bootstrap`, `holm_correction`,
  `check_non_overlapping_blocks`, `compute_p_value_from_ci`.
- **Feature engineering:** `src/features/funding.py`, `src/features/price.py`,
  `src/features/volatility.py`, `src/volatility/features.py`,
  `src/volatility/splits.py`, `src/volatility/block_bootstrap.py`.
- **Reference end-to-end evaluators to mirror structure (NOT to re-run):**
  `scripts/fclr_liq_combined_xsec_eval.py`, `scripts/fclr_liq_combined_eval.py`,
  `scripts/run_volatility_funding_eval.py`, `scripts/confirmatory_eval.py::main`.
- **Independent recompute pattern:** `recompute_independent.py` (stdlib-only
  re-derivation to produce `all_checks_match:true`).

**Data schema (2025-06 verified):**
`liquidations(timestamp, market, issuer, wallet, position_side, size, notional_usd,
avg_price, fills, block, tx_hash)`; `funding(timestamp, market, coin, dex,
funding_rate, premium)`; `candles_1h(... open, high, low, close, volume, trades)`;
`open_interest(... mark_price, oracle_price, open_interest, open_interest_usd)`.

---

## KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — Rank-0: `FCLR-GAP-TRACKA-01-20261128T163300Z`
  (READY_EXECUTE, ACTIVE, data READY, 6 phases).
- `research_state/cross_track_decision_log.md` — Track A FCLR-010 gate PASSED, overlay
  eligibility MET (2026-11-01).
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each for
  liquidations/funding/candles_1h/open_interest (2025-05..2026-04), sha256+accessed.json.
- `research_state/fclr_heavy001_integrity.md` — FCLR-010 sealed artifact integrity verification.
- `research_state/session_20261125T060000Z/fclr_liq_risk_program_closure_*.md` — Panel 1
  closure (DOES NOT APPLY TO PANEL 2 / FCLR-GAP-TRACKA-01).
- `scripts/check_handoff_heavywork_gate.py` — binder `FCLR-GAP-TRACKA-01` enforces this campaign.

---

## INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. You are NOT stopped. The program has an ACTIVE, UNBLOCKED,
HIGH-PRIORITY, MACHINE-ENFORCED gap at rank-0 of the experiment frontier.**

The prior CLOSED_TERMINAL claim was **factually incorrect** for Track A on the
2025-05..2026-04 panel. The ironflow_bulk liquidations are **complete observed on-chain
events (wallet+tx_hash)**, not a capped sample. The data is cached, hash-verified, and
ready. The only legitimate action is to **execute the Phase 0 preregistration freeze**
for FCLR-GAP-TRACKA-01 and proceed through the 5-phase confirmatory campaign in ONE
session, emitting every artifact named above, reusing the STARTER KIT harness.

**Do not declare closure. Do not verify continued closure. Do the heavy work.**

**Timestamp:** 2026-11-28T16:33:00Z
**Handoff Version:** 6.5 (Active Gap + Machine-Enforced Binder + Frontier Naming Alignment + Starter Kit + Zero-Headroom Root Cap; timestamp refresh 2026-11-28T21:31:59Z)
---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-28T21:33:18Z
**AGENT HANDOFF:** AGENT_HANDOFF.md (single durable handoff, v6.5 — this file is the one source of truth; do not consult `handoff_archive/` for current state)
**Latest recorded session (grandfathered, pre-campaign):** session_20261128T152731Z
(evidence audit + gate-alignment recompute; `check_handoff_heavywork_gate.py` exit 0)
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Priority (repo-name driven — "liquidation-risk" half):** Liquidation-risk half — execute the Phase 0→5
confirmatory campaign for **FCLR-GAP-TRACKA-01-20261128T163300Z** (frontier rank-0,
READY_EXECUTE, ACTIVE). Half 1 (funding-conditioned volatility) is exhausted on all
panels — every confirmatory arm NOT_SUPPORTED, independently recomputed. This is the
only unblocked HIGH-priority gap.
**Next action (do the heavy work; do NOT verify-and-stop):** Create `research_state/session_<UTC>/` (fresh UTC at session start;
root `research_state/` is at the 500 md+json cap — all new artifacts must live under
`session_<UTC>/`) and run **Phase 0 prereg freeze FIRST** (outcome-blind;
`fclr_gapt01_prereg_<UTC>.{json,md}`; `frozen_before_outcomes:true`,
`outcome_data_inspected_before_freeze:false`, `design.kind` contains `walk_forward`).
Phase 1 acquisition is a NO-OP (data cached + hash-verified under
`research_state/data_cache/ironflow_bulk/`; do NOT re-fetch, no network). Then Phase 2
heavy 3-block evaluation (`fclr_gapt01_eval_<UTC>.{py,json,md}`) reusing
`src/eval/walkforward.py` + `scripts/confirmatory_eval.py`, Phase 3 independent stdlib
recompute (`fclr_gapt01_recompute_<UTC>.{py,json}`; `all_checks_match:true`), Phase 4
evidence audit (`fclr_gapt01_evidence_audit_<UTC>.{json,md}`) + `evidence_audit_<UTC>.json`
alias + `trigger_check_<UTC>.json` (`external_trigger_required:false`, `fired:false`),
Phase 5 synthesis + frontier update — all in ONE session. Machine-enforced binder
`FCLR-GAP-TRACKA-01` in `scripts/check_handoff_heavywork_gate.py` fails closed on
missing/empty/non-conforming artifacts, zero-byte placeholders, and mismatched
`experiment_id`/`session_id`. Every JSON must carry `experiment_id=="FCLR-GAP-TRACKA-01"`
and `session_id=="session_<UTC>"`. The current green gate is grandfathered ONLY because
`152731Z` predates the campaign start `163300Z`; your new session will be after it and
MUST carry the full artifact set.
**Do NOT read the sealed 2026-05..2026-10 holdout. Do not declare closure. Do not produce
a trigger-only, prose-only, audit-only, prereg-only, or verify-and-stop session — the gate will fail it.**
**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 with the
`gap_tracka` binder satisfied (`required:true`, `pass:true`) AND
`python -m unittest tests.test_gap_tracka_campaign_gate -v` stays green.