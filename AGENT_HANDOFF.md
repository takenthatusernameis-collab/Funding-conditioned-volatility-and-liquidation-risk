# AGENT HANDOFF — refreshed 20261213T032652Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-13T03:26:52Z — EXECUTE forward look 2 (FCLR-VOL-FWD-02-20261212T091813Z) on/after 2027-01-08 via the fail-closed EXECUTE driver; before then, publication-triggered heavy work: probe Binance Vision for Dec-12 cells (HEAD https://data.binance.vision/data/futures/um/daily/markPriceKlines/BTCUSDT/1h/BTCUSDT-1h-2026-12-12.zip), then EITHER a full PREP-advance session (200) OR tested EXECUTE-path hardening (404) — never idle report, never verify-and-stop, never copy-forward**

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Rank-0 campaign**: FCLR-VOL-FWD-02-20261212T091813Z (forward look 2 on 2026-12, k=2, alpha_2 = 0.05/(2*3) = 0.008333...)
**Last completed heavy session**: session_20261213T022821Z (PREP-advance-3 complete, gate-hardened, EXECUTE driver tested)
**Program status**: ACTIVE — EXECUTE time-gated to 2027-01-08; PREP + PREP-advance + PREP-advance-2 + PREP-advance-3 done, EXECUTE path driver-enforced; **active_heavy_work=true** (publication-triggered PREP-advance or EXECUTE-path hardening owed this session before 2027-01-08)
**Grandfather / phase marker**: VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

> **Repudiated duplicate**: `AGENT_HANDOFF_20261213T030751Z.md` (root-level stray, now archived as `handoff_archive/AGENT_HANDOFF_20261213T030751Z.superseded.md`) is **superseded and invalid** — its "if before 2027-01-08, report status only, no heavy work" instruction reinstates the verify-and-stop escape hatch deleted in PREP-advance-2, and its `scripts/fclr_volfwd_*` paths do not exist (those scripts live in session dirs). This file is the **single durable handoff**. Do not create another root `AGENT_HANDOFF_*.md`.

---

### YOUR SINGLE TASK

On/after **2027-01-08**, EXECUTE **forward look 2** in **ONE fresh session** (`session_YYYYMMDDTHHMMSSZ`, your start UTC) under campaign **FCLR-VOL-FWD-02-20261212T091813Z**, producing the complete EXECUTE artifact set below. PREP, PREP-advance, PREP-advance-2 and PREP-advance-3 are already complete — do not redo them, and do not compute any December outcome before the EXECUTE prereg freeze.

Panel (frozen in PREP prereg): **2026-10-15..2027-01-07** — train **2026-10-25..2026-11-23** (30d), embargo **2026-11-24..2026-11-30** (7d), test **2026-12-01..2026-12-31** (31d) + 7d maturity to 2027-01-07.

**EXECUTE checklist (in order, one session — drive it with the tested driver, do not hand-order steps):**

0. **Copy the PREP-advance-3 scripts** into your session first: `fclr_volfwd_backfill_<PREP-advance-3>.py` (remainder-only probe), `fclr_volfwd_frontier_recompute_<...>.py`, `fclr_volfwd_premium_check_<...>.py`, `fclr_volfwd_execute_driver_<...>.py`, `fclr_volfwd_staging_check_<...>.py`, `fclr_volfwd_eval_<...>.py`, `fclr_volfwd_recompute_<...>.py`, `fclr_volfwd_evidence_audit_<...>.py` from `research_state/session_20261213T022821Z/` (rename suffixes to your stamp; backfill/driver derive session/stamp and the latest prior prereg/manifest from their directory — eval/recompute keep placeholder pins for the staging helper).
1. **Preflight (fail-closed)**: `pip install -r requirements.txt`, then `python3 fclr_volfwd_execute_driver_<your>.py --preflight research_state/session_<your>` — it refuses (exit 1) until deps import AND frontier is complete AND premium is 0-flagged over the **complete 425-cell** panel. This runner lacks numpy/pandas/scipy (verified 2026-12-13), so the install is step zero, not an afterthought.
2. **Backfill the 410-cell remainder** (remainder-only script): present cells sha256-verified locally vs prior manifest, only FAILED remainder cells network-probed/downloaded: daily mark/premium/index 2026-12-12..2027-01-07 + fundingRate monthly 2026-12, Binance Vision only. Everything published through 2026-12-11 is already on disk (900 verified cells); at PREP-advance-3 (2026-12-13T02:32Z) and at 2026-12-13T03:22Z Dec-12 was still 404 — expect the full remainder to land only near EXECUTE.
3. **Frontier recompute**: require `panel_and_funding_complete=true` (0 incomplete symbol-days, Dec-2026 funding present all 5 symbols). If incomplete, STOP — do not evaluate a truncated block. (The gate's EXECUTE phase now also fails closed on `panel_and_funding_complete != true`.)
4. **Premium VALUE-check over the complete panel**: every premium cell, `median(|close|) <= 0.05` per cell (Nov-2026 corrupt-premium rule), require `n_flagged=0` AND `n_cells_checked=425`. Any flagged cell: quarantine with sha256 provenance + re-download upstream under the unchanged prereg (look-1 precedent), then re-check. A PREP-phase 290-cell clear does **not** qualify (driver-enforced).
5. **EXECUTE prereg freeze BEFORE any December outcome** via `python3 fclr_volfwd_execute_driver_<your>.py --build-prereg --phase EXECUTE --notes "..."`: identical design to PREP prereg (sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`), PREP-advance prereg (sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`), PREP-advance-2 prereg (sha256 `5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0`) and PREP-advance-3 prereg (sha256 `38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa`) — same corrected estimator, features B0/B1/C1/C2, windows, seed 20261114, verdict rule (SUPPORTED_FORWARD_PILOT iff rel. QLIKE reduction >= 2% AND 95% CI upper < 0 AND Holm-primary adj-p < alpha_2; else NOT_SUPPORTED / INCONCLUSIVE on lineage failure), status ceiling FORWARD_LOOK_2_PILOT_COMPLETE. The driver binds all prior PREP prereg shas + your backfill/frontier/premium/driver shas and **refuses** (writing nothing) unless the panel is complete and premium-clean. `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`.
6. **Stage + run eval via the tested pin-helper** (do NOT hand-edit pins): `python3 fclr_volfwd_staging_check_<your>.py --stage-eval --session-utc <your> --prereg-name fclr_volfwd_prereg_<your>.json --prereg-sha256 <EXECUTE prereg sha> --manifest-json-sha256 <...> --frontier-json-sha256 <...>`. Run heavy evaluation (primary C2 vs B1 paired QLIKE @24h; secondaries descriptive only).
7. **Stage + run independent recompute AFTER the eval exists**, pins computed by `fclr_volfwd_execute_driver_<your>.py` `recompute_pins()` (it **raises** if the eval JSON does not exist yet — the post-eval ordering trap is machine-enforced, not prose): `INVALID_EVAL_SHA256` = sha256 of the eval **JSON** file itself, `EVAL_PY_SHA256` = sha256 of the staged eval **.py**. Then staging helper `--stage-recompute` (+ manifest/frontier/prereg pins) and run. Require `all_checks_match=true`.
8. **Evidence audit (+alias) + trigger check** under `fclr_volfwd_` prefix family (copy+run the SAVED audit script from session_20261213T022821Z); update frontier rank-0 + this handoff (your session becomes latest; keep the campaign line above as first FWD-02 mention). Audit/trigger/frontier JSONs must carry your `session`/`session_id` + campaign fields — the hardened gate rejects mismatches.

Gate-bound: `scripts/check_handoff_heavywork_gate.py` vol_fwd binder, EXECUTE phase (effective UTC after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z). After expiry a prep-only or trigger-only session **fails closed**.

---

### WHAT THE LAST HEAVY SESSIONS COMPLETED (do not redo needlessly)

- **PREP-advance-3 — session_20261213T022821Z (latest)**: remainder-only probe vs latest prior manifest (900 sha-verified, 410 HEAD-probed, 0 downloaded — Dec-12 still 404 at 2026-12-13T02:32Z); frontier incomplete only from 2026-12-12 (135 symbol-days) + funding-2026-12 x5 missing, train/embargo/Dec 01–11 complete; premium **290 cells, 0 flagged**; driver self-test **11/11** (incl. `template_is_latest_prior_prereg` — dynamic prior-chain derivation via `max(session)`, fixing an iterdir-order bug caught pre-audit); staging self-test 7/7; identical-design prereg sha256 `38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa`; evidence audit `all_checks_match=true` (13 checks) + alias; trigger `FORWARD_LOOK2_PREP_ADVANCE3_COMPLETE_EXECUTE_GATED_20270108`. Gate hardened: driver/staging/backfill.py content-bound in BOTH phases, audit alias content-bound, PREP outcome eval/recompute JSON forbidden, EXECUTE eval-prereg-sha + recompute-campaign bound (32 gate tests OK).
- **PREP-advance-2 — session_20261213T020730Z**: remainder-only probe built (13s vs 3m10s full rerun); fail-closed EXECUTE driver built + self-tested (10 checks); gate session/campaign content-hardening; prereg sha256 `5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0`.
- **PREP-advance — session_20261213T002048Z**: staging pin-helper origin; prereg sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`.
- **PREP — session_20261212T110244Z**: original PREP set; prereg sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`.
- **This handoff repair (2026-12-13T03:24:38Z, no new session dir)**: the 02:19Z handoff pointed at session_20261213T020730Z while PREP-advance-3 (session_20261213T022821Z) was already on disk — gate top-level **FAIL** (`HANDOFF_STALE_LATEST_SESSION:session_20261213T022821Z`). Archived that handoff to `handoff_archive/AGENT_HANDOFF_20261213T021900Z.md`, archived the stray root duplicate (above), and refreshed this file to PREP-advance-3. No outcome computed or read; no frozen artifact touched. **Lesson for every future session: after creating your session dir, your LAST step is updating this handoff to name it — a stale handoff fails the whole gate.**

---

### HARD CONSTRAINTS — VIOLATION = GATE FAILURE

| Constraint | Enforcement |
|---|---|
| **NEVER re-score 2026-11** (consumed by look 1, FCLR-VOL-FWD-01-20261212T082446Z, NOT_SUPPORTED) or any `TESTED_WINDOWS` month as a fresh test block | `next_campaign_status.py` TESTED_WINDOWS ledger + vol_fwd binder |
| **NEVER read/score the sealed holdout 2026-05..2026-10 as fresh evidence** (inspected once; Binance-arm windows consumed through 2026-10-31) | Program closure synthesis; holdout SEALED |
| **NEVER evaluate a truncated December block** (daily cells + Dec funding + 168h maturity must complete first; EXECUTE on/after 2027-01-08) | Binder EXECUTE phase + frontier `complete=true` requirement + driver `--build-prereg` refusal |
| **Do not chase the `2024-01`/`2024-02` "ready" months** in status output — train-infeasible trap (2023-11/12 missing), not an executable block | `disjoint_block_frontier` feasible=false |
| **NEVER add root-level `research_state/*.md\|*.json`** (cap 500, currently 498) | Gate ROOT_COUNT_CAP=500 |
| **NEVER create a second root handoff** (`AGENT_HANDOFF_*.md` at repo root) — archive superseded handoffs under `handoff_archive/` only | Single durable handoff = this file; stale/duplicate handoffs fail `HANDOFF_STALE_LATEST_SESSION` |
| **ALL new artifacts under your `session_<UTC>/`** | Gate prefix/content checks (session-bound) |
| **NEVER threshold-shop after outcomes; NEVER relabel exploratory as confirmatory; no promotion past FORWARD_LOOK_2_PILOT_COMPLETE from this look** | Frozen prereg verdict rule; gate content checks |
| **NEVER re-run any COMPLETED_VALIDATED campaign** (ranks 1–32 terminal) | `experiment_frontier.json` |
| **NEVER copy-forward a prior session's artifacts** (renamed session_id in the prereg only) to satisfy the gate | Hardened content checks: every vol_fwd JSON bound to latest session + campaign |

---

### VERIFICATION COMMANDS

```bash
python3 scripts/next_campaign_status.py --json   # vol_fwd_campaign_status.phase / active_heavy_work
python3 scripts/check_handoff_heavywork_gate.py --json   # payload["pass"], payload["vol_fwd"]["phase"]
python3 scripts/fclr_campaign_gate.py --arm all   # fullhist arms (already consumed)
python3 -m unittest tests.test_vol_fwd_campaign_gate tests.test_next_campaign_status  # binder + status regressions
python3 research_state/session_20261213T022821Z/fclr_volfwd_execute_driver_20261213T022821Z.py --preflight research_state/session_20261213T022821Z  # must REFUSE (deps+incomplete) until EXECUTE-ready
```

**Expected as of 2026-12-13T03:24Z**: status `phase="PREP_COMPLETE_EXECUTE_PENDING"`, `active_heavy_work=true`, `executed=false`, `last_verdict="LOOK_1_NOT_SUPPORTED"`; gate top-level `pass=true`, `vol_fwd.phase="PREP"`, `vol_fwd.pass=true` with zero missing artifacts and zero content failures in session_20261213T022821Z; driver `--preflight` exit 1 (EXECUTE_READY=false) for the honest PREP reasons (missing deps + 135 incomplete symbol-days + 290≠425 premium cells + funding-2026-12 missing).

---

### CONTEXT: WHY FORWARD ACCRUAL IS THE ONLY PATH (repository-name priority)

The repository name has **two halves** — "funding-conditioned volatility" AND "liquidation risk" — prioritized as follows:

1. **Funding-conditioned volatility (live rank-0 path)**: the sequential forward-accrual design (RESEARCH_PROMPT.md §17) is the only honest fresh-evidence path. Each look consumes ONE never-scored calendar month under alpha_k = 0.05/(k(k+1)) with identical corrected estimator and its own outcome-blind prereg. Look 1 (2026-11, alpha_1=0.025) = NOT_SUPPORTED, primary C2 vs B1 @24h rel +3.344%, 95% CI [-9.04%, +4.34%], p=0.731, n=3600. Look 2 (2026-12, alpha_2=0.008333) is next (§ YOUR SINGLE TASK above); look 3 (2027-01, alpha_3=0.05/12) accrues after, pooled promotion only under a further preregistered amendment after >=3 looks.
2. **Liquidation risk (exhausted; reopen triggers only)**: both halves are confirmatory-exhausted on admissible free data (structural closure synthesis, 8+ routes x 2 source families, all NOT_SUPPORTED; every rank 1–32 campaign terminal). Do NOT invent a liquidation campaign. Act ONLY if a machine-checkable reopen trigger fires: (a) `GATE4_BRANCH_1` — external/legal evidence resolving FCLR-016 v5 terms (`status=RESOLVED_VERIFIED`, `fabricated=false`); (b) `NEW_OBSERVED_LIQUIDATION_SOURCE` — new unauthenticated source passing §5/§16 rubric (>=5 instruments, >=3 non-overlapping 30d blocks or >=1 complete month, observed labels only, provenance/license documented); (c) `HL_LABEL_EXTENSION` — verified Hyperliquid observed liquidation labels extending past 2026-10-31 (>=100 days depth); (d) `EXPANSION_ROBUSTNESS_REDO` — newly preregistered design upgrading TRACKA-HL-EXPANSION FRAGILE (LOIO >=6/8, placebo/permutation PASS).

### IF YOU ARE READING THIS BEFORE 2027-01-08

**Do not idle, do not fabricate churn, do not exit artifact-free, and do not merely "report status honestly"** (the repudiated 03:07:51Z duplicate's instruction — invalid). The binding rule is publication-triggered heavy work. Rank-0 is **FCLR-VOL-FWD-02** (forward look 2, 2026-12 block, k=2, alpha_2 = 0.05/(2*3) = 0.008333...); no future session may avoid it.

1. **Probe first** (one HEAD request, seconds): `https://data.binance.vision/data/futures/um/daily/markPriceKlines/BTCUSDT/1h/BTCUSDT-1h-<next-unpublished-date>.zip` (first unpublished date was 2026-12-12 at 2026-12-13T03:22Z; advance it as cells land). Re-probing a 404 endpoint with no new evidence is not progress — do not loop it.

2. **If 200 (new cells published)**: you owe one full PREP-advance session under a fresh `research_state/session_<UTC>/`, adapted from PREP-advance-3 scripts: remainder-only backfill probe, frontier recompute, premium value-check, identical-design prereg bound to `38d9d4bf...`, driver + staging self-tests, evidence audit + alias, trigger check. The gate's PREP binder enforces exactly this set on any post-start session directory — a minimal or prose-only dir fails closed, and copied-forward JSONs fail the session-bound content checks too. Each such session shrinks the 410-cell remainder the EXECUTE session must fetch.

3. **If still 404 (no new cells)**: you still owe heavy work — a **tested EXECUTE-path fix or hardening** (code + regression test) landed in a full PREP-set session (remainder probe, frontier, premium, driver-bound prereg, audit, trigger), exactly as PREP-advance-2/3 did. "No new cells" is a finding to record in that set, not a licence to stop. Named hardening backlog (pick one, prove it with a failing-then-passing test; do not re-ship a copy):
   - **Flagged-premium repair path**: EXECUTE currently only *refuses* on a flagged premium cell; the Nov-2026 quarantine+re-download was manual. Build a tested quarantine helper (sha256 provenance in, verified replacement out, design unchanged) so an EXECUTE-day flag cannot strand the session.
   - **Look-3 scaffold**: auto-derive the look-3 (2027-01, k=3, alpha_3=0.05/12) prereg skeleton from the EXECUTE prereg chain (dynamic `max(session)` derivation, no hardcoded stamp), fixture-tested without touching any outcome.
   - **Funding-monthly readiness**: distinguish daily-cell readiness from the fundingRate-2026-12 monthly cell in frontier/preflight reporting (monthly publishes later; conflating them risks a false "complete"), with a fixture test for each state.
   If you genuinely find none of these applicable, say so with evidence **inside** a full PREP-set session whose driver self-test you re-ran — never as a bare verify-and-exit.

4. **Last step, always**: update this handoff (new timestamp, your session as latest, archive the prior version to `handoff_archive/AGENT_HANDOFF_<old-stamp>.md`) and re-run the gate to `pass=true` before finishing. A session dir newer than this handoff = `HANDOFF_STALE_LATEST_SESSION` = gate FAIL.

5. **Never** compute truncated December outcomes, never re-score consumed windows (2024-01/02 are train-infeasible traps), never write root-level `research_state/*` files (498/500 cap), never create a second root handoff.

### EVIDENCE ANCHORS (immutable, on-disk)

- `research_state/experiment_frontier.json` rank 0 -> FCLR-VOL-FWD-02-20261212T091813Z (phases: look1 COMPLETE, look2 PREP COMPLETE incl. PREP-advance-3 session_20261213T022821Z, look2 EXECUTE READY_EXECUTE_TIME_GATED_20270108, look3 REGISTERED_ACCRUAL)
- `research_state/session_20261213T022821Z/` -> PREP-advance-3 set (remainder-probe manifest 900 sha-verified / 410 remaining, frontier recompute with session_id, premium check 290/0, EXECUTE driver + self-test 11/11, staging pin-helper + self-test 7/7, prereg sha256 `38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa`, staged eval/recompute copies, SAVED evidence-audit script + audit `all_checks_match=true` + alias, trigger check)
- `research_state/session_20261213T020730Z/` -> PREP-advance-2 set (prereg sha256 `5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0`)
- `research_state/session_20261213T002048Z/` -> PREP-advance set (prereg sha256 `c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e`)
- `research_state/session_20261212T110244Z/` -> original PREP set (prereg sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`)
- `research_state/session_20261212T085247Z/fclr_volfwd_eval_*.json` -> look 1 NOT_SUPPORTED; `..._recompute_*.json` -> all_checks_match=true (149 checks); `..._premium_repair_*.json` -> Nov-2026 incident quarantined + repaired
- Prior handoffs archived: `handoff_archive/AGENT_HANDOFF_20261213T021900Z.md` (superseded by this file), `handoff_archive/AGENT_HANDOFF_20261213T030751Z.superseded.md` (invalid stray duplicate); this file is the single durable handoff

**This handoff is machine-enforced.** The two-phase `check_handoff_heavywork_gate.py` vol_fwd binder binds publication-triggered PREP-advance sessions now and the full EXECUTE set after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z, with session/campaign-bound content checks on every JSON. Prose-only, trigger-only, audit-only, prereg-only, verify-and-stop, copy-forward, truncated-target, stale-handoff, or arbitrary `recompute_*` sessions **fail closed**.
