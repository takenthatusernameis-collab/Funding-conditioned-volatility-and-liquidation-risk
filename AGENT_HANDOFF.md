# AGENT HANDOFF — 2026-12-01T10:03:21Z
## SINGLE DURABLE HANDOFF — FCLR-LIQ-CONTAGION-001 IS THE SOLE REMAINING EXECUTABLE HEAVY WORK

**Repository:** `Funding-conditioned-volatility-and-liquidation-risk`
**Priority inference (from the repository name):** the name mandates three pillars —
(1) funding-conditioned, (2) volatility, (3) liquidation risk. No prior campaign has
joined all three. The one remaining campaign that does is the rank-0 frontier below.

| Pillar | Status | Evidence |
|--------|--------|----------|
| **Half 1 — Funding-conditioned volatility** | **EXHAUSTED** | 16+ confirmatory routes × 2 source families (ironflow_bulk 342-coin + Binance 5-symbol) all `NOT_SUPPORTED` per `RESEARCH_PROMPT.md` §16 |
| **Half 2 — Liquidation risk** | **ONE CAMPAIGN REMAINING** | `FCLR-LIQ-CONTAGION-001` — cross-coin liquidation contagion on the frozen 1.74M-event panel |

**Current rank-0** (`research_state/experiment_frontier.json`):
`FCLR-LIQ-CONTAGION-001-20261201T022133Z` — `status: READY_EXECUTE`, `program_status: ACTIVE`,
all four phases `PENDING`, `completed_session: null`.

**Last completed heavy session:** `session_20261201T020000Z` (FCLR-VOL-OI-01, verdict
`NOT_SUPPORTED`, 0.0% relative QLIKE < 2% floor, independent recompute `all_checks_match=true`
8/8, all 13 gate artifacts emitted). That session closed the volatility half.

---

## BOTTLENECKS REMOVED THIS SESSION (2026-12-01T10:03:21Z)

These were blocking or wasting every future session. All are fixed and verified:

1. **Gate-blocking marker (was fatal for ALL sessions).** `AGENT_HANDOFF.md` was missing the
   required marker `INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION`, so
   `check_handoff_heavywork_gate.py` failed closed (`HANDOFF_MARKERS_MISSING`) no matter what
   a session produced. **Fixed** — this file now carries the marker.
2. **Status-tool false negative (contradiction with the gate).** `next_campaign_status.py`
   counted the *grandfathered pre-start* session `session_20261121T193000Z` as "executed", so it
   reported `contagion_campaign_status.active_heavy_work = false` while the gate still demanded a
   **fresh** post-start session. A future agent trusting the status tool would conclude "no heavy
   work" and then hit the gate. **Fixed** — `executed` is now scoped to sessions created *after*
   the campaign start; verified `active_heavy_work = true`, `executed = false`.
3. **Missing runtime dependencies (heavy eval could not run).** `numpy`, `pandas`, `pyarrow`,
   `scipy` were absent (only `requests` present). **Fixed** — installed from `requirements.txt`
   (numpy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, scipy 1.18.1); imports verified.
4. **Handoff proliferation (ambiguity about the single source of truth).** Two extra root-level
   timestamped handoffs (`AGENT_HANDOFF_20261201T022133Z.md`, `AGENT_HANDOFF_20261201T095755Z.md`)
   competed with this file. **Fixed** — both moved to `handoff_archive/`. This file is the
   **single durable handoff**; the gate reads only `AGENT_HANDOFF.md`.
5. **Stale tests (false red).** The `vol_oi` "active heavy work" tests failed after the frontier
   advanced to contagion. **Fixed** — replaced with contagion equivalents; `tests/test_next_campaign_status.py`
   is 24/24 green.

---

## THE NEXT FOCUS CAMPAIGN — MACHINE-ENFORCED, CANNOT BE AVOIDED

| Field | Value |
|-------|-------|
| **Campaign ID** | `FCLR-LIQ-CONTAGION-001-20261201T022133Z` |
| **Estimand** | Cross-coin liquidation contagion — does observed liquidation intensity in coin *i* at *t* forecast boundary-breach / liquidation risk in coin *j* at *t+1*, beyond own-coin history? |
| **Data (READ-ONLY, FROZEN)** | `research_state/fclr_liq_combined_panel_20261115T181405Z.parquet` — 1,740,415 deduped observed liquidation events, 15 funded coins (AAVE, ADA, AVAX, BNB, BTC, CRV, DOGE, ETH, LINK, LTC, NEAR, SOL, SUI, UNI, XRP), 2025-03-23 → 2026-10-31 |
| **Panel SHA256** | `81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14` |
| **Build report** | `research_state/fclr_liq_combined_panel_build_report_20261115T181405Z.json` |
| **Design** | 3-block chronological walk-forward, 168h purge/embargo, panel fixed-effects; baseline = own-coin liquidation history; candidate = cross-coin liquidation network features; symmetric verdict rule; frozen 2% materiality floor |
| **Gate** | `python3 scripts/check_handoff_heavywork_gate.py contagion` (fails closed) |

**Why it cannot be dodged:** the gate binds the exact 13-artifact package to a session whose
UTC is **strictly greater than 20261201T022133Z**; the status tool now reports
`active_heavy_work = true`; the frontier shows rank-0 `READY_EXECUTE`; and the 3-block kline
exhaustion does **not** cover this event-panel domain (`RESEARCH_PROMPT.md` §16).

---

## MANDATORY 4-PHASE EXECUTION — ALL 13 ARTIFACTS UNDER ONE FRESH `session_<UTC>/`

Create the session directory first, with **UTC > 20261201T022133Z**:

```bash
SESSION_UTC=$(date -u +"%Y%m%dT%H%M%SZ")   # MUST be > 20261201T022133Z
mkdir -p "research_state/session_${SESSION_UTC}/"
```

| Phase | Artifacts (13 total, all non-empty) | Non-negotiable constraint |
|-------|--------------------------------------|---------------------------|
| **0. Source registry + prereg** | `fclr_liq_contagion01_source_registry_<UTC>.{json,md}`, `fclr_liq_contagion01_prereg_<UTC>.{json,md}` | Prereg frozen **BEFORE** any outcome (`outcome_data_inspected_before_freeze: false`, `frozen_before_outcomes: true`), hash-bound to the panel SHA256 |
| **1. Heavy evaluation** | `fclr_liq_contagion01_eval_<UTC>.{py,json,md}` | 3 chronological test blocks, 168h purge/embargo, panel fixed-effects, baseline = own-coin history, candidate = cross-coin network features; stdlib + numpy + pandas + pyarrow + scipy only |
| **2. Independent recompute** | `fclr_liq_contagion01_recompute_<UTC>.{py,json}` | Separate code path; `all_checks_match=true` (8/8 minimum) |
| **3. Evidence audit + trigger** | `fclr_liq_contagion01_evidence_audit_<UTC>.{json,md}`, `evidence_audit_<UTC>.json` (gate alias), `trigger_check_<UTC>.json` | `audit_pass=true`; trigger check non-empty |

**Hard constraints (violation = gate failure):** no network; no paid data; no credentials;
read-only frozen panel; no root-level `research_state/*.md|*.json` (root at 500-file cap — all
artifacts go under `session_<UTC>/`); no threshold-shopping after outcomes; no relabeling
exploratory as confirmatory; do not re-run any closed volatility arm; do not re-open sealed
holdouts.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **EXECUTE FCLR-LIQ-CONTAGION-001 NOW — IT IS THE FINAL HEAVY WORK MANDATED BY THE REPOSITORY NAME.**
>
> The repository is `Funding-conditioned-volatility-and-liquidation-risk`. Half 1 (funding-
> conditioned volatility) is exhausted across two independent source families (16+ confirmatory
> routes, all `NOT_SUPPORTED`). Half 2 (liquidation risk) has exactly one unexecuted confirmatory
> campaign on a different data domain: **cross-coin liquidation contagion** on the frozen
> 1.74M-event panel. This is the last heavy work; no further campaigns exist on admissible free data.
>
> **Your task:** create `research_state/session_<UTC>/` with **UTC > 20261201T022133Z**, execute the
> full 4-phase sequence, emit all 13 `fclr_liq_contagion01_*` artifacts (plus the gate-critical
> `evidence_audit_<UTC>.json` alias and a non-empty `trigger_check_<UTC>.json`), and pass the gate.
> Do **not** declare progress until `python3 scripts/check_handoff_heavywork_gate.py contagion`
> returns exit 0.
>
> **Data:** `research_state/fclr_liq_combined_panel_20261115T181405Z.parquet` (read-only; SHA256
> `81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14`; 1,740,415 events; 15 coins;
> 2025-03-23 → 2026-10-31).
> **Design:** 3-block chronological walk-forward, 168h purge/embargo, panel fixed-effects, baseline =
> own-coin liquidation history, candidate = cross-coin liquidation network features; symmetric verdict
> rule; frozen 2% materiality floor.
> **Constraints:** stdlib + numpy + pandas + pyarrow + scipy only (already installed); no network;
> prereg frozen before outcomes; no root-level files; no threshold-shopping.
> **Gate:** `python3 scripts/check_handoff_heavywork_gate.py contagion` — validates all 13 artifacts,
> prereg timing, recompute match, audit pass, trigger check.
>
> **If the contagion campaign returns `NOT_SUPPORTED`** (statistically significant edges but below
> the 2% materiality floor, as the earlier `session_20261121T193000Z` / `session_20261121T210000Z`
> reconciliation suggested), record the null honestly, then update `experiment_frontier.json` to
> `COMPLETED_VALIDATED` and write the next single durable handoff. Do not invent a new campaign to
> avoid the null; the program is then genuinely closed on admissible free data.

---

## VERIFY BEFORE STARTING

```bash
# 1. Rank-0 is the contagion campaign and it is active heavy work (must print active_heavy_work: true)
python3 scripts/next_campaign_status.py --json | python3 -c "import sys,json;print(json.load(sys.stdin)['contagion_campaign_status'])"

# 2. Panel present and SHA256 matches
sha256sum research_state/fclr_liq_combined_panel_20261115T181405Z.parquet
# Expected: 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14

# 3. Runtime deps importable
python3 -c "import numpy,pandas,pyarrow,scipy;print('deps ok')"
```

---

## SUCCESS CRITERIA — ALL MUST PASS

- [ ] Fresh `session_<UTC>/` created with UTC > 20261201T022133Z
- [ ] All 13 `fclr_liq_contagion01_*` artifacts emitted under that session directory (non-empty)
- [ ] Source registry documents the frozen panel provenance + SHA256
- [ ] Prereg frozen **before** outcomes (`outcome_data_inspected_before_freeze: false`)
- [ ] Heavy evaluation: 3-block walk-forward on the event panel with panel fixed-effects
- [ ] Independent recompute `all_checks_match=true` (separate code path)
- [ ] Evidence audit `audit_pass=true`; gate alias `evidence_audit_<UTC>.json` present
- [ ] Trigger check `trigger_check_<UTC>.json` non-empty
- [ ] `python3 scripts/check_handoff_heavywork_gate.py contagion` → **PASS** (exit 0)
- [ ] `python3 scripts/next_campaign_status.py --json` shows `contagion_campaign_status.active_heavy_work: false` (campaign complete)

---

## KEY FILES

| File | Purpose |
|------|---------|
| `research_state/fclr_liq_combined_panel_20261115T181405Z.parquet` | Frozen liquidation event panel (read-only) |
| `research_state/fclr_liq_combined_panel_build_report_20261115T181405Z.json` | Panel build provenance |
| `research_state/experiment_frontier.json` | Campaign registry — rank-0 is FCLR-LIQ-CONTAGION-001 |
| `scripts/check_handoff_heavywork_gate.py` | Gate (contagion family binds the 13-artifact package) |
| `scripts/next_campaign_status.py` | Status tool — now reports `active_heavy_work: true` for contagion |
| `RESEARCH_PROMPT.md` §14/§16/§19 | Protocol, adaptive-feasibility, per-session definition of done |

**Archived (superseded) handoffs:** `handoff_archive/AGENT_HANDOFF_20261201T022133Z.md`,
`handoff_archive/AGENT_HANDOFF_20261201T095755Z.md`. This file is the single durable handoff.

---
*Generated: 2026-12-01T10:03:21Z — durable, timestamped, gate-aligned.*