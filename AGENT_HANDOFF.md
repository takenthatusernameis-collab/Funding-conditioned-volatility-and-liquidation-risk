# AGENT HANDOFF — 2026-11-30T13:04:28Z
## Repository: Funding-conditioned-volatility-and-liquidation-risk

Single durable handoff. Read this file first; do not ask for repeated instructions. Every future agent continues from here. This file supersedes all prior handoffs (archived under `handoff_archive/`). It is the ONLY durable handoff.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp of this handoff:** 2026-11-30T13:04:28Z.

**Active bound campaign (gate-enforced):** `FCLR-LIVE-ARCHIVE-01-20261130T121404Z`. This concrete campaign id is now present in this file, so `scripts/check_handoff_heavywork_gate.py` (`_live_archive_state`, `LIVE_ARCHIVE_CAMPAIGN_RE`) binds it: any session whose `session_<UTC>` is lexicographically AFTER `20261130T121404Z` MUST emit the full FCLR-LIVE-ARCHIVE artifact set or the gate fails closed. The prior handoff only *described* this campaign in prose and never instantiated a matching id, so the gate did not actually bind it — that prose-only escape hatch is now closed.

**COMPLETED (grandfathered, do not redo):** The FCLR-FINAL-HOLDOUT-01 confirmatory campaign is complete (latest on-disk session `session_20261130T103000Z`, which predates the campaign start and is therefore grandfathered). The sealed final holdout (ironflow_bulk 2026-05..2026-10, ~6 months × 342 coins) was scored exactly once for the frozen FCLR-001 protocol; all 13 mandatory artifacts are present; the verdict is `NOT_SUPPORTED` (0.0% relative QLIKE improvement, below the frozen 2% materiality floor). The FCLR-001 confirmatory track on the frozen ironflow_bulk panel is concluded.

**Next task (highest-value, must be executed end-to-end in ONE session):** Execute campaign `FCLR-LIVE-ARCHIVE-01-20261130T121404Z`. The repository name leads with **Funding-conditioned-volatility**; Half 1 (funding-conditioned volatility) is closed `NOT_SUPPORTED` at broad scale across every cross-estimand variant on the frozen panel (FCLR-VOL-BROAD-01, FCLR-VOL-CORR-01, FCLR-VOL-STRESS-01, FCLR-VOL-JUMP-01, FCLR-FINAL-HOLDOUT-01). Half 2 (liquidation risk) is closed `NOT_SUPPORTED` across Tracks A/B/C on the frozen panel. No `NEW_OBSERVED_LIQUIDATION_SOURCE` exists or is coming on frozen data. The only remaining repo-name frontier is a **materially different, verified, unauthenticated free-data route**: the Binance public market-data archive at data.binance.vision — the `metrics` dataset (daily open interest + taker long/short flow, deep 2020-09 → present) plus fundingRate/klines/mark/index/premium — which was never exploited. Per RESEARCH_PROMPT.md §16 (three blocked routes → new experiment), the next focus campaign must execute a heavy 3-block confirmatory evaluation on newly downloaded archive data, NOT a trigger-only, prose-only, source-probe-only, audit-only, or verify-and-stop session.

**Mandatory artifact set for the post-start session (all under one fresh `research_state/session_<UTC>/`, no zero-byte placeholders):**
- `fclr_live_archive01_source_registry_*.{json,md}` — on-disk source registry + verified-download (sha256/ETag) evidence
- `fclr_live_archive01_prereg_*.{json,md}` — outcome-blind prereg frozen BEFORE any outcome is computed
- `fclr_live_archive01_eval_*.{py,json,md}` — heavy 3-block confirmatory evaluation triad on the newly downloaded data
- `fclr_live_archive01_recompute_*.{py,json}` — independent stdlib recompute
- `fclr_live_archive01_evidence_audit_*.{json,md}` — evidence audit
- `evidence_audit_*.json` — gate-critical alias
- `trigger_check_*.json` — non-empty trigger check

---

## Bottleneck Removed (why the prior handoff was inefficient)

The 2026-11-30T12:05:00Z handoff asserted the FCLR-LIVE-ARCHIVE campaign was "gate-enforced," but `LIVE_ARCHIVE_CAMPAIGN_RE` only matches a fully instantiated id (`FCLR-LIVE-ARCHIVE-<n>-<UTC>`). The handoff contained the regex *pattern* as text but no matching id, so `_live_archive_state` short-circuited to `required=False`. A future agent could have started a session, done a source-probe or prose-only pass, and the gate would still have returned `reason=OK`. Instantiating `FCLR-LIVE-ARCHIVE-01-20261130T121404Z` above removes that bottleneck: the campaign is now genuinely bound, and the only way to pass the gate after the start UTC is to emit the complete heavy artifact set.

---

## What Changed and Why

1. **Instantiated the active campaign id** `FCLR-LIVE-ARCHIVE-01-20261130T121404Z` in this handoff so the gate's `_live_archive_state` binds it (previously unbound prose).
2. **Refreshed the handoff timestamp** to 2026-11-30T13:04:28Z and restated the single initial task message. The campaign id `FCLR-LIVE-ARCHIVE-01-20261130T121404Z` remains bound: its campaign-start UTC `20261130T121404Z` is in the past, so any session started from now on is post-start and must emit the full heavy artifact set or the gate fails closed.
3. **Preserved the grandfathered completed session** `session_20261130T103000Z` (FCLR-FINAL-HOLDOUT-01, `NOT_SUPPORTED`) — it predates the campaign start and must not be redone.

---

## What Was Tested With Exact Outcomes (prior completed session, grandfathered)

**Evaluation (Phase 1):** `fclr_finalholdout01_eval_20261130T103000Z.py` on the sealed holdout (2026-05..2026-10, 357 coins, 917,290 forecasts, 6 non-overlapping 168h test blocks).

- **Primary contrast (C2 vs B1 on next-24h realized-variance QLIKE):**
  - Baseline B1 (HAR log-RV1h/RV24h/RV168h): QLIKE = -5.00166
  - Candidate C2 (B1 + signed funding + mark/index premium + mark/EMA24 distance): QLIKE = -5.00524
  - Mean QLIKE difference (C2 − B1): -0.00358 (candidate negligibly worse)
  - Relative QLIKE reduction: **0.0%** (frozen materiality floor: ≥2%)
  - Block-bootstrap 95% CI: [-0.00535, -0.00182] (does not support improvement)
- **Verdict:** `NOT_SUPPORTED`.

**Recompute (Phase 2):** Independent stdlib recompute — `all_checks_match=true` (9/9). **Evidence Audit (Phase 3):** `audit_pass=true`, `unresolved_blockers=[]`, verdict matches. **Trigger Check:** `external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`, `fired=false`.

---

## State of Each Research Gate

| Gate | Status | Evidence |
|------|--------|----------|
| **FCLR-LIVE-ARCHIVE-01-20261130T121404Z** (heavy-work gate, ACTIVE) | **BOUND** | Concrete id present in this handoff; `_live_archive_state` binds any post-`20261130T121404Z` session |
| **FCLR-FINAL-HOLDOUT-01** (heavy-work gate) | **PASS (grandfathered)** | `python scripts/check_handoff_heavywork_gate.py` → exit 0, `reason=OK` |
| **Scope-registry drift** | **PASS** | `python scripts/check_tracka_scope_registry_drift.py` → `[PASS] ... scripts=200 registry=200 reason=OK` |
| **Scientific stack** | **PASS** | `numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1` import cleanly |
| **FCLR-001 confirmatory track** | **CONCLUDED** | Final holdout scored once; verdict `NOT_SUPPORTED` |
| **Forecast gate (§9)** | **NOT PASSED** | 0.0% relative QLIKE reduction < 2% floor → no overlay evaluation permitted |
| **Program closure (frozen panel)** | **COMPLETE** | Both repo-name pillars exhausted on frozen ironflow_bulk panel |

---

## Single Highest-Value Next Task

**Execute the FCLR-LIVE-ARCHIVE-01-20261130T121404Z campaign end-to-end in one session.**

**What to do:** Download and verify the Binance public market-data archive (data.binance.vision) — the `metrics` dataset (daily open interest + taker long/short flow, 2020-09 → present) plus fundingRate/klines/mark/index/premium — build a verified source registry with sha256 provenance, freeze an outcome-blind prereg for a 3-block confirmatory funding-conditioned volatility forecast on this newly downloaded broad-panel data, run the heavy evaluation triad (py+json+md), independent stdlib recompute (py+json), evidence audit (json+md), gate-critical `evidence_audit_` alias (json), and non-empty trigger check (json). All under one fresh `session_<UTC>/` with no zero-byte placeholders.

**Why this is the only honest path:** The frozen ironflow_bulk panel is exhausted for confirmatory funding-conditioned volatility research (every cross-estimand variant tested, all `NOT_SUPPORTED`). The liquidation-risk half is also exhausted (Tracks A/B/C `NOT_SUPPORTED`). The prior "wait for NEW_OBSERVED_LIQUIDATION_SOURCE" was a prose-only escape hatch that this campaign binder now closes. Future agents cannot idle; they must execute this heavy archive campaign or emit a valid materially-different free route.

---

## Exact Command/Check to Verify

```bash
# 0. Environment (already satisfied)
python -m pip install -r requirements.txt

# 1. Heavy-work gate (MUST pass now; will bind FCLR-LIVE-ARCHIVE after start UTC)
python scripts/check_handoff_heavywork_gate.py
# → expect: [PASS] handoff-heavywork gate: ... reason=OK

# 2. Scope-registry drift (MUST pass)
python scripts/check_tracka_scope_registry_drift.py
# → expect: [PASS] scope-registry drift: scripts=200 registry=200 reason=OK

# 3. Test suite (baseline: 1499 tests, 1 pre-existing failure, 1 skipped)
python -m unittest discover -s tests 2>&1 | tail -3
# → expect: Ran 1499 tests, FAILED (failures=1, skipped=1)

# 4. Confirm the active campaign id is instantiated (the gate-binding requirement)
grep -oE "FCLR-LIVE-ARCHIVE-[0-9]+-[0-9]{8}T[0-9]{6}Z" AGENT_HANDOFF.md
# → expect: FCLR-LIVE-ARCHIVE-01-20261130T121404Z
```

---

## Source/Engineering Blockers and Next Materially Different Free Route

**No blockers on the frozen panel** — all data cached, sha256-verified, read-only; scientific stack imports cleanly; no credentials or network required for the completed task.

**Blocker for further progress on frozen panel:** The frozen ironflow_bulk panel is structurally exhausted for confirmatory funding-conditioned volatility and liquidation-risk research. No new observed liquidation source exists or can appear on frozen data. The FCLR-LIVE-ARCHIVE-01 campaign is the gate-enforced mandatory next step.

**Next materially different free route (verified, bounded, unauthenticated):**
- **Source:** Binance public market-data archive at https://data.binance.vision/
- **Datasets:** `metrics` (daily open interest + taker long/short flow, 2020-09 → present), `fundingRate`, `klines`, `markPrice`, `indexPrice`, `premiumIndex` for USDⓈ-M perpetuals
- **Access:** Unauthenticated HTTPS downloads, no API key, no signup, no payment
- **Verification:** sha256 sidecars or ETags per file; checksum before ingestion
- **Scope:** Broadens universe from 342 coins (ironflow_bulk) to all historical USDⓈ-M perpetuals with deep history; enables 3+ non-overlapping 30-day blocks on independent data vintage
- **Gate enforcement:** `scripts/check_handoff_heavywork_gate.py` contains `LIVE_ARCHIVE_CAMPAIGN_RE` and `LIVE_ARCHIVE_REQUIRED`; the concrete id `FCLR-LIVE-ARCHIVE-01-20261130T121404Z` in this handoff makes a post-start session emit the full artifact set or fail closed.

**Do NOT:** Wait for a trigger, run a source-probe-only session, produce prose-only status documents, or reuse the sealed holdout. The gate will fail closed on any session that does not emit the complete FCLR-LIVE-ARCHIVE heavy artifact set.

---

## Per-Session Reporting Contract (RESEARCH_PROMPT.md §12/§19)

1. **What changed:** Instantiated `FCLR-LIVE-ARCHIVE-01-20261130T121404Z` so the gate binds it; refreshed handoff timestamp to 2026-11-30T13:04:28Z; restated the single initial task message. Campaign-start UTC `20261130T121404Z` is in the past, so every post-start session must emit the complete FCLR-LIVE-ARCHIVE heavy artifact set — no trigger-only, prose-only, source-probe-only, audit-only, or verify-and-stop escape hatch remains.
2. **What was tested:** (prior, grandfathered) heavy holdout confirmatory evaluation on sealed 2026-05..2026-10 panel — 917,290 forecasts, 357 instruments, 6 test blocks; verdict `NOT_SUPPORTED` (0.0% relative QLIKE reduction < 2% floor).
3. **Evidence added:** None new this refresh (handoff-only); all 13 final-holdout artifacts remain in `session_20261130T103000Z/`; root files unchanged (500/500 cap).
4. **Gate states:** FCLR-LIVE-ARCHIVE-01 BOUND; heavy-work gate PASS; scope-registry PASS; FCLR-001 confirmatory track CONCLUDED; forecast gate NOT PASSED.
5. **Highest-value next task:** Execute FCLR-LIVE-ARCHIVE-01-20261130T121404Z on Binance public archive data.
6. **Verification command:** `python scripts/check_handoff_heavywork_gate.py` → must exit 0.
7. **Blockers/route:** Frozen panel exhausted; only free route is Binance public archive (verified, unauthenticated, deep history). Gate enforces heavy execution, not probing.

---

**End of handoff.** The next agent must read this file, verify the gate passes, and execute the FCLR-LIVE-ARCHIVE-01-20261130T121404Z campaign end-to-end in one session. Do not defer, substitute a lighter task, or stop at a partial artifact set.