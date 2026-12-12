# AGENT HANDOFF — refreshed 2026-12-12T13:47:14Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Message timestamp (UTC): 2026-12-12T13:47:14Z — EXECUTE forward look 2 (FCLR-VOL-FWD-02-20261212T091813Z) on/after 2027-01-08**

**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Rank-0 campaign**: FCLR-VOL-FWD-02-20261212T091813Z (forward look 2 on 2026-12, k=2, alpha_2 = 0.05/(2*3) = 0.008333...)
**Last completed heavy session**: session_20261212T110244Z (look-2 PREP complete, gate-green)
**Program status**: ACTIVE — EXECUTE time-gated to 2027-01-08, PREP already done (no idle bottleneck remains)
**Grandfather / phase marker**: VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z

---

### YOUR SINGLE TASK

On/after **2027-01-08**, EXECUTE **forward look 2** in **ONE fresh session** (`session_YYYYMMDDTHHMMSSZ`, your start UTC) under campaign **FCLR-VOL-FWD-02-20261212T091813Z**, producing the complete EXECUTE artifact set below. PREP is already complete — do not redo it, and do not compute any December outcome before the EXECUTE prereg freeze.

Panel (frozen in PREP prereg): **2026-10-15..2027-01-07** — train **2026-10-25..2026-11-23** (30d), embargo **2026-11-24..2026-11-30** (7d), test **2026-12-01..2026-12-31** (31d) + 7d maturity to 2027-01-07.

**EXECUTE checklist (in order, one session):**

1. **Backfill the 410-cell remainder** (adapt the PREP backfill script from session_20261212T110244Z to your session stamp; same URLs/layout/panel): daily mark/premium/index 2026-12-12..2027-01-07 + fundingRate monthly 2026-12, Binance Vision only, skip-if-present verified. PREP already fetched everything published through 2026-12-11.
2. **Frontier recompute** (adapt PREP script): require `panel_and_funding_complete=true` (0 incomplete symbol-days, Dec-2026 funding present all 5 symbols). If incomplete, STOP — do not evaluate a truncated block.
3. **Premium VALUE-check** (adapt PREP script): every premium cell in the complete panel, `median(|close|) <= 0.05` per cell (Nov-2026 corrupt-premium rule), 0 flagged. Any flagged cell: quarantine with sha256 provenance + re-download upstream under the unchanged prereg (look-1 precedent), then re-check.
4. **EXECUTE prereg freeze BEFORE any December outcome**: identical design to PREP prereg (sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`) — same corrected estimator, features B0/B1/C1/C2, windows, seed 20261114, verdict rule (SUPPORTED_FORWARD_PILOT iff rel. QLIKE reduction >= 2% AND 95% CI upper < 0 AND Holm-primary adj-p < alpha_2; else NOT_SUPPORTED / INCONCLUSIVE on lineage failure), status ceiling FORWARD_LOOK_2_PILOT_COMPLETE. Bind PREP prereg sha256 + EXECUTE backfill/frontier/premium shas. `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`.
5. **Stage-update + run eval**: copy PREP-staged `fclr_volfwd_eval_*.py` into your session; update SESSION_ID/SESSION_UTC, PREREG_NAME/PREREG_SHA256, MANIFEST/FRONTIER sha pins (checklist in its docstring; unstaged placeholders fail closed by design). Run heavy evaluation (primary C2 vs B1 paired QLIKE @24h; secondaries descriptive only).
6. **Independent recompute**: copy PREP-staged `fclr_volfwd_recompute_*.py`; update SESSION_UTC + all sha pins (incl. premium-check). Require `all_checks_match=true`.
7. **Evidence audit (+alias) + trigger check** under `fclr_volfwd_` prefix family; update frontier rank-0 + this handoff (your session becomes latest; keep the campaign line above as first FWD-02 mention).

Gate-bound: `scripts/check_handoff_heavywork_gate.py` vol_fwd binder, EXECUTE phase (effective UTC after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z). After expiry a prep-only or trigger-only session **fails closed**.

---

### WHAT THIS SESSION COMPLETED (PREP — do not redo)

Session **session_20261212T110244Z** executed the full PREP set (formerly impossible: the old single-phase binder required the complete look from any post-start session, so legitimate prep failed the gate and idle handoff-refresh was the only passing strategy). Bottleneck removed by a two-phase binder (PREP before expiry / EXECUTE after; effective UTC = max(handoff ts, session UTC) so backdating cannot extend PREP) + `next_campaign_status.py` phase reporting.

- Removed the stray pre-expiry vol_fwd session artifacts that violated the two-phase binder (invalid partial session; latest on-disk session is session_20261212T110244Z).
- **Backfill**: 1310 expected = 840 skipped-present-verified + **60 downloaded-verified** (2026-12-08..11 daily cells, the only unpublished-at-look-1 cells now published) + 410 FAILED/404 = unpublished future cells (2026-12-12..2027-01-07 x15 + funding-2026-12 x5), recorded honestly for EXECUTE retry.
- **Frontier recompute**: panel incomplete **only from 2026-12-12** (135 symbol-days) + funding-2026-12 missing x5; train/embargo/Dec 01–11 complete. `panel_and_funding_complete=false` expected in PREP.
- **Premium value-check**: **290 cells, 0 flagged**, max median|close| = 0.000603 (threshold 0.05).
- **PREP prereg frozen pre-outcomes** (sha256 above) before any December outcome existed; no target/QLIKE/forward return computed or read at any PREP step.
- **Staged eval/recompute scripts** adapted from the EXECUTED look-1 code path (identical estimator; look-2 windows/k=2/alpha_2), guarded by placeholder pins.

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

**Expected as of 2026-12-12T13:47:14Z**: status `phase="PREP_COMPLETE_EXECUTE_PENDING"`, `active_heavy_work=true`, `executed=false`, `last_verdict="LOOK_1_NOT_SUPPORTED"`; gate `pass=true`, `vol_fwd.phase="PREP"`, `vol_fwd.required=true` with zero missing artifacts in session_20261212T110244Z.

---

### CONTEXT: WHY FORWARD ACCRUAL IS THE ONLY PATH

The repository name has **two halves** — "funding-conditioned volatility" AND "liquidation risk" — and both are confirmatory-exhausted on admissible free data (structural closure synthesis, 8+ routes x 2 source families, all NOT_SUPPORTED; every rank 1–32 campaign terminal). The sequential forward-accrual design (RESEARCH_PROMPT.md §17) is the only honest fresh-evidence path: each look consumes ONE never-scored calendar month under alpha_k = 0.05/(k(k+1)) with identical corrected estimator and its own outcome-blind prereg. Look 1 (2026-11, alpha_1=0.025) = NOT_SUPPORTED, primary C2 vs B1 @24h rel +3.344%, 95% CI [-9.04%, +4.34%], p=0.731, n=3600. Look 2 (2026-12, alpha_2=0.008333) is next; look 3 (2027-01) accrues after, pooled promotion only under a further preregistered amendment after >=3 looks.

### IF YOU ARE READING THIS BEFORE 2027-01-08

PREP is done and gate-green. **Do not fabricate work, do not compute truncated December outcomes, and do not create a new `session_<UTC>/` dir** (a post-start dir before expiry owes the full PREP set again; after expiry it fails closed without EXECUTE). The valid pre-January action is: verify the gate/status above, then stop cleanly. Heavy work resumes at EXECUTE on/after 2027-01-08 per the checklist.

### EVIDENCE ANCHORS (immutable, on-disk)

- `research_state/experiment_frontier.json` rank 0 -> FCLR-VOL-FWD-02-20261212T091813Z (phases: look1 COMPLETE, look2 PREP COMPLETE, look2 EXECUTE READY_EXECUTE_TIME_GATED_20270108, look3 REGISTERED_ACCRUAL)
- `research_state/session_20261212T110244Z/` -> PREP set (backfill manifest, frontier recompute, premium check, PREP prereg sha256 `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`, staged eval/recompute, evidence audit + alias, trigger check)
- `research_state/session_20261212T085247Z/fclr_volfwd_eval_*.json` -> look 1 NOT_SUPPORTED; `..._recompute_*.json` -> all_checks_match=true (149 checks); `..._premium_repair_*.json` -> Nov-2026 incident quarantined + repaired
- Prior handoff archived: `handoff_archive/AGENT_HANDOFF_20261212T102000Z.md` (superseded; this file is the single durable handoff)

**This handoff is machine-enforced.** The two-phase `check_handoff_heavywork_gate.py` vol_fwd binder binds PREP-complete sessions now and the full EXECUTE set after VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z. Prose-only, trigger-only, audit-only, prereg-only, verify-and-stop, truncated-target, or arbitrary `recompute_*` sessions **fail closed**.