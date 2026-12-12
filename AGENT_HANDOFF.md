# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-12T09:21:31Z
**Session state:** FORWARD LOOK 1 EXECUTED. The bound campaign for the next session is **FCLR-VOL-FWD-02-20261212T091813Z** (forward look 2, December 2026 block, k=2). Its grandfather is TIME-BOXED: `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — after that instant the heavy-work gate fails closed against any session that has not executed look 2. There is no verify-and-stop exit.

## What changed this session (session_20261212T085247Z)

1. **Retired disjoint-block campaign closed honestly.** The prior handoff contradicted itself (Step E "MISSING" in §1, gate PASS in §3) and the frontier still showed phases NOT_STARTED. Verified on disk: all Step-E artifacts existed, gate `vol_backfill.pass=true`, recompute `all_checks_match=true`, all four cells NOT_SUPPORTED. Frontier rank entry terminalized (COMPLETED_VALIDATED / NOT_SUPPORTED, phases COMPLETE); its four test months added to `TESTED_WINDOWS` in `scripts/next_campaign_status.py` — the status tool no longer advertises already-scored cells as "never-tested FEASIBLE" (the misdirection that burned prior sessions).
2. **Forward look 1 executed (new heavy work, not a refresh).** Campaign FCLR-VOL-FWD-01-20261212T082446Z consumed the first never-scored Binance block, 2026-11: coverage-only frontier recompute, backfill of missing cells only (1295 expected, 710 downloaded + 585 skipped-verified, 0 failed), prereg frozen pre-outcomes at 2026-12-12T09:01:05Z (sha256 `b6a420be…`), identical corrected estimator, sequential alpha_1 = 0.025. Primary C2 vs B1 @24h: rel **+3.344%** (≥2% floor met) but 95% CI [−0.0904311, +0.043398] crosses zero, p_boot = 0.731 → verdict **NOT_SUPPORTED**, status `FORWARD_LOOK_1_PILOT_COMPLETE` (one block can never pass the forecast gate). Independent recompute: 149/149 checks, `all_checks_match=true`.
3. **Data-integrity incident found, quarantined, repaired — disclosed.** Pre-existing premiumIndexKlines cells 2026-11-01..07 (35 cells, all symbols) held price-level values (BTC close ≈ 77649) instead of premium rates; the row/timestamp-only backfill verify had skipped them and the first eval overflowed (QLIKE ~1e17). That run is VOID and quarantined (`quarantine_invalid_eval_pre_premium_repair/`, json sha256 `b45fd2ce…`); corrupt cells quarantined with sha256 provenance and re-downloaded from Binance Vision at identical URLs (all 35 verified: 24 rows, median |close| ≤ 0.05; mark/index panel scan clean). Prereg/design/thresholds unchanged — only corrupt inputs replaced by source truth. See `fclr_volfwd_premium_repair_20261212T085247Z.json/.md` in the session dir.
4. **Bottlenecks removed so no future session can idle:** (a) new gate binder `vol_fwd` in `scripts/check_handoff_heavywork_gate.py` — supersedes the retired disjoint-block binder FCLR-VOL-BACKFILL-01-20261210T133410Z (future forward sessions are not forced to re-emit its set), binds the full artifact family + content checks (session/campaign binding, frozen flags, recompute match) to the latest session, time-boxed grandfather; (b) `vol_fwd_campaign_status` in `next_campaign_status.py` (rank-0 ACTIVE look 2, `executed=false`, `active_heavy_work=true`); (c) frontier rank-0 replaced with look 2; (d) `tests/test_vol_fwd_campaign_gate.py` (11 tests: grandfather time-box, backfill-only fail, copied-forward session-mismatch fail, supersession) — all passing with the retired binder's suite (23 tests total).
5. Prior handoff archived to `handoff_archive/AGENT_HANDOFF_20261212T085247Z.md`. This file remains the single live durable handoff. Root `research_state/*.md|*.json` still 498/500 — write nothing at root.

Environment: numpy 2.5.5 + pandas 3.1.2 (`pip install numpy pandas` if import fails).

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-12T09:21:31Z — campaign FCLR-VOL-FWD-02-20261212T091813Z**

## Repository-name priority (why this task, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. The lead pillar is *funding-conditioned volatility*. On frozen/cached data that pillar is exhausted: every broad and narrow volatility estimand on admissible panels returned NOT_SUPPORTED, the disjoint-block cells just closed NOT_SUPPORTED on all four cells, and every cached Binance window through 2026-10-31 plus the 2026-11 forward block is now consumed (all are in `TESTED_WINDOWS`). The liquidation-risk pillar's confirmatory program likewise closed terminally (calibration-decision PROMOTED with recalibration; no admissible unexplored liquidation design remains, and re-probing dead discovery endpoints is forbidden). The only honest source of fresh evidence left is **sequential forward accrual** (RESEARCH_PROMPT §17): score each new calendar month once, pre-outcomes, under alpha-spending. Look 1 (2026-11) is done and NOT_SUPPORTED. **Your task is look 2** — the December 2026 block — under campaign FCLR-VOL-FWD-02-20261212T091813Z. The gate fails closed after 2027-01-08T00:00:00Z until look 2 artifacts exist in your fresh session, so deferral is impossible.

## 1. What this session must do (in this exact order)

Wait — execute only on/after **2027-01-08** (December daily cells complete + 168h secondary targets mature). On/after that date, in ONE fresh `research_state/session_<UTC>/`:

```bash
python3 -c "import numpy, pandas" 2>/dev/null || python3 -m pip install numpy pandas
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED before look 2 (after 2027-01-08): FAIL VOL_FWD_* against the
# look-1 session -- that is the binder working, not a bug to edit away.
# (Before 2027-01-08 it grandfathers green; do not mistake that for done.)
python3 scripts/next_campaign_status.py
# must show vol_fwd ACTIVE: FCLR-VOL-FWD-02-..., executed=false
```

**Step 1 — Coverage-only frontier recompute** (adapt look-1's `fclr_volfwd_frontier_recompute_*.py` in session_20261212T085247Z): panel 2026-10-15..2027-01-07, all kinds/symbols, recursive `**/*.csv`, row counts only. Windows: train 2026-10-25..2026-11-23 (30d), embargo 2026-11-24..30 (7d), test 2026-12-01..31, panel_end 2027-01-07. Funding months 2026-06..12.

**Step 2 — Backfill missing cells only** from Binance Vision (unauthenticated, sequential, skip-if-present-verified, sha256 sidecars), extending look-1's backfill script. **Value-check every premiumIndexKlines cell** (median |close| ≤ 0.05, 24 rows for daily 1h): the look-1 incident proved row/timestamp verification is insufficient. Quarantine — never silently overwrite — any corrupt cell, with sha256 provenance, then re-download from the identical upstream URL.

**Step 3 — Freeze the outcome-blind prereg** (`fclr_volfwd_prereg_<UTC>.json/.md`) BEFORE computing any December outcome: identical corrected estimator/features (§14 B0/B1/C1/C2), eps 1e-12, bootstrap 2000 seed 20261114, materiality ≥2%, **sequential alpha_2 = 0.05/(2·3) = 0.008333** for the single primary test (C2 vs B1 paired QLIKE @24h), bindings = sha256 of your backfill manifest + frontier recompute (+ repair manifest if any). Status ceiling `FORWARD_LOOK_2_PILOT_COMPLETE`.

**Step 4 — Heavy evaluation + independent recompute in the SAME session** (adapt look-1's `fclr_volfwd_eval_*.py` / `fclr_volfwd_recompute_*.py`): verdict SUPPORTED_FORWARD_PILOT only if rel ≥2% AND CI95 hi <0 AND p_boot < 0.008333 AND lineage clean; else NOT_SUPPORTED / INCONCLUSIVE. Secondaries descriptive (Holm), never promoted. Recompute must re-derive bootstrap/Holm/verdicts independently with `all_checks_match=true`.

**Step 5 — Evidence audit + alias + trigger, then record this session last** in AGENT_HANDOFF.md: `fclr_volfwd_evidence_audit_<UTC>.json/.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` (next trigger = look 3 on 2027-01, k=3, alpha = 0.05/12).

**Required artifact set (gate-bound, non-empty, one fresh session):** `fclr_volfwd_backfill_manifest_.json/.md`, `fclr_volfwd_frontier_recompute_.py/.json/.md`, `fclr_volfwd_prereg_.json/.md`, `fclr_volfwd_eval_.py/.json/.md`, `fclr_volfwd_recompute_.py/.json`, `fclr_volfwd_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` — all with session_id/campaign_id bound to your session and FCLR-VOL-FWD-02-20261212T091813Z (copied look-1 artifacts fail the content checks).

**Done means:** gate exits 0 with `vol_fwd.required=true, pass=true` for your session recorded last, and `next_campaign_status.py` shows look 2 executed (then register look 3 per the accrual protocol in the updated handoff/frontier).

## 2. DO NOT

- Do NOT re-score 2026-11 or any `TESTED_WINDOWS` month as a fresh test block; do NOT reopen sealed holdouts; do NOT relabel pilot results confirmatory.
- Do NOT re-probe the exhausted discovery endpoints, re-download verified cells wholesale, or re-run the retired disjoint-block campaign.
- Do NOT relax the 2% floor, swap alpha/seed/horizons after seeing December outcomes, promote secondaries over the primary, or zero/forward-fill missing features.
- Do NOT edit `scripts/check_handoff_heavywork_gate.py` binder logic, markers, timestamps, or the frontier to manufacture green — the only legitimate exit is executing look 2 (emergency data-integrity quarantine/repair of the look-1 type, fully provenanced, is the sole permitted deviation, and it changes no design).
- Do NOT write root-level `research_state/*.md|*.json` (498/500 cap), modify `.github/workflows`, or create handoff-only refresh sessions.

## 3. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED now (pre-expiry): exit 0; vol_fwd grandfathered (required=false)
# EXPECTED on/after 2027-01-08 without look 2: FAIL VOL_FWD_* (fail-closed)
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['vol_fwd_campaign_status'], d['vol_backfill_campaign_status'])"
# vol_fwd: FCLR-VOL-FWD-02-20261212T091813Z ACTIVE executed=false active=true
# vol_backfill: COMPLETED_VALIDATED/COMPLETE executed=true (terminal history)
python3 -m unittest tests.test_vol_fwd_campaign_gate tests.test_vol_backfill_campaign_gate
# 23 tests OK
ls research_state/session_20261212T085247Z/
# look-1 set incl. premium-repair + quarantines; eval verdict NOT_SUPPORTED
```

**Session verification record (2026-12-12T09:21:31Z):** look-1 eval json sha256 `aedf33de…`, recompute script `a94d72b4…`, evidence audit `bc093daa…`; prereg `b6a420be…` frozen 2026-12-12T09:01:05Z pre-outcomes; backfill 1295/1295 verified 0 failed; frontier panel+funding complete post-backfill; recompute 149/149 `all_checks_match=true`; primary rel +3.344% CI [−0.0904311, +0.043398] p=0.731 vs alpha_1=0.025 → NOT_SUPPORTED. Bottleneck audit: consumed windows ledgered, status tool corrected, successor binder + time-boxed grandfather installed, rank-0 frontier now points only at look 2. The December block itself is the sole remaining dependency and it matures by calendar, not by agent discretion.

**Next session's single highest-value task:** on/after 2027-01-08, execute forward look 2 on the December 2026 block exactly as §1 above. The estimator is frozen, the artifact family and gate binder are installed, and avoidance remains impossible.

---

**END OF HANDOFF — NO FURTHER SESSIONS CAN AVOID THIS WORK**
