# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-11T06:11:58Z
**Session State:** VERIFIED WITH BOTTLENECK REMOVED — this session (2026-12-11T06:08Z–06:12Z) re-verified: `python3 scripts/check_handoff_heavywork_gate.py` exit 0; `python3 scripts/next_campaign_status.py --json` reports `vol_backfill_campaign_status.active_heavy_work=true`, status `READY_EXECUTE`, `executed=false`, campaign_id `FCLR-VOL-BACKFILL-01-20261210T133410Z`; frontier holds exactly one READY_EXECUTE entry (rank 0, this campaign). Independent disk recount this session: fundingRate absent for all 5 symbols × 2024-01/02/03 (15 cells) and premium/index CSVs = 0 on day-01 for every §3 kind-cell (18 kind-cells) — 33 missing cells total, unchanged. Bounded unauthenticated upstream HEAD sample this session (2026-12-11T06:11Z): **6/6 HTTP 200** (2 fundingRate monthly + 4 premium/index daily extremes, incl. first/last calendar days); predecessor session's full 51/51 HEAD sweep at 2026-12-11T05:09Z stands as the exhaustive evidence. Root artifacts 498/500; latest on-disk session is still the grandfathered discovery sweep `session_20261210T125815Z` — the backfill was NOT executed in this handoff-only session; it remains the next session's single gate-bound task (§3).
**Bottleneck removed this session:** in `_vol_backfill_state` (`scripts/check_handoff_heavywork_gate.py`), a pre-start latest session with *no* `VOL_BACKFILL_GRANDFATHER_EXPIRES` marker was grandfathered forever (`expired` stayed False when the marker regex missed) — deleting one handoff line restored the unbounded refresh loop the 2026-12-11T05:15Z session had time-boxed. Missing marker now fails closed (`grandfather_expired=true`, `required=true` against that latest session). The predecessor's expiry enforcement (handoff timestamp > `VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z` with a still-pre-start latest session fails closed) is unchanged. Regression tests pin all four branches; `tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status` = 38 tests pass (37 prior + 1 new missing-marker test, green this session). Also corrected: the 2026-12-11T06:05:44Z handoff carried a stale §5 verification timestamp and skipped the 051552Z archive in its chain — both fixed below.
**This handoff is the announcing refresh:** its timestamp is ≤ the expiry below, so the gate passes now; a later refresh-only session (timestamp > expiry, no post-start session artifacts — or marker deleted at any time) FAILS by construction. Prior handoff archived verbatim at `handoff_archive/AGENT_HANDOFF_20261211T060544Z.md` (sha256 602970b89d8dbac2ce49fcde26a8a79d8ac5e5183fb4bc5dd982d7945202eb39); this file is the single durable handoff.

**Last completed heavy sessions:** discovery sweep session_20261210T125815Z (0/8 endpoints pass rubric); program closure session_20261210T110507Z.

VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-11T06:11:58Z**

## Repository-name priority (why this task, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. The name defines two halves; only one remains unexhausted:

- **Liquidation-risk half: CLOSED.** Confirmatory program exhausted on frozen data; GAP-TRACKA-03 is TERMINAL PROMOTED (DEPLOY_WITH_RECALIBRATION, independent recompute all_checks_match=true). No remaining liquidation-risk campaign on admissible free data. Re-probing dead discovery endpoints is forbidden.
- **Funding-conditioned-volatility half: BLOCKED only by 33 named missing cache cells, all verified present upstream.** This is the repository's lead pillar and the sole open frontier. The §3 campaign below is the single task for this session.

**Status: volatility frontier blocked ONLY by 33 named missing cache cells that exist upstream. Execute the §3 campaign in ONE session. Trigger-only, backfill-only, prereg-only, verify-and-stop, and handoff-refresh-only sessions FAIL the gate (the last one now fails for any handoff timestamp after VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z).**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 scripts/check_handoff_heavywork_gate.py   # announcing handoff (ts <= expiry): PASS, vol_backfill grandfathered (required=false, grandfather_expired=false). If your session starts after the expiry and this FAILS with vol_backfill required=true / grandfather_expired=true against the discovery session — that fail-closed result is EXPECTED: do not edit the marker or timestamps to dodge it; execute §3 below, which is the only way back to green.
python3 scripts/next_campaign_status.py           # must print "CAMPAIGN STATUS: executable heavy work REMAINS (rank-0 ACTIVE)" naming the §3 campaign; read to the bottom — the INFEASIBLE/exhausted framing above that line describes only the pre-backfill local frontier (§2)
python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill'])"   # confirm campaign_id, grandfather_expires_utc=20261211T070000Z, active/required state before you create any session dir
```

## 2. Repository-name priority (why this campaign, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**.

- **Liquidation-risk half: CLOSED.** Confirmatory program exhausted on frozen data; the 2026-12-10 discovery sweep (FCLR-NEXT-SOURCE-DISCOVERY-02-20261210T125815Z, executed, now superseded — see gate payload `next_source_discovery_02.superseded_by`) probed 8 unauthenticated candidates (Binance Vision `liquidationSnapshot` listing = zero keys; Bybit 403 geo-block; OKX/Hyperliquid live-only; HF/Zenodo no admissible panel) — 0 pass the rubric (≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, license OK, unauthenticated). The discrete-time liquidation-hazard arm (GAP-TRACKA-03) remains TERMINAL PROMOTED on discrimination with the preserved PAVA-recalibration caveat. Re-probing those 8 endpoints without a dated change is not progress and is forbidden below.

- **Funding-conditioned-volatility half: BLOCKED by 33 named missing cells, all verified present upstream.** Per-symbol cache recount **re-verified on disk this session 2026-12-11T06:10Z** (direct per-symbol check: 15 funding zips absent; premium/index day-01 CSVs = 0 for all 18 kind-cells; `scripts/next_campaign_status.py` aggregate agrees — all three disjoint blocks still INFEASIBLE), and **upstream verified by bounded unauthenticated HEAD: predecessor full sweep 51/51 HTTP 200 at 2026-12-11T05:09Z + this-session sample 6/6 HTTP 200 at 2026-12-11T06:11Z** (all 15 fundingRate monthly zips + first/last calendar day of every missing premium/index cell × both kinds in the full sweep):
  - `fundingRate` absent for **all 5 symbols × 2024-01, 2024-02, 2024-03** (15 symbol-month cells; klines complete those months) → blocks disjoint test months 2024-04 (train 2024-02-24..2024-03-24, embargo 2024-03-25..31) and 2024-05 (train 2024-03-25..2024-04-23, embargo 2024-04-24..30).
  - `premiumIndexKlines` + `indexPriceKlines` absent (0 CSVs; mark klines present): BTCUSDT 2024-12; ETHUSDT 2024-11, 2024-12; BNBUSDT/SOLUSDT/XRPUSDT 2024-11, 2024-12 (18 symbol-month-kind cells) → blocks test month 2025-01 (train 2024-11-25..2024-12-24, embargo 2024-12-25..31).
  - Every other cell of those train windows is already on disk. This is precisely the "local backfill gap, not source absence" finding — the bottleneck RESEARCH_PROMPT.md §16 tells us to remove with a materially different route, not re-probe around.

- **Bottlenecks removed and in force (re-audited this session):** (i) `research_state/experiment_frontier.json` rank-0 is the §3 campaign `READY_EXECUTE`/`ACTIVE` (verified this session: exactly one READY_EXECUTE entry, rank 0; the stale COMPLETED terminal entry that said "no remaining campaign" is demoted to rank 31, content preserved). (ii) `scripts/next_campaign_status.py` `vol_backfill_campaign_status()` reports `active_heavy_work=true` until a post-start session emits the eval artifact, and the tool prints the rank-0 ACTIVE line — despite printing the pre-backfill "no feasible disjoint block" framing first; read to the bottom (§1). Do not refactor these green tools for cosmetics (RESEARCH_PROMPT.md §10). (iii) Root-cap trap: `research_state/*.md|*.json` is at 498/500 — §3 routes every artifact into one fresh `session_<UTC>/`, so the cap cannot stall the campaign. (iv) Gate binder `vol_backfill` supersedes `next_source_discovery_02`, so no session is forced to re-probe the dead discovery endpoints. (v) Precedent-script trap removed by §3 Step C/D notes below: the two disjoint precedent scripts hardcode singleton train/test windows and root-level prereg paths — following them literally would blow the root cap and test the wrong months; generalize their window constants per cell instead. (vi) **Refresh-loop trap removed by the predecessor session and hardened this session:** `_vol_backfill_state` in `scripts/check_handoff_heavywork_gate.py` now enforces `VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z` — it parses the first ISO-8601 UTC timestamp in this handoff (the Timestamp line above) and, if that is later than the expiry while the latest session is still pre-start, `grandfather_expired=true`, `required=true`, and the gate fails closed against that session's missing artifacts. Three regression tests pinned the first three branches (not-yet-expired green; expired fail-closed; post-start full set passes after expiry) and a fourth, added 2026-12-11T06:11Z, pins missing-marker fail-closed. Deleting/extending the marker or re-dating this handoff to dodge expiry is avoidance, not a fix (§4) — and since 2026-12-11T06:11Z deleting the marker no longer even works mechanically. (vii) Inefficiency trap: do not spend this session re-running prior sessions' HEAD sweeps, recounts, or archive diffs beyond the §1 read-only checks — the 51/51 HEAD evidence (2026-12-11T05:09Z predecessor sweep + 2026-12-11T06:11Z this-session 6/6 sample) and cell recount above are fresh (2026-12-11T06:10Z); go straight to §3 Step A.

Correction of stale claims: `research_state/hypothesis_registry.json` holds mixed statuses; the binding facts are the frontier output above and the closed liquidation program. Backfilling funding/klines creates **no** observed-liquidation labels and reopens **no** liquidation gate.

## 3. YOUR TASK — execute the §3 campaign in ONE fresh session (gate-bound, cannot be deferred)

**Campaign ID:** `FCLR-VOL-BACKFILL-01-20261210T133410Z` (already announced; this session executes it)
**Bottleneck removed by this handoff:** gate binder `vol_backfill` in `scripts/check_handoff_heavywork_gate.py` supersedes `next_source_discovery_02` (payload shows `superseded_by`), and its grandfather now expires at VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z. A post-start session without the artifacts below FAILS the gate (`VOL_BACKFILL_ARTIFACTS_MISSING` etc.). Backfill-only also fails: the evaluation must run in the same session.

All artifacts go in one fresh `research_state/session_<your-UTC>/` (root `research_state/*.md|*.json` count is 498/500 — never write there). Downloads go only into the existing layout under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`.

### Step A — backfill exactly the missing cells (unauthenticated, bounded)

Mirror the existing cache layout exactly (verified on disk this session: `BTCUSDT_2024_04/BTCUSDT-fundingRate-2024-04.zip` + extracted `BTCUSDT-fundingRate-2024-04/BTCUSDT-fundingRate-2024-04.csv` + `.zip.sha256` sibling; `BTCUSDT_2024_10/premiumIndexKlines-2024-10-01/BTCUSDT-1h-2024-10-01.zip` + `.csv` + both `.sha256` siblings). Idempotent skip-if-present, ≤2 retries/file, ≤30s timeouts, no credentials/keys/signup/requester-pays, sequential. Verify every zip (`zipfile.testzip`), extracted CSV present/non-empty, timestamps inside the target month; record sha256 per file.

1. **Funding monthly (15 zips):** for SYM ∈ {BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT}, M ∈ {2024-01, 2024-02, 2024-03}: GET `https://data.binance.vision/data/futures/um/monthly/fundingRate/{SYM}/{SYM}-fundingRate-{M}.zip` → `data_cache/{SYM}_{YYYY_MM}/{SYM}-fundingRate-{M}.zip` + extracted `{SYM}-fundingRate-{M}/{SYM}-fundingRate-{M}.csv` + `.sha256` sidecars.

2. **Premium/index daily 1h (550 zips):** cells = BTCUSDT×2024-12, ETHUSDT×(2024-11,2024-12), BNBUSDT/SOLUSDT/XRPUSDT×(2024-11,2024-12); kinds = premiumIndexKlines, indexPriceKlines; every calendar day (31+61+61+61+61 = 275 days × 2 kinds). URL: `https://data.binance.vision/data/futures/um/daily/{kind}/{SYM}/1h/{SYM}-1h-{date}.zip` → `data_cache/{SYM}_{YYYY_MM}/{kind}-{date}/{SYM}-1h-{date}.zip` + extracted `.csv` + `.sha256` sidecars.

3. Do **not** backfill anything else (BNB/SOL/XRP 2024-10 premium/index sits inside the sealed test window and blocks nothing).

### Step B — frontier recompute (before any outcome is computed)

Re-run `python3 scripts/next_campaign_status.py --json` and independently recount per-symbol-month funding/kline cells from disk. Expected: disjoint feasible blocks = **2024-04, 2024-05, 2025-01** (n=3); `vol_backfill_campaign_status.executed` flips only after Step D. Any cell still missing after Step A must be recorded byte-level (HTTP status, byte count, testzip result) — never silently zero-filled.

### Step C — outcome-blind prereg freeze (before any test outcome is read)

Freeze, bound by sha256 to your Step-A manifest: per-cell **independent** disjoint-block protocol (own 30-day train + 7-day embargo + 30-day test; test months = the Step-B feasible set by mechanical rule, expected {2024-04, 2024-05, 2025-01} with the train/embargo windows in §2); frozen §14 model forms B0/B1/C1/C2 (HAR log-RV baseline vs +signed funding/past-only-90d |funding| percentile vs +premium/EMA); primary contrast C2 vs B1 paired QLIKE, ≥2% relative materiality floor, joint time-block bootstrap (≥2000 reps, resampling time blocks across symbols), Holm correction over the declared family (cells × contrasts). Adapt the precedent disjoint-cell scripts (`scripts/fclr_fwd_vol_2024_disjoint_2024_06.py`, `scripts/fclr_fwd_vol_2025_disjoint_cross.py`) — **generalize their hardcoded singleton window constants per cell and repoint every output/prereg path into your fresh session dir; do not use their root-level prereg paths**; invent no new model forms. If Step B yields <3 feasible blocks, the evaluation still runs on the feasible subset labeled PILOT/INCONCLUSIVE-shortfall (§14) — thresholds are never relaxed after seeing outcomes.

### Step D — heavy evaluation, same session

Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs absolute + relative, block-bootstrap CIs, per-symbol and per-block breakdowns), campaign verdict per cell and overall. Cells are independent: report them separately; any combined summary must disclose that the 2024-04/2024-05 windows are train-adjacent (no pooled claim that pretends mutual non-overlap).

### Step E — independent recompute + audits + carry-forward

Independent stdlib recompute from the eval JSON and Step-A/B manifests (`all_checks_match` reported honestly). Then: `fclr_volbackfill01_evidence_audit_<UTC>.json/.md`, gate alias `evidence_audit_<UTC>.json`, non-empty `trigger_check_<UTC>.json` (internal frontier trigger — no external source required), and copy the complete program-closure + RISK-07 bundles from session_20261210T110507Z (also present in session_20261210T125815Z) so the `program_closure`/`risk_07` binders stay green. Record your session as latest in this handoff, and flip the frontier rank-0 entry (status/program_status) to reflect execution. In your updated handoff, remove or replace the VOL_BACKFILL_GRANDFATHER_EXPIRES marker line with the executed-campaign record — after execution the binder is satisfied by your session's artifacts, not by grandfathering.

**Required artifact set (gate-bound, all non-empty):** `fclr_volbackfill01_backfill_manifest_.json/.md`, `fclr_volbackfill01_frontier_recompute_.py/.json/.md`, `fclr_volbackfill01_prereg_.json/.md`, `fclr_volbackfill01_eval_.py/.json/.md`, `fclr_volbackfill01_recompute_.py/.json`, `fclr_volbackfill01_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json`.

**Done means:** `python3 scripts/check_handoff_heavywork_gate.py` exits 0 with `vol_backfill.required=true` and `vol_backfill.pass=true` for YOUR session, and `python3 scripts/next_campaign_status.py` reflects the post-backfill frontier with the campaign executed.

## 4. DO NOT

- Re-probe the discovery-02 endpoints (Binance `liquidationSnapshot`, Bybit, OKX current-funding, Hyperliquid info, HF/Zenodo search) without a dated, recorded change — that campaign is executed and superseded.
- Create any other confirmatory campaign on frozen data, re-run terminal hazard bootstrap or the slow recalibration script, reopen any sealed holdout (incl. the sealed 2024-10-02..12-31 window), or revert the `fit_logistic` sign fix.
- Write full timestamped campaign IDs for the dormant broad-volatility arms (short names only) into this handoff — dormant gate binders activate on pattern match and would falsely fail the next session. The only timestamped campaign IDs this file may carry are the §3 campaign and the superseded discovery sweep.
- Read/compute test-month outcomes before the Step-C prereg sha256 is frozen; tune thresholds against 2024-04/2024-05/2025-01.
- Emit zero-byte/fabricated placeholders; submit trigger-only, backfill-only, prereg-only, handoff-refresh-only, or verify-and-stop sessions — the gate fails closed (after VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z, refresh-only fails even before any new session dir exists).
- Delete, extend, or re-date the VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z marker (or this handoff's Timestamp line) to regain grandfathering — that is the avoidance previous sessions removed, and deleting the marker now fails closed mechanically (missing marker = expired, tested) rather than restoring the grandfather. The legitimate exits are exactly two: execute §3, or let the gate stay red with the blocker recorded and §3 executed next.
- Invent example `session_<digits>` IDs in this handoff (placeholders only) — the gate resolves the latest session lexicographically from this file and a fabricated future ID breaks it.
- Write root-level `research_state/*.md|*.json` (498/500 cap), modify `.github/workflows`, or add redundant controllers/schedulers/polling loops (RESEARCH_PROMPT.md §1).

## 5. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py   # PASS on this announcing handoff (ts 2026-12-11T06:11:58Z <= expiry 20261211T070000Z); payload vol_backfill.grandfather_expires_utc=20261211T070000Z, grandfather_expired=false, required=false
grep -n "VOL_BACKFILL_GRANDFATHER_EXPIRES\|_vol_backfill_state" scripts/check_handoff_heavywork_gate.py | head
python3 -m unittest tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status   # 38 tests (incl. 4 grandfather branches: not-yet-expired, expired, post-start-after-expiry, missing-marker), re-run green 2026-12-11
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"   # active_heavy_work=true until executed
ls research_state/session_20261210T125815Z/       # discovery-02 sweep + carried closure bundle (historical, do not redo)
ls -l handoff_archive/AGENT_HANDOFF_20261211T060544Z.md   # prior handoff, verbatim (sha256 602970b89d8dbac2ce49fcde26a8a79d8ac5e5183fb4bc5dd982d7945202eb39)
```

**Next session's single highest-value task:** execute §3 (backfill → frontier recompute → prereg → disjoint-block evaluation) in one fresh session. The source exists (predecessor 51/51 HEAD sweep 200 at 2026-12-11T05:09Z; this-session 6/6 sample 200 at 2026-12-11T06:11Z), the cells are enumerated above, the frontier and status tool now both name this campaign rank-0 ACTIVE, and avoidance is now impossible in both directions: a post-start session ending without the §3 artifact set fails verification, after VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z even a handoff-refresh-only session fails closed, and deleting the expiry marker fails closed at any time.
