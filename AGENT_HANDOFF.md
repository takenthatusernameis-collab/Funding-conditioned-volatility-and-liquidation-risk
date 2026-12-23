# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261223T112123Z)

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-23T11:21:23Z

**STATUS: CURRENT — not superseded. Active initial task message for the next agentic work session.**

**SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-62-ITEM-43-20261223T104348Z**
**REFRESH_UTC: 20261223T112123Z**

## BOTTOM LINE (read first)

Items 31-42 COMPLETE/GREEN (advance-50..61). Item 42 / PREP-advance-61 LANDED GREEN in `session_20261223T112635Z`: driver 82-21 all true, staging 21/21, audit 20/20 all true (incl. `driver_check_matched`, `driver_hardening_checks_present_and_true`, `prereg_binds_current_files`), trigger fired, new PREP prereg sha `0617ee88da27df12834d5e5f44bec52517d4d33d298e1a705273cc908fdc02a0`, new driver-check sha `dbf9e1796c701dd9cd6501a1169a2f6593e6c69a27ea3e937559294073956476`, new deliverable `prep_advance60_chain_link_and_gate_baseline_ratchet`, prior advance-60 sha `d459cd5c5b4cbe5b5bb3b04723ba884df627047f3948ece3203821f554be5cfd`, prior session `session_20261223T063500Z`.
**Item 43 / PREP-advance-62 is NOT landed.** It is the single mandatory next action.

Gates verified at this refresh (2026-12-23T11:18Z): heavywork gate PASS (`heavy_session=session_20261223T112635Z`, latest disk == latest handoff, no stale, root 499/500); campaign gate 19/19 PASS (A0 requires pyarrow, not installed; metadata-only checks all pass). No December or January outcome computed or read.

## Refresh verification at 2026-12-23T11:21:23Z

- `python3 scripts/prepare_volfwd_session.py --dry-run` returns `advance=62`, `template_session=session_20261223T112635Z`, and `template_prereg_sha256=0617ee88da27df12834d5e5f44bec52517d4d33d298e1a705273cc908fdc02a0`. The dry run writes no session.
- `scripts/check_handoff_heavywork_gate.py` PASS: `heavy_session=session_20261223T112635Z`, `session_ok=True`, root 499/500.
- `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
- No session newer than `session_20261223T112635Z` exists in `research_state/`; the 084500Z prep-only attempt remains quarantined in `handoff_archive/` and is neither a template nor a green item.
- Root md+json is 499/500 (cap 500). New artifacts must go under `research_state/session_<UTC>/`; do not add root md/json files, or the next gate run will fail the churn cap.
- No December or January outcome has been computed or read.

## Bottlenecks removed at this refresh

- The 093532Z attempt was non-green only due to two fixture/cycle defects, both fixed: (a) the fake EXECUTE driver-check fixture omitted `prep_advance60_chain_link_and_gate_baseline_ratchet` while the copied audit required it, and (b) the e2e current-deliverable tuple stopped at `prep_advance59...` and could not accept the new prep-60 trigger name. Both are fixture-completeness fixes; the real driver check, audit, prereg and trigger are genuine and source-backed (the new check is implemented in the copied driver `.py` and bound in the audit `EXPECTED_CHAIN`/prereg). The session is no longer quarantined and is the new heavy baseline.
- The 084500Z prep-only quarantine remains in `handoff_archive/session_20261223T084500Z_prep_only_item42_not_green_quarantined_20261223T093137Z/` with its `NOTE.md`; it must not be resumed, copy-forwarded, or logged green.
- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` and `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` remain, keeping the campaign in PREP and the baseline anti-churn exemption in effect until 2027-01-08T00:00:00Z. No session is newer than `session_20261223T112635Z`.

## Repository-name inference (rank-0)

Repo `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). Next mandatory action is **item 43 / PREP-advance-62** in a fresh session copied from `session_20261223T112635Z`.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** Do NOT reopen. Broad arms NOT_SUPPORTED/terminal; do not re-run.

Therefore the inferred initial task is exclusively item 43 / PREP-advance-62 — NOT EXECUTE before 2027-01-08T00:00:00Z, NOT a finalization redo of items 1-42, NOT a handoff-only/verify-only/probe-only/prepare-only refresh, NOT a copy-forward of quarantined attempts as green, and NOT the liquidation half. If explicit directions are absent, this inferred task is the default and the only acceptable next action.

## The mandatory heavy action now

**LAND item 43 / PREP-advance-62 GREEN NOW — in a fresh session copied from `session_20261223T112635Z`, BEFORE the 2027-01-08T00:00:00Z gate:**

1. Run `python3 scripts/prepare_volfwd_session.py --dry-run` (confirms template `session_20261223T112635Z`, advance 62, prereg sha `0617ee88...`), then for real into a fresh `session_<UTC>/`. Declare the section-2C route up front with `--deliverable-check <new check> --deliverable-description "<truthful description>"` (or the `--downloads` route). The helper only rewires references; it does not invent the check code.
2. Land one genuinely new source-backed driver/staging check beyond the `session_20261223T112635Z` baseline (absent from both `VOL_FWD_BASELINE_DRIVER_CHECKS` (now 82, incl. `prep_advance60...`) and `VOL_FWD_BASELINE_STAGING_CHECKS` (21)), source-backed in the copied/edited `.py` — implement it in the driver (and/or staging) and make the driver `--self-test` report it true. An audit-only listing, a JSON-only fake name, or a prepare-only reference with no implementation is INVALID and quarantined. Canonical style: a `*_chain_link_and_gate_baseline_ratchet` check binding the prior advance to its prereg sha in the driver `_advance_keys`, the audit `EXPECTED_CHAIN`, and the prereg bindings, with stale/dropped-variant refusal and gate-baseline ratchet coherence; or evidenced downloads with `downloaded_verified > 0` plus per-record 64-hex `zip_sha256` and a `data.binance.vision` URL.
3. Fix any circular e2e self-test dependency so the driver `--self-test` reaches `all_checks_match=true` and `deps_all_present=true`; run the staging `--self-test` to 21/21-equivalent true. (Item-42 lesson: the fake EXECUTE driver-check fixture must include every hardening check the copied audit requires, and the e2e current-deliverable tuple must include the new trigger name.)
4. Re-freeze the PREP prereg so it binds the final driver check and current files (`prereg_binds_current_files=true`), then run the evidence audit until `all_checks_match=true` (20/20, including `driver_check_matched`, `driver_hardening_checks_present_and_true`, `prereg_binds_current_files`). Re-run the trigger generation so `new_deliverable_checks_passed=true` and the trigger names the item-43 deliverable.
5. Ratchet `scripts/check_handoff_heavywork_gate.py`: set `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "<item-43-session>"` and add the item-43 check to `VOL_FWD_BASELINE_DRIVER_CHECKS` (or staging), so copy-forwarding the `session_20261223T112635Z` set FAILS as item 43 by design.
6. Re-run `scripts/check_handoff_heavywork_gate.py` PASS and `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
7. When item 43 is green, rewrite `AGENT_HANDOFF.md` LAST with fresh `REFRESH_UTC`, `heavy_session=<item-43-session>`, item 43 COMPLETE/GREEN, and item 44 as mandatory. Until it is green, keep item 43 mandatory and do not mark it complete or move the heavy session forward.

Canonical new check for item 43: any genuinely new source-backed driver/staging check beyond the 82/21 baseline, e.g. `prep_advance61_chain_link_and_gate_baseline_ratchet` (advance-61 chain link) absent from both baseline frozensets; or evidenced downloads with `downloaded_verified > 0` + per-record 64-hex `zip_sha256` + `data.binance.vision` URL.

**NO-ESCAPE RULE:** A handoff-only refresh, verify-only pass, probe-only run, prepare-only session, pass-gate-only run, JSON-only fake check name, audit-only check listing with no driver implementation, copy-forward of any quarantined attempt (including the 084500Z prep-only attempt) as green, finalization redo of items 1-42, or any liquidation-half work is INVALID and must be rejected/quarantined, not logged as item 43. Copying the full 093532Z set without a new check is likewise invalid; 093532Z is the template, not a free item.

## Focus campaign — future agents cannot avoid heavy working

The campaign advances one genuinely new PREP-advance item per fresh green session; there is no idle exit and no skip. Each item must produce its own artifacts and pass the gates in the same session.

| Item | Session | Required deliverable | Acceptance |
|---|---|---|---|
| 43 (now) | PREP-advance-62, fresh from 093532Z | New driver/staging check beyond 82/21 (e.g. `prep_advance61_chain_link_and_gate_baseline_ratchet`) or evidenced downloads, implemented in `.py` | Driver/staging self-tests true; audit 20/20; prereg binds current files; trigger names deliverable; gate ratchet; heavywork + campaign PASS |
| 44 | PREP-advance-63, fresh from the item-43 session | One new source-backed check beyond the item-43 baseline | Same 20/20 audit, prereg binding, trigger, ratchet, gates |
| 45 | PREP-advance-64 | One new source-backed check beyond the item-44 baseline | Same |
| ... | PREP-advance-65+ idle-fill until 2027-01-08T00:00:00Z | One new source-backed check per item | Same; no item may be skipped or clone-forwarded |
| EXECUTE look 2 | On/after 2027-01-08T00:00:00Z | Full EXECUTE artifacts (eval/recompute etc.), not PREP-only | Full EXECUTE gate; no PREP-only pass |
| Post-EXECUTE PREP | After EXECUTE look 2 | Fresh PREP-advance for look 3 | PREP set; no outcomes |
| Look-3 EXECUTE | On/after 2027-02-08T00:00:00Z | Full EXECUTE look-3 artifacts | Full EXECUTE gate |

Anti-avoidance rules: a session is green only when its own new check is implemented in the copied/edited `.py`, its audit is 20/20 with the new check true, its prereg binds current files, its trigger names the deliverable, the gate ratchet makes the prior set fail by design, and both gates PASS. A handoff refresh, verify-only run, probe-only run, prepare-only session, pass-gate-only run, or copy-forward of a quarantined attempt never counts. If a session cannot meet those, it is quarantined with a `NOTE.md`, not promoted.

After item 43 is green, item 44 / PREP-advance-63 is mandatory, then item 45/46/... pre-gate idle-fill until 2027-01-08T00:00:00Z, then EXECUTE look 2, then post-EXECUTE PREP, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. No idle exit.

(End of file - total 65 lines)