# INITIAL TASK MESSAGE — 2026-12-30T17:19:20Z (VOL-FWD-02 / item 73)

## SINGLE DURABLE HANDOFF (source of truth)
AGENT_HANDOFF.md (REFRESH 2026-12-30T12:22:12Z). Ignore handoff_archive and every other handoff copy.

## REPOSITORY-NAME PRIORITY (binding)
Repo = `Funding-conditioned-volatility-and-liquidation-risk` → Rank 0 = Half 1 — funding-conditioned volatility, campaign `FCLR-VOL-FWD-02-20261212T091813Z` (volatility-track only). Half 2 — liquidation-risk is terminal CLOSED (`FCLR-LIQ-RISK-PROGRAM-CLOSURE-01`, 2026-12-10): do NOT reopen, compute, verify, or touch it. All effort is volatility-track only.

## CURRENT ITEM: 73 / PREP-advance-92 — NOT LANDED
Current genuine baseline = `session_20261229T161500Z` / 112-21 (item 72 / PREP-advance-91 LANDED). Gate baseline set = exactly those 112 checks (no 91/92). The false 113/91/103500Z entries were corrected. Quarantined sessions (070948Z, 081000Z, 130807Z, 150000Z, 020200Z, 040952Z, 052000Z, 061500Z, 103500Z, plus older archive attempts) are NOT workstreams — never resume, promote, template, or copy-forward them.

## MANDATORY NEXT HEAVY TASK
Land item 73 / PREP-advance-92 in a fresh `session_<UTC>/` templated from genuine `session_20261229T161500Z` / 112-21 via `scripts/prepare_volfwd_session.py` (no copy-forward of quarantined sessions). Add exactly one real check `prep_advance91_chain_link_and_gate_baseline_ratchet`, rebuild the full coherent chain fresh (backfill manifest → frontier recompute → premium check → prereg → staging → evidence audit + `evidence_audit_` alias → trigger, all new session timestamps, no 161500Z JSON copied forward), correct `EXPECTED_CHAIN` to the NEW prereg sha via the helper, ratchet `VOL_FWD_BASELINE_DRIVER_CHECKS` 112→113, pass both gates + full suite, and rewrite AGENT_HANDOFF.md LAST.

## ACCEPTANCE
- Fresh `session_<UTC>/` from template `session_20261229T161500Z` (no quarantined copy-forward).
- `prep_advance91_chain_link_and_gate_baseline_ratchet` is a real computed, non-comment, non-literal-assignment check in the new driver `.py`.
- Full coherent chain rebuilt fresh under the new session id; no 161500Z JSON copied forward.
- `EXPECTED_CHAIN` corrected to NEW prereg sha via helper; driver computes check from prereg + audit + gate baseline (not hardcoded).
- `VOL_FWD_BASELINE_DRIVER_CHECKS` ratcheted 112→113 (add `prep_advance91_...`, remove none); `session_20261229T161500Z` remains 112/112 true; tests renamed/updated (`test_vol_fwd_baseline_ratcheted_to_advance92`, `test_prep_adv91_new_check_beyond_ratcheted_baseline_passes`).
- `python3 scripts/check_handoff_heavywork_gate.py` PASS on the new genuine session (and still PASS on 161500Z/112-21 after any quarantine).
- `python3 scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
- Full pytest suite GREEN (record exact passed/skipped/subtests/0 failures).
- AGENT_HANDOFF.md rewritten LAST with new timestamp, new TASK_ID, new session id, item 74 queued.

## FORBIDDEN AS PROGRESS/EXIT
Refresh-only, verify-only, probe-only, prepare-only, gate-only, re-run, JSON-only fake, copy-forward, generator, comment-only check, constant `True`, quarantined session, idle exit. A handoff-only refresh is NOT an exit. Only (a) a fresh genuine session landing the check, or (b) explicit escalation with evidence + named blocker.

## MACHINE ENFORCEMENT
`scripts/check_handoff_heavywork_gate.py` fails closed on stale/quarantined/missing latest, `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`, `PREP_BASELINE_CHECKS_MISSING`, unbacked new-check names, comment-only/constant/JSON-only fakes, quarantined sessions. `scripts/fclr_campaign_gate.py --arm all` must stay 19/19. A handoff-only refresh printing PASS before 2027-01-08 grandfather expiry is a blind spot, not completion — do not exit idle.

## ITEM 74 QUEUE (NOT NEXT)
Item 74 / PREP-advance-93 queued immediately after item 73 lands. Not the current task.
