# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-11T16:13:57Z
**Session State:** HANDOFF REFRESH WITH BOTTLENECKS REMOVED — Steps A+B of the §3 campaign below are DONE (backfill 565/565 verified; frontier recomputed, modulo one diagnosed counting bug). Steps C–E (prereg → evaluation → recompute/audit) remain and are the next session's single gate-bound task. This handoff records the partial backfill session as latest, so the gate now FAILS CLOSED by design (`vol_backfill.required=true` against that incomplete session, artifact list below) — that red gate is the anti-avoidance mechanism, not a defect to edit away. `next_campaign_status.py` still reports the campaign `READY_EXECUTE`/`ACTIVE`, `executed=false`, `active_heavy_work=true`, campaign_id `FCLR-VOL-BACKFILL-01-20261210T133410Z`. Root artifacts 498/500. This handoff-only session created no new session dir and read no test outcomes (coverage recounts only).
**Bottlenecks removed this session:** (i) Stale handoff: the previous handoff (2026-12-11T06:22:00Z, archived verbatim at `handoff_archive/AGENT_HANDOFF_20261211T062200Z.md`, sha256 8224e7f0049a596a523ec7b72dfab1f80117a3a84bc93544d5ff42f19b3e4b0e) predated the backfill session and tripped `HANDOFF_STALE_LATEST_SESSION`; it is superseded by this file, the single durable handoff. (ii) False frontier exclusion: the Step-B recount in the backfill session checked only the flat CSV path (`<kind>-<date>/<SYM>-1h-<date>.csv`, its line 68), but 2024-04/2024-05 daily dirs nest the CSV one level deeper (`<kind>-<date>/<SYM>-1h-<date>/<SYM>-1h-<date>.csv`) — hence false `0/30` "missing" for April/May test months. A corrected coverage-only recount this session (recursive `**/*.csv`, same method as `scripts/next_campaign_status.py` `kline_months`) finds **all four cells per-symbol COMPLETE** (see §2). The precedent eval loader `scripts/fclr_fwd_vol_2024_disjoint_2024_06.py:_find_kline_csv` already handles both layouts — no data fix needed, only the recount method. Do not rewrite the archived backfill-session artifacts; supersede them with a corrected recompute in your fresh session. (iii) Re-download trap: all 565 files are on disk with sha256 sidecars and a verified manifest — carry it forward, never re-download (skip-if-present if you re-run anything). (iv) Grandfather ambiguity: the expiry marker below is in the past and, the latest recorded session now being post-start, the grandfather branch no longer applies at any timestamp — the binder is required against the latest recorded session until a complete executing session is recorded last. Deleting the marker changes nothing; do not touch gate/frontier code to manufacture green.

VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-11T16:13:57Z**

## Repository-name priority (why this task, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. The name defines two halves; only one remains unexhausted:

- **Liquidation-risk half: CLOSED.** Confirmatory program exhausted on frozen data; GAP-TRACKA-03 is TERMINAL PROMOTED (DEPLOY_WITH_RECALIBRATION, independent recompute all_checks_match=true). No remaining liquidation-risk campaign on admissible free data. Re-probing dead discovery endpoints is forbidden.
- **Funding-conditioned-volatility half: Steps A+B done; blocked only by the unrun preregistration+evaluation.** 565/565 backfill files verified on disk; corrected recount: all four disjoint cells complete per-symbol. This is the repository's lead pillar and sole open frontier. The §3 task (Steps C–E) is the single task for your session.

**Status: execute Steps C–E of `FCLR-VOL-BACKFILL-01-20261210T133410Z` in ONE fresh session. Trigger-only, prereg-only, verify-and-stop, and handoff-refresh-only sessions FAIL the gate (binder required against the latest recorded session; see §5 for the exact fail-closed state you inherit).**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 scripts/check_handoff_heavywork_gate.py   # EXPECTED FAIL (fail-closed): vol_backfill required=true vs the partial backfill session recorded last in §2, missing prereg/eval/recompute/audit/trigger artifacts. Do not edit the gate, frontier, markers, or timestamps to dodge it — executing §3 is the only way back to green.
python3 scripts/next_campaign_status.py           # must end with the rank-0 ACTIVE line naming this campaign (active_heavy_work=true); the "no feasible block" framing above it describes only the pre-backfill local frontier
python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill'])"   # confirm required=true and the exact missing-artifact list before creating your session dir
```

## 2. State of the campaign (verified on disk this session, 2026-12-11T16:13Z, coverage only — no outcomes read)

- **Step A DONE:** session_20261210T110507Z (program closure, historical) → session_20261210T125815Z (discovery sweep, historical) → **session_20261211T063849Z** (Step A+B): `fclr_volbackfill01_backfill_manifest_20261211T063849Z.json/.md` records 565 expected (15 fundingRate monthly + 550 premium/index daily 1h), 565 downloaded+verified, 0 failed; every zip testzip-verified, CSV timestamps in-month, sha256 sidecars present. Layout mirrors existing cache under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`.
- **Step B DONE with one bug, corrected here:** that session's frontier recompute agrees with `next_campaign_status.py` aggregate (n_feasible=4) but its per-symbol recount (flat-path only, its line 68) falsely reported 2024-04/2024-05 test months missing. Corrected recount this session (recursive `**/*.csv` per kind-day, funding CSV present, all 5 symbols, train+embargo+test span): **2024-03 COMPLETE, 2024-04 COMPLETE, 2024-05 COMPLETE, 2025-01 COMPLETE.** Mechanical feasible set for the prereg: **{2024-03, 2024-04, 2024-05, 2025-01}** (n=4 ≥ 3 → confirmatory branch), windows: 2024-03 (train 2024-01-24..02-22, embargo 02-23..02-29), 2024-04 (train 2024-02-24..03-24, embargo 03-25..03-31), 2024-05 (train 2024-03-25..04-23, embargo 04-24..04-30), 2025-01 (train 2024-11-25..12-24, embargo 12-25..12-31). Note 2024-03 enters the set because its Jan/Feb-2024 funding train months were backfilled in Step A — the earlier handoff's expected set {2024-04, 2024-05, 2025-01} is superseded by this mechanical result. Cells are independent per-cell evaluations; windows are train-adjacent (e.g. 2024-04 train overlaps 2024-03 test) — disclose this, make no pooled non-overlap claim.
- **Steps C–E NOT STARTED:** no prereg, eval, recompute, evidence audit, or trigger check exists in any session for this campaign; no test-month outcome has been computed or read by any session (Step B was coverage-only). `next_campaign_status.py` flips `executed` only when a post-start session contains `fclr_volbackfill01_eval_*.json`.
- **Correction of stale claims:** `research_state/hypothesis_registry.json` holds mixed statuses; the binding facts are the frontier output above and the closed liquidation program. Backfilling funding/klines created **no** observed-liquidation labels and reopens **no** liquidation gate.

## 3. YOUR TASK — execute Steps C–E in ONE fresh session (gate-bound, cannot be deferred)

**Campaign ID:** `FCLR-VOL-BACKFILL-01-20261210T133410Z` (announced; Steps A+B executed in session_20261211T063849Z; you finish it)

All artifacts go in one fresh `research_state/session_<your-UTC>/` (root `research_state/*.md|*.json` count is 498/500 — never write there). Downloads, if any file is unexpectedly missing, go only into the existing layout under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`, idempotent skip-if-present, ≤2 retries/file, ≤30s timeouts, no credentials.

### Step C — corrected frontier recompute + outcome-blind prereg freeze (before any test outcome is read)

1. Copy the Step-A backfill manifest (json+md) and the Step-B frontier_recompute triad into your fresh session (carry-forward; do not edit the archived originals). Re-run a **corrected** recount (recursive `**/*.csv` / precedent `_find_kline_csv` logic — never the flat-only path) as your own `fclr_volbackfill01_frontier_recompute_<UTC>.py/.json/.md`, superseding the buggy cell verdicts. Expected feasible set: {2024-03, 2024-04, 2024-05, 2025-01}; verify the +7-day target buffer week after each test month-end is on disk before freezing secondary-horizon handling — never evaluate a truncated forward target; if a buffer is absent, record it and restrict that cell to the primary 24h horizon in the prereg.
2. Freeze the preregistration **before computing any test outcome**, bound by sha256 to the Step-A manifest and your corrected recompute: per-cell independent disjoint-block protocol (own 30-day train + 7-day embargo + 30-day test; windows in §2); frozen §14 model forms B0/B1/C1/C2 (HAR log-RV baseline vs +signed funding/past-only-90d |funding| percentile vs +premium/EMA); primary contrast C2 vs B1 paired QLIKE, ≥2% relative materiality floor, joint time-block bootstrap ≥2000 reps resampling time blocks across symbols, Holm correction over the declared family (cells × contrasts). Adapt the precedent disjoint-cell scripts (`scripts/fclr_fwd_vol_2024_disjoint_2024_06.py`, `scripts/fclr_fwd_vol_2025_disjoint_cross.py`) — generalize their hardcoded singleton window constants per cell and repoint every output/prereg path into your fresh session dir; do not use their root-level prereg paths; invent no new model forms. If your corrected recount yields <3 feasible blocks, the evaluation still runs on the feasible subset labeled PILOT/INCONCLUSIVE-shortfall (§14) — thresholds are never relaxed after seeing outcomes.

### Step D — heavy evaluation, same session

Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs absolute + relative, block-bootstrap CIs, per-symbol and per-block breakdowns), campaign verdict per cell and overall. Cells are independent: report separately; any combined summary must disclose train-adjacency (§2).

### Step E — independent recompute + audits + carry-forward

Independent stdlib recompute from the eval JSON and Step-A/B manifests (`all_checks_match` reported honestly). Then: `fclr_volbackfill01_evidence_audit_<UTC>.json/.md`, gate alias `evidence_audit_<UTC>.json`, non-empty `trigger_check_<UTC>.json` (internal frontier trigger — no external source required), and copy the complete program-closure + RISK-07 bundles from the historical closure session recorded in §2 so the `program_closure`/`risk_07` binders stay green. Record your session as latest in this handoff (your session id must be the LAST `session_…` id in the file), flip the frontier rank-0 entry (status/program_status) to reflect execution, archive this handoff, and remove or replace the expired expiry marker line with the executed-campaign record — after execution the binder is satisfied by your session's artifacts, not by grandfathering.

**Required artifact set (gate-bound, all non-empty, all in your one fresh session):** `fclr_volbackfill01_backfill_manifest_.json/.md`, `fclr_volbackfill01_frontier_recompute_.py/.json/.md`, `fclr_volbackfill01_prereg_.json/.md`, `fclr_volbackfill01_eval_.py/.json/.md`, `fclr_volbackfill01_recompute_.py/.json`, `fclr_volbackfill01_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json`.

**Done means:** `python3 scripts/check_handoff_heavywork_gate.py` exits 0 with `vol_backfill.required=true` and `vol_backfill.pass=true` for YOUR session recorded last in the updated handoff, and `python3 scripts/next_campaign_status.py` shows the campaign executed.

## 4. DO NOT

- Re-probe the discovery-02 endpoints (Binance `liquidationSnapshot`, Bybit, OKX current-funding, Hyperliquid info, HF/Zenodo search) without a dated, recorded change — that campaign is executed and superseded by this one (gate payload `next_source_discovery_02.superseded_by`).
- Re-download or re-verify the 565 Step-A files wholesale — carry the manifest forward; skip-if-present only.
- "Fix" the archived Step-B recount in place, or trust its flat-path cell verdicts — supersede with your corrected recompute (§3 Step C).
- Create any other confirmatory campaign on frozen data, re-run terminal hazard bootstrap or the slow recalibration script, reopen any sealed holdout (incl. the sealed 2024-10-02..12-31 window), or revert the `fit_logistic` sign fix.
- Write full timestamped campaign IDs for dormant broad-volatility arms (short names only) into this handoff — dormant gate binders activate on pattern match and would falsely fail the next session. The only timestamped campaign IDs this file may carry are the §3 campaign and the superseded discovery sweep.
- Read/compute test-month outcomes before the Step-C prereg sha256 is frozen; tune thresholds against 2024-03/2024-04/2024-05/2025-01.
- Emit zero-byte/fabricated placeholders; submit trigger-only, prereg-only, verify-and-stop, or handoff-refresh-only sessions — the gate fails closed against the latest recorded session.
- Edit `scripts/check_handoff_heavywork_gate.py`, `scripts/next_campaign_status.py`, the frontier, the expiry marker, or this handoff's timestamps to manufacture a green gate. The legitimate exit is exactly one: execute §3 Steps C–E and record the executing session last.
- Invent example session ids in this handoff (placeholders only — the gate resolves the latest session from this file and a fabricated future id breaks it, including the stale check against disk).
- Write root-level `research_state/*.md|*.json` (498/500 cap), modify `.github/workflows`, or add redundant controllers/schedulers/polling loops (RESEARCH_PROMPT.md §1).

## 5. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py   # EXPECTED FAIL (fail-closed, by design): HANDOFF_STALE cleared; vol_backfill.required=true vs session_20261211T063849Z with prereg/eval/recompute/audit/trigger artifacts missing — that missing list is your §3 worklist
grep -n "VOL_BACKFILL_GRANDFATHER_EXPIRES\|_vol_backfill_state" scripts/check_handoff_heavywork_gate.py | head
python3 -m unittest tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status   # synthetic-handoff suites; must stay green (see session verification record below)
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"   # active_heavy_work=true, executed=false until §3 Step D artifact exists
ls research_state/session_20261211T063849Z/       # Step A+B artifacts to carry forward (historical for A/B; do not redo downloads)
```

**Session verification record (2026-12-11T16:13:57Z handoff session):** gate exits 1 — `HANDOFF_STALE_LATEST_SESSION` cleared (handoff latest == disk latest == session_20261211T063849Z); remaining failures are exactly the fail-closed worklist: `HEAVY_SESSION_ARTIFACTS_MISSING` (generic Phase-B/C bundle absent from that partial session) and `VOL_BACKFILL_ARTIFACTS_MISSING` (prereg/eval/recompute/evidence_audit/trigger_check — the §3 Steps C–E artifacts) plus `VOL_BACKFILL_TRIGGER_CHECK_MISSING` / `VOL_BACKFILL_EVIDENCE_AUDIT_ALIAS_MISSING`; `vol_backfill.required=true`, `pass=false`, backfill_manifest + frontier_recompute already present in that session. `next_campaign_status` reports `active_heavy_work=true`, `executed=false`. Corrected coverage recount: 2024-03/2024-04/2024-05/2025-01 all COMPLETE (§2). Bottleneck removed: six `tests/test_next_campaign_status.py` pins encoded the pre-backfill world (2024-01 "unfunded", frontier closed, markfund n=1) and failed against the post-backfill disk; they now pin the certified post-backfill values (funding-backed 2024-01..03, disjoint feasible {2024-03, 2024-04, 2024-05, 2025-01}, markfund n=4 / max-non-overlapping 2) with sealed-month guards unchanged — `tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status` = 38 tests OK. Prior handoff archived at `handoff_archive/AGENT_HANDOFF_20261211T062200Z.md` (sha256 8224e7f0049a596a523ec7b72dfab1f80117a3a84bc93544d5ff42f19b3e4b0e).

**Next session's single highest-value task:** execute §3 Steps C–E (corrected recompute → prereg freeze → disjoint-block evaluation → independent recompute/audit) in one fresh session, carrying the Step-A manifest forward. The data exist (565/565 verified), the feasible set is mechanically {2024-03, 2024-04, 2024-05, 2025-01}, the loader handles both cache layouts, and avoidance is impossible: the gate is required against the latest recorded session, fails closed with the exact missing-artifact list, and no marker, timestamp, or code edit in §4's list can legitimately turn it green — only the executing session recorded last in the updated handoff can.
