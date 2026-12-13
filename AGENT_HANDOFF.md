# AGENT HANDOFF — refreshed 20261213T021622Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-13T02:16:22Z — EXECUTE forward look 2 (FCLR-VOL-FWD-02-20261212T091813Z) on/after 2027-01-08 via the fail-closed EXECUTE driver; before then, publication-triggered PREP-advance or tested EXECUTE-path heavy work in a full PREP-set session (no verify-and-stop, no copy-forward)**

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Rank-0 campaign**: FCLR-VOL-FWD-02-20261212T091813Z (forward look 2 on 2026-12, k=2, alpha_2 = 0.05/(2*3) = 0.008333...)
**Last completed heavy session**: session_20261213T020730Z (PREP-advance-2 complete, gate-hardened, EXECUTE driver tested)
**Program status**: ACTIVE — EXECUTE time-gated to 2027-01-08; PREP + PREP-advance + PREP-advance-2 done, EXECUTE path driver-enforced
**Grandfather / phase marker**: VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

---

### YOUR SINGLE TASK

On/after **2027-01-08**, EXECUTE **forward look 2** in **ONE fresh session** (`session_YYYYMMDDTHHMMSSZ`, your start UTC) under campaign **FCLR-VOL-FWD-02-20261212T091813Z**, producing the complete EXECUTE artifact set below. PREP, PREP-advance and PREP-advance-2 are already complete — do not redo them, and do not compute any December outcome before the EXECUTE prereg freeze.

Panel (frozen in PREP prereg): **2026-10-15..2027-01-07** — train **2026-10-25..2026-11-23** (30d), embargo **2026-11-24..2026-11-30** (7d), test **2026-12-01..2026-12-31** (31d) + 7d maturity to 2027-01-07.

**EXECUTE checklist (in order, one session — drive it with the tested driver, do not hand-order steps):**

0. **Copy the PREP-advance-2 scripts** into your session first: `fclr_volfwd_backfill_<PREP-advance-2>.py` (remainder-only probe), `fclr_volfwd_frontier_recompute_<...>.py`, `fclr_volfwd_premium_check_<...>.py`, `fclr_volfwd_execute_driver_<...>.py`, `fclr_volfwd_staging_check_<...>.py`, `fclr_volfwd_eval_<...>.py`, `fclr_volfwd_recompute_<...>.py` from `research_state/session_20261213T020730Z/` (rename suffixes to your stamp; frontier/premium/driver scripts derive session/stamp from their directory — eval/recompute keep placeholder pins for the staging helper).
1. **Preflight (fail-closed)**: `pip install -r requirements.txt`, then `python3 fclr_volfwd_execute_driver_<your>.py --preflight research_state/session_<your>` — it refuses (exit 1) until deps import AND frontier is complete AND premium is 0-flagged over the **complete 425-cell** panel. This runner lacks numpy/pandas/scipy (verified 2026-12-13), so the install is step zero, not an afterthought.
2. **Backfill the 410-cell remainder** (remainder-only script): present cells sha256-verified locally vs prior manifest, only FAILED remainder cells network-probed/downloaded: daily mark/premium/index 2026-12-12..2027-01-07 + fundingRate monthly 2026-12, Binance Vision only. Everything published through 2026-12-11 is already on disk (900 verified cells); at PREP-advance-2 (2026-12-13T02:08Z) Dec-12 was still 404 — expect the full remainder to land only near EXECUTE.
3. **Frontier recompute**: require `panel_and_funding_complete=true` (0 incomplete symbol-days, Dec-2026 funding present all 5 symbols). If incomplete, STOP — do not evaluate a truncated block. (The gate's EXECUTE phase now also fails closed on `panel_and_funding_complete != true`.)
4. **Premium VALUE-check over the complete panel**: every premium cell, `median(|close|) <= 0.05` per cell (Nov-2026 corrupt-premium rule), require `n_flagged=0` AND `n_cells_checked=425`. Any flagged cell: quarantine with sha256 provenance + re-download upstream under the unchanged prereg (look-1 precedent), then re-check. A PREP-phase 290-cell clear does **not** qualify (driver-enforced).
5. **EXECUTE prereg freeze BEFORE any December outcome** via `python3 fclr_volfwd_execute_driver_<your>.py --build-prereg --phase EXECUTE --notes "..."`: identical design to PREP prereg (sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`), PREP-advance prereg (sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`) and PREP-advance-2 prereg (sha256 `5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0`) — same corrected estimator, features B0/B1/C1/C2, windows, seed 20261114, verdict rule (SUPPORTED_FORWARD_PILOT iff rel. QLIKE reduction >= 2% AND 95% CI upper < 0 AND Holm-primary adj-p < alpha_2; else NOT_SUPPORTED / INCONCLUSIVE on lineage failure), status ceiling FORWARD_LOOK_2_PILOT_COMPLETE. The driver binds all prior PREP prereg shas + your backfill/frontier/premium/driver shas and **refuses** (writing nothing) unless the panel is complete and premium-clean. `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`.
6. **Stage + run eval via the tested pin-helper** (do NOT hand-edit pins): `python3 fclr_volfwd_staging_check_<your>.py --stage-eval --session-utc <your> --prereg-name fclr_volfwd_prereg_<your>.json --prereg-sha256 <EXECUTE prereg sha> --manifest-json-sha256 <...> --frontier-json-sha256 <...>`. Run heavy evaluation (primary C2 vs B1 paired QLIKE @24h; secondaries descriptive only).
7. **Stage + run independent recompute AFTER the eval exists**, pins computed by `fclr_volfwd_execute_driver_<your>.py` `recompute_pins()` (it **raises** if the eval JSON does not exist yet — the post-eval ordering trap is machine-enforced, not prose): `INVALID_EVAL_SHA256` = sha256 of the eval **JSON** file itself, `EVAL_PY_SHA256` = sha256 of the staged eval **.py**. Then staging helper `--stage-recompute` (+ manifest/frontier/prereg pins) and run. Require `all_checks_match=true`.
8. **Evidence audit (+alias) + trigger check** under `fclr_volfwd_` prefix family; update frontier rank-0 + this handoff (your session becomes latest; keep the campaign line above as first FWD-02 mention). Audit/trigger/frontier JSONs must carry your `session`/`session_id` + campaign fields — the hardened gate rejects mismatches.

Gate-bound: `scripts/check_handoff_heavywork_gate.py` vol_fwd binder, EXECUTE phase (effective UTC after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z). After expiry a prep-only or trigger-only session **fails closed**.

---

### WHAT THIS SESSION COMPLETED (PREP-advance-2 — do not redo needlessly)

Session **session_20261213T020730Z** removed the last three EXECUTE/copy-forward bottlenecks instead of refreshing prose. The Dec-13 01:56Z handoff still told pre-January agents that a 404 probe licensed ending **without creating artifacts** — an escape hatch this session deletes (rule below) — and the gate's PREP content checks bound only the prereg flags + premium `n_flagged`, so copied-forward prior-session JSONs passed with zero recomputation.

- **Remainder-only backfill probe (13s vs 3m10s full rerun)**: 1310 expected = **900 present sha256-verified locally** against the session_20261213T002048Z manifest + **0 downloaded** + **410 FAILED/404 remainder** HEAD-probed once each (8-way bounded). Dec-12 daily cells were still 404 at 2026-12-13T02:08Z, so the delta is honestly zero — but the probe now costs seconds, and any cell published mid-session is downloaded+verified by the same script. Idempotent, zero cache writes on a zero delta.
- **Frontier recompute**: panel incomplete **only from 2026-12-12** (135 symbol-days) + funding-2026-12 missing x5; train/embargo/Dec 01–11 complete. `panel_and_funding_complete=false` expected in PREP. Frontier JSON now emits `session_id` (gate-bound).
- **Premium value-check**: **290 cells, 0 flagged**, max median|close| = 0.000603 (threshold 0.05).
- **Fail-closed EXECUTE driver built and tested** (`fclr_volfwd_execute_driver_20261213T020730Z.py`, `--self-test` all_checks_match=true, 10 checks): EXECUTE prereg refusal on incomplete frontier / 290-cell partial premium / flagged premium; PREP refusal on flagged premium; happy-path design **deep-equal** to the real template PREP prereg; `recompute_pins()` refuses before the eval JSON exists and matches hashlib after; deps preflight honestly reports this runner's missing numpy/pandas/scipy. `--preflight` against the PREP session correctly refuses EXECUTE_READY (deps + 135 incomplete + 290≠425). `--build-prereg` froze this session's PREP prereg (sha256 `5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0`) binding both prior PREP preregs — no outcome computed or read at any step.
- **Staging pin-helper re-tested** in the new session (`--self-test` all_checks_match=true, 7 checks): staged copies compile with pins replaced in a temp dir; unstaged eval fails closed writing no eval JSON; prereg-sha assert precedes panel load.
- **Gate content-hardening** (`scripts/check_handoff_heavywork_gate.py` `_vol_fwd_state`, both phases): backfill session + counts-sum-to-expected, frontier `session_id` + campaign (EXECUTE: `panel_and_funding_complete=true`), premium session + campaign + 0-flagged (EXECUTE: `n_cells_checked == 425`), prereg campaign, evidence audit session + campaign + `all_checks_match`, trigger session + campaign + `trigger_fired`. Copy-forward/mismatch mutations fail closed in `tests/test_vol_fwd_campaign_gate.py` (7 new tests; 50 tests OK incl. `test_next_campaign_status`).

---

### HARD CONSTRAINTS — VIOLATION = GATE FAILURE

| Constraint | Enforcement |
|---|---|
| **NEVER re-score 2026-11** (consumed by look 1, FCLR-VOL-FWD-01-20261212T082446Z, NOT_SUPPORTED) or any `TESTED_WINDOWS` month as a fresh test block | `next_campaign_status.py` TESTED_WINDOWS ledger + vol_fwd binder |
| **NEVER read/score the sealed holdout 2026-05..2026-10 as fresh evidence** (inspected once; Binance-arm windows consumed through 2026-10-31) | Program closure synthesis; holdout SEALED |
| **NEVER evaluate a truncated December block** (daily cells + Dec funding + 168h maturity must complete first; EXECUTE on/after 2027-01-08) | Binder EXECUTE phase + frontier `complete=true` requirement + driver `--build-prereg` refusal |
| **Do not chase the `2024-01`/`2024-02` "ready" months** in status output — train-infeasible trap (2023-11/12 missing), not an executable block | `disjoint_block_frontier` feasible=false |
| **NEVER add root-level `research_state/*.md\|*.json`** (cap 500, currently 498) | Gate ROOT_COUNT_CAP=500 |
| **ALL new artifacts under your `session_<UTC>/`** | Gate prefix/content checks (session-bound) |
| **NEVER threshold-shop after outcomes; NEVER relabel exploratory as confirmatory; no promotion past FORWARD_LOOK_2_PILOT_COMPLETE from this look** | Frozen prereg verdict rule; gate content checks |
| **NEVER re-run any COMPLETED_VALIDATED campaign** (ranks 1–32 terminal) | `experiment_frontier.json` |
| **NEVER copy-forward a prior session's artifacts** (renamed session_id in the prereg only) to satisfy the gate | Hardened content checks: every vol_fwd JSON bound to latest session + campaign |

---

### VERIFICATION COMMANDS

```bash
python3 scripts/next_campaign_status.py --json   # vol_fwd_campaign_status.phase / active_heavy_work
python3 scripts/check_handoff_heavywork_gate.py --json   # payload["vol_fwd"]["phase"], payload["pass"]
python3 scripts/fclr_campaign_gate.py --arm all   # fullhist arms (already consumed)
python3 -m unittest tests.test_vol_fwd_campaign_gate tests.test_next_campaign_status  # binder + status regressions
python3 research_state/session_20261213T020730Z/fclr_volfwd_execute_driver_20261213T020730Z.py --preflight research_state/session_20261213T020730Z  # must REFUSE (deps+incomplete) until EXECUTE-ready
```

**Expected as of 2026-12-13T02:16:22Z**: status `phase="PREP_COMPLETE_EXECUTE_PENDING"`, `active_heavy_work=true`, `executed=false`, `last_verdict="LOOK_1_NOT_SUPPORTED"`; gate `pass=true`, `vol_fwd.phase="PREP"`, `vol_fwd.required=true` with zero missing artifacts and zero content failures in session_20261213T020730Z; driver `--preflight` exit 1 (EXECUTE_READY=false) for the honest PREP reasons.

---

### CONTEXT: WHY FORWARD ACCRUAL IS THE ONLY PATH

The repository name has **two halves** — "funding-conditioned volatility" AND "liquidation risk" — and both are confirmatory-exhausted on admissible free data (structural closure synthesis, 8+ routes x 2 source families, all NOT_SUPPORTED; every rank 1–32 campaign terminal). The sequential forward-accrual design (RESEARCH_PROMPT.md §17) is the only honest fresh-evidence path: each look consumes ONE never-scored calendar month under alpha_k = 0.05/(k(k+1)) with identical corrected estimator and its own outcome-blind prereg. Look 1 (2026-11, alpha_1=0.025) = NOT_SUPPORTED, primary C2 vs B1 @24h rel +3.344%, 95% CI [-9.04%, +4.34%], p=0.731, n=3600. Look 2 (2026-12, alpha_2=0.008333) is next; look 3 (2027-01) accrues after, pooled promotion only under a further preregistered amendment after >=3 looks.

### IF YOU ARE READING THIS BEFORE 2027-01-08

**Do not idle, do not fabricate churn, and do not exit artifact-free.** The Dec-13 01:56Z "if 404, verify-and-stop" clause is **removed**: a pre-January session that creates no session artifacts and lands no tested code/test change is invalid under this handoff, whatever the probe says. The binding rule is publication-triggered heavy work:

1. **Probe first** (one HEAD request, seconds): `https://data.binance.vision/data/futures/um/daily/markPriceKlines/BTCUSDT/1h/BTCUSDT-1h-<next-unpublished-date>.zip` (first unpublished date was 2026-12-12 at 2026-12-13T02:08Z; advance it as cells land).
2. **If 200**: you owe one full PREP-advance session (fresh `session_<UTC>/`, adapted PREP-advance-2 scripts: remainder-only backfill probe, frontier recompute, premium check, identical-design prereg bound to `5df9ea44...`, driver + staging self-tests, evidence audit + alias, trigger check). The gate's PREP binder enforces exactly this set on any post-start session directory — a minimal or prose-only dir fails closed, and (since PREP-advance-2) copied-forward JSONs fail the session-bound content checks too. Each such session shrinks the 410 remainder the EXECUTE session must fetch.
3. **If still 404**: you still owe heavy work — a **tested EXECUTE-path fix or hardening** (code + regression test) landed in a full PREP-set session (remainder probe, frontier, premium, driver-bound prereg, audit, trigger), exactly as PREP-advance-2 did. "No new cells" is a finding to record in that set, not a licence to stop. If you genuinely find nothing to fix, say so with evidence **inside** a full PREP-set session whose driver self-test you re-ran — never as a bare verify-and-exit.
4. **Never** compute truncated December outcomes, never re-score consumed windows, never write root-level `research_state/*` files (498/500).

### EVIDENCE ANCHORS (immutable, on-disk)

- `research_state/experiment_frontier.json` rank 0 -> FCLR-VOL-FWD-02-20261212T091813Z (phases: look1 COMPLETE, look2 PREP COMPLETE incl. PREP-advance-2 session_20261213T020730Z, look2 EXECUTE READY_EXECUTE_TIME_GATED_20270108, look3 REGISTERED_ACCRUAL)
- `research_state/session_20261213T020730Z/` -> PREP-advance-2 set (remainder-probe manifest 900 sha-verified / 410 remaining, frontier recompute with session_id, premium check 290/0, EXECUTE driver + self-test 10/10, prereg sha256 `5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0`, staged eval/recompute copies, staging pin-helper + self-test all_checks_match=true, evidence audit + alias, trigger check)
- `research_state/session_20261213T002048Z/` -> PREP-advance set (prereg sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`, staging pin-helper origin)
- `research_state/session_20261212T110244Z/` -> original PREP set (prereg sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`)
- `research_state/session_20261212T085247Z/fclr_volfwd_eval_*.json` -> look 1 NOT_SUPPORTED; `..._recompute_*.json` -> all_checks_match=true (149 checks); `..._premium_repair_*.json` -> Nov-2026 incident quarantined + repaired
- Prior handoff archived: `handoff_archive/AGENT_HANDOFF_20261213T015611Z.md` (superseded; this file is the single durable handoff)

**This handoff is machine-enforced.** The two-phase `check_handoff_heavywork_gate.py` vol_fwd binder binds publication-triggered PREP-advance sessions now and the full EXECUTE set after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z, with session/campaign-bound content checks on every JSON. Prose-only, trigger-only, audit-only, prereg-only, verify-and-stop, copy-forward, truncated-target, or arbitrary `recompute_*` sessions **fail closed**.
