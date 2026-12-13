# Prereg — FCLR-VOL-FWD-02-20261212T091813Z (session_20261213T034702Z, PREP)

- Frozen: 2026-12-13T04:09:42Z | status: FROZEN_PRE_OUTCOMES
- sha256: 64867da118f56225a7ecc564f3c972831eba1bfc5ac11008a4cb6f2fd5f5f3fd

Design identical to template PREP prereg (driver-enforced deep-copy equality). Bindings:

- backfill_manifest_json_sha256: 5f7d70b2d514a79a93adf6e36c0475c5d1812281134cf566ce14a1a8da83b8dd
- backfill_manifest_md_sha256: 04551caf5635c82525b9e70e5a477144d442b0eddb23f9d914529a139bed09aa
- execute_driver_check_json_sha256: 8200d7848ac21d620cca4279350a5982e67303037bdd8fc32f8de2b2a73eb25a
- frontier_recompute_json_sha256: 6c6372c800cfd41806f6c2a05502a4c37d0030b5c660c7ab98f81027a497f4fc
- frontier_recompute_py_sha256: 002efb584119484acd1cb05b7082107757b3cc4e8d61d4fc8af1a22d79cba6dd
- premium_check_json_sha256: 14df408080c0501db2483288e1708916eb7c9ab885ba1e643161ab58a65fdda2
- prep_coverage_state: panel incomplete at PREP freeze by design (EXECUTE session re-verifies complete=true)
- prior_prep_advance_2_prereg_sha256: 5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0
- prior_prep_advance_3_prereg_sha256: 38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa
- prior_prep_advance_prereg_sha256: c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e
- prior_prep_prereg_sha256: 2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d
- prior_prep_session: session_20261213T002048Z
- prior_session_id: session_20261213T022821Z
- prior_session_prereg_sha256: 38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa
- staging_check_json_sha256: 9dcbcde86dacaf6327e0bf03af351bc971a055d4e460f0f6956351bc214f2d92

PREP-advance-4: remainder probe 900 verified/410 remaining (Dec-12 still 404), frontier split readiness daily=false funding_monthly=false (135 incomplete from 2026-12-12), premium 290/0, driver hardening (funding-split, premium-repair helper, prereg-chain advance_3 binding fix) self-test 18/18, staging 7/7. Identical design to PREP-advance-3 prereg; no December outcome computed or read.
