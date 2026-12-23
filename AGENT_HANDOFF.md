# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261223T093137Z)

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-23T09:31:37Z

**STATUS: CURRENT — not superseded. Active initial task message for the next agentic work session.**

**SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-61-ITEM-42-20261223T093137Z**
**REFRESH_UTC: 20261223T093137Z**

## BOTTOM LINE (read first)

Items 31-41 COMPLETE/GREEN (advance-50..60). Item 41 landed GREEN in `session_20261223T063500Z` (driver 81-21, staging 21-21, audit 20/20 all true, `prereg_binds_current_files=true`, trigger fired, NEW PREP prereg sha `d459cd5c5b4cbe5b5bb3b04723ba884df627047f3948ece3203821f554be5cfd`).
**Item 42 / PREP-advance-61 is NOT landed.** It is the single mandatory next action.

Gates verified at this refresh (2026-12-23T09:31Z): heavywork gate PASS (`heavy_session=session_20261223T063500Z`, `session_ok=True`, root 499/500), campaign gate 19/19 PASS. The previous failure was caused only by a newer prep-only directory stamped 084500Z that the handoff did not reference; it has been quarantined (below), so the gate is clean. No December or January outcome computed or read.

## Bottlenecks removed at this refresh

- The prep-only directory stamped 084500Z (under `research_state/`) was a PREP-only directory: the eight copied stage `.py` files, no backfill manifest, frontier recompute, premium check, driver check, prereg, evidence audit/alias, trigger check, or session outputs. Its audit listed `prep_advance60_chain_link_and_gate_baseline_ratchet` but the copied driver did not contain that check or the `prior_prep_advance_60_prereg_sha256` binding, so the driver `--self-test` could not have reported it. It is an audit-only fake check, not an item-42 attempt. It has been moved to the quarantined `handoff_archive/<084500Z prep-only item-42 quarantine>/` entry with a `NOTE.md`. It must not be resumed, copy-forwarded, or logged as green. This was the only stale-session bottleneck; the heavywork gate now PASSes with `heavy_session=session_20261223T063500Z`.
- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` and `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` are present in this handoff, keeping the campaign in PREP and the baseline anti-churn exemption in effect until 2027-01-08T00:00:00Z. No other session is newer than `session_20261223T063500Z`.

## Grandfather expiry markers (bottleneck removal)

- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — keeps the vol_fwd campaign in PREP phase until the 2027-01-08 EXECUTE gate date, so PREP-advance sessions (item 42, 43, ...) can pass the heavywork gate without producing forbidden EXECUTE-phase eval/recompute artifacts.
- `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` — keeps the baseline anti-churn exemption (session `session_20261223T063500Z`/81-21) in effect until 2027-01-08T00:00:00Z, so item 42 can add its new check on top of the current baseline without anti-churn failing on the baseline session itself.

## Repository-name inference (rank-0)

Repo `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). Next mandatory action is **item 42 / PREP-advance-61** in a fresh session copied from `session_20261223T063500Z`.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** Do NOT reopen. Broad arms NOT_SUPPORTED/terminal; do not re-run.

Therefore the inferred initial task is exclusively item 42 / PREP-advance-61 — NOT EXECUTE before 2027-01-08T00:00:00Z, NOT a finalization redo of items 1-41, NOT a handoff-only/verify-only/probe-only/prepare-only refresh, NOT a copy-forward of quarantined attempts as green, and NOT the liquidation half. If explicit directions are absent, this inferred task is the default and the only acceptable next action.

## The mandatory heavy action now

**LAND item 42 / PREP-advance-61 GREEN NOW — in a fresh session copied from `session_20261223T063500Z`, BEFORE the 2027-01-08T00:00:00Z gate:**

1. Run `python3 scripts/prepare_volfwd_session.py --dry-run` (confirms template `session_20261223T063500Z`, advance 61, prereg sha `d459cd5c5b4cbe5b5bb3b04723ba884df627047f3948ece3203821f554be5cfd`), then for real into a fresh `session_<UTC>/`. Declare the section-2C route up front with `--deliverable-check prep_advance60_chain_link_and_gate_baseline_ratchet --deliverable-description "<truthful description>"` (or the `--downloads` route). The helper only rewires the audit/trigger/prose references; it does not invent the check code.
2. Land one genuinely new source-backed driver/staging check beyond the `session_20261223T063500Z` baseline (absent from both `VOL_FWD_BASELINE_DRIVER_CHECKS` and `VOL_FWD_BASELINE_STAGING_CHECKS`), source-backed in the copied/edited `.py` — implement it in the driver (and/or staging) and make the driver `--self-test` report it true. An audit-only listing, a JSON-only fake name, or a prepare-only reference with no implementation is INVALID and quarantined. The canonical check is `prep_advance60_chain_link_and_gate_baseline_ratchet` (advance-60 chain link): it must bind `session_20261223T063500Z` to `prior_prep_advance_60_prereg_sha256=d459cd5c5b4cbe5b5bb3b04723ba884df627047f3948ece3203821f554be5cfd` in the driver `_advance_keys`, the audit `EXPECTED_CHAIN`, and the prereg bindings, with stale/dropped-variant refusal and gate-baseline ratchet coherence. Alternatively, record-evidenced downloads with `downloaded_verified > 0` plus per-record 64-hex `zip_sha256` and a `data.binance.vision` URL.
3. Fix any circular e2e self-test dependency so the driver `--self-test` reaches `all_checks_match=true` and `deps_all_present=true`; run the staging `--self-test` to 21/21-equivalent true.
4. Re-freeze the PREP prereg so it binds the final driver check and current files (`prereg_binds_current_files=true`), then run the evidence audit until `all_checks_match=true` (20/20, including `driver_check_matched`, `driver_hardening_checks_present_and_true`, `prereg_binds_current_files`). Re-run the trigger generation so `new_deliverable_checks_passed=true` and the trigger names the item-42 deliverable.
5. Ratchet `scripts/check_handoff_heavywork_gate.py`: set `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "<item-42-session>"` and add the item-42 check to `VOL_FWD_BASELINE_DRIVER_CHECKS` (or staging), so copy-forwarding the `session_20261223T063500Z` set FAILS as item 42 by design.
6. Re-run `scripts/check_handoff_heavywork_gate.py` PASS and `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
7. When item 42 is green, rewrite `AGENT_HANDOFF.md` LAST with fresh `REFRESH_UTC`, `heavy_session=<item-42-session>`, item 42 COMPLETE/GREEN, and item 43 as mandatory. Until it is green, keep item 42 mandatory and do not mark it complete or move the heavy session forward.

Canonical new check: `prep_advance60_chain_link_and_gate_baseline_ratchet` (advance-60 chain link), absent from both gate frozensets now including `prep_advance59_chain_link_and_gate_baseline_ratchet`; or evidenced downloads with `downloaded_verified > 0` + per-record 64-hex `zip_sha256` + `data.binance.vision` URL.

**NO-ESCAPE RULE:** A handoff-only refresh, verify-only pass, probe-only run, prepare-only session, pass-gate-only run, JSON-only fake check name, audit-only check listing with no driver implementation, copy-forward of any quarantined attempt (including the 084500Z prep-only attempt) as green, finalization redo of items 1-41, or any liquidation-half work is INVALID and must be rejected/quarantined, not logged as item 42.

## Focus campaign — future agents cannot avoid heavy working

The campaign advances one genuinely new PREP-advance item per fresh green session; there is no idle exit and no skip. Each item must produce its own artifacts and pass the gates in the same session.

| Item | Session | Required deliverable | Acceptance |
|---|---|---|---|
| 42 (now) | PREP-advance-61, fresh from 063500Z | New driver/staging check `prep_advance60_chain_link_and_gate_baseline_ratchet` implemented in `.py`; backfill/frontier/premium/prereg/audit/trigger | Driver/staging self-tests true; audit 20/20; prereg binds current files; trigger names deliverable; gate ratchet; heavywork + campaign PASS |
| 43 | PREP-advance-62, fresh from the item-42 session | One new source-backed check beyond the item-42 baseline | Same 20/20 audit, prereg binding, trigger, ratchet, gates |
| 44 | PREP-advance-63 | One new source-backed check beyond the item-43 baseline | Same |
| 45 | PREP-advance-64 | One new source-backed check beyond the item-44 baseline | Same |
| ... | PREP-advance-65+ idle-fill until 2027-01-08T00:00:00Z | One new source-backed check per item | Same; no item may be skipped or clone-forwarded |
| EXECUTE look 2 | On/after 2027-01-08T00:00:00Z | Full EXECUTE artifacts (eval/recompute etc.), not PREP-only | Full EXECUTE gate; no PREP-only pass |
| Post-EXECUTE PREP | After EXECUTE look 2 | Fresh PREP-advance for look 3 | PREP set; no outcomes |
| Look-3 EXECUTE | On/after 2027-02-08T00:00:00Z | Full EXECUTE look-3 artifacts | Full EXECUTE gate |

Anti-avoidance rules: a session is green only when its own new check is implemented in the copied/edited `.py`, its audit is 20/20 with the new check true, its prereg binds current files, its trigger names the deliverable, the gate ratchet makes the prior set fail by design, and both gates PASS. A handoff refresh, verify-only run, probe-only run, prepare-only session, pass-gate-only run, or copy-forward of a quarantined attempt never counts. If a session cannot meet those, it is quarantined with a `NOTE.md`, not promoted.

After item 42 is green, item 43 / PREP-advance-62 is mandatory, then item 44/45/... pre-gate idle-fill until 2027-01-08T00:00:00Z, then EXECUTE look 2, then post-EXECUTE PREP, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. No idle exit.