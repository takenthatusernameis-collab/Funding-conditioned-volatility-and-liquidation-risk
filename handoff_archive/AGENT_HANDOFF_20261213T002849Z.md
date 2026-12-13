# AGENT HANDOFF — refreshed 2026-12-13T00:28:49Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-13T00:28:49Z — EXECUTE forward look 2 (FCLR-VOL-FWD-02-20261212T091813Z) on/after 2027-01-08; before then, publication-triggered PREP-advance only (no idle verify-and-stop)**

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Rank-0 campaign**: FCLR-VOL-FWD-02-20261212T091813Z (forward look 2 on 2026-12, k=2, alpha_2 = 0.05/(2*3) = 0.008333...)
**Last completed heavy session**: session_20261213T002048Z (PREP-advance complete, gate-green, staging helper tested)
**Program status**: ACTIVE — EXECUTE time-gated to 2027-01-08; PREP + PREP-advance done, EXECUTE path de-bottlenecked
**Grandfather / phase marker**: VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

---

### YOUR SINGLE TASK

On/after **2027-01-08**, EXECUTE **forward look 2** in **ONE fresh session** (`session_YYYYMMDDTHHMMSSZ`, your start UTC) under campaign **FCLR-VOL-FWD-02-20261212T091813Z**, producing the complete EXECUTE artifact set below. PREP and PREP-advance are already complete — do not redo them, and do not compute any December outcome before the EXECUTE prereg freeze.

Panel (frozen in PREP prereg): **2026-10-15..2027-01-07** — train **2026-10-25..2026-11-23** (30d), embargo **2026-11-24..2026-11-30** (7d), test **2026-12-01..2026-12-31** (31d) + 7d maturity to 2027-01-07.

**EXECUTE checklist (in order, one session):**

0. **Install deps first**: `pip install -r requirements.txt` (numpy/pandas). Verified 2026-12-13: this runner's python3 has neither — the staged eval dies on import before its prereg assert in a bare env.
1. **Backfill the 410-cell remainder** (copy the PREP-advance backfill script from session_20261213T002048Z into your session; same URLs/layout/panel): daily mark/premium/index 2026-12-12..2027-01-07 + fundingRate monthly 2026-12, Binance Vision only, skip-if-present verified. Everything published through 2026-12-11 is already on disk (900 verified cells).
2. **Frontier recompute** (copy PREP-advance script): require `panel_and_funding_complete=true` (0 incomplete symbol-days, Dec-2026 funding present all 5 symbols). If incomplete, STOP — do not evaluate a truncated block.
3. **Premium VALUE-check** (copy PREP-advance script): every premium cell in the complete panel, `median(|close|) <= 0.05` per cell (Nov-2026 corrupt-premium rule), 0 flagged. Any flagged cell: quarantine with sha256 provenance + re-download upstream under the unchanged prereg (look-1 precedent), then re-check.
4. **EXECUTE prereg freeze BEFORE any December outcome**: identical design to PREP prereg (sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`) and PREP-advance prereg (sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`) — same corrected estimator, features B0/B1/C1/C2, windows, seed 20261114, verdict rule (SUPPORTED_FORWARD_PILOT iff rel. QLIKE reduction >= 2% AND 95% CI upper < 0 AND Holm-primary adj-p < alpha_2; else NOT_SUPPORTED / INCONCLUSIVE on lineage failure), status ceiling FORWARD_LOOK_2_PILOT_COMPLETE. Bind both PREP prereg sha256 values + EXECUTE backfill/frontier/premium shas. `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`.
5. **Stage + run eval via the tested pin-helper** (do NOT hand-edit pins): copy PREP-advance staged `fclr_volfwd_eval_*.py` + `fclr_volfwd_staging_check_*.py` into your session, then `python3 fclr_volfwd_staging_check_<your>.py --stage-eval --session-utc <your> --prereg-name fclr_volfwd_prereg_<your>.json --prereg-sha256 <EXECUTE prereg sha> --manifest-json-sha256 <...> --frontier-json-sha256 <...>` (helper verifies the prereg sha on disk, refuses already-staged scripts, byte-compiles the result). Run heavy evaluation (primary C2 vs B1 paired QLIKE @24h; secondaries descriptive only).
6. **Stage + run independent recompute AFTER the eval exists** (ordering trap found 2026-12-13): the recompute pins `INVALID_EVAL_JSON` to the eval-JSON path itself, so `INVALID_EVAL_SHA` must be the eval JSON's sha256 — knowable only post-eval. Copy staged `fclr_volfwd_recompute_*.py`, then `... --stage-recompute ... --eval-py-sha256 <sha256 of staged eval .py> --invalid-eval-sha256 <sha256 of eval .json> --repair-json-sha256 <EXECUTE premium-check json sha>` (+ manifest/frontier/prereg pins). Require `all_checks_match=true`.
7. **Evidence audit (+alias) + trigger check** under `fclr_volfwd_` prefix family; update frontier rank-0 + this handoff (your session becomes latest; keep the campaign line above as first FWD-02 mention).

Gate-bound: `scripts/check_handoff_heavywork_gate.py` vol_fwd binder, EXECUTE phase (effective UTC after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z). After expiry a prep-only or trigger-only session **fails closed**.

---

### WHAT THIS SESSION COMPLETED (PREP-advance — do not redo needlessly)

Session **session_20261213T002048Z** removed the last two EXECUTE bottlenecks instead of refreshing prose. The Dec-12 handoff told pre-January agents to "verify the gate, then stop cleanly" for 26 days — an idle loop this session replaces with a publication-triggered rule (below).

- **Backfill re-verification (honest zero delta)**: 1310 expected = **900 skipped-present-verified** (840 prior + 60 downloaded in session_20261212T110244Z) + **0 downloaded** + **410 FAILED/404** unpublished future cells. Dec-12 daily cells were still 404 at 2026-12-13T00:23Z (Binance Vision daily lag > 1 day), so no new cell existed to fetch; the second full verify (3m10s) reproduced the Dec-12 state exactly with zero cache writes — idempotency proven, remainder honestly unchanged at 410.
- **Frontier recompute**: panel incomplete **only from 2026-12-12** (135 symbol-days) + funding-2026-12 missing x5; train/embargo/Dec 01–11 complete. `panel_and_funding_complete=false` expected in PREP.
- **Premium value-check**: **290 cells, 0 flagged**, max median|close| = 0.000603 (threshold 0.05).
- **PREP-advance prereg frozen pre-outcomes** (sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`), identical design, binding the Dec-12 PREP prereg + all new session shas; no target/QLIKE/forward return computed or read at any step.
- **EXECUTE staging pin-helper built and tested** (`fclr_volfwd_staging_check_20261213T002048Z.py`, `--self-test` all_checks_match=true, 7 checks): staged copies compile with every placeholder pin replaced in a temp dir; the unstaged eval fails closed writing no eval JSON; the prereg-sha assert is proven (source order) to precede any panel load. Found and documented the post-eval `INVALID_EVAL_SHA` ordering trap (step 6 above) and the missing numpy/pandas env trap (step 0) — both would have burned the EXECUTE session mid-run.

---

### HARD CONSTRAINTS — VIOLATION = GATE FAILURE

| Constraint | Enforcement |
|---|---|
| **NEVER re-score 2026-11** (consumed by look 1, FCLR-VOL-FWD-01-20261212T082446Z, NOT_SUPPORTED) or any `TESTED_WINDOWS` month as a fresh test block | `next_campaign_status.py` TESTED_WINDOWS ledger + vol_fwd binder |
| **NEVER read/score the sealed holdout 2026-05..2026-10 as fresh evidence** (inspected once; Binance-arm windows consumed through 2026-10-31) | Program closure synthesis; holdout SEALED |
| **NEVER evaluate a truncated December block** (daily cells + Dec funding + 168h maturity must complete first; EXECUTE on/after 2027-01-08) | Binder EXECUTE phase + frontier `complete=true` requirement |
| **Do not chase the `2024-01`/`2024-02` "ready" months** in status output — train-infeasible trap (2023-11/12 missing), not an executable block | `disjoint_block_frontier` feasible=false |
| **NEVER add root-level `research_state/*.md\|*.json`** (cap 500, currently 498) | Gate ROOT_COUNT_CAP=500 |
| **ALL new artifacts under your `session_<UTC>/`** | Gate prefix/content checks (session-bound) |
| **NEVER threshold-shop after outcomes; NEVER relabel exploratory as confirmatory; no promotion past FORWARD_LOOK_2_PILOT_COMPLETE from this look** | Frozen prereg verdict rule; gate content checks |
| **NEVER re-run any COMPLETED_VALIDATED campaign** (ranks 1–32 terminal) | `experiment_frontier.json` |

---

### VERIFICATION COMMANDS

```bash
python3 scripts/next_campaign_status.py --json   # vol_fwd_campaign_status.phase / active_heavy_work
python3 scripts/check_handoff_heavywork_gate.py --json   # payload["vol_fwd"]["phase"], payload["pass"]
python3 scripts/fclr_campaign_gate.py --arm all   # fullhist arms (already consumed)
python3 -m unittest tests.test_vol_fwd_campaign_gate tests.test_next_campaign_status  # binder + status regressions
```

**Expected as of 2026-12-13T00:28:49Z**: status `phase="PREP_COMPLETE_EXECUTE_PENDING"`, `active_heavy_work=true`, `executed=false`, `last_verdict="LOOK_1_NOT_SUPPORTED"`; gate `pass=true`, `vol_fwd.phase="PREP"`, `vol_fwd.required=true` with zero missing artifacts in session_20261213T002048Z.

---

### CONTEXT: WHY FORWARD ACCRUAL IS THE ONLY PATH

The repository name has **two halves** — "funding-conditioned volatility" AND "liquidation risk" — and both are confirmatory-exhausted on admissible free data (structural closure synthesis, 8+ routes x 2 source families, all NOT_SUPPORTED; every rank 1–32 campaign terminal). The sequential forward-accrual design (RESEARCH_PROMPT.md §17) is the only honest fresh-evidence path: each look consumes ONE never-scored calendar month under alpha_k = 0.05/(k(k+1)) with identical corrected estimator and its own outcome-blind prereg. Look 1 (2026-11, alpha_1=0.025) = NOT_SUPPORTED, primary C2 vs B1 @24h rel +3.344%, 95% CI [-9.04%, +4.34%], p=0.731, n=3600. Look 2 (2026-12, alpha_2=0.008333) is next; look 3 (2027-01) accrues after, pooled promotion only under a further preregistered amendment after >=3 looks.

### IF YOU ARE READING THIS BEFORE 2027-01-08

**Do not idle, and do not fabricate churn.** The Dec-13 PREP-advance proved a blind re-run costs 3m10s for a guaranteed zero delta while no new cell is published. The binding pre-January rule is publication-triggered:

1. **Probe first** (one HEAD request, seconds): `https://data.binance.vision/data/futures/um/daily/markPriceKlines/BTCUSDT/1h/BTCUSDT-1h-<next-unpublished-date>.zip` (first unpublished date was 2026-12-12 at Dec-13T00:23Z; advance it as cells land).
2. **If 200**: you owe one full PREP-advance session (fresh `session_<UTC>/`, adapted PREP-advance scripts: backfill remainder-to-date, frontier recompute, premium check, identical-design prereg bound to `c8b1e413...`, staging-check self-test, evidence audit + alias, trigger check). The gate's PREP binder enforces exactly this set on any post-start session directory — a minimal or prose-only dir fails closed. Each such session shrinks the 410 remainder the EXECUTE session must fetch.
3. **If still 404**: do not create a session dir and do not re-run the backfill. The only valid heavy work is a tested EXECUTE-path fix (code + test in a full PREP-set session); if none exists, verify the gate above and end without creating artifacts — the Dec-13 PREP-advance session carries the gate forward until either cells publish or the 2027-01-08 EXECUTE phase begins (after expiry + handoff timestamps past the marker, a prep-only carry-forward fails closed by design).
4. **Never** compute truncated December outcomes, never re-score consumed windows, never write root-level `research_state/*` files.

### EVIDENCE ANCHORS (immutable, on-disk)

- `research_state/experiment_frontier.json` rank 0 -> FCLR-VOL-FWD-02-20261212T091813Z (phases: look1 COMPLETE, look2 PREP COMPLETE incl. PREP-advance session_20261213T002048Z, look2 EXECUTE READY_EXECUTE_TIME_GATED_20270108, look3 REGISTERED_ACCRUAL)
- `research_state/session_20261213T002048Z/` -> PREP-advance set (backfill manifest 900 verified / 410 remaining, frontier recompute, premium check 290/0, prereg sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`, staged eval/recompute copies, staging pin-helper + self-test all_checks_match=true, evidence audit + alias, trigger check)
- `research_state/session_20261212T110244Z/` -> original PREP set (prereg sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`)
- `research_state/session_20261212T085247Z/fclr_volfwd_eval_*.json` -> look 1 NOT_SUPPORTED; `..._recompute_*.json` -> all_checks_match=true (149 checks); `..._premium_repair_*.json` -> Nov-2026 incident quarantined + repaired
- Prior handoff archived: `handoff_archive/AGENT_HANDOFF_20261212T134714Z.md` (superseded; this file is the single durable handoff)

**This handoff is machine-enforced.** The two-phase `check_handoff_heavywork_gate.py` vol_fwd binder binds publication-triggered PREP-advance sessions now and the full EXECUTE set after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z. Prose-only, trigger-only, audit-only, prereg-only, verify-and-stop, truncated-target, or arbitrary `recompute_*` sessions **fail closed**.
