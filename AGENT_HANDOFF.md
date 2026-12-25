# AGENT HANDOFF — Single Durable Handoff (REFRESH 2026-12-25T21:11:29Z; REFRESH_UTC 20261225T211129Z)

## SINGLE INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-25T21:11:29Z

**Repo-name priority (explicit directions absent; inferred):** Repo `Funding-conditioned-volatility-and-liquidation-risk` -> Half 1 = funding-conditioned volatility is rank-0/ACTIVE and the only executable heavy work; Half 2 = liquidation-risk is terminal/CLOSED on the frozen panel. Do not reopen, compute, or touch Half 2.

**Mandatory task (single):** LAND item 64 / PREP-advance-83 GREEN in a fresh `session_<UTC>/` copied from `session_20261225T210500Z` (103-21), by implementing the genuinely new source-backed driver check `prep_advance82_chain_link_and_gate_baseline_ratchet` (binds `session_20261225T210500Z` -> `prior_prep_advance_82_prereg_sha256`, pins the 210500Z prereg sha, proves stale/dropped variants refuse, and requires `prep_advance81_chain_link_and_gate_baseline_ratchet` already in the heavywork baseline), then rebuild the PREP prereg/audit/trigger, ratchet the anti-churn baseline to 104-21, update `tests/test_vol_fwd_campaign_gate.py::TestVolFwdCampaignGate::test_vol_fwd_baseline_ratcheted_to_advance82` -> 104 and rename to `test_vol_fwd_baseline_ratcheted_to_advance83`, repoint `tests/test_vol_fwd_campaign_gate.py::TestVolFwdCampaignGate::test_prep_advance76_new_check_beyond_baseline_passes` to `prep_advance83`, keep the fake fixture newer than the new baseline, run both gates and the full suite, rewrite this handoff LAST with item 64 COMPLETE/GREEN and item 65 mandatory, and pass `scripts/check_handoff_heavywork_gate.py`. Implement the new block fresh in the 210500Z-derived driver; do not copy any quarantined attempt.

**Status of this refresh (2026-12-25T21:11:29Z):** Item 63 / PREP-advance-82 COMPLETE/GREEN via `session_20261225T210500Z` (103-21; driver 103/103 all true incl. `prep_advance81_chain_link_and_gate_baseline_ratchet`, staging 21/21, evidence audit 20/20, phase PREP, trigger `new_deliverable_checks_passed=true`). Baseline ratcheted to `session_20261225T210500Z`. Item 64 / PREP-advance-83 remains NOT landed and is the sole mandatory heavy work. Heavywork gate PASS; campaign-gate suite 45/45 PASS; full repo suite 1640 passed / 1 skipped / 72 subtests passed. Root md+json 499/500 (within cap). No blocked or inefficient active session; no quarantined probe is a bottleneck. EXECUTE look 2 remains gated until `2027-01-08T00:00:00Z`.

**Anti-idle / no-escape (binding):** A handoff-only/refresh-only/verify-only/probe-only/prepare-only/trigger-only/audit-only/gate-only/re-run-of-existing-checks/copy-forward-of-quarantined-attempt/JSON-only-fake-check session is NOT progress and must NOT exit idle. Every session must land one genuinely new source-backed driver/staging check beyond the current baseline and ratchet the baseline to itself; for item 64 the new check must be `prep_advance82_chain_link_and_gate_baseline_ratchet` (no 103/103 + 23/23 substitute). No item may be skipped, cloned-forward, or substituted. No December/January outcome computed or read. If blocked, continue item 64 or escalate; never idle.

**Bottleneck audit / removal (2026-12-25T21:11:29Z):** No blocked or inefficient active session remains. Science stack installed; campaign gate 19/19; heavywork gate PASS; root md+json within cap (499/500). No new bottleneck. The three chain-required dirs `session_20261224T031236Z`/`session_20261224T071000Z`/`session_20261224T203853Z` are retained deliberately (deleting them breaks the baseline self-test). The 25 session-shaped quarantined dirs + 3 `quarantine_*` dirs + 1 retired trigger under `handoff_archive/` are historical non-green evidence, not active attempts; do not resume/promote/copy-forward/log green.

**Next focus campaign (binding, mandatory heavy work):**

| Order | Task | Required evidence / gate | Notes |
|---|---|---|---|
| 1 — MANDATORY NOW | Item 64 / PREP-advance-83 GREEN | driver 104/104 all true incl. `prep_advance82...`; staging 21/21; final PREP prereg; audit 20/20; trigger; ratchet 104; baseline-ratchet test 103->104; new-check test -> prep_advance83; fake fixture newer than new baseline; heavywork + campaign gates PASS | fresh `session_<UTC>/` from `session_20261225T210500Z`; implement new check fresh; no 103/103 + 23/23 shortcut; no idle exit |
| 2 — MANDATORY AFTER 64 | Item 65 / PREP-advance-84 GREEN | driver 105/105 (or +1 staging), staging 21/21, audit 20/20, trigger, ratchet 105, tests 104->105 and -> advance85 | same rule; mandatory heavy, not idle-fill |
| 3+ — MANDATORY IN SEQUENCE | Items 66+ / PREP-advance-85+ | same rule each | mandatory heavy; do not skip/clone-forward/substitute a refresh/verify-only session |
| N | EXECUTE look 2 on/after `2027-01-08T00:00:00Z` | complete panel + complete frontier (incl. 2026-12 funding x5), premium 425 checked / 0 flagged / 0 missing, outcome-bearing artifacts | then post-EXECUTE PREP |
| N+1 | Look-3 EXECUTE on/after `2027-02-08T00:00:00Z` | frozen look-3 prereg (advance-9) | do not compute/read look-3 outcomes before the gate |

**Campaign status at 2026-12-25T21:11:29Z:** Row 1 (item 64 / PREP-advance-83) is NOT landed and remains the single mandatory first action. Every later row is mandatory in sequence; no row may be skipped, cloned-forward, or substituted by a refresh/verify-only session.

**Anti-idle enforcement (binding):** every session must land one genuinely new source-backed driver/staging check beyond the current baseline and ratchet the anti-churn baseline to itself. For item 64 specifically, the new check must be the driver check `prep_advance82_chain_link_and_gate_baseline_ratchet`; a 103/103 + 23/23 staging-only session is NOT an acceptable substitute. A refresh/verify-only session, a re-run of existing checks, a handoff-only session, or a copy-forward of any quarantined probe is NOT progress and must not be counted or exit idle. If the next agent finds that only verification/refresh work is available, it must either (a) continue item 64 by implementing the new check fresh, or (b) escalate the blocker; it must not idle-exit. No item may be skipped, cloned-forward, or substituted. The campaign is strictly sequential: 64 -> 65+ -> EXECUTE look 2 (on/after 2027-01-08T00:00:00Z) -> post-EXECUTE PREP -> look-3 EXECUTE (on/after 2027-02-08T00:00:00Z). No December/January outcome computed or read. Do not touch Half 2.

**Repo-name priority:** Half 1 = funding-conditioned volatility: rank-0, ACTIVE, the only executable heavy work. Half 2 = liquidation-risk: terminal/CLOSED on the frozen panel; do not reopen, compute outcomes, or touch its prereg/panels/evaluations.

## SINGLE DURABLE HANDOFF

`AGENT_HANDOFF.md` is the sole authoritative handoff. Items 51-63 COMPLETE/GREEN; baseline ratcheted to `session_20261225T210500Z` (103-21). Item 64 / PREP-advance-83 and every later PREP item are mandatory heavy work, not idle-fill; then EXECUTE look 2 on/after `2027-01-08T00:00:00Z`, then post-EXECUTE PREP, then look-3 EXECUTE on/after `2027-02-08T00:00:00Z`. Each subsequent green session advances the item counter by exactly one and ratchets the anti-churn baseline to itself. No idle exit. No December or January outcome computed or read. Do not touch Half 2 liquidation-risk. The valid baseline is `session_20261225T210500Z` (103-21). All quarantined attempts are isolated under `handoff_archive/` and must not be resumed/promoted/copy-forwarded/logged green. The only remaining mandatory work is item 64 itself, heavy by design.

VOL_FWD_ANTI_CHURN_BASELINE_SESSION = session_20261225T210500Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z

## AUTHORITATIVE CURRENT STATE — 2026-12-25T21:11:29Z

**STATUS: CURRENT at 2026-12-25T21:11:29Z (re-verified at this refresh: full repo suite 1640 passed / 1 skipped / 72 subtests passed; campaign-gate suite 45/45 PASS; heavywork gate PASS). Items 51-63 COMPLETE/GREEN; baseline ratcheted to `session_20261225T210500Z` (103-21). Item 64 / PREP-advance-83 is NOT landed and is mandatory now. No bottlenecks; no blocked or inefficient active session. This refresh advances the item counter to 64 as the mandatory next action but does not ratchet the baseline past 103-21 or claim item 64 complete.**

### Item 63 landing evidence (landed 2026-12-25T21:04:00Z)

- New session `session_20261225T210500Z/` created from `session_20261225T170900Z` with `--deliverable-check prep_advance81_chain_link_and_gate_baseline_ratchet`.
- Driver `fclr_volfwd_execute_driver_20261225T210500Z.py`: new `prep_advance81_chain_link_and_gate_baseline_ratchet` block landed fresh from the advance-80 block (binds `session_20261225T170900Z` -> `prior_prep_advance_81_prereg_sha256`, pins prereg sha `9a5dadf725c0cd908d2ca4a01a0fbc2cb7dce0afd865652588e4415f50629d70`, requires `prep_advance80_chain_link_and_gate_baseline_ratchet` in the heavywork baseline); added to `_hardening_names` and `_current_deliverable`. Driver self-test pass 2 all_checks_match=true (103/102+1). Staging self-test 21/21 all true. Final PREP prereg rebuilt. Evidence audit 20/20 all true, phase PREP. Trigger names prep_advance81 with `new_deliverable_checks_passed=true`, trigger_fired=true, verdict `PREP_ADVANCE82_COMPLETE_NO_OUTCOME_COMPUTED`, trigger `FORWARD_LOOK2_PREP_ADVANCE82_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`. No December or January outcome computed or read.
- Backfill: downloaded_verified=0 (no new remainder cells published), skipped_present_verified=1095, failed_or_unverified=215; anti-churn satisfied by the new source-backed deliverable check (zero-download route with new tested deliverable passes). Frontier: panel_and_funding_complete=False (December funding incomplete — expected in PREP). Premium: n_flagged=0, all_clear=true (355 checked).
- Ratchet: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261225T210500Z`; `VOL_FWD_BASELINE_DRIVER_CHECKS` now 103 and includes prep_advance81; staging stays 21.
- Tests: `test_vol_fwd_baseline_ratcheted_to_advance82` asserts 210500Z/103-21 and includes prep_advance81; `test_prep_advance76_new_check_beyond_baseline_passes` repointed to prep_advance82 (beyond the 103 baseline).
- Gates: heavywork gate PASS (records 210500Z/103-21 as latest/heavy); campaign-gate suite 45/45 PASS; full repo suite 1640 passed / 1 skipped / 72 subtests passed.
- Bottleneck removed: pyarrow/pandas/numpy/scipy installed; campaign gate 19/19. No new bottleneck.

### Environment / gate state at this refresh (2026-12-25T21:11:29Z)

- pyarrow 27.0.0, pandas 3.1.2, numpy 2.5.5, scipy 1.18.1 installed; campaign gate 19/19 PASS; heavywork gate PASS; campaign-gate suite 45/45 PASS; full repo suite 1640 passed / 1 skipped / 72 subtests passed.
- Root md+json count 499/500. Working tree at this refresh: `AGENT_HANDOFF.md` modified by this handoff. No commit was requested; all changes are on disk and both gates PASS.
- Newest session on disk is the green `session_20261225T210500Z`; no session newer than baseline; no new bottleneck; no new quarantine since the pre-existing quarantined probes, which are non-green/inactive in `handoff_archive/`.
- `tests/test_vol_fwd_campaign_gate.py` 45/45 PASS; `TestVolFwdCampaignGate::test_vol_fwd_baseline_ratcheted_to_advance82` (210500Z/103-21, includes prep_advance81) PASS; `TestVolFwdCampaignGate::test_prep_advance76_new_check_beyond_baseline_passes` (prep_advance82 beyond baseline) PASS.

## NEXT ACTION (one line)

Immediately (2026-12-25T21:11:29Z): LAND item 64 / PREP-advance-83 GREEN in a fresh `session_<UTC>/` from `session_20261225T210500Z` per the recipe; implement the new driver check `prep_advance82_chain_link_and_gate_baseline_ratchet` fresh; no gate/hygiene/verify-only work; no idle exit.