# INITIAL TASK MESSAGE — 2026-12-05T04:01:58Z

## Repository-Name Prioritization (Single Source of Truth)

**Repository:** `Funding-conditioned-volatility-and-liquidation-risk`
**Name-derived priority:** The name has two halves — H1 (funding-conditioned volatility) and H2 (liquidation risk).
- **H1 is CLOSED NOT_SUPPORTED** across ALL estimands (QLIKE, correction-time/hazard, stress/tail, signed-jump, broad panel + 5-coin archive). FCLR-SIGNAL-EXISTENCE-01 (k=1 on 2025-09..2025-11) and FCLR-SIGNAL-EXISTENCE-02 (k=2 on 2025-12..2026-04) both returned NOT_SUPPORTED. The flexible k-NN upper bound was worse than B1 on both halves across the full development panel (2025-05..2026-04). No confirmatory work remains.
- **H2 (liquidation risk) is the ONLY remaining frontier.** Cross-sectional regime-conditioned funding effects (FCLR-XSEC-004/005/006) returned SUPPORTED but `promotable=false` (materiality floor NOT MET, temporal stability NOT_STABLE). The **liquidation HAZARD / time-to-event estimand (waiting time until next observed liquidation per coin) has NEVER been tested confirmatory** on the frozen panel. This is the highest-information-gain unfinished task aligned with the repository name.

**Conclusion:** The next session MUST execute FCLR-GAP-TRACKA-03 heavy work on the frozen ironflow_bulk panel. No exceptions, no substitutes, no escape hatches.

---

## Active Rank-0 Campaign (Gate-Enforced)

**Campaign:** `FCLR-GAP-TRACKA-03-20261203T150907Z`
**Status:** `ACTIVE rank-0` (`READY_EXECUTE`, `program_status=ACTIVE`, `active_heavy_work=true`)
**Gate:** `scripts/check_handoff_heavywork_gate.py` — currently GREEN only because no post-start session exists (grandfathered). **Will FAIL CLOSED (`pass=false`)** the instant any `research_state/session_<UTC>/` with UTC > `20261203T150907Z` appears WITHOUT the full `fclr_gapt03_*` artifact set.

**Rejected session types:** trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, arbitrary `recompute_*`.

---

## Mandatory Heavy-Work Path (FCLR-GAP-TRACKA-03)

**Estimand (DISTINCT from all closed terminals):** Discrete-time liquidation hazard / time-to-event. Model waiting time until next observed liquidation per coin as discrete-time survival/hazard regression. Compare C2 (RV-HAR + signed funding + trailing \|funding\| percentile + mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier.

**Frozen Data (read-only, on disk):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (72 parquet + 72 `.sha256` sidecars). Dev panel 2025-06..2026-04. Sealed holdout `2026-05..2026-10` stays **SEALED**.

**Outcome-Blind Prereg (frozen BEFORE outcomes):**
- Sequential look: k=1, alpha_1 = 0.05 (two-sided)
- Chronology: fit through 2025-11-30; scored walk-forward within 2025-06..2026-04 (≥3 non-overlapping 30-day blocks, ≥5 instruments, 48h purge+embargo at all splits)
- Estimand: per-coin + pooled out-of-sample time-dependent C-index + discrete-time hazard log-loss/Brier improvement of C2 over B1
- Decision rule: ≥2% relative improvement; block-bootstrap 95% CI excluding 0 in favorable direction; Holm across declared blocks/metrics; significance at alpha_1
- Multiplicity: raw + Holm-adjusted for all declared blocks/metrics; no post-hoc promotion

---

## Required Artifacts (Under ONE Fresh `research_state/session_<UTC>/`, UTC > `20261203T150907Z`)

All non-empty, no zero-byte placeholders. Machine-readable content validated by gate.

| # | Artifact Prefix | Formats | Key Validation |
|---|-----------------|---------|----------------|
| 1 | `fclr_gapt03_source_registry_` | json+md | sha256 inventory (≥54 files), `input_integrity.sha256_all_match=true`, `sha256_verified_bad=0` |
| 2 | `fclr_gapt03_prereg_` | json+md | `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`, `design.kind`=walk_forward, `materiality_floor_rel`≥2%, `source_registry_sha256` bound |
| 3 | `fclr_gapt03_eval_` | py+json+md | Heavy discrete-time hazard triad: C-index + hazard log-loss/Brier, walk-forward, bootstrap CI, Holm; `status`∈{CONFIRMATORY_COMPLETE,NOT_SUPPORTED,PROMOTED,INCONCLUSIVE}, `holdout_opened=true`, `n_events`≥1, `metrics.{baseline,candidate}.brier\|log_loss`, `verdict`∈{PROMOTED,NOT_SUPPORTED,INCONCLUSIVE} |
| 4 | `fclr_gapt03_recompute_` | py+json | Independent stdlib recompute from stored hashes/config; `all_checks_match=true` |
| 5 | `fclr_gapt03_evidence_audit_` + `evidence_audit_` (alias) | json+md + json | `audit_pass=true`, `unresolved_blockers=[]`, verdict matching eval (alias verdict must match too) |
| 6 | `trigger_check_` | json | Non-empty, `external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`, `fired=false` |

**All machine-readable artifacts MUST carry:** `experiment_id="FCLR-GAP-TRACKA-03"` and bind to fresh `session_id`/`session_utc`.

---

## Verification Commands (MUST PASS)

```bash
# 1. Heavy-work gate (post-start session must make this pass with required=true)
python3 scripts/check_handoff_heavywork_gate.py --json
# → pass=true, failures=[], gap_tracka_03.required=true, gap_tracka_03.pass=true

# 2. Control-plane tests (35 tests)
python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate
# → OK

# 3. Full suite (then restore cache)
python3 -m unittest discover -s tests
# → OK
git checkout -- research_state/ironflow_fastpath_cache.json  # MANDATORY before any git/gate step
```

---

## Hard Constraints (VIOLATION = GATE FAILURE)

- ❌ DO NOT re-run FCLR-GAP-TRACKA-01/02 or ANY terminal campaign (FCLR-VOL-*, FCLR-LIVE-ARCHIVE-*, FCLR-LIQ-*, FCLR-SIGNAL-EXISTENCE-*, FCLR-JOINT-*, FCLR-POOLED-*)
- ❌ DO NOT open sealed holdout (`2026-05..2026-10`) — SEALED
- ❌ DO NOT build risk overlay (forecast gate not passed)
- ❌ DO NOT add root-level `research_state/*.md|*.json` (cap 500; currently 492 — all new artifacts under fresh `session_<UTC>/`)
- ❌ DO NOT threshold-shop after outcomes; DO NOT relabel exploratory as confirmatory
- ❌ Firewall: Hyperliquid `ironflow` (Track A / observed) ONLY — no Binance merge; modeled != observed
- ❌ DO NOT modify `.github/workflows/*` (protected control plane)

---

## Bottleneck Status: ALL REMOVED

- ✅ Control-plane freshness independently verified (`check_handoff_heavywork_gate.py --json` → `pass=true`, `failures=[]`, `handoff_stale=false`, `gap_tracka_03.required=false` grandfathered, `gap_tracka_03.pass=true`)
- ✅ 35/35 control-plane tests PASS
- ✅ Frozen panel 72/72 parquet with sha256 sidecars confirmed on disk
- ✅ No post-start session exists (grandfathered correctly)
- ✅ Root `research_state/*.md|*.json` = 492/500 (8 slots headroom)
- ✅ No session blocked or inefficient
- ✅ Heavy-work path mandatory and gate-enforced

---

## Resume/Reopen Condition (Future Sessions Only)

New admissible unauthenticated liquidation/funding source passing rubric (≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — **must pre-register new experiment ID BEFORE outcome inspection**. If FCLR-GAP-TRACKA-03 returns NOT_SUPPORTED, liquidation-risk half is also closed on frozen panel; stable closeout pending trigger.

---

## Single Highest-Value Next Task (This Session)

**Execute FCLR-GAP-TRACKA-03 heavy work end-to-end:** Build discrete-time hazard evaluation on frozen ironflow_bulk panel (2025-06..2026-04 dev), produce all 6 required artifact families under one fresh `research_state/session_<UTC>/` (UTC > `20261203T150907Z`), pass gate verification. This is the ONLY task that advances the repository-name frontier.

**Exact artifact/command demonstrating progress:**
`python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true` with `gap_tracka_03.required=true` and `gap_tracka_03.pass=true` once post-start session exists.

---

**This message is the single durable handoff for the next agentic work session. Do not fork it. Archive superseded copies to `handoff_archive/` only. Heavy work is mandatory. No escape hatches.**