# Prereg — FCLR-VOL-FWD-02-20261212T091813Z (session_20261213T020730Z, PREP)

- Frozen: 2026-12-13T02:09:16Z | status: FROZEN_PRE_OUTCOMES
- sha256: 5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0

Design identical to template PREP prereg (driver-enforced deep-copy equality). Bindings:

- backfill_manifest_json_sha256: 3eb4441a0ef42876b2ac97d19a6c46ab393a8f2886f0c75e619d848050d0943c
- backfill_manifest_md_sha256: 0a7eadcc453a7aadd355f5f2ec387bd1ba778d21693e14aa27a57440a6c71a2f
- execute_driver_check_json_sha256: 4107d5b449f200e7f97e395bbc81072a6889f6aebed7512c16caf97f82c499d1
- frontier_recompute_json_sha256: 38e1f1d94e2b6527490214d77e6f9afb583b4bb62388098b9a8a1d1864b597ef
- frontier_recompute_py_sha256: 74acdb208d6e7349b7a0b07a32b0aba9a26685600ee27e7b2c29a252c0d769cf
- premium_check_json_sha256: 928da95d650525ec0e70e4acc805031d11f9c250feaf7447233b66da6f58d154
- prep_coverage_state: panel incomplete at PREP freeze by design (EXECUTE session re-verifies complete=true)
- prior_prep_advance_prereg_sha256: c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e
- prior_prep_prereg_sha256: 2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d
- prior_prep_session: session_20261213T002048Z

PREP-advance-2 freeze (session_20261213T020730Z) for forward look 2, identical design to PREP-advance prereg sha256 c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e (session_20261213T002048Z), frozen before ANY December 2026 test outcome was computed. This advance ran the remainder-only backfill probe (900 present sha256-verified locally vs prior manifest, only the 410 FAILED remainder HEAD-probed: 0 downloaded -- Dec-12 daily cells still 404 at 2026-12-13T02:08Z, honest 410 remainder), frontier recompute incomplete only from 2026-12-12 (135 symbol-days) + funding-2026-12 missing x5, premium VALUE-check 290 cells 0 flagged (max median|close|=0.000603), EXECUTE driver self-test all_checks_match (fail-closed prereg/premium/frontier/pin logic, temp fixtures, no outcomes), staging pin-helper self-test all_checks_match=true. No forward return, realized-variance target, QLIKE, or December outcome of any kind was computed or read. EXECUTE on/after 2027-01-08 must freeze its own identical-design prereg via the driver (complete panel + 425-cell premium clear required) BEFORE outcomes, binding this prereg sha256.
