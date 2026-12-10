# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-10T13:34:10Z
**Session State:** HANDOFF REFRESH + BOTTLENECK REMOVAL. The prior handoff (2026-12-10T13:08:42Z, archived at `handoff_archive/AGENT_HANDOFF_20261210T130842Z_superseded.md`) mandated re-executing `FCLR-NEXT-SOURCE-DISCOVERY-02-20261210T125815Z` — a campaign already executed in session_20261210T125815Z (8 probes, 0 pass rubric) — while its own §3.3 forbade re-probing identical endpoints without new evidence. That contradiction blocked every future session (redo the sweep = inefficiency, skip it = gate FAIL). It is removed: DISCOVERY-02 is superseded in the gate by the new campaign below, which converts the sweep's one actionable finding (the frontier is blocked by a *local backfill gap*, not source absence) into heavy work.
**Last completed heavy sessions:** discovery sweep session_20261210T125815Z; program closure `FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z` (incl. RISK-07 fast recalibration, campaign `FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z`), session_20261210T110507Z.

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-10T13:34:10Z**
**Status: liquidation program CLOSED; volatility frontier blocked only by named missing cache cells that exist upstream. Execute FCLR-VOL-BACKFILL-01 in one session. Verify-and-stop, backfill-only, and prereg-only sessions FAIL the gate.**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 scripts/check_handoff_heavywork_gate.py   # must PASS; vol_backfill grandfathered, next_source_discovery_02 superseded_by FCLR-VOL-BACKFILL-01-20261210T133410Z
python3 scripts/next_campaign_status.py           # baseline: "no feasible 3-block design in ANY domain"; READY months 2024-04, 2024-05, 2025-01
```

## 2. Repository-name priority (why this campaign, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**.

- **Liquidation-risk half: closed.** Confirmatory program exhausted on frozen data; the 2026-12-10 discovery sweep probed 8 unauthenticated candidates (Binance Vision `liquidationSnapshot` listing = zero keys; Bybit 403 geo-block; OKX/Hyperliquid live-only; HF/Zenodo no admissible panel) — 0 pass the rubric (≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, license OK, unauthenticated). The discrete-time liquidation-hazard arm (GAP-TRACKA-03) remains TERMINAL PROMOTED on discrimination with the preserved PAVA-recalibration caveat. Re-probing those 8 endpoints without a dated change is not progress and is forbidden below.
- **Funding-conditioned-volatility half: blocked by 33 named missing cells, all verified present upstream on 2026-12-10** (this session's bounded HEAD checks: fundingRate monthly zips 15/15 HTTP 200; daily `1h` premium/index kline paths sampled 200). Per-symbol cache recount (`scripts/next_campaign_status.py` logic):
  - `fundingRate` absent for **all 5 symbols × 2024-01, 2024-02, 2024-03** (klines complete those months) → blocks disjoint test months 2024-04 (train 2024-02-24..03-24) and 2024-05 (train 2024-03-25..04-23).
  - `premiumIndexKlines` + `indexPriceKlines` absent: BTCUSDT 2024-12; ETHUSDT 2024-11, 2024-12; BNBUSDT/SOLUSDT/XRPUSDT 2024-11, 2024-12 (mark klines present) → blocks test month 2025-01 (train 2024-11-25..12-24).
  - Every other cell of those train windows is already on disk. This is precisely the "local backfill gap, not source absence" finding of the discovery sweep — the bottleneck §16 of RESEARCH_PROMPT.md tells us to remove with a materially different route, not re-probe around.

Correction of stale claims: `research_state/hypothesis_registry.json` holds 35 entries with mixed statuses (7 NOT_SUPPORTED, 7 NOT_MET, 6 NOT_REPLICATED, 4 SUPPORTED, …); the binding facts are the frontier output above and the closed liquidation program. Backfilling funding/klines creates **no** observed-liquidation labels and reopens **no** liquidation gate.

## 3. YOUR TASK — execute FCLR-VOL-BACKFILL-01 in ONE fresh session (gate-bound, cannot be deferred)

**Campaign ID:** `FCLR-VOL-BACKFILL-01-20261210T133410Z`
**Bottleneck removed by this handoff:** gate binder `vol_backfill` in `scripts/check_handoff_heavywork_gate.py` supersedes `next_source_discovery_02` (payload shows `superseded_by`). A post-start session without the artifacts below FAILS the gate (`VOL_BACKFILL_ARTIFACTS_MISSING` etc.). Backfill-only also fails: the evaluation must run in the same session.

All artifacts go in one fresh `research_state/session_<your-UTC>/` (root `research_state/*.md|*.json` count is 498/500 — never write there). Downloads go only into the existing layout under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`.

### Step A — backfill exactly the missing cells (unauthenticated, bounded)
Mirror the existing cache layout exactly (inspect `BTCUSDT_2024_04/BTCUSDT-fundingRate-2024-04*` and `BTCUSDT_2024_10/premiumIndexKlines-2024-10-01/` first). Idempotent skip-if-present, ≤2 retries/file, ≤30s timeouts, no credentials/keys/signup/requester-pays, sequential. Verify every zip (`zipfile.testzip`), extracted CSV present/non-empty, timestamps inside the target month; record sha256 per file.

1. **Funding monthly (15 zips):** for SYM ∈ {BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT}, M ∈ {2024-01, 2024-02, 2024-03}: GET `https://data.binance.vision/data/futures/um/monthly/fundingRate/{SYM}/{SYM}-fundingRate-{M}.zip` → `data_cache/{SYM}_{YYYY_MM}/{SYM}-fundingRate-{M}.zip` + extracted `{SYM}-fundingRate-{M}/{SYM}-fundingRate-{M}.csv` + `.sha256` sidecars.
2. **Premium/index daily 1h (550 zips):** cells = BTCUSDT×2024-12, ETHUSDT×(2024-11,2024-12), BNBUSDT/SOLUSDT/XRPUSDT×(2024-11,2024-12); kinds = premiumIndexKlines, indexPriceKlines; every calendar day (31+61+61+61+61 = 275 days × 2 kinds). URL: `https://data.binance.vision/data/futures/um/daily/{kind}/{SYM}/1h/{SYM}-1h-{date}.zip` → `data_cache/{SYM}_{YYYY_MM}/{kind}-{date}/{SYM}-1h-{date}.zip` + extracted `.csv` + `.sha256` sidecars.
3. Do **not** backfill anything else (BNB/SOL/XRP 2024-10 premium/index sits inside the sealed FCLR-003 test window and blocks nothing).

### Step B — frontier recompute (before any outcome is computed)
Re-run `python3 scripts/next_campaign_status.py --json` and independently recount per-symbol-month funding/kline cells from disk. Expected: disjoint feasible blocks = **2024-04, 2024-05, 2025-01** (n=3). Any cell still missing after Step A must be recorded byte-level (HTTP status, byte count, testzip result) — never silently zero-filled.

### Step C — outcome-blind prereg freeze (before any test outcome is read)
Freeze, bound by sha256 to your Step-A manifest: per-cell **independent** disjoint-block protocol (own 30-day train + 7-day embargo + 30-day test; test months = the Step-B feasible set by mechanical rule, expected {2024-04, 2024-05, 2025-01}); frozen §14 model forms B0/B1/C1/C2 (HAR log-RV baseline vs +signed funding/past-only-90d |funding| percentile vs +premium/EMA); primary contrast C2 vs B1 paired QLIKE, ≥2% relative materiality floor, joint time-block bootstrap (≥2000 reps, resampling time blocks across symbols), Holm correction over the declared family (cells × contrasts). Adapt the precedent disjoint-cell scripts (`scripts/fclr_fwd_vol_2024_disjoint_2024_06.py`, `scripts/fclr_fwd_vol_2025_disjoint_cross.py`); invent no new model forms. If Step B yields <3 feasible blocks, the evaluation still runs on the feasible subset labeled PILOT/INCONCLUSIVE-shortfall (§14) — thresholds are never relaxed after seeing outcomes.

### Step D — heavy evaluation, same session
Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs absolute + relative, block-bootstrap CIs, per-symbol and per-block breakdowns), campaign verdict per cell and overall. Cells are independent: report them separately; any combined summary must disclose that the 2024-04/2024-05 windows are train-adjacent (no pooled claim that pretends mutual non-overlap).

### Step E — independent recompute + audits + carry-forward
Independent stdlib recompute from the eval JSON and Step-A/B manifests (`all_checks_match` reported honestly). Then: `fclr_volbackfill01_evidence_audit_<UTC>.json/.md`, gate alias `evidence_audit_<UTC>.json`, non-empty `trigger_check_<UTC>.json` (internal frontier trigger — no external source required), and copy the complete program-closure + RISK-07 bundles from session_20261210T110507Z (also present in session_20261210T125815Z) so the `program_closure`/`risk_07` binders stay green. Record your session as latest in this handoff.

**Required artifact set (gate-bound, all non-empty):** `fclr_volbackfill01_backfill_manifest_.json/.md`, `fclr_volbackfill01_frontier_recompute_.py/.json/.md`, `fclr_volbackfill01_prereg_.json/.md`, `fclr_volbackfill01_eval_.py/.json/.md`, `fclr_volbackfill01_recompute_.py/.json`, `fclr_volbackfill01_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json`.
**Done means:** `python3 scripts/check_handoff_heavywork_gate.py` exits 0 with `vol_backfill.required=true` and `vol_backfill.pass=true` for YOUR session, and `python3 scripts/next_campaign_status.py` reflects the post-backfill frontier.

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
python3 -m unittest tests.test_vol_backfill_campaign_gate   # binder + supersession regression (8 tests)
ls research_state/session_20261210T125815Z/       # discovery-02 sweep + carried closure bundle (historical, do not redo)
```

**Next session's single highest-value task:** execute §3 (backfill → frontier recompute → prereg → disjoint-block evaluation) in one fresh session. The source exists, the cells are enumerated above, and the gate makes avoidance impossible: a session ending without the §3 artifact set fails verification by construction.
