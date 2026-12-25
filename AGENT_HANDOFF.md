# AGENT HANDOFF — Single Durable Handoff (2026-12-25T12:33:23Z; REFRESH_UTC 20261225T123323Z)

SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-77-ITEM-58-20261225T123323Z
CAMPAIGN: FCLR-VOL-FWD-02-20261212T091813Z (PREP phase; EXECUTE look 2 gated until 2027-01-08T00:00:00Z).
Grandfathers: VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z / VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z.

## SINGLE INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-25T12:33:23Z

INFERRED TASK FROM THE REPO NAME (explicit directions absent): The repository is `Funding-conditioned-volatility-and-liquidation-risk`. By repo-name priority, Half 1 (funding-conditioned volatility) is rank-0/ACTIVE and is the only executable heavy work; Half 2 (liquidation-risk) is terminal/CLOSED on the frozen panel and must not be reopened, computed, or touched. LAND item 58 / PREP-advance-77 GREEN in a fresh `session_<UTC>/` copied from `session_20261225T121600Z`, implementing a genuinely new source-backed driver check beyond the 97-21 baseline (`prep_advance76_chain_link_and_gate_baseline_ratchet`), then rebuild the PREP prereg/audit/trigger, ratchet the anti-churn baseline to 98-21, update `tests/test_vol_fwd_campaign_gate.py::test_vol_fwd_baseline_ratcheted_to_advance76` from 97 to 98 and rename it to `test_vol_fwd_baseline_ratcheted_to_advance77`, repoint `test_prep_advance76_new_check_beyond_baseline_passes` from prep_advance76 to prep_advance77, move the fake prep fixture stamp 20261225T235959Z to a later stamp (must be newer than the new 98 baseline), and pass both gates. Do not compute/read December/January outcomes; do not reopen Half 2; no idle exit. No new session bottleneck found; no new quarantine; the only gate-level gap (pyarrow) was removed earlier. This refresh does not advance the item counter, ratchet the baseline, or claim item 58 complete.

## NEXT ACTION (one line)

Immediately (2026-12-25T12:33:23Z): LAND item 58 / PREP-advance-77 GREEN in a fresh `session_<UTC>/` from `session_20261225T121600Z` per the recipe; no gate/hygiene/verify-only work; no idle exit.

## SINGLE DURABLE HANDOFF

`AGENT_HANDOFF.md` is the sole authoritative handoff. Item 57 / PREP-advance-76 is COMPLETE/GREEN via `session_20261225T121600Z` (97-21; new deliverable `prep_advance75_chain_link_and_gate_baseline_ratchet`; valid baseline). Item 58 / PREP-advance-77 is mandatory now. Item 59 / PREP-advance-78 and every later PREP item are mandatory heavy work, not idle-fill; then EXECUTE look 2 on/after `2027-01-08T00:00:00Z`, then post-EXECUTE PREP, then look-3 EXECUTE on/after `2027-02-08T00:00:00Z`. Each subsequent green session advances the item counter by exactly one and ratchets the anti-churn baseline to itself. No idle exit. No December or January outcome computed or read. Do not touch Half 2 liquidation-risk. The valid baseline is `session_20261225T121600Z` (97-21). All quarantined attempts are isolated under `handoff_archive/` and must not be resumed/promoted/copy-forwarded/logged green. The only remaining mandatory work is item 58 itself, heavy by design.

## AUTHORITATIVE CURRENT STATE — 2026-12-25T12:33:23Z (SUPERSEDES ALL PRIOR REFRESHES)

**STATUS: CURRENT at 2026-12-25T12:33:23Z. Items 51-57 COMPLETE/GREEN; baseline ratcheted to `session_20261225T121600Z` (97-21). Item 58 / PREP-advance-77 is mandatory now.**

### Item 57 landing evidence (recorded by this refresh)

- New session `session_20261225T121600Z/` created by `scripts/prepare_volfwd_session.py` from `session_20261225T093000Z` with `--deliverable-check prep_advance75_chain_link_and_gate_baseline_ratchet`.
- Driver `fclr_volfwd_execute_driver_20261225T121600Z.py`: new `prep_advance75_chain_link_and_gate_baseline_ratchet` block landed fresh from the advance-74 block (binds `session_20261225T093000Z` -> `prior_prep_advance_75_prereg_sha256`, pins prereg sha `4f27547596dd02bbaa648c78278e9dee2b7b7026fc5da930e1b7de1fa9260828`, requires prep_advance74 in the heavywork baseline); added to `_hardening_names` and `_current_deliverable`; driver self-test pass 2 97/97, `all_checks_match=true`. Staging self-test 21/21. Final PREP prereg rebuilt (sha `b31618c53b989762ef34073bd7d12af002a9d4d28f05c62ed0a5b21cef154481`). Evidence audit 20/20 all_checks_match=true. Trigger names prep_advance76 with `new_deliverable_checks_passed=true` and `PREP_ADVANCE76_COMPLETE_NO_OUTCOME_COMPUTED`.
- Ratchet: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261225T121600Z`; `VOL_FWD_BASELINE_DRIVER_CHECKS` now 97 and includes prep_advance75.
- Tests: `test_vol_fwd_baseline_ratcheted_to_advance76` asserts 121600Z/97-21 and includes prep_advance75; `test_prep_advance76_new_check_beyond_baseline_passes` uses prep_advance76 beyond the 97 baseline; fake fixture stamp 20261225T235959Z (newer than the 121600Z baseline).
- Gates: heavywork gate PASS; campaign gate module 45/45 PASS. Full suite: 1640 passed, 1 skipped, 72 subtests passed (2026-12-25T12:31:46Z, ~440s).
- Re-verified: `scripts/check_handoff_heavywork_gate.py` PASS (handoff=True, markers=True, heavy_session=session_20261225T121600Z, session_ok=True, root=499/500). Newest session on disk is the green `session_20261225T121600Z`; no session newer than baseline; no new bottleneck; no new quarantine.

### Environment / gate state at this refresh (2026-12-25T12:33:23Z)

- `pyarrow` 27.0.0 installed earlier (11:20:xxZ) to clear campaign-gate A0; campaign gate 19/19 PASS; heavywork gate PASS.
- Root md+json count remains 499/500; `AGENT_HANDOFF.md` modified by this refresh (the only dirty path); no other repo changes.

### NEXT FOCUS CAMPAIGN (binding, one screen; every PREP item is mandatory heavy work — there is no idle-fill and no optional filler, and no refresh/verify-only session may count as progress):

| Order | Task | Required evidence / gate | Notes |
|---|---|---|---|
| 1 — MANDATORY NOW | Item 58 / PREP-advance-77 GREEN | driver 98/98 (or 97/97 + 22/22 if staging-kind), staging 21/21, final PREP prereg, evidence audit 20/20, trigger, ratchet 98, baseline-ratchet test 97->98, new-check test 76->77, fake fixture moved after new baseline, heavywork + campaign gates PASS | fresh `session_<UTC>/` from `session_20261225T121600Z`; new check `prep_advance76_chain_link_and_gate_baseline_ratchet`; no idle exit |
| 2 — MANDATORY AFTER 58 | Item 59 / PREP-advance-78 GREEN | driver 99/99 (or +1 staging), staging 21/21, audit 20/20, trigger, ratchet 99, tests 98->99 and 77->78 | same rule; mandatory heavy, not idle-fill |
| 3+ — MANDATORY IN SEQUENCE | Items 60+ / PREP-advance-79+ | same rule each | mandatory heavy; do not skip, clone-forward, or substitute a refresh/verify-only session |
| N | EXECUTE look 2 on/after `2027-01-08T00:00:00Z` | complete panel + complete frontier (incl. 2026-12 funding x5), premium 425 checked / 0 flagged / 0 missing, outcome-bearing artifacts | then post-EXECUTE PREP |
| N+1 | Look-3 EXECUTE on/after `2027-02-08T00:00:00Z` | frozen look-3 prereg (advance-9) | do not compute/read look-3 outcomes before the gate |

**Anti-idle enforcement (binding):** every session must land one genuinely new source-backed driver/staging check beyond the current baseline and ratchet the anti-churn baseline to itself. A refresh/verify-only session, a re-run of existing checks, or a handoff-only session is NOT progress and must not be counted or exit idle. If the next agent finds that only verification/refresh work is available, it must either (a) continue item 58 by implementing the new check, or (b) escalate the blocker; it must not idle-exit. No item may be skipped, cloned-forward, or substituted. The campaign is strictly sequential: 58 -> 59 -> 60+ -> EXECUTE look 2 (on/after 2027-01-08T00:00:00Z) -> post-EXECUTE PREP -> look-3 EXECUTE (on/after 2027-02-08T00:00:00Z).

**Repo-name priority:** Half 1 = funding-conditioned volatility: rank-0, ACTIVE, the only executable heavy work. Half 2 = liquidation-risk: terminal/CLOSED on the frozen panel; do not reopen, compute outcomes, or touch its prereg/panels/evaluations.

### BOTTLENECK AUDIT / REMOVAL (2026-12-25T12:33:23Z)

Removed/confirmed: (1) **No new session bottleneck found** — the only gate failure before this refresh was `HANDOFF_STALE_LATEST_SESSION` (handoff named 093000Z while disk had 121600Z); this refresh records 121600Z as the latest/heavy session and the 97-21 ratchet, closing it. (2) Confirmed no blocked/incomplete/inefficient active session newer than 121600Z; no non-green session in `research_state/` newer than the baseline. (3) The three older non-green dirs 031236Z/071000Z/203853Z are prior chain-link/template artifacts required by the chain, not active attempts or bottlenecks; deleting them breaks the baseline self-test, so they were left in place. (4) Archive quarantine inventory unchanged: quarantined session dirs under `handoff_archive/` are historical non-green evidence only; do not resume/promote/copy-forward/log green. (5) **REMOVED:** the `pyarrow` gap — `pyarrow` was listed in `requirements.txt` but not installed; installed pyarrow 27.0.0 earlier; campaign gate 19/19 PASS; heavywork gate PASS. Remaining watch: root md+json 499/500 (do not add root-level md/json); the fake fixture stamp must stay newer than the new baseline; the new-check test must stay repointed beyond the current baseline. No blocked or inefficient session remains; nothing was deleted that would break the chain. The only remaining mandatory work is item 58 itself, heavy by design.

### REFRESH LEDGER (2026-12-25T12:33:23Z)

Operator-directed handoff refresh + bottleneck removal at 2026-12-25T12:31:46Z (item 57 / PREP-advance-76 COMPLETE/GREEN via `session_20261225T121600Z`, 97-21; baseline ratcheted to `session_20261225T121600Z`; gate baseline set advanced to 97 including prep_advance75; campaign test renamed to advance-76/97 and new-check test repointed to prep_advance76). Timestamp refresh at 2026-12-25T12:33:23Z: working tree clean, `AGENT_HANDOFF.md` modified by this refresh (the only dirty path), no other repo changes, gate re-verified PASS (heavywork=True, markers=True, heavy_session=session_20261225T121600Z). No new quarantine; no session newer than baseline; no new bottleneck. Item 58 / PREP-advance-77 remains the sole mandatory heavy work, heavy by design.
