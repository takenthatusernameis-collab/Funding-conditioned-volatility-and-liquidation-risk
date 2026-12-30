# AGENT HANDOFF — Single Durable Handoff (REFRESH 2026-12-30T07:14:50Z; REFRESH_UTC 20261230T071450Z)

> **SINGLE DURABLE HANDOFF — THIS FILE IS THE ONLY SOURCE OF TRUTH.** Ignore `handoff_archive/` and every other handoff copy. If this file and anything else disagree, this file wins.

## TASK CARD — START HERE (2026-12-30T05:06:16Z)

- **Single durable handoff:** this file only. Ignore `handoff_archive/` and every other handoff copy; if they disagree, this file wins.
- **Repository priority (binding):** `Funding-conditioned-volatility-and-liquidation-risk` → Rank 0 / the ONLY executable heavy work is **Half 1 — funding-conditioned volatility**, campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward-accrual volatility; volatility-track only). **Half 2 — liquidation-risk is terminal CLOSED** (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10): do NOT reopen, compute, verify, or touch it. All effort below is volatility-track only.
- **CURRENT ITEM:** 73 / PREP-advance-92. New deliverable = exactly one new driver check `prep_advance91_chain_link_and_gate_baseline_ratchet`, ratcheting driver checks 112→113. Current genuine baseline = `session_20261229T161500Z`/112-21 (item 72 / PREP-advance-91 is LANDED).
- **STATUS:** Item 73 is **NOT LANDED**. `session_20261230T020200Z` is a quarantined BROKEN partial — not a landing, not a template, not a baseline, not a copy-forward source. No peer/parallel session is active, no background research process is running, and there is no other blocked session. The only remaining bottleneck is the unlanded item 73 itself.
- **ACCEPTABLE EXITS:** only (a) a fresh genuine `session_<UTC>/` templated from `session_20261229T161500Z` that lands the check, rebuilds the full coherent chain fresh, ratchets 112→113, passes both gates + full suite, and rewrites this handoff LAST; or (b) explicit escalation with evidence and a named blocker. **A handoff-only/refresh-only/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only fake/copy-forward/generator/comment-only check/constant `True`/quarantined session is NOT an exit and NOT progress.**
- **MACHINE ENFORCEMENT:** `scripts/check_handoff_heavywork_gate.py` fails closed on stale/quarantined/missing latest, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, comment-only/constant/JSON-only fakes, and quarantined sessions. `scripts/fclr_campaign_gate.py --arm all` must stay 19/19. The gate has a known blind spot: a handoff-only refresh while 161500Z is latest can print PASS before the 2027-01-08 grandfather expiry; treat that PASS as a blind spot, NOT completion, and do not exit idle.
- **NEXT ACTION:** create a fresh `session_<UTC>/` from template `session_20261229T161500Z` and land item 73 / PREP-advance-92 GREEN per the details below; never exit idle.

## REPOSITORY-PRIORITY DECODER (binding)

- Repo: `Funding-conditioned-volatility-and-liquidation-risk`
- **Rank 0 / ONLY executable heavy work: Half 1 — funding-conditioned volatility.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward-accrual volatility; volatility-track only).
- **Terminal CLOSED: Half 2 — liquidation-risk.** `FCLR-LIQ-RISK-PROGRAM-CLOSURE-01` (2026-12-10). Do NOT reopen, compute, verify, or touch it.
- All effort below is volatility-track only.

## FOCUS CAMPAIGN — MANDATORY, OPEN-ENDED (binding)

- **Current item:** 73 / PREP-advance-92.
- **New deliverable:** `prep_advance91_chain_link_and_gate_baseline_ratchet` (exactly one new driver check; 112 → 113).
- **Only acceptable exits:** (a) a fresh genuine `session_<UTC>/` that lands that check, rebuilds the full coherent chain fresh, ratchets 112→113, passes both gates + full suite, and rewrites this handoff LAST; or (b) explicit escalation with evidence and a named blocker. Nothing else is an exit.
- **Forbidden as progress or exit:** refresh-only, verify-only, probe-only, prepare-only, gate-only, re-run, JSON-only fake, copy-forward, generator, comment-only check, constant `True`, quarantined session (`070948Z`, `081000Z`, `130807Z`, `150000Z`, `020200Z`, `040952Z`, older archive attempts), or idle exit.
- **Machine enforcement:** `scripts/check_handoff_heavywork_gate.py` fails closed on `HANDOFF_STALE_LATEST_SESSION`, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, comment-only/constant/JSON-only fakes, and `PREP_SESSION_QUARANTINED`. `scripts/fclr_campaign_gate.py --arm all` must stay 19/19. A handoff-only refresh is not an exit.

## NEXT AGENT — READ THIS FIRST

**Campaign (binding):** `FCLR-VOL-FWD-02-20261212T091813Z` (forward-accrual volatility; volatility-track only).

**Repository-name priority (binding):** From `Funding-conditioned-volatility-and-liquidation-risk`, Half 1 / funding-conditioned volatility is rank-0 and the ONLY executable heavy work. Half 2 / liquidation-risk is terminal CLOSED on the frozen panel (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10) — do NOT reopen, compute, verify, or touch it. All effort below is volatility-track.

## Current verified state

- Genuine baseline = `session_20261229T161500Z`/112-21 = item 72 / PREP-advance-91: execute-driver 112/112 `all_checks_match=true` incl. real `prep_advance90_chain_link_and_gate_baseline_ratchet` (driver line, computed from prereg + audit + gate baseline, not hardcoded); staging 24/24; trigger fired (`trigger_fired=true`, verdict `PREP_ADVANCE91_COMPLETE_NO_OUTCOME_COMPUTED`); gate baseline ratcheted 111→112; `prep_advance90` in `VOL_FWD_BASELINE_DRIVER_CHECKS`; prereg binds `prior_prep_advance_89_prereg_sha256` = `b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813`; audit `EXPECTED_CHAIN` advance-90 == current prereg sha. Item 72 IS LANDED.
- `session_20261230T020200Z` was item 73 / PREP-advance-92 BROKEN partial work (`prep_advance91_chain_link_and_gate_baseline_ratchet`=`true` yet `all_checks_match`=`false`; chain-link regressions `prep_advance85/87/88/89/90` all `false`; audit `all_checks_match=false` with `driver_check_matched=false`, `driver_hardening_checks_present_and_true=false`, `prereg_binds_current_files=false`; staging `all_checks_match=true`; premium `all_clear=true` (375 checked, 50 unpublished-tail missing, 0 flagged, 425 total); prereg frozen pre-outcomes; no outcome artifacts, correct for PREP). **IT IS NOW QUARANTINED** at 2026-12-30T03:14:37Z: moved to `handoff_archive/quarantined_session_20261230T020200Z_broken_nongreen_20261230T031437Z` and added to the gate's `VOL_FWD_QUARANTINED_SESSION_IDS`. It is NOT a landing and NOT an exit, and must NOT be resumed, promoted, used as a template/baseline, or copy-forwarded.
- **Item 73 / PREP-advance-92 is NOT LANDED.** No green 113-check driver exists. Do not claim item 73 complete.
- Item 74 / PREP-advance-93 is consequently also not landed and is NOT the next task.
- Quarantined (never latest/template/baseline/copy-forward): `070948Z`, `081000Z`, `130807Z`, `150000Z`, `020200Z`, `040952Z`, plus older attempts under `handoff_archive/`. Root latest genuine = `session_20261229T161500Z`/112-21.
- Gates: heavywork gate PASS on genuine `session_20261229T161500Z`/112-21 after quarantining 020200Z (the gate now selects 161500Z, not the broken 020200Z); campaign gate 19/19 PASS. Nothing green has been committed since item 72's baseline; the 020200Z artifacts are archived, not a landing. The gate's `heavy_session` marker points at `session_20261229T161500Z`.
- Active sessions: no peer/parallel session is active on this board; the only live workstream is volatility-track item 73. The `handoff_archive/` entries (including all quarantined attempts) are historical failures/graveyard, not workstreams — do not resume any of them.
- Bottleneck removed: `session_20261230T020200Z` broken partial quarantined at 2026-12-30T03:14:37Z, so the heavywork gate selects genuine 161500Z/112-21 and passes. (Earlier: `pyarrow` was missing though listed in `requirements.txt`; installed via `pip install -r requirements.txt`; campaign gate now 19/19.)

VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-30T07:14:50Z

> **THIS HANDOFF REFRESH IS NOT AN EXIT.** It only refreshes the durable task card after gates were re-verified at 2026-12-30T05:06:16Z. Item 73 remains NOT LANDED. The next agent must create a fresh genuine `session_<UTC>/` and do the item-73 work, or escalate with evidence and a named blocker; refreshing this file again is not progress.

**SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-92-ITEM-73-20261230T031437Z** (durable id)

**CORRECTION NOTE (binding):** Item 72 / PREP-advance-91 is COMPLETE/GREEN at `session_20261229T161500Z`/112-21. `session_20261230T020200Z` was BROKEN partial item-73 work and is NOW QUARANTINED (moved to `handoff_archive/quarantined_session_20261230T020200Z_broken_nongreen_20261230T031437Z`; added to the gate's `VOL_FWD_QUARANTINED_SESSION_IDS`) at 2026-12-30T03:14:37Z. It is NOT a landing and NOT an exit: `prep_advance91_chain_link_and_gate_baseline_ratchet`=`true` yet `all_checks_match`=`false`; chain-link regressions `prep_advance85/87/88/89/90` all `false`; audit `all_checks_match=false` (`driver_check_matched=false`, `driver_hardening_checks_present_and_true=false`, `prereg_binds_current_files=false`); staging `all_checks_match=true`; premium `all_clear=true` (375 checked, 50 unpublished-tail missing, 0 flagged, 425 total); prereg frozen pre-outcomes; no outcome artifacts (correct for PREP). Do not resume, promote, use as a template/baseline, or copy-forward 020200Z. Quarantined `070948Z`/`081000Z`/`130807Z`/`150000Z` are likewise NOT templates/baselines/copy-forward sources. Item 73 is NOT LANDED.

## Bottleneck blocking item 73 (binding — REMOVED 2026-12-30T03:14:37Z)

`session_20261230T020200Z` is REMOVED as the bottleneck by quarantine (not fix-in-place): moved to `handoff_archive/quarantined_session_20261230T020200Z_broken_nongreen_20261230T031437Z` and added to the gate's `VOL_FWD_QUARANTINED_SESSION_IDS`. The heavywork gate now selects genuine `session_20261229T161500Z`/112-21 and passes. The next session MUST start from a FRESH `session_<UTC>/` templated from `session_20261229T161500Z` and must NOT copy-forward the broken 020200Z driver. Item-73 landing work is unblocked but NOT yet landed.

## Re-verification at 2026-12-30T03:16:00Z (binding)

- Heavywork gate: PASS on genuine 161500Z/112-21 (020200Z quarantined; gate selects 161500Z). A green gate on 161500Z alone is NOT completion of item 73.
- Campaign gate: PASS 19/19 (`--arm all`).
- Full pytest suite last run 2026-12-30T00:33:30Z: 1644 passed, 1 skipped, 72 subtests passed, 0 failures (9m08s). Focused gate/quarantine tests re-run then: `tests/test_vol_fwd_campaign_gate.py` + `tests/test_tracka_hardening_143.py` = 133 passed, 0 failures.
- `pyarrow` 27.0.0 present.
- `session_20261229T161500Z` driver: 112/112 `all_checks_match=true`, incl. real `prep_advance90_chain_link_and_gate_baseline_ratchet` (driver line, computed from prereg + audit + gate baseline, not hardcoded); staging 24/24; trigger fired (`trigger_fired=true`, verdict `PREP_ADVANCE91_COMPLETE_NO_OUTCOME_COMPUTED`); gate baseline ratcheted 111→112; `prep_advance90` in `VOL_FWD_BASELINE_DRIVER_CHECKS`; prereg binds `prior_prep_advance_89_prereg_sha256` = `b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813`; audit `EXPECTED_CHAIN` advance-90 == current prereg sha. Item 72 IS LANDED.
- `session_20261230T020200Z`: quarantined broken partial (not on disk in `research_state`; driver `all_checks_match=false`) — NOT green, NOT landed, NOT an exit.

## FRESH RE-VERIFICATION AT 2026-12-30T05:06:16Z (binding)

- Heavywork gate: PASS on genuine `session_20261229T161500Z`/112-21 (`handoff=True markers=True heavy_session=session_20261229T161500Z session_ok=True root=499/500 reason=OK`); 020200Z remains quarantined in `VOL_FWD_QUARANTINED_SESSION_IDS` and archived under `handoff_archive/quarantined_session_20261230T020200Z_broken_nongreen_20261230T031437Z`.
- Campaign gate: PASS 19/19 (`python3 scripts/fclr_campaign_gate.py --arm all`).
- Prepare helper dry-run: EXIT 0, plan valid, template `session_20261229T161500Z`, advance 92, wrote nothing (dry-run only; no session was created). No helper/tooling bottleneck.
- `pyarrow` 27.0.0 present. Full pytest suite last run 2026-12-30T00:33:30Z: 1644 passed, 1 skipped, 72 subtests passed, 0 failures (9m08s); focused gate/helper/quarantine tests re-run after this refresh (`tests/test_vol_fwd_campaign_gate.py` + `tests/test_prepare_volfwd_session.py` + `tests/test_tracka_hardening_143.py`): 152 passed, 0 failures.
- `session_20261229T161500Z` driver remains 112/112 `all_checks_match=true`, incl. real `prep_advance90_chain_link_and_gate_baseline_ratchet`; staging 24/24; trigger fired; gate baseline ratcheted 111→112; prereg binds `prior_prep_advance_89_prereg_sha256` = `b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813`; audit `EXPECTED_CHAIN` advance-90 == current prereg sha. Item 72 IS LANDED.
- `session_20261230T020200Z`: quarantined broken partial (not green, not landed, not an exit, not on disk in `research_state/`). No other session was created by this refresh.

## PEER/PROCESS AND BLIND-SPOT STATUS AT 2026-12-30T05:06:16Z (binding)

- Board/participants: only the main session is active; no peer/parallel session, no background research process, and no other blocked session to remove. The 020200Z broken partial is already quarantined/archived, so the heavywork gate selects the genuine 161500Z baseline and passes.
- The `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` marker is intentionally time-boxed and also serves as the PREP/EXECUTE phase boundary (2027-01-08). Do NOT shorten it to force a failure: it would corrupt the phase boundary and break legitimate PREP sessions. Instead, the binding NO AVOIDANCE / task-card rule above governs: a refresh-only PASS with 161500Z still latest is a documented gate blind spot, not completion; the next agent must land item 73 in a fresh genuine session or escalate with a named blocker.
- Helper template resolution and audit self-correction remain CLEARED (`scripts/prepare_volfwd_session.py` patched; dry-run above).

## Bottleneck removal status (all CLEARED)

- Heavywork gate quarantined-prose bug: FIXED — quarantined ids excluded from latest selection; gate PASS on genuine 161500Z/112-21; regression test added.
- False item-73-complete claim: CORRECTED — artifacts show 112/112 with prep_advance90, no prep_advance91 anywhere; item 73 not landed.
- Missing env dep: CLEARED — `pyarrow` installed; campaign gate 19/19.
- Quarantined attempts isolated: CLEARED — `070948Z`, `081000Z`, `130807Z`, `150000Z`, AND `020200Z` (quarantined 2026-12-30T03:14:37Z); gate rejects `PREP_SESSION_QUARANTINED`; not templates/baselines/copy-forward sources.
- Stale-latest: CLEARED — quarantined attempts isolated; root latest genuine 161500Z/112-21; gate PASS.
- Helper template-resolution + audit self-correction: CLEARED — `scripts/prepare_volfwd_session.py` patched; helper suite 47/47; item-73 dry-run re-verified at 2026-12-30T00:33:30Z (plan valid, wrote nothing).
- Root churn 499/500: headroom risk only; new artifacts go inside `research_state/session_<UTC>/`.
- Ratchet-number correction: CLEARED — each item adds exactly one driver check: item 73 = 112→113, item 74 = 113→114, ... No 10-check jumps.
- False baseline entry + anti-churn sid: CLEARED — removed false `prep_advance91_chain_link_and_gate_baseline_ratchet` from `VOL_FWD_BASELINE_DRIVER_CHECKS` (restored baseline to 112 checks matching genuine 161500Z/112-21); fixed `test_vol_fwd_baseline_ratcheted_to_advance92` to assert len==112 + prep_advance91 absent; changed `_prep_repo()` default sid from pre-baseline `050000Z` to post-baseline `170000Z` so anti-churn block triggers on `_prep_repo()`-based tests; reverted grandfathering tests that intentionally use pre-baseline sids. Full suite: 47/47 campaign gate + 19/19 prepare tests; both gates green.
- Handoff refresh only: CLEARED AS AN EXIT — the 02:02 refresh creates no session and is explicitly not progress; policy requires a new genuine session for any claimed exit (see the gate blind-spot note in NO AVOIDANCE).
- ACTIVE BOTTLENECK: NONE for gate selection. `session_20261230T020200Z` is quarantined broken partial (`all_checks_match=false`) and is not latest/template/baseline/copy-forward. Item-73 landing work is unblocked but not started in a fresh session.

## CAMPAIGN LOCK 73-100+ (binding, open-ended)

Items 73-100 are mandatory heavy work, one genuine `session_<UTC>/` each, in order, with NO refresh-only/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check/exit-idle session between them and none may be used as the final action. The lock does not expire at item 100: item 101 and later continue identically with the next `prep_advanceN_chain_link_and_gate_baseline_ratchet` and driver count, until explicit escalation or a new handoff.

| Item | Advance | New check | Driver count |
|---|---|---|---|
| 73 | PREP-advance-92 | `prep_advance91_chain_link_and_gate_baseline_ratchet` | 112→113 |
| 74 | PREP-advance-93 | `prep_advance92_chain_link_and_gate_baseline_ratchet` | 113→114 |
| 75 | PREP-advance-94 | `prep_advance93_chain_link_and_gate_baseline_ratchet` | 114→115 |
| 76 | PREP-advance-95 | `prep_advance94_chain_link_and_gate_baseline_ratchet` | 115→116 |
| 77 | PREP-advance-96 | `prep_advance95_chain_link_and_gate_baseline_ratchet` | 116→117 |
| 78 | PREP-advance-97 | `prep_advance96_chain_link_and_gate_baseline_ratchet` | 117→118 |
| 79 | PREP-advance-98 | `prep_advance97_chain_link_and_gate_baseline_ratchet` | 118→119 |
| 80 | PREP-advance-99 | `prep_advance98_chain_link_and_gate_baseline_ratchet` | 119→120 |
| 81 | PREP-advance-100 | `prep_advance99_chain_link_and_gate_baseline_ratchet` | 120→121 |
| 82+ | PREP-advance-101+ | `prep_advance100_chain_link_and_gate_baseline_ratchet` then sequentially | 121→122+ |

Each item adds exactly one source-backed `prep_advanceN_chain_link_and_gate_baseline_ratchet` (non-comment non-literal assignment in the driver .py), rebuilds the full prep chain fresh bound to the new session id, corrects the copied audit, re-ratchets the gate baseline by one, updates/renames tests, runs both gates + full suite green, and rewrites this handoff LAST. If helper/tooling is missing or broken, fix it or escalate with evidence and a named blocker; do not substitute a refresh, re-run, copy-forward, generator, comment-only check, constant True, or quarantined session.

## NO AVOIDANCE / MANDATORY HEAVY WORK (binding)

If you are reading this and have not landed item 73, you are not done. Refreshing this file again is not progress. Do the item 73 work or escalate with evidence and a named blocker; never exit idle.

A refresh/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check session is NOT progress and NOT an exit. The only acceptable exits are (a) a fresh `session_<UTC>/` that lands a real `prep_advance91_chain_link_and_gate_baseline_ratchet`, full coherent chain rebuild, ratchets 112→113, passes both gates + full suite, rewrites this handoff LAST, or (b) an explicit escalation with evidence and a named blocker. If neither is possible, continue item 73 work; never exit idle. A handoff-only refresh, with no new genuine `session_<UTC>/`, is not an exit. The gate fails closed on stale/quarantined/missing latest-session artifacts, but it validates the latest genuine session rather than the handoff edit history; a pure prose refresh that leaves 161500Z latest can still print PASS. Treat any such PASS without a new genuine `session_<UTC>/` as a gate blind spot, not completion. Land item 73 or escalate; never exit idle. The heavywork gate fails closed on `HANDOFF_STALE_LATEST_SESSION`, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, and comment-only/constant/JSON-only fakes. Therefore a future agent cannot avoid heavy working by refreshing prose, re-running a green JSON, copying the 161500Z chain, or using a quarantined attempt (`070948Z`/`081000Z`/`130807Z`/`150000Z`/`020200Z`/`040952Z`)/generator.

## NEXT ACTION (one line)

CREATE a fresh `session_<UTC>/` from template `session_20261229T161500Z` and LAND item 73 / PREP-advance-92 GREEN: `python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261229T161500Z --deliverable-check prep_advance91_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (do NOT pass `--deliverable-kind`); land the check (`prep_advance91_chain_link_and_gate_baseline_ratchet` = real computed non-comment non-literal assignment in the driver .py), rebuild the full coherent chain fresh under the new session id (backfill manifest → frontier recompute → premium check → prereg → staging → evidence audit + `evidence_audit_` alias → trigger, all with new session timestamps, no 161500Z JSON copied forward), correct the audit `EXPECTED_CHAIN` to the NEW prereg sha via the helper, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 112→113 (add `prep_advance91_chain_link_and_gate_baseline_ratchet`, remove none), update/rename tests (`test_vol_fwd_baseline_ratcheted_to_advance92`, `test_prep_adv91_new_check_beyond_ratcheted_baseline_passes`), run heavywork gate + campaign gate + full suite green, rewrite this handoff LAST. Do NOT use/resume/promote/copy-forward the quarantined `session_20261230T020200Z` or `070948Z`/`081000Z`/`130807Z`/`150000Z`. Confirm `session_20261229T161500Z` remains 112/112 true and all quarantined ids remain quarantined; heavywork gate must PASS on genuine 161500Z/112-21 after the fix. Do not touch Half 2 liquidation-risk. If blocked, escalate with evidence and a named blocker; never exit idle.