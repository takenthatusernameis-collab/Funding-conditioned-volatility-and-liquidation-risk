# AGENT HANDOFF — FCLR-GAP-TRACKA-01 (rank-0 active gap)
**Generated:** 2026-11-29T03:30:26Z
**Refreshed:** 2026-11-29T03:30:26Z (this refresh: re-verified live, no state change — `python scripts/check_handoff_heavywork_gate.py` exit 0 `heavy_session=session_20261128T152731Z session_ok=True root=500/500 reason=OK`; `python -m unittest tests.test_gap_tracka_campaign_gate -v` 6/6; deps importable numpy 2.5.5 / pandas 3.1.1 / scipy 1.18.1 / pyarrow 26.0.1; `check_ironflow_cache_integrity.py` 48 objects / 0 failures; frontier scan = 1×READY_EXECUTE/ACTIVE (rank-0), 15×COMPLETED_VALIDATED/COMPLETE, 2×COMPLETED_VALIDATED/ACTIVE, 1×SUPERSEDED/COMPLETE, 1×SUPERSEDED_TERMINAL/COMPLETE, **0 blocked / 0 HOLD**; latest disk session session_20261128T152731Z still predates campaign start 20261128T163300Z so the gate is green ONLY via the intentional grandfather — the next session with UTC > 163300Z is forced through the full binder.)
**Program Status:** ACTIVE_GAP_UNBLOCKED — PRIORITY_WORK_AVAILABLE — DO NOT REFRESH-AND-STOP
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md` and `handoff_archive/HANDOFF_NEXT_SESSION.md`. Do not consult the archive for current state.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T03:30:26Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Priority (repo-name driven — the "liquidation-risk" half):** Execute the Phase 0→5 confirmatory campaign for **FCLR-GAP-TRACKA-01-20261128T163300Z** (frontier rank-0, `READY_EXECUTE`, `ACTIVE`, blockers None, data READY on disk). The "funding-conditioned-volatility" half is EXHAUSTED on every panel (all confirmatory arms NOT_SUPPORTED, independently recomputed); the only unblocked HIGH-priority gap is the observed-liquidation half. Every other panel/campaign is CLOSED or gated behind unsatisfied GATE4 / Gate-16 conditions — do NOT act on those.

> You are NOT blocked. You are NOT stopped. This is NOT a verify-and-stop. Refreshing this handoff is NOT the job and does NOT satisfy the gate. The single legitimate action is to create ONE fresh `research_state/session_<UTC>/` (UTC > 20261128T163300Z) and emit the full heavy artifact set below in that one session, reusing the STARTER KIT. Do the heavy work.

**FAST-PATH (copy-paste, run from repo root — this is the whole job):**
```
pip install -r requirements.txt            # one-time setup only; NOT data acquisition
export UTC=$(date -u +%Y%m%dT%H%M%SZ)      # fresh UTC at session start; MUST be > 20261128T163300Z
export SESSION=session_$UTC
mkdir -p research_state/$SESSION           # ALL artifacts go here; root is 500/500, ZERO headroom
# Phase 0 prereg (outcome-blind) -> Phase 2 eval -> Phase 3 recompute -> Phase 4 audit+trigger -> Phase 5 frontier
#   emit: fclr_gapt01_prereg_$UTC.{json,md}
#         fclr_gapt01_eval_$UTC.{py,json,md}
#         fclr_gapt01_recompute_$UTC.{py,json}
#         fclr_gapt01_evidence_audit_$UTC.{json,md} + evidence_audit_$UTC.json + trigger_check_$UTC.json
python scripts/check_handoff_heavywork_gate.py    # MUST exit 0 with gap_tracka required:true pass:true
python -m unittest tests.test_gap_tracka_campaign_gate -v   # MUST stay green
```

**Do first (only permitted network use):** `pip install -r requirements.txt` once (numpy/pandas/scipy/pyarrow/requests) — ~30s setup, already verified importable in this container at 2026-11-29T03:30:26Z (numpy 2.5.5 / pandas 3.1.1 / scipy 1.18.1 / pyarrow 26.0.1). If your container is fresh, re-run it; it is setup, NOT data acquisition. Do NOT fetch any new market data — the frozen, hash-verified cache under `research_state/data_cache/ironflow_bulk/` (liquidations/funding/candles_1h/open_interest, 2025-05..2026-10, 18 parquets each, 48/48 integrity OK) is authoritative.

**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 with the `gap_tracka` binder satisfied (`required:true`, `pass:true`) AND `python -m unittest tests.test_gap_tracka_campaign_gate -v` stays green. A partial, prose-only, audit-only, prereg-only, trigger-only, verify-and-stop, or arbitrary `recompute_*` session FAILS closed.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived)
The repository name mandates two halves:
- **Half 1 — Funding-conditioned volatility: CLOSED.** Binance 5-symbol archive (FCLR-LIVE-ARCHIVE-01..08) + broad ironflow panel (FCLR-VOL-BROAD/CORR/STRESS/JUMP-01) all COMPLETED_VALIDATED, all NOT_SUPPORTED, all `all_checks_match=true`. No further volatility work is warranted; do not re-run any closed arm.
- **Half 2 — Liquidation risk: ONE unblocked HIGH gap remains.** `FCLR-GAP-TRACKA-01-20261128T163300Z` — funding-conditioned features vs an RV-only baseline for next-24h observed Hyperliquid liquidation intensity on 2025-06..2026-04 (disjoint from the sealed 2026-05..2026-10 holdout), using complete observed on-chain ironflow labels.

---

## 2. DATA READINESS (verified on disk 2026-11-29T03:30:26Z — acquisition is a NO-OP)
| Input | Path | State |
|---|---|---|
| Observed liquidation labels (complete on-chain, wallet+tx_hash) | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18) | READY |
| 1h candles (RV context) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 + `.sha256` + `.accessed.json`) | READY |
| Open interest | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18) | READY |
| Sealed holdout | `.../ironflow_bulk/*/2026-05..2026-10.parquet` | SEALED — never read/score |

**No new fetch. No Binance merge. No Track A/B/C label merging. ironflow Hyperliquid only.**

---

## 3. MANDATORY FOCUS CAMPAIGN — PHASE 0→5 IN ONE SESSION (exact artifact names)
Create `research_state/session_<UTC>/` (fresh UTC at session start; root `research_state/` is at the EXACT 500 md+json cap — all new artifacts MUST live under `session_<UTC>/`). Emit, in ONE session:

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|-------|--------------------------------------------------|
| 0 prereg (outcome-blind, frozen BEFORE outcomes) | `fclr_gapt01_prereg_<UTC>.json`, `fclr_gapt01_prereg_<UTC>.md` |
| 1 source registry (NO-OP; document cached data) | documented inside prereg/registry — acquisition is NO-OP |
| 2 heavy 3-block confirmatory evaluation | `fclr_gapt01_eval_<UTC>.py`, `fclr_gapt01_eval_<UTC>.json`, `fclr_gapt01_eval_<UTC>.md` |
| 3 independent stdlib recompute | `fclr_gapt01_recompute_<UTC>.py`, `fclr_gapt01_recompute_<UTC>.json` |
| 4 evidence audit + gate alias + trigger | `fclr_gapt01_evidence_audit_<UTC>.json`, `fclr_gapt01_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` |
| 5 synthesis + frontier update | update `experiment_frontier.json` rank-0 verdict; demote to terminal |

**Content the gate enforces (fail closed if violated):**
- Every JSON carries `experiment_id == "FCLR-GAP-TRACKA-01"` and `session_id == "session_<UTC>"` (or `session_utc == "<UTC>"`).
- Prereg: `frozen_before_outcomes:true`, `outcome_data_inspected_before_freeze:false`, `design.kind` contains `walk_forward`, numeric `train_frac` in (0,1), integer `purge_embargo_h` >= 1, positive `materiality_floor_rel_qlike`, and `source_registry_sha256` bound to the source-registry file.
- Eval: `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened:true`, integer `n_forecasts`>=1 and `n_test_blocks`>=1, `metrics.{baseline,candidate}.{qlike,mse}` numeric >= 0, boolean `materiality_met`, concrete `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.
- Recompute: `all_checks_match:true`, non-null `n_checks`.
- Evidence audit + alias: `audit_pass:true`, `unresolved_blockers:[]`, `verdict` == eval verdict.
- Trigger: `external_trigger_required:false`, `trigger_source:"FROZEN_IRONFLOW_BULK"`, `fired:false`.
- **Do NOT read the sealed 2026-05..2026-10 holdout.**

**Machine-enforced binder:** `FCLR-GAP-TRACKA-01` in `scripts/check_handoff_heavywork_gate.py` fails closed on missing/empty/non-conforming artifacts, zero-byte placeholders, and mismatched `experiment_id`/`session_id`. Your new session (UTC > `20261128T163300Z`) MUST carry the full set above.

---

## 4. BOTTLENECKS — SCAN RESULT (this refresh, 03:30:26Z)
✅ **No blocked or inefficient sessions found.** Frontier scan: rank-0 `FCLR-GAP-TRACKA-01` is the ONLY `READY_EXECUTE`/`ACTIVE` item; ranks 1-19 are `COMPLETED_VALIDATED`/`SUPERSEDED` (no re-run permitted). 0 sessions are `BLOCKED`/`HOLD`. Nothing to unblock beyond keeping the grandfather intact.
✅ **The only residual "inefficiency" is the refresh-and-stop loop itself.** Prior sessions repeatedly refreshed this handoff without creating a post-start session. That is now explicitly disallowed in §0: refreshing is NOT the job; the gate stays green today ONLY via the grandfather (latest on-disk session `session_20261128T152731Z` predates campaign start `20261128T163300Z`). The first session with UTC > `163300Z` is forced through the full binder and cannot pass with a refresh, a trigger check, an audit, a prereg, or an arbitrary `recompute_*` file.
✅ **Dependency bottleneck pre-cleared:** `pip install -r requirements.txt` already executed and verified importable this container (numpy 2.5.5 / pandas 3.1.1 / scipy 1.18.1 / pyarrow 26.0.1). Re-run only if your container is fresh (~30s, setup not data acquisition).
✅ **Do NOT create a new session dir or root file during a handoff refresh** (root is 500/500, ZERO headroom) — the gate fails closed. The next session creates its own `session_<UTC>/`.

---

## 5. HARD CONSTRAINTS (IMMUTABLE)
- **No new market-data network access** — the frozen cache is authoritative. Only permitted network use is one-time `pip install -r requirements.txt`.
- **No re-run** of any closed volatility arm (Panel 1 all 7 NOT_SUPPORTED; Panel 3 all 8 NOT_SUPPORTED) or Panel 1 terminal liquidation tracks.
- **No risk overlay** (§9 forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (root at EXACTLY 500/500 — ZERO headroom). All new artifacts under `research_state/session_<UTC>/`.
- **No threshold-shop** or floor relaxation after outcomes; **no relabeling** exploratory as confirmatory.
- **No future/non-existent session IDs** in this handoff before artifacts exist (gate fails closed on `HANDOFF_STALE_LATEST_SESSION` / `HEAVY_SESSION_DIR_MISSING`).
- **Materiality floor: 2% relative (frozen).** **Multiplicity:** Holm familywise-error across declared experiment family.
- **Verdict rule:** `NOT_SUPPORTED`/`NOT_STABLE`/`STRUCTURALLY_BLOCKED` preserved honestly; no fabrication; no fabricated pass.

---

## 6. STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild from scratch)
All stdlib + numpy + pandas + pyarrow (install once via `pip install -r requirements.txt`). Import and adapt.
- **Data load / integrity:** `scripts/fclr_ironflow_bulk.py` (`local_path`, `sidecar_path`, `verify_object`, `validate_schema`, `read_sidecar`); `scripts/check_ironflow_cache_integrity.py` (`run(datasets, months)`).
- **Walk-forward splits + train-only normalization + per-split eval:** `src/eval/walkforward.py` (`build_walkforward_splits`, `SplitBounds`, `apply_train_only_normalization`, `evaluate_split`).
- **Confirmatory statistics:** `scripts/confirmatory_eval.py` (`fit_standardized_ols`, `predict_standardized_ols`, `compute_metrics` QLIKE/MSE, `compute_paired_bootstrap`, `holm_correction`, `check_non_overlapping_blocks`, `compute_p_value_from_ci`).
- **Feature engineering:** `src/features/funding.py`, `src/features/price.py`, `src/features/volatility.py`, `src/volatility/features.py`, `src/volatility/splits.py`, `src/volatility/block_bootstrap.py`.
- **Reference evaluators to mirror structure (NOT to re-run):** `scripts/fclr_liq_combined_xsec_eval.py`, `scripts/fclr_liq_combined_eval.py`, `scripts/run_volatility_funding_eval.py`, `scripts/confirmatory_eval.py::main`.
- **Independent recompute pattern:** `recompute_independent.py` (stdlib-only re-derivation → `all_checks_match:true`).

**Data schema (2025-06 verified):** `liquidations(timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash)`; `funding(timestamp, market, coin, dex, funding_rate, premium)`; `candles_1h(... open, high, low, close, volume, trades)`; `open_interest(... mark_price, oracle_price, open_interest, open_interest_usd)`.

---

## 7. KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — Rank-0: `FCLR-GAP-TRACKA-01-20261128T163300Z` (READY_EXECUTE, ACTIVE, data READY, 6 phases).
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each for liquidations/funding/candles_1h/open_interest (2025-05..2026-10), sha256 + accessed.json.
- `scripts/check_handoff_heavywork_gate.py` — binder `FCLR-GAP-TRACKA-01` enforces this campaign.
- `tests/test_gap_tracka_campaign_gate.py` — 6/6 regression pinning the grandfather + full-package contract.

---

## 8. INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. Do NOT declare closure. Do NOT verify continued closure. Do NOT refresh this handoff and stop. Do the heavy work.** The prior CLOSED_TERMINAL claim was factually incorrect for Track A on the 2025-05..2026-04 panel — ironflow_bulk liquidations are complete observed on-chain events (wallet+tx_hash), cached, hash-verified, ready. Execute the Phase 0 preregistration freeze for FCLR-GAP-TRACKA-01 and proceed through the 5-phase confirmatory campaign in ONE session, emitting every artifact in §3, reusing the STARTER KIT.

**Timestamp:** 2026-11-29T03:30:26Z
**Handoff Version:** 6.34 (Active Gap + Machine-Enforced Binder + Repo-Name Priority + Zero-Headroom Root Cap + Dependency Pre-cleared + No-Blocked-Sessions re-confirmed + Refresh-and-Stop explicitly disallowed)