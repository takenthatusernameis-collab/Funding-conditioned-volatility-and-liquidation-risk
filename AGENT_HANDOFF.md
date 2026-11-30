# AGENT HANDOFF — 2026-11-30T13:15:00Z
## Repository: Funding-conditioned-volatility-and-liquidation-risk

Single durable handoff. Read this file first; do not ask for repeated instructions. Every future agent continues from here. This file supersedes all prior handoffs (archived under `handoff_archive/`). It is the ONLY durable handoff.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp of this handoff:** 2026-11-30T13:15:00Z.

**Active bound campaign (gate-enforced):** `FCLR-VOL-OI-01-20261130T131500Z`. This concrete campaign id is present in this file, so `scripts/check_handoff_heavywork_gate.py` (`_vol_oi_state`, `VOL_OI_CAMPAIGN_RE`) binds it: any session whose `session_<UTC>` is lexicographically AFTER `20261130T131500Z` MUST emit the full FCLR-VOL-OI artifact set or the gate fails closed.

**COMPLETED (grandfathered, do not redo):**
- `FCLR-FINAL-HOLDOUT-01` — sealed ironflow_bulk 2026-05..2026-10 holdout opened exactly once for the frozen FCLR-001 protocol in `session_20261130T103000Z`; verdict `NOT_SUPPORTED` (0.0% relative QLIKE reduction, below the frozen 2% floor). The holdout is now exhausted.
- `FCLR-LIVE-ARCHIVE-01` … `FCLR-LIVE-ARCHIVE-08` — Binance public-archive ladder on a 5-coin panel; all `NOT_SUPPORTED`. **Do not re-run.**
- Broad-panel `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` — all `NOT_SUPPORTED`; all conditioned on **funding + price only**.
- Liquidation-risk half (Tracks A/B/C, program closure) — all `NOT_SUPPORTED` on the frozen panel.

**Next task (highest-value, must be executed end-to-end in ONE session):** Execute campaign `FCLR-VOL-OI-01-20261130T131500Z`. The repository name leads with **Funding-conditioned-volatility**. Every broad-panel volatility arm so far conditioned only on funding + price; the only arms that ever used open interest + taker flow ran on a narrow 5-coin Binance archive. The one repo-name frontier never tested confirmatory at broad scale is whether **open interest + observed-liquidation intensity** features (both cached on disk for 342 coins, 2025-05..2026-04) improve out-of-sample next-24h realized-variance (QLIKE) forecasts beyond a funding+price HAR baseline. This is a heavy 3-block confirmatory evaluation on the broad ironflow_bulk development panel — NOT a trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, or re-run-a-terminal-endpoint session.

**Mandatory artifact set for the post-start session (all under one fresh `research_state/session_<UTC>/`, no zero-byte placeholders):**
- `fclr_voloi01_source_registry_*.{json,md}` — on-disk source registry (ironflow_bulk OI + liquidations + funding + candles, sha256 provenance)
- `fclr_voloi01_prereg_*.{json,md}` — outcome-blind prereg frozen BEFORE any outcome is computed
- `fclr_voloi01_eval_*.{py,json,md}` — heavy broad-panel walk-forward evaluation triad (B1 funding+price vs C = B1 + OI + liquidation-intensity)
- `fclr_voloi01_recompute_*.{py,json}` — independent stdlib recompute
- `fclr_voloi01_evidence_audit_*.{json,md}` — evidence audit
- `evidence_audit_*.json` — gate-critical alias
- `trigger_check_*.json` — non-empty trigger check

---

## Bottleneck Removed (why the prior handoff was inefficient)

The 2026-11-30T13:08:51Z handoff declared `FCLR-LIVE-ARCHIVE-01-20261130T121404Z` "active/bound" and told future agents to execute it. That was a re-run of an **already-terminal** endpoint: `FCLR-LIVE-ARCHIVE-01` ran to `NOT_SUPPORTED` on 2026-11-26 (`session_20261126T042519Z`), and the whole 01–08 ladder is exhausted. Because the latest on-disk session (`20261130T103000Z`) predated the fabricated start UTC, the gate reported `live_archive.required=false` and `reason=OK` — a future agent could re-derive a dead campaign and burn a session. This handoff retires that dead id and binds a genuinely new, repo-name-prioritized, heavy campaign (`FCLR-VOL-OI-01`) whose start UTC is in the past, so the only way to pass the gate after start is to emit the complete heavy OI+liquidation artifact set.

---

## State of Each Research Gate

| Gate | Status | Evidence |
|------|--------|----------|
| **FCLR-VOL-OI-01-20261130T131500Z** (heavy-work gate, ACTIVE) | **BOUND** | Concrete id present in this handoff; `_vol_oi_state` binds any post-`20261130T131500Z` session |
| **FCLR-FINAL-HOLDOUT-01** (heavy-work gate) | **PASS (grandfathered)** | `session_20261130T103000Z`; verdict `NOT_SUPPORTED` |
| **FCLR-LIVE-ARCHIVE-01..08** | **CONCLUDED** | All `NOT_SUPPORTED` (5-coin Binance) |
| **Scope-registry drift** | **PASS** | `python scripts/check_tracka_scope_registry_drift.py` → `reason=OK` |
| **Scientific stack** | **PASS** | `numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1` import cleanly |
| **Forecast gate (§9)** | **NOT PASSED** | 0.0% relative QLIKE reduction < 2% floor → no overlay evaluation permitted |
| **Program closure (frozen panel, funding+price)** | **COMPLETE** | Both repo-name pillars exhausted for funding+price conditioning |

---

## Single Highest-Value Next Task

**Execute the FCLR-VOL-OI-01-20261130T131500Z campaign end-to-end in one session.**

**What to do:** On the broad 342-coin ironflow_bulk **development** panel (2025-05..2026-04; cached + sha256-verified under `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/`), build a verified source registry, freeze an outcome-blind prereg for a 3-block chronological walk-forward (7-day purge/embargo) comparing baseline **B1** (HAR log-RV1h/RV24h/RV168h + funding + mark/index premium) against candidate **C** (B1 + open-interest level/change + observed-liquidation intensity) on next-24h realized-variance QLIKE with the frozen ≥2% materiality floor, run the heavy evaluation triad (py+json+md), independent stdlib recompute (py+json), evidence audit (json+md), gate-critical `evidence_audit_` alias (json), and non-empty trigger check (json). All under one fresh `session_<UTC>/` with no zero-byte placeholders.

**Why this is the only honest path:** Funding+price conditioning is exhausted at broad scale (all `NOT_SUPPORTED`); the 5-coin archive that used OI is exhausted; the sealed holdout is exhausted. Open interest + observed-liquidation intensity at broad scale is the last untested repo-name frontier and is fully available on disk with no network. The gate closes the re-run-terminal-endpoint and verify-and-stop escape hatches.

---

## Exact Command/Check to Verify

```bash
# 0. Environment (already satisfied)
python -m pip install -r requirements.txt

# 1. Heavy-work gate (MUST pass now; binds FCLR-VOL-OI after start UTC)
python scripts/check_handoff_heavywork_gate.py
# → expect: [PASS] handoff-heavywork gate: ... reason=OK

# 2. Scope-registry drift (MUST pass)
python scripts/check_tracka_scope_registry_drift.py
# → expect: [PASS] scope-registry drift: ... reason=OK

# 3. Test suite (baseline: 1499 tests, 1 pre-existing failure, 1 skipped)
python -m unittest discover -s tests 2>&1 | tail -3
# → expect: Ran 1499 tests, FAILED (failures=1, skipped=1)

# 4. Confirm the active campaign id is instantiated (the gate-binding requirement)
grep -oE "FCLR-VOL-OI-[0-9]+-[0-9]{8}T[0-9]{6}Z" AGENT_HANDOFF.md
# → expect: FCLR-VOL-OI-01-20261130T131500Z
```

---

## Source/Engineering Blockers and Route

**No blockers.** ironflow_bulk open_interest + liquidations + funding + candles_1h are cached and sha256-verified for 342 coins, 2025-05..2026-04; scientific stack imports cleanly; no credentials or network required.

**Do NOT:** Re-run any terminal arm (all `FCLR-VOL-*`, `FCLR-LIVE-ARCHIVE-01..08`, `FCLR-FINAL-HOLDOUT-01`); re-open the sealed 2026-05..2026-10 holdout; add root-level `research_state` files (root `*.md|*.json` at cap 500 — write only under a fresh `session_<UTC>/`); threshold-shop after outcomes; relabel exploratory as confirmatory. The gate fails closed on any post-start session that does not emit the complete FCLR-VOL-OI heavy artifact set.

---

## Per-Session Reporting Contract (RESEARCH_PROMPT.md §12/§19)

1. **What changed:** Retired the dead `FCLR-LIVE-ARCHIVE-01` re-run; bound new campaign `FCLR-VOL-OI-01-20261130T131500Z` in the gate (`VOL_OI_*`, `_vol_oi_state`, `vol_oi` payload); updated `experiment_frontier.json` rank-0 to the new campaign and demoted the completed final holdout; refreshed handoff timestamp to 2026-11-30T13:15:00Z.
2. **What was tested:** (prior, grandfathered) sealed holdout confirmatory evaluation — 917,290 forecasts, 357 coins, 6 test blocks; verdict `NOT_SUPPORTED` (0.0% relative QLIKE reduction < 2% floor).
3. **Evidence added:** None new this refresh (handoff/frontier/gate only); all final-holdout artifacts remain in `session_20261130T103000Z/`; root files unchanged (500/500 cap).
4. **Gate states:** FCLR-VOL-OI-01 BOUND; heavy-work gate PASS; scope-registry PASS; FCLR-001 confirmatory track CONCLUDED; forecast gate NOT PASSED.
5. **Highest-value next task:** Execute FCLR-VOL-OI-01-20261130T131500Z on the broad ironflow_bulk development panel (open interest + observed-liq features).
6. **Verification command:** `python scripts/check_handoff_heavywork_gate.py` → must exit 0.
7. **Blockers/route:** None; broad-panel OI+liq frontier is fully cached and gate-enforced.

---

**End of handoff.** The next agent must read this file, verify the gate passes, and execute the FCLR-VOL-OI-01-20261130T131500Z campaign end-to-end in one session. Do not defer, substitute a lighter task, re-run a terminal endpoint, or stop at a partial artifact set.