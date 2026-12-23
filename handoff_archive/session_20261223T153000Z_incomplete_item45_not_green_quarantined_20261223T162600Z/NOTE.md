# NOTE — quarantined incomplete PREP-advance-64 attempt (NOT GREEN, do not copy-forward)

Source session: `research_state/session_20261223T153000Z` (moved here 20261223T162600Z).
Reason: item 45 / PREP-advance-64 is NOT landed. The session has genuine new
work (the `prep_advance63_chain_link_and_gate_baseline_ratchet` check is
implemented in the copied driver and reports True) but its driver check and
evidence audit are NOT green, so it must not be promoted, copy-forwarded, or
used as a template/baseline.

## Evidence at quarantine (2026-12-23T16:26Z)

- Driver check: 85 checks, `all_checks_match=False`; sole failure
  `prep_advance62_chain_link_and_gate_baseline_ratchet`.
- Evidence audit: `all_checks_match=False`; failures
  `backfill_verified_vs_latest_prior`, `driver_check_matched`,
  `driver_hardening_checks_present_and_true`.
- Backfill manifest finished 2026-12-23T15:56:55Z; audit JSON generated
  2026-12-23T15:51:26Z (audit predates the regenerated manifest, so
  `backfill_verified_vs_latest_prior` is stale, not a content failure).
- PREP prereg frozen 2026-12-23T15:58:35Z; final driver check JSON written
  2026-12-23T15:58:51Z (prereg predates the final driver check JSON, so its
  driver-check binding is stale until rebuilt).
- `prep_advance63_chain_link_and_gate_baseline_ratchet` is True and
  source-backed in the copied driver; it is a real new deliverable, not a
  JSON-only fake name. But the session still fails the driver self-test.

## Root causes

1. **Stale historical advance-62 check (systemic).** The copied
   `prep_advance62_chain_link_and_gate_baseline_ratchet` block binds
   `TEMPLATE_PREREG` and assumes the template is advance-62. In the advance-64
   session the template is advance-63 (`session_20261223T123000Z`), so the
   check resolves the advance-63 key and fails. It must bind the actual
   advance-62 session `session_20261223T112635Z` and its prereg sha
   `c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc`,
   with stale/dropped refusal, while requiring the advance-61 ratchet in the
   heavywork baseline. The helper copies this stale block forward, so every
   new session must patch it (or the helper must be fixed to patch it).
2. **Stale audit JSON.** The audit JSON was generated before the backfill
   manifest was finalized; rerun the audit after all inputs are final.
3. **Stale prereg binding.** The prereg was frozen before the final driver
   check JSON; rebuild the PREP prereg after the final driver self-test so it
   rebinds the current driver-check sha and current files.

## Correct path (canonical, not this directory)

Do not resume or copy-forward this directory. Run
`scripts/prepare_volfwd_session.py` into a fresh `session_<UTC>/` copied from
`session_20261223T123000Z` (advance 64), declare the section-2C deliverable
`--deliverable-check prep_advance63_chain_link_and_gate_baseline_ratchet`
(or another genuinely new source-backed check beyond the 84/21 baseline),
then:

1. Land the new check in the copied driver (and/or staging) `.py`.
2. **Also patch the copied `prep_advance62_...` check to bind
   `session_20261223T112635Z` / sha `c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc`
   explicitly instead of `TEMPLATE_PREREG`,** otherwise the driver self-test
   fails on advance-62 and the session cannot be green.
3. Run backfill -> frontier -> premium -> driver `--self-test` (pass 1) ->
   staging `--self-test` -> driver `--build-prereg --phase PREP` (preliminary)
   -> driver `--self-test` (pass 2) -> driver `--build-prereg --phase PREP`
   (final, after the final driver check JSON) -> audit/trigger -> gate ratchet
   -> campaign gate. Rerun the audit only after the backfill manifest and all
   other inputs are final; rebuild the prereg only after the final driver
   check JSON.
4. Ratchet `scripts/check_handoff_heavywork_gate.py` to the new session and
   add `prep_advance63_chain_link_and_gate_baseline_ratchet` to
   `VOL_FWD_BASELINE_DRIVER_CHECKS` (now 85).
5. Rewrite `AGENT_HANDOFF.md` LAST with the new `heavy_session`, item 45
   COMPLETE/GREEN, and item 46 as the next mandatory item.

This directory is retained only as non-green evidence/quarantine and as a
reference for the advance-63 implementation; it is not a template, not a
baseline, and not a free item.