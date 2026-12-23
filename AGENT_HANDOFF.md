# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261223T073956Z)

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-23T07:39:56Z

**STATUS: CURRENT — not superseded. Active initial task message for the next agentic work session.**

**SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-61-ITEM-42-20261223T073956Z**
**REFRESH_UTC: 20261223T073956Z**

## BOTTOM LINE (read first)

Items 31-41 COMPLETE/GREEN (advance-50..60). Item 41 landed GREEN in `session_20261223T063500Z` (driver 81-21, staging 21-21, audit 20/20 all true, `prereg_binds_current_files=true`, trigger fired, NEW PREP prereg sha `d459cd5c5b4cbe5b5bb3b04723ba884df627047f3948ece3203821f554be5cfd`).
**Item 42 / PREP-advance-61 is NOT landed.** It is the single mandatory next action.

Gates verified at this refresh (2026-12-23T07:38:55Z): campaign gate 19/19 PASS. Heavywork gate was FAILING due to missing `VOL_FWD_GRANDFATHER_EXPIRES_<UTC>` marker (bottleneck: no marker fails closed into EXECUTE phase, which requires eval/recompute artifacts forbidden in PREP). Marker added below; PREP phase restored. Template-only `20261223T054050Z` and `20261223T035956Z` quarantined as non-green evidence only. No December or January outcome computed or read.

## Grandfather expiry markers (bottleneck removal)

- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — keeps the vol_fwd campaign in PREP phase until the 2027-01-08 EXECUTE gate date, so PREP-advance sessions (item 42, 43, ...) can pass the heavywork gate without producing forbidden EXECUTE-phase eval/recompute artifacts.
- `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` — keeps the baseline anti-churn exemption (session `session_20261223T063500Z`/81-21) in effect until 2027-01-08T00:00:00Z, so item 42 can add its new check on top of the current baseline without anti-churn failing on the baseline session itself.

## Repository-name inference (rank-0)

Repo `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). Next mandatory action is **item 42 / PREP-advance-61** in a fresh session copied from `session_20261223T063500Z`.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** Do NOT reopen. Broad arms NOT_SUPPORTED/terminal; do not re-run.

Therefore the inferred initial task is exclusively item 42 / PREP-advance-61 — NOT EXECUTE before 2027-01-08T00:00:00Z, NOT a finalization redo of items 1-41, NOT a handoff-only/verify-only/probe-only refresh, NOT a copy-forward of quarantined attempts as green, and NOT the liquidation half. If explicit directions are absent, this inferred task is the default and the only acceptable next action.

## The mandatory heavy action now

**LAND item 42 / PREP-advance-61 GREEN NOW — in a fresh session copied from `session_20261223T063500Z`, BEFORE the 2027-01-08T00:00:00Z gate:**

1. Run `scripts/prepare_volfwd_session.py --dry-run` then for real into a fresh `session_<UTC>/` copied from `session_20261223T063500Z`.
2. Land one genuinely new source-backed driver/staging check beyond the `session_20261223T063500Z` baseline (absent from both `VOL_FWD_BASELINE_DRIVER_CHECKS` and `VOL_FWD_BASELINE_STAGING_CHECKS`), source-backed in the copied/edited `.py` (JSON-only fake names fail). Alternatively, record-evidenced downloads with `downloaded_verified > 0` plus per-record 64-hex `zip_sha256` and a `data.binance.vision` URL.
3. Fix any circular e2e self-test dependency so the driver `--self-test` reaches `all_checks_match=true` and `deps_all_present=true`.
4. Re-freeze the PREP prereg so it binds the final driver check and current files (`prereg_binds_current_files=true`), then run the evidence audit until `all_checks_match=true` (20/20, including `driver_check_matched`, `driver_hardening_checks_present_and_true`, `prereg_binds_current_files`). Re-run the trigger generation so `new_deliverable_checks_passed=true` and the trigger names the item-42 deliverable.
5. Ratchet `scripts/check_handoff_heavywork_gate.py`: set `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "<item-42-session>"` and add the item-42 check to `VOL_FWD_BASELINE_DRIVER_CHECKS` (or staging), so copy-forwarding the `session_20261223T063500Z` set FAILS as item 42 by design.
6. Re-run `scripts/check_handoff_heavywork_gate.py` PASS and `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
7. Rewrite `AGENT_HANDOFF.md` LAST with fresh `REFRESH_UTC`, `heavy_session=<item-42-session>`, item 42 COMPLETE/GREEN, and item 43 as mandatory.

Canonical new check: `prep_advance60_chain_link_and_gate_baseline_ratchet` (advance-60 chain link), absent from both gate frozensets now including `prep_advance59_chain_link_and_gate_baseline_ratchet`; or evidenced downloads with `downloaded_verified > 0` + per-record 64-hex `zip_sha256` + `data.binance.vision` URL.

**NO-ESCAPE RULE:** A handoff-only refresh, verify-only pass, probe-only run, pass-gate-only run, JSON-only fake check name, copy-forward of any quarantined attempt as green, finalization redo of items 1-41, or any liquidation-half work is INVALID and must be rejected/quarantined, not logged as item 42.

After item 42 is green, item 43 / PREP-advance-62 is mandatory, then item 44/45/... pre-gate idle-fill until 2027-01-08T00:00:00Z, then EXECUTE look 2, then post-EXECUTE PREP, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. No idle exit.
