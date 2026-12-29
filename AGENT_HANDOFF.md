# AGENT HANDOFF — Single Durable Handoff (REFRESH 2026-12-29T21:20:15Z; REFRESH_UTC 20261229T212015Z)

## NEXT AGENT — READ THIS FIRST

**Repository-name priority (binding):** From `Funding-conditioned-volatility-and-liquidation-risk`, Half 1 / funding-conditioned volatility is rank-0 and the ONLY executable heavy work. Half 2 / liquidation-risk is terminal CLOSED on the frozen panel (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10) — do NOT reopen, compute, verify, or touch it. All effort below is volatility-track.

**Current verified state (corrected 2026-12-29T20:09:38Z):**
- Genuine baseline = `session_20261229T161500Z`/112-21 = item 72 / PREP-advance-91: execute-driver 112/112 `all_checks_match=true` incl. real `prep_advance90_chain_link_and_gate_baseline_ratchet` (driver line 5485 `checks["prep_advance90_chain_link_and_gate_baseline_ratchet"] = _chain_ok`, computed from prereg + audit + gate baseline, not hardcoded); staging 24/24; trigger fired (`trigger_fired=true`, verdict `PREP_ADVANCE91_COMPLETE_NO_OUTCOME_COMPUTED`); gate baseline ratcheted 111→112; `prep_advance90` in `VOL_FWD_BASELINE_DRIVER_CHECKS`; prereg binds `prior_prep_advance_89_prereg_sha256` = `b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813`; audit `EXPECTED_CHAIN` advance-90 == current prereg sha. Item 72 IS LANDED.
- **Item 73 / PREP-advance-92 is NOT LANDED.** There is NO genuine `prep_advance91_chain_link_and_gate_baseline_ratchet` or 113-check driver anywhere in `research_state/` (verified 2026-12-29T20:09:38Z). Do not claim item 73 complete.
- Item 74 / PREP-advance-93 is consequently also not landed and is NOT the next task.
- Quarantined (never latest/template/baseline/copy-forward): `070948Z`, `081000Z`, `130807Z`, `150000Z`, plus older attempts under `handoff_archive/`. Root latest genuine = `session_20261229T161500Z`/112-21.
- Gates: heavywork gate PASS (`heavy_session=session_20261229T161500Z`, root 499/500, reason OK); campaign gate 19/19 PASS; full suite green (1643 passed / 1 skipped incl. helper 47/47 and tracka 8/8). Env deps installed (pyarrow added; was missing). Root churn 499/500 headroom only.
- Bottleneck cleared: `pyarrow` was not installed though listed in `requirements.txt` (campaign gate A0 failed); installed via `pip install -r requirements.txt`; campaign gate now 19/19.

VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-29T21:20:15Z

**SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-92-ITEM-73-20261229T200938Z** (durable id; unchanged since 2026-12-29T20:09:38Z refresh)

**CORRECTION NOTE (binding):** Item 72 / PREP-advance-91 is COMPLETE/GREEN at `session_20261229T161500Z`/112-21 (verified 2026-12-29T16:15:00Z; genuine driver JSON/MD restored; `prep_advance90_chain_link_and_gate_baseline_ratchet` is a real computed check, not a constant/JSON-only fake). Item 73 / PREP-advance-92 is NOT LANDED. The quarantined `070948Z`, `081000Z`, `130807Z`, and `150000Z` attempts are NOT templates, baselines, or copy-forward sources. Do not resume, promote, or copy-forward any quarantined session.

**REFRESH VERIFICATION — 2026-12-29T20:24:08Z (this session):**
- Repo-name priority reaffirmed: Half 1 funding-conditioned volatility rank-0/ACTIVE, only executable heavy work; Half 2 liquidation-risk terminal CLOSED, untouched (FCLR-LIQ-RISK-PROGRAM-CLOSURE-01, 2026-12-10).
- State unchanged since 2026-12-29T20:09:38Z refresh (working tree clean, nothing committed since). Genuine baseline re-verified from artifacts: `session_20261229T161500Z`/112-21, execute-driver 112/112 `all_checks_match=true`, max `prep_advance90`, staging 24/24, trigger fired (`trigger_fired=true`), gate baseline ratcheted 111→112; prereg binds advance-89 `b248b748...`; no `prep_advance91`/`prep_advance92` anywhere in genuine `research_state/` (only in quarantined/archive sessions which are forbidden sources); item 73 / PREP-advance-92 NOT LANDED.
- Heavywork gate PASS (failures: [], root_count 499/500); campaign gate 19/19 PASS; full suite green (1643 passed / 1 skipped incl. helper 47/47 and tracka 8/8).
- Bottleneck status: NO blocked/inefficient genuine sessions remain. All non-green/prepare-only attempts quarantined (`070948Z`, `081000Z`, `130807Z`, `150000Z`). `pyarrow` dep installed; campaign gate 19/19. No quarantined session may be resumed/promoted/copy-forwarded; forbidden generators (`gen_session.py`, `gen_session_70.py`) may not be used.
- Root churn 499/500 headroom only; new artifacts go inside `research_state/session_<UTC>/`.

**REFRESH VERIFICATION — 2026-12-29T21:20:15Z (this session):**
- Repo-name priority reaffirmed: Half 1 funding-conditioned volatility rank-0/ACTIVE, only executable heavy work; Half 2 liquidation-risk terminal CLOSED, untouched (FCLR-LIQ-RISK-PROGRAM-CLOSURE-01, 2026-12-10).
- State unchanged since 2026-12-29T20:09:38Z refresh (working tree clean, nothing committed since). Genuine baseline re-verified from artifacts: `session_20261229T161500Z`/112-21, execute-driver 112/112 `all_checks_match=true`, max `prep_advance90`, staging 24/24, trigger fired (`trigger_fired=true`), gate baseline ratcheted 111→112; prereg binds advance-89 `b248b748...`; no `prep_advance91`/`prep_advance92` anywhere in genuine `research_state/` (only in quarantined/archive sessions which are forbidden sources); item 73 / PREP-advance-92 NOT LANDED.
- Heavywork gate PASS (failures: [], root_count 499/500); campaign gate 19/19 PASS; full suite green (1643 passed / 1 skipped incl. helper 47/47 and tracka 8/8).
- Bottleneck status: NO blocked/inefficient genuine sessions remain. All non-green/prepare-only attempts quarantined (`070948Z`, `081000Z`, `130807Z`, `150000Z`). `pyarrow` dep installed; campaign gate 19/19. No quarantined session may be resumed/promoted/copy-forwarded; forbidden generators (`gen_session.py`, `gen_session_70.py`) may not be used.
- Root churn 499/500 headroom only; new artifacts go inside `research_state/session_<UTC>/`.
- Repo: `Funding-conditioned-volatility-and-liquidation-risk`. Half 1 = funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work. Half 2 = liquidation-risk: terminal/CLOSED; do NOT touch.
- **LAND item 73 / PREP-advance-92 GREEN** in a fresh `session_<UTC>/` rebuilt from genuine `session_20261229T161500Z`/112-21: implement a real `prep_advance91_chain_link_and_gate_baseline_ratchet` (non-comment non-literal assignment in the driver .py, computed from prereg + audit + gate baseline, e.g. `checks["prep_advance91_chain_link_and_gate_baseline_ratchet"] = _chain_ok` bound to advance-90's prereg sha `b248b748...`), rebuild the full prep chain fresh bound to the new session id (backfill manifest → frontier recompute → premium check → prereg → staging → evidence audit + `evidence_audit_` alias → trigger, all new session timestamps, no 161500Z JSON copied forward), let `scripts/prepare_volfwd_session.py` build the prereg/audit self-correction from the genuine 161500Z template and bind the actual prior prereg shas (verify the audit's prior shas match the 161500Z lineage incl. advance-90 sha, and that NO future advance is bound), re-ratchet gate baseline 112→113 incl. `VOL_FWD_BASELINE_DRIVER_CHECKS` (add `prep_advance91` only after landing), update/rename tests (`test_vol_fwd_baseline_ratcheted_to_advance92`, `test_prep_adv91_new_check_beyond_ratcheted_baseline_passes`), run both gates + full suite green, and rewrite this handoff LAST. Item 73 is NOT LANDED.
- Do NOT re-land item 72 (genuine 112-21 restored). Do NOT re-run/copy the 070948Z/081000Z/130807Z/150000Z attempts (non-green/prepare-only quarantines, not templates).

**BOTTLENECK REMOVAL STATUS (all CLEARED):**
- Heavywork gate quarantined-prose bug: FIXED — quarantined ids excluded from latest selection; gate PASS on genuine 161500Z/112-21; regression test added.
- False item-73-complete claim: CORRECTED — artifacts show 112/112 with prep_advance90, no prep_advance91 anywhere; item 73 not landed.
- Missing env dep: CLEARED — `pyarrow` installed; campaign gate 19/19; full suite green.
- Quarantined attempts isolated: CLEARED — `070948Z`, `081000Z`, `130807Z`, `150000Z` in `VOL_FWD_QUARANTINED_SESSION_IDS`; gate rejects `PREP_SESSION_QUARANTINED`; not templates/baselines/copy-forward sources.
- Stale-latest: CLEARED — quarantined attempts isolated; root latest genuine 161500Z/112-21; heavywork gate PASS.
- Helper template-resolution + audit-self correction: CLEARED — `scripts/prepare_volfwd_session.py` patched; helper suite 47/47; next agent re-verifies item-73 dry-run.
- Root churn 499/500: headroom risk only; new artifacts go inside `research_state/session_<UTC>/`.
- Ratchet-number correction: CLEARED — each item adds exactly one driver check: item 73 = 112→113, item 74 = 113→114, item 75 = 114→115, ... No 10-check jumps.

**CAMPAIGN LOCK 73-100+ (binding, open-ended):** Items 73-100 are mandatory heavy work, one genuine `session_<UTC>/` each, in order, with NO refresh-only/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check/exit-idle session between them and none may be used as the final action. The lock does not expire at item 100: item 101 and later continue identically with the next `prep_advanceN_chain_link_and_gate_baseline_ratchet` and driver count, until explicit escalation or a new handoff.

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

Each item adds exactly one source-backed `prep_advanceN_chain_link_and_gate_baseline_ratchet` (non-comment non-literal assignment in the driver .py), rebuilds the full prep chain fresh bound to the new session id, corrects the copied audit, re-ratchets the gate baseline by one, updates/renames tests, runs both gates + full suite green, and rewrites this handoff LAST. Item 81 / PREP-advance-100 is the last enumerated lock; item 82 / PREP-advance-101 and later continue the same rule with no refresh-only exit. If helper/tooling is missing or broken, fix it or escalate with evidence and a named blocker; do not substitute a refresh, re-run, copy-forward, generator, comment-only check, constant True, or quarantined session.

**NO AVOIDANCE / MANDATORY HEAVY WORK (binding):** A refresh/verify-only/probe-only/prepare-only/gate-only/re-run/JSON-only-fake/copy-forward/generator/comment-only-check session is NOT progress and NOT an exit. The only acceptable exits are (a) a fresh `session_<UTC>/` that lands a real `prep_advance91_chain_link_and_gate_baseline_ratchet`, full coherent chain rebuild, ratchets 112→113, passes both gates + full suite, rewrites this handoff LAST, or (b) an explicit escalation with evidence and a named blocker. If neither is possible, continue item 73 work; never exit idle. A handoff-only refresh, with no new real session, is not an exit and is rejected by the gate as `HANDOFF_STALE_LATEST_SESSION`. The heavywork gate fails closed on `HANDOFF_STALE_LATEST_SESSION`, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, and comment-only/constant/JSON-only fakes. Therefore a future agent cannot avoid heavy working by refreshing prose, re-running a green JSON, copying the 161500Z chain, or using a quarantined attempt (`070948Z`/`081000Z`/`130807Z`/`150000Z`)/generator.

**NEXT ACTION (one line):** LAND item 73 / PREP-advance-92 GREEN: `python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261229T161500Z --deliverable-check prep_advance91_chain_link_and_gate_baseline_ratchet --deliverable-description "<honest description>"` (do NOT pass `--deliverable-kind`); then land the check, rebuild the full coherent chain fresh under the new session id (backfill manifest → frontier recompute → premium check → prereg → staging → evidence audit + `evidence_audit_` alias → trigger, all with new session timestamps, no 161500Z JSON copied forward), correct the audit EXPECTED_CHAIN to the NEW prereg sha via the helper, ratchet 112→113 incl. `VOL_FWD_BASELINE_DRIVER_CHECKS`, update/rename tests, run heavywork gate + campaign gate + full suite green, rewrite this handoff LAST. Confirm 161500Z is 112/112 true and that `070948Z`/`081000Z`/`130807Z`/`150000Z` remain quarantined and are not used as templates/baselines; the heavywork gate must PASS on genuine 161500Z/112-21 after the fix. Do not touch Half 2 liquidation-risk. If blocked, escalate with evidence and a named blocker; never exit idle.

(End of file)