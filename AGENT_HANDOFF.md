# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-11T02:18:16Z
**Session State:** ACTIVE BOTTLENECK REMOVED — VERIFIED GREEN, REFRESHED. Gate `scripts/check_handoff_heavywork_gate.py` exits 0 (`vol_backfill.required=false` grandfathered until a post-start session dir exists, `vol_backfill.pass=true`, `next_source_discovery_02.superseded_by=FCLR-VOL-BACKFILL-01-20261210T133410Z`). `scripts/next_campaign_status.py` prints `CAMPAIGN STATUS: executable heavy work REMAINS (rank-0 ACTIVE)` naming the §3 campaign; `--json` reports `vol_backfill_campaign_status.active_heavy_work=true`, status `READY_EXECUTE`, `executed=false`. All 34 tests in `tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status` pass. Working tree clean, root artifacts 498/500, gate exit 0, campaign `FCLR-VOL-BACKFILL-01-20261210T133410Z` READY_EXECUTE/ACTIVE/executed=False. The backfill was NOT executed — it remains the next session's single gate-bound task (§3). A post-start session ending without the §3 artifact set FAILS verification by construction. Prior handoff archived verbatim at `handoff_archive/AGENT_HANDOFF_20261211T011719Z.md`; this file is the single durable handoff.

**Last completed heavy sessions:** discovery sweep session_20261210T125815Z (0/8 endpoints pass rubric); program closure session_20261210T110507Z.

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-11T02:18:16Z**
**Status: liquidation program CLOSED; volatility frontier blocked ONLY by 33 named missing cache cells that exist upstream. Execute the §3 campaign in ONE session. Trigger-only, backfill-only, prereg-only, verify-and-stop sessions FAIL the gate.**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 scripts/check_handoff_heavywork_gate.py   # must PASS; vol_backfill grandfathered (required=false until a post-start session dir exists), next_source_discovery_02 superseded_by the §3 campaign
python3 scripts/next_campaign_status.py           # must print "CAMPAIGN STATUS: executable heavy work REMAINS (rank-0 ACTIVE)" naming the §3 campaign; disjoint blocks still INFEASIBLE pre-backfill (local cells missing, §2)
```

## 2. Repository-name priority (why this campaign, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**.

- **Liquidation-risk half: CLOSED.** Confirmatory program exhausted on frozen data; the 2026-12-10 discovery sweep (FCLR-NEXT-SOURCE-DISCOVERY-02-20261210T125815Z, executed, now superseded — see gate payload `next_source_discovery_02.superseded_by`) probed 8 unauthenticated candidates (Binance Vision `liquidationSnapshot` listing = zero keys; Bybit 403 geo-block; OKX/Hyperliquid live-only; HF/Zenodo no admissible panel) — 0 pass the rubric (≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, license OK, unauthenticated). The discrete-time liquidation-hazard arm (GAP-TRACKA-03) remains TERMINAL PROMOTED on discrimination with the preserved PAVA-recalibration caveat. Re-probing those 8 endpoints without a dated change is not progress and is forbidden below.

- **Funding-conditioned-volatility half: BLOCKED by 33 named missing cells, all verified present upstream on 2026-12-10** (bounded HEAD checks: fundingRate monthly zips 15/15 HTTP 200; daily `1h` premium/index kline paths sampled 200). Per-symbol cache recount **re-verified on disk 2026-12-11T01:29Z** (this session; direct per-symbol glob + `next_campaign_status.py` aggregate — all three disjoint blocks still INFEASIBLE, funding absent 2024-01..03 for every symbol, premium/index 0/<days-in-month> for every §3 cell):
  - `fundingRate` absent for **all 5 symbols × 2024-01, 2024-02, 2024-03** (15 symbol-month cells; klines complete those months) → blocks disjoint test months 2024-04 (train 2024-02-24..03-24) and 2024-05 (train 2024-03-25..04-23).
  - `premiumIndexKlines` + `indexPriceKlines` absent (0 CSVs; mark klines present): BTCUSDT 2024-12; ETHUSDT 2024-11, 2024-12; BNBUSDT/SOLUSDT/XRPUSDT 2024-11, 2024-12 (18 symbol-month-kind cells) → blocks test month 2025-01 (train 2024-11-25..12-24).
  - Every other cell of those train windows is already on disk. This is precisely the "local backfill gap, not source absence" finding — the bottleneck RESEARCH_PROMPT.md §16 tells us to remove with a materially different route, not re-probe around.

- **Bottlenecks removed (2026-12-11T01:10:50Z, still in force):** (i) `research_state/experiment_frontier.json` rank-0 was the stale COMPLETED GAP-TRACKA-03 entry ("No remaining rank-0 campaign… Do NOT create new campaigns") — it contradicted this handoff and the gate, so no session could tell what rank-0 work was. It is now demoted to rank 31 (content preserved, verified this session) and the §3 campaign is rank-0 `READY_EXECUTE`/`ACTIVE`. (ii) `scripts/next_campaign_status.py` had campaign-status helpers for old campaigns but none for this one, so it printed only "no feasible 3-block design in ANY domain" — telling sessions to stop. It now has `vol_backfill_campaign_status()` (JSON key `vol_backfill_campaign_status`, `active_heavy_work=true` until a post-start session emits the eval artifact) and prints the rank-0 ACTIVE line. Regression tests updated/added in `tests/test_next_campaign_status.py` (34 tests pass with `tests.test_vol_backfill_campaign_gate`, re-run this session). (iii) Root-cap trap: `research_state/*.md|*.json` is at 498/500 — any session writing root artifacts exhausts it in one step; §3 routes every artifact into one fresh `session_<UTC>/` instead (see §4), so the cap cannot stall the campaign.

Correction of stale claims: `research_state/hypothesis_registry.json` holds mixed statuses; the binding facts are the frontier output above and the closed liquidation program. Backfilling funding/klines creates **no** observed-liquidation labels and reopens **no** liquidation gate.

## 3. YOUR TASK — execute the §3 campaign in ONE fresh session (gate-bound, cannot be deferred)

**Campaign ID:** `FCLR-VOL-BACKFILL-01-20261210T133410Z` (already announced; this session executes it)
**Bottleneck removed by this handoff:** gate binder `vol_backfill` in `scripts/check_handoff_heavywork_gate.py` supersedes `next_source_discovery_02` (payload shows `superseded_by`). A post-start session without the artifacts below FAILS the gate (`VOL_BACKFILL_ARTIFACTS_MISSING` etc.). Backfill-only also fails: the evaluation must run in the same session.

All artifacts go in one fresh `research_state/session_<your-UTC>/` (root `research_state/*.md|*.json` count is 498/500 — never write there). Downloads go only into the existing layout under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`.

### Step A — backfill exactly the missing cells (unauthenticated, bounded)

Mirror the existing cache layout exactly (inspect `BTCUSDT_2024_04/BTCUSDT-fundingRate-2024-04*` and `BTCUSDT_2024_10/premiumIndexKlines-2024-10-01/` first). Idempotent skip-if-present, ≤2 retries/file, ≤30s timeouts, no credentials/keys/signup/requester-pays, sequential. Verify every zip (`zipfile.testzip`), extracted CSV present/non-empty, timestamps inside the target month; record sha256 per file.

1. **Funding monthly (15 zips):** for SYM ∈ {BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT}, M ∈ {2024-01, 2024-02, 2024-03}: GET `https://data.binance.vision/data/futures/um/monthly/fundingRate/{SYM}/{SYM}-fundingRate-{M}.zip` → `data_cache/{SYM}_{YYYY_MM}/{SYM}-fundingRate-{M}.zip` + extracted `{SYM}-fundingRate-{M}/{SYM}-fundingRate-{M}.csv` + `.sha256` sidecars.

2. **Premium/index daily 1h (550 zips):** cells = BTCUSDT×2024-12, ETHUSDT×(2024-11,2024-12), BNBUSDT/SOLUSDT/XRPUSDT×(2024-11,2024-12); kinds = premiumIndexKlines, indexPriceKlines; every calendar day (31+61+61+61+61 = 275 days × 2 kinds). URL: `https://data.binance.vision/data/futures/um/daily/{kind}/{SYM}/1h/{SYM}-1h-{date}.zip` → `data_cache/{SYM}_{YYYY_MM}/{kind}-{date}/{SYM}-1h-{date}.zip` + extracted `.csv` + `.sha256` sidecars.

3. Do **not** backfill anything else (BNB/SOL/XRP 2024-10 premium/index sits inside the sealed FCLR-003 test window and blocks nothing).

### Step B — frontier recompute (before any outcome is computed)

Re-run `python3 scripts/next_campaign_status.py --json` and independently recount per-symbol-month funding/kline cells from disk. Expected: disjoint feasible blocks = **2024-04, 2024-05, 2025-01** (n=3); `vol_backfill_campaign_status.executed` flips only after Step D. Any cell still missing after Step A must be recorded byte-level (HTTP status, byte count, testzip result) — never silently zero-filled.

### Step C — outcome-blind prereg freeze (before any test outcome is read)

Freeze, bound by sha256 to your Step-A manifest: per-cell **independent** disjoint-block protocol (own 30-day train + 7-day embargo + 30-day test; test months = the Step-B feasible set by mechanical rule, expected {2024-04, 2024-05, 2025-01}); frozen §14 model forms B0/B1/C1/C2 (HAR log-RV baseline vs +signed funding/past-only-90d |funding| percentile vs +premium/EMA); primary contrast C2 vs B1 paired QLIKE, ≥2% relative materiality floor, joint time-block bootstrap (≥2000 reps, resampling time blocks across symbols), Holm correction over the declared family (cells × contrasts). Adapt the precedent disjoint-cell scripts (`scripts/fclr_fwd_vol_2024_disjoint_2024_06.py`, `scripts/fclr_fwd_vol_2025_disjoint_cross.py`); invent no new model forms. If Step B yields <3 feasible blocks, the evaluation still runs on the feasible subset labeled PILOT/INCONCLUSIVE-shortfall (§14) — thresholds are never relaxed after seeing outcomes.

### Step D — heavy evaluation, same session

Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs absolute + relative, block-bootstrap CIs, per-symbol and per-block breakdowns), campaign verdict per cell and overall. Cells are independent: report them separately; any combined summary must disclose that the 2024-04/2024-05 windows are train-adjacent (no pooled claim that pretends mutual non-overlap).

### Step E — independent recompute + audits + carry-forward

Independent stdlib recompute from the eval JSON and Step-A/B manifests (`all_checks_match` reported honestly). Then: `fclr_volbackfill01_evidence_audit_<UTC>.json/.md`, gate alias `evidence_audit_<UTC>.json`, non-empty `trigger_check_<UTC>.json` (internal frontier trigger — no external source required), and copy the complete program-closure + RISK-07 bundles from session_20261210T110507Z (also present in session_20261210T125815Z) so the `program_closure`/`risk_07` binders stay green. Record your session as latest in this handoff, and flip the frontier rank-0 entry (status/program_status) to reflect execution.

**Required artifact set (gate-bound, all non-empty):** `fclr_volbackfill01_backfill_manifest_.json/.md`, `fclr_volbackfill01_frontier_recompute_.py/.json/.md`, `fclr_volbackfill01_prereg_.json/.md`, `fclr_volbackfill01_eval_.py/.json/.md`, `fclr_volbackfill01_recompute_.py/.json`, `fclr_volbackfill01_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json`.

**Done means:** `python3 scripts/check_handoff_heavywork_gate.py` exits 0 with `vol_backfill.required=true` and `vol_backfill.pass=true` for YOUR session, and `python3 scripts/next_campaign_status.py` reflects the post-backfill frontier with the campaign executed.

## 4. DO NOT

- Re-probe the discovery-02 endpoints (Binance `liquidationSnapshot`, Bybit, OKX current-funding, Hyperliquid info, HF/Zenodo search) without a dated, recorded change — that campaign is executed and superseded.
- Create any other confirmatory campaign on frozen data, re-run terminal hazard bootstrap or the slow recalibration script, reopen any sealed holdout (incl. FCLR-003's 2024-10-02..12-31 window), or revert the `fit_logistic` sign fix.
- Read/compute test-month outcomes before the Step-C prereg sha256 is frozen; tune thresholds against 2024-04/2024-05/2025-01.
- Emit zero-byte/fabricated placeholders; submit trigger-only, backfill-only, prereg-only, or verify-and-stop sessions — the gate fails closed.
- Write root-level `research_state/*.md|*.json` (498/500 cap), modify `.github/workflows`, or add redundant controllers/schedulers/polling loops (RESEARCH_PROMPT.md §1).

## 5. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py   # PASS; vol_backfill present+grandfathered, next_source_discovery_02 superseded_by set
grep -n "VOL_BACKFILL\|vol_backfill" scripts/check_handoff_heavywork_gate.py | head
python3 -m unittest tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status   # binder + supersession + rank-0 regression (34 tests, re-run green 2026-12-11T01:29Z)
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"   # active_heavy_work=true until executed
ls research_state/session_20261210T125815Z/       # discovery-02 sweep + carried closure bundle (historical, do not redo)
ls -l handoff_archive/AGENT_HANDOFF_20261211T011719Z.md   # prior handoff, verbatim
```

**Next session's single highest-value task:** execute §3 (backfill → frontier recompute → prereg → disjoint-block evaluation) in one fresh session. The source exists, the cells are enumerated above, the frontier and status tool now both name this campaign rank-0 ACTIVE, and the gate makes avoidance impossible: a session ending without the §3 artifact set fails verification by construction.
