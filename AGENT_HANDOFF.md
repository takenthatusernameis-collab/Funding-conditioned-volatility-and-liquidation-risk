# AGENT HANDOFF — 2026-12-01T14:10:37Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** This file (`AGENT_HANDOFF.md`) is the SINGLE source of truth. All prior handoffs — including every file under `handoff_archive/` and any message that claimed `CLOSED_TERMINAL` / "no executable work" — are SUPERSEDED and must not be followed. Do not create a second root handoff.

> **STOP — READ THIS FIRST.** A prior archived message declared the program "TERMINALLY CLOSED / no executable work." That is FALSE as of this handoff. The machine-checked frontier (`research_state/experiment_frontier.json` rank 0 = `READY_EXECUTE`) and the gate (`scripts/check_handoff_heavywork_gate.py`, contagion family) both bind a live, unexecuted heavy campaign. Trust the repo + gate, never archived prose. Running `next_campaign_status.py` and seeing "no feasible 3-block design" refers ONLY to the Binance 5-symbol contiguous frontier; it does NOT close the liquidation-contagion forecast-skill campaign below.

> **RE-VERIFIED THIS HANDOFF (2026-12-01T14:10:37Z):** gate is GREEN today (`check_handoff_heavywork_gate.py --json` → `contagion.required=false, pass=true, failures=[]`) because the latest on-disk session `20261201T020000Z` is PRE-start; it flips to `required=true` the instant you create a `session_<UTC>` with UTC > `20261201T022133Z`. Frozen panel SHA256 re-hashed and MATCHES `81a100d5…c7f14`. Coin count CORRECTED below (15, not 164 — see bottleneck #7).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**EXECUTE THE FORECAST-SKILL ESTIMAND OF `FCLR-LIQ-CONTAGION-001-20261201T022133Z` NOW — and nothing else.**

This is the only remaining heavy work that honors the repository name (Funding-conditioned-volatility-**and-liquidation-risk**). The volatility half is structurally exhausted (16+ confirmatory routes × 2 source families, all NOT_SUPPORTED). The liquidation-risk half has exactly one unexecuted estimand: **does cross-coin liquidation-network structure forecast a target coin's boundary-breach / liquidation risk BEYOND its own history?**

> **CRITICAL — DO NOT CONFUSE THIS WITH THE COMPLETED STRUCTURE STUDIES.** The network-STRUCTURE campaigns `FCLR-LIQ-CONTAGION-001` (session `20261121T193000Z`) and `FCLR-LIQ-CONTAGION-002` (session `20261121T210000Z`) are **DONE** (edge-set discovery, Bonferroni/BH-FDR/permutation robustness ladder, 2% materiality, bootstrap/tercile/temporal stability — verdicts SUPPORTED). They are **NOT** this task and **MUST NOT be re-run**. The rank-0 task is a **distinct forecast-SKILL estimand** (out-of-sample C2-vs-B1 predictive comparison), frozen under a **new** outcome-blind prereg with start UTC `20261201T022133Z`. Any session that re-emits structure artifacts, or re-runs 001/002, has done the wrong work.

### Why it cannot be avoided
1. Repo name commits to liquidation risk; Half 1 (volatility) is closed.
2. The 1.74M-event, **15-coin** panel is frozen, SHA256-verified, on disk — **no network, no downloads**.
3. `scripts/check_handoff_heavywork_gate.py` binds the CONTAGION-01 family (see `CONTAGION_CAMPAIGN_RE` / `CONTAGION_REQUIRED`): any `session_<UTC>` with **UTC > 20261201T022133Z** that does not emit the full artifact package **fails closed**. Grandfathering only covers pre-start sessions (the latest on-disk session `20261201T020000Z` is pre-start, so the gate is green today — it will bind the moment you create a post-start session).

### ARTIFACT PREFIX IS LOAD-BEARING (this was the prior bottleneck — now fixed)
The gate binds the prefix **`fclr_liq_contagion01_`** (WITH an underscore between `liq` and `contagion`). Earlier handoffs/frontier text said `fclr_liqcontagion01_` (no underscore); a session that followed that would emit the wrong filenames and **fail the gate forever**. The correct prefix is `fclr_liq_contagion01_`. Verify with:
```bash
python3 -c "import sys;sys.path.insert(0,'scripts');import check_handoff_heavywork_gate as g;print(g.CONTAGION_REQUIRED)"
```

### Required session
Fresh `research_state/session_<UTC>/` with **UTC > 20261201T022133Z** (and > `20261201T020000Z`, the last completed session). All artifacts under that ONE directory; root `research_state/*.md|*.json` is at cap 500 — **no new root files**.

```
session_<UTC>/
├── fclr_liq_contagion01_source_registry_<UTC>.json
├── fclr_liq_contagion01_prereg_<UTC>.json              # FROZEN BEFORE OUTCOMES
├── fclr_liq_contagion01_prereg_<UTC>.md
├── fclr_liq_contagion01_eval_<UTC>.py
├── fclr_liq_contagion01_eval_<UTC>.json
├── fclr_liq_contagion01_eval_<UTC>.md
├── fclr_liq_contagion01_recompute_<UTC>.py             # independent code path
├── fclr_liq_contagion01_recompute_<UTC>.json           # all_checks_match=true
├── fclr_liq_contagion01_evidence_audit_<UTC>.json
├── fclr_liq_contagion01_evidence_audit_<UTC>.md
├── evidence_audit_<UTC>.json                          # gate-critical ALIAS (exact name)
└── trigger_check_<UTC>.json                           # non-empty
```

### Frozen assets (read-only, no network)
- Panel: `research_state/fclr_liq_combined_panel_20261115T181405Z.parquet`
  SHA256 `81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14`, **1,740,415** deduped liquidation events, **15 coins** (AAVE, ADA, AVAX, BNB, BTC, CRV, DOGE, ETH, LINK, LTC, NEAR, SOL, SUI, UNI, XRP → **15×14 = 210 ordered coin pairs**), 2025-03-22..2026-10-31.
  Columns: `timestamp, coin, notional_usd, side, source, tx_hash, fundingRate, premium, abs_fund_pct, mark, ema_dist, rv24h, rv168h`.
  **`side` encoding is mixed:** `long` (1,068,733), `short` (486,409), plus legacy `A` (108,108) / `B` (77,165). Normalize `A→long`, `B→short` (or treat as an explicit third category) BEFORE building any long/short-imbalance feature; do not silently drop the 185k A/B rows.
- Build report: `research_state/fclr_liq_combined_panel_build_report_20261115T181405Z.json` (authoritative `funded_coins` list = the 15 above).
- Source cache: `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (48/48 SHA256 OK).

### Execution contract (4 phases, one session)
- **Phase 0 — source registry + outcome-blind prereg freeze:** read panel + build report, verify SHA256, define cross-coin network features (e.g. aggregate other-coin liquidation intensity / notional / long-short imbalance at origin t, excluding the target coin; 15 coins → 210 ordered pairs) and the C2-vs-B1 contrast, freeze 3-block walk-forward (train/test boundaries from coverage, **168h purge/embargo**) BEFORE any outcome is computed. Emit prereg json+md (hash-bound, `frozen_before_outcomes: true`).
- **Phase 1 — heavy evaluation:** B1 (own-coin history: rv24h/rv168h/funding/ema_dist) vs C2 (+ cross-coin network features) on 3 non-overlapping test blocks with 168h purge; primary = C2 vs B1 on the pre-registered target (boundary-breach / liquidation-risk proxy); 2% relative materiality floor; Holm correction across the declared family. Emit eval py+json+md.
- **Phase 2 — independent recompute:** a SEPARATE code path rebuilds features from the frozen panel and asserts `all_checks_match=true`. Emit recompute py+json. (See bottleneck #8: "independent" means a distinct implementation of features/splits/metrics — it does NOT forbid using the already-installed pandas/pyarrow to READ the parquet.)
- **Phase 3 — evidence audit + alias + trigger check:** lineage audit (panel hash → features → splits → metrics → verdict). Emit evidence_audit json+md, the exact `evidence_audit_<UTC>.json` alias, and a non-empty `trigger_check_<UTC>.json`.

### Verify before finishing
```bash
python3 scripts/next_campaign_status.py                       # rank-0 = this campaign
python3 scripts/check_handoff_heavywork_gate.py --json        # MUST pass; heavy_session = your session
ls -la research_state/session_<YOUR_UTC>/fclr_liq_contagion01_* \
       research_state/session_<YOUR_UTC>/evidence_audit_*.json \
       research_state/session_<YOUR_UTC>/trigger_check_*.json
```
Then update `research_state/experiment_frontier.json` rank 0 to `COMPLETED_VALIDATED` with the reproduced verdict, and record the new latest session id in this handoff.

---

## STATE SNAPSHOT (authoritative: repo, not prose)

| Rank | Campaign | Status | Program | Verdict |
|------|----------|--------|---------|---------|
| **0** | **FCLR-LIQ-CONTAGION-001-20261201T022133Z** (forecast-skill) | **READY_EXECUTE** | **ACTIVE** | **PENDING** |
| 1 | FCLR-VOL-OI-01 | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |
| 2 | FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | ACTIVE | NOT_SUPPORTED |
| 3+ | All volatility / live-archive arms | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |

**Already done — do NOT re-run:** FCLR-LIQ-CONTAGION-001@`20261121T193000Z` and FCLR-LIQ-CONTAGION-002@`20261121T210000Z` (structure/robustness), FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01, FCLR-LIVE-ARCHIVE-01..08, all FCLR-VOL-*.

**Last completed heavy session:** `session_20261201T020000Z` (FCLR-VOL-OI-01, NOT_SUPPORTED). Your session UTC MUST be strictly greater.

## BOTTLENECKS REMOVED THIS HANDOFF
1. **Wrong artifact prefix** (`fclr_liqcontagion01_` vs gate-required `fclr_liq_contagion01_`) → fixed in this handoff AND in `experiment_frontier.json`; a literal-follow session would have failed the gate forever.
2. **Contradictory archived "CLOSED_TERMINAL" message** → explicitly marked SUPERSEDED/FALSE at top; repo+gate are authoritative.
3. **Two competing root handoffs (historical)** → consolidated to this one; duplicates archived under `handoff_archive/`.
4. **Structure-vs-forecast-skill ambiguity** → rank-0 explicitly scoped to the forecast-skill estimand; structure campaigns marked DONE.
5. **No data/network needed** → frozen panel + cache on disk, SHA256-verified.
6. **No root-file flooding** → all artifacts under `session_<UTC>/`; root at cap 500.
7. **Coin-count error `164` → `15` (CORRECTED).** The frozen panel has **15** funded coins (build report `funded_coins` + parquet `coin.nunique()==15`), i.e. a 15×15 lead-lag matrix / 210 ordered pairs — exactly the "15x15, 210-pair" the gate comment describes. The stale "164" (a digit-slip from 1.74M) would have made the next agent design the wrong network. Fixed here and in `experiment_frontier.json`.
8. **"stdlib-only" misread as "cannot read parquet" (CLARIFIED).** `numpy/pandas/scipy/pyarrow/requests` are already installed (`requirements.txt`) and are the intended way to READ the frozen parquet. The gate's "independent stdlib recompute" requirement means a second, separate implementation of the feature/split/metric code path that reproduces `all_checks_match=true` — it is NOT a ban on the parquet reader. Do not `pip install`; do not skip the parquet read.

## VERDICT
One job: execute the FCLR-LIQ-CONTAGION-001-20261201T022133Z forecast-skill estimand end-to-end and emit the `fclr_liq_contagion01_*` package (correct underscore prefix) under a fresh `session_<UTC>` with UTC > 20261201T022133Z. Do not declare exhaustion. Do not pivot. Do not re-run the completed structure studies. Execute the forecast-skill campaign.

---
*Handoff generated: 2026-12-01T14:10:37Z*
*Gate enforcer: scripts/check_handoff_heavywork_gate.py (CONTAGION_CAMPAIGN_RE / CONTAGION_REQUIRED, contagion-01 family; prefix `fclr_liq_contagion01_`)*