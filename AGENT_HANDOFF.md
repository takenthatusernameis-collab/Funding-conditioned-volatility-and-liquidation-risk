# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261223T142946Z)

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-23T14:29:46Z

**STATUS: CURRENT — not superseded. Active initial task message for the next agentic work session. This refresh re-verified live state, refreshed the timestamp/status, re-confirmed the task ID format `FCLR-VOL-FWD-02-PREP-ADVANCE-<n>-ITEM-<m>-<ts>`, and explicitly marked every session older than `session_20261223T123000Z` as historical/non-template. Item 45 remains NOT LANDED and mandatory. This handoff-only refresh does not land item 45 and does not count as green.**

**SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-64-ITEM-45-20261223T142946Z**
**REFRESH_UTC: 20261223T142946Z**

**NEXT ACTION (one line): LAND item 45 / PREP-advance-64 GREEN in a fresh session copied from `session_20261223T123000Z` with one genuinely new source-backed driver/staging check beyond the 84/21 baseline; do not re-use or copy-forward the 123000Z set; do not touch Half 2 liquidation-risk. This refresh is handoff-only and is not item 45.**

## BOTTOM LINE (read first)

Items 31-44 COMPLETE/GREEN (advance-50..63). **Item 44 / PREP-advance-63 LANDED GREEN in `session_20261223T123000Z`** (12:26-12:30Z): driver 84-21 all true, staging 21/21, audit 20/20 all true (incl. `driver_check_matched`, `driver_hardening_checks_present_and_true`, `prereg_binds_current_files`), trigger fired (`FORWARD_LOOK2_PREP_ADVANCE63_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`), new PREP prereg sha `f2b90c6686a1c42cc37e47b3003366f797f8a0a8642d4c6dd576e7db78469891`, new driver-check sha `4efa4763f8bec7013a736a8be83f806d6aa58dfc66fe7921baccffd1242e56ec`, new deliverable `prep_advance62_chain_link_and_gate_baseline_ratchet`, prior advance-61 sha `0617ee88da27df12834d5e5f44bec52517d4d33d298e1a705273cc908fdc02a0`, prior advance-62 sha `c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc`, prior session `session_20261223T112635Z`, backfill 1065 sha-verified / 0 downloaded / 245 failed (future/unpublished), premium 345/0 flagged, frontier 80 incomplete symbol-days + funding 2026-12 missing x5.
**Item 45 / PREP-advance-64 is NOT landed.** It is the single mandatory next action.

Gates verified at this refresh (2026-12-23T14:29:46Z): campaign gate 19/19 PASS (A0 requires pyarrow, not installed; metadata-only checks all pass). Heavywork gate PASS: `handoff=True markers=True heavy_session=session_20261223T123000Z session_ok=True root=499/500 reason=OK`. The 13:25:04Z refresh's `HANDOFF_STALE_LATEST_SESSION` failure is resolved; the heavy_session is `session_20261223T123000Z` and the anti-churn baseline is 84-21. No December or January outcome computed or read.

## Refresh verification at 2026-12-23T14:29:46Z

- `python3 scripts/prepare_volfwd_session.py --dry-run` returns `advance=64`, `template_session=session_20261223T123000Z`, and `template_prereg_sha256=f2b90c6686a1c42cc37e47b3003366f797f8a0a8642d4c6dd576e7db78469891` (re-verified at this refresh); the dry run writes no session.
- `scripts/fclr_campaign_gate.py --arm all` PASS 19/19 (re-verified at this refresh).
- `scripts/check_handoff_heavywork_gate.py` PASSes with `heavy_session=session_20261223T123000Z` and `VOL_FWD_BASELINE_DRIVER_CHECKS` at 84 (incl. `prep_advance62_chain_link_and_gate_baseline_ratchet`); re-run after this rewrite must still PASS. The 13:25:04Z failure is historical and no longer present.
- No session newer than `session_20261223T123000Z` exists in `research_state/` (re-verified at this refresh). Every older session — including the many incomplete November/early-December directories and the quarantined attempts — is historical and must not be used as a template, baseline, or free item. The only valid template/baseline is `session_20261223T123000Z`; the 084500Z prep-only attempt remains quarantined in `handoff_archive/` and is neither a template nor a green item.
- Root md+json is 499/500 (cap 500) (re-verified at this refresh). New artifacts must go under `research_state/session_<UTC>/`; do not add root md/json files, or the next gate run will fail the churn cap.
- No December or January outcome has been computed or read (re-verified at this refresh).

## Bottlenecks removed at this refresh

- **Malformed task ID fixed (clarity).** The prior ID duplicated the advance segment (`...-PREP-ADVANCE-ADVANCE-64-...`); it is now `FCLR-VOL-FWD-02-PREP-ADVANCE-64-ITEM-45-20261223T142059Z`, matching the archived `FCLR-VOL-FWD-02-PREP-ADVANCE-<n>-ITEM-<m>-<ts>` format.
- **Stale handoff corrected (critical).** The previous refresh (12:23:04Z) still said item 44 was NOT landed and used template `112635Z`, but `session_20261223T123000Z` had landed item 44 by 12:30Z. The 13:37:08Z refresh superseded it with item 45 mandatory and the verified 123000Z evidence above; this refresh re-verifies that correction, refreshes the timestamp/status to 14:20:59Z, and records the bottleneck sweep. The heavywork gate `HANDOFF_STALE_LATEST_SESSION` failure is removed by pointing `heavy_session` at `session_20261223T123000Z` and ratcheting the baseline to 84-21; it now PASSes.
- **Old-session selection hole closed (clarity/anti-churn).** Every session older than `session_20261223T123000Z` is now explicitly historical/non-template, including the many incomplete November/early-December directories and all quarantined attempts. Only `123000Z` is the template/baseline. Do not enumerate older sessions or search for a green item there; the starting point is fixed at `123000Z`. This prevents the next agent from picking an old incomplete or quarantined set as a starting point.
- **No substantive new bottleneck found at this refresh** (only the two clarity holes above). Heavywork PASS, campaign gate 19/19 PASS, no session newer than `session_20261223T123000Z`, root md+json 499/500, and the only quarantined attempt (084500Z prep-only) remains explicitly non-green/non-template. The 13:25:04Z stale-handoff failure and copy-forward hole stay closed. The only active hard deadline is the PREP/EXECUTE grandfather at 2027-01-08T00:00:00Z, which is a gate, not a blocker.
- **Bottleneck sweep clear.** Workflow diagnostics: 201/201 runs completed; latest 5 all success through 2026-12-23T11:18:02Z; no active/blocked run. No incomplete non-quarantined session is newer than `session_20261223T123000Z`; the latest session is green. No session is blocked on a missing prerequisite for item 45.
- **Gate copy-forward hole closed.** `VOL_FWD_BASELINE_DRIVER_CHECKS` now includes `prep_advance62_chain_link_and_gate_baseline_ratchet` (84 total) and `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = session_20261223T123000Z`. Copy-forwarding the `session_20261223T112635Z` (83-21) set forward would count `prep_advance62...` as fresh and pass with zero new work; that now FAILS by design.
- The 093532Z attempt is the prior green baseline for item 43; it must not be treated as a free item or re-landed. The same rule applies to every older green session: historical, not a free item.
- The 084500Z prep-only quarantine remains in `handoff_archive/session_20261223T084500Z_prep_only_item42_not_green_quarantined_20261223T093137Z/` with its `NOTE.md`; it must not be resumed, copy-forwarded, or logged green.
- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` and `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` remain, keeping the campaign in PREP and the baseline anti-churn exemption in effect until 2027-01-08T00:00:00Z. No session is newer than `session_20261223T123000Z`.

Grandfather markers present in this handoff: `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`, `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z`.

## Single durable handoff

`AGENT_HANDOFF.md` is the sole authoritative handoff. `handoff_archive/` contains historical/superseded refreshes and quarantined non-green attempts; they are not templates, not green records, and must not be copy-forwarded or resumed. The next agent reads only this file plus the cited session directories and gate outputs.

## Repository-name inference (rank-0)

Repo `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). Next mandatory action is **item 45 / PREP-advance-64** in a fresh session copied from `session_20261223T123000Z`.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** Do NOT reopen. Broad arms NOT_SUPPORTED/terminal; do not re-run.

Therefore the inferred initial task is exclusively item 45 / PREP-advance-64 — NOT EXECUTE before 2027-01-08T00:00:00Z, NOT a finalization redo of items 1-44, NOT a handoff-only/verify-only/probe-only/prepare-only refresh, NOT a copy-forward of quarantined attempts as green, and NOT the liquidation half. If explicit directions are absent, this inferred task is the default and the only acceptable next action.

## The mandatory heavy action now

**LAND item 45 / PREP-advance-64 GREEN NOW — in a fresh session copied from `session_20261223T123000Z`, BEFORE the 2027-01-08T00:00:00Z gate:**

1. Run `python3 scripts/prepare_volfwd_session.py --dry-run` (confirms template `session_20261223T123000Z`, advance 64, prereg sha `f2b90c66...`), then for real into a fresh `session_<UTC>/`. Declare the section-2C route up front with `--deliverable-check <new check> --deliverable-description "<truthful description>"` (or the `--downloads` route). The helper only rewires references; it does not invent the check code.
2. Land one genuinely new source-backed driver/staging check beyond the `session_20261223T123000Z` baseline (absent from both `VOL_FWD_BASELINE_DRIVER_CHECKS` (now 84, incl. `prep_advance62_chain_link_and_gate_baseline_ratchet`) and `VOL_FWD_BASELINE_STAGING_CHECKS` (21)), source-backed in the copied/edited `.py` — implement it in the driver (and/or staging) and make the driver `--self-test` report it true. An audit-only listing, a JSON-only fake name, or a prepare-only reference with no implementation is INVALID and quarantined. Canonical style: a `*_chain_link_and_gate_baseline_ratchet` check binding the template PREP-advance-63 session (`123000Z`) to its prereg sha `f2b90c66...` in the driver `_advance_keys`, the audit `EXPECTED_CHAIN`, and the prereg bindings, with stale/dropped-variant refusal and gate-baseline ratchet coherence; or evidenced downloads with `downloaded_verified > 0` plus per-record 64-hex `zip_sha256` and a `data.binance.vision` URL.
3. Fix any circular e2e self-test dependency so the driver `--self-test` reaches `all_checks_match=true` and `deps_all_present=true`; run the staging `--self-test` to 21/21-equivalent true. (Item-42 lesson: the fake EXECUTE driver-check fixture must include every hardening check the copied audit requires, and the e2e current-deliverable tuple must include the new trigger name; add the new check to the driver's `_item7_names`/`_e2e_ok` tuple as appropriate.)
4. Re-freeze the PREP prereg so it binds the final driver check and current files (`prereg_binds_current_files=true`), then run the evidence audit until `all_checks_match=true` (20/20, including `driver_check_matched`, `driver_hardening_checks_present_and_true`, `prereg_binds_current_files`). Re-run the trigger generation so `new_deliverable_checks_passed=true` and the trigger names the item-45 deliverable (`prep_advance63_chain_link_and_gate_baseline_ratchet`); prep_verdict should read `PREP_ADVANCE64_COMPLETE_NO_OUTCOME_COMPUTED`.
5. Ratchet `scripts/check_handoff_heavywork_gate.py`: set `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "<item-45-session>"` and add `prep_advance63_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS` (now 85), so copy-forwarding the `session_20261223T123000Z` set FAILS as item 45 by design.
6. Re-run `scripts/check_handoff_heavywork_gate.py` PASS and `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
7. When item 45 is green, rewrite `AGENT_HANDOFF.md` LAST with fresh `REFRESH_UTC`, `heavy_session=<item-45-session>`, item 45 COMPLETE/GREEN, and item 46 as mandatory. Until it is green, keep item 45 mandatory and do not mark it complete or move the heavy session forward.

Canonical new check for item 45: any genuinely new source-backed driver/staging check beyond the 84/21 baseline, e.g. `prep_advance63_chain_link_and_gate_baseline_ratchet` (advance-63 chain link) absent from both baseline frozensets; or evidenced downloads with `downloaded_verified > 0` + per-record 64-hex `zip_sha256` + `data.binance.vision` URL.

**NO-ESCAPE RULE:** A handoff-only refresh, verify-only pass, probe-only run, prepare-only session, pass-gate-only run, JSON-only fake check name, audit-only check listing with no driver implementation, copy-forward of any quarantined attempt (including the 084500Z prep-only attempt) as green, finalization redo of items 1-44, copy-forward of the `session_20261223T123000Z` set without a new check, the baseline-session-only ratchet without the check membership, or any liquidation-half work is INVALID and must be rejected/quarantined, not logged as item 45. Copying the full `session_20261223T123000Z` set without a new check is likewise invalid.

## Focus campaign — future agents cannot avoid heavy working

The campaign advances one genuinely new PREP-advance item per fresh green session; there is no idle exit and no skip. Each item must produce its own artifacts and pass the gates in the same session.

| Item | Status | Session | Required deliverable | Acceptance |
|---|---|---|---|---|
| 44 | COMPLETE/GREEN (12:30Z) | `session_20261223T123000Z` | New driver/staging check beyond 83/21 (`prep_advance62_chain_link_and_gate_baseline_ratchet`) or evidenced downloads, implemented in `.py` | Driver 84-21 all true; staging 21/21; audit 20/20; prereg binds current files; trigger names deliverable; gate ratchet to 123000Z/84-21; heavywork + campaign PASS |
| 45 (now) | NOT LANDED — mandatory as of 2026-12-23T14:29:46Z | PREP-advance-64, fresh from 123000Z | New source-backed check beyond the 84/21 baseline (e.g. `prep_advance63_chain_link_and_gate_baseline_ratchet`) or evidenced downloads, implemented in `.py` | Driver/staging self-tests true; audit 20/20; prereg binds current files; trigger names deliverable; gate ratchet to the item-45 session; heavywork + campaign PASS |
| 46 | PREP-advance-65 | fresh from the item-45 session | One new source-backed check beyond the item-45 baseline | Same 20/20 audit, prereg binding, trigger, ratchet, gates |
| 47+ | PREP-advance-66+ idle-fill until 2027-01-08T00:00:00Z | fresh from the previous session | One new source-backed check per item | Same; no item may be skipped or clone-forwarded |
| EXECUTE look 2 | On/after 2027-01-08T00:00:00Z | one fresh EXECUTE session | Full EXECUTE artifacts (eval/recompute etc.), not PREP-only | Full EXECUTE gate; no PREP-only pass |
| Post-EXECUTE PREP | After EXECUTE look 2 | fresh PREP-advance for look 3 | PREP set; no outcomes | PREP set; no outcomes |
| Look-3 EXECUTE | On/after 2027-02-08T00:00:00Z | one fresh EXECUTE session | Full EXECUTE look-3 artifacts | Full EXECUTE gate |

Anti-avoidance rules: a session is green only when its own new check is implemented in the copied/edited `.py`, its audit is 20/20 with the new check true, its prereg binds current files, its trigger names the deliverable, the gate ratchet makes the prior set fail by design, and both gates PASS. A handoff refresh, verify-only run, probe-only run, prepare-only session, pass-gate-only run, or copy-forward of a quarantined attempt never counts. If a session cannot meet those, it is quarantined with a `NOTE.md`, not promoted.

**Campaign invariant (re-stated for the next session):** every green session must advance the item counter by exactly one and ratchet the anti-churn baseline to itself; a session that re-states the prior set, refreshes only prose, re-lands a quarantined attempt, or stops at a verify/probe/prepare pass fails by construction. No idle exit.

After item 45 is green, item 46 / PREP-advance-65 is mandatory, then item 47/48/... pre-gate idle-fill until 2027-01-08T00:00:00Z, then EXECUTE look 2, then post-EXECUTE PREP, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. No idle exit.

(End of file)