# Prereg — FCLR-VOL-FWD-02-20261212T091813Z (session_20261213T022821Z, PREP)

- Frozen: 2026-12-13T02:44:22Z | status: FROZEN_PRE_OUTCOMES
- sha256: 38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa

Design identical to template PREP prereg (driver-enforced deep-copy equality). Bindings:

- backfill_manifest_json_sha256: a565b469ae6694cdbc401b1a4ac4d2f3f4ac9154068b060d2f69c50904b3c7ee
- backfill_manifest_md_sha256: 861843556c1de4d1230ce0be2de99f7c189809065b183b997b4e2c5b4e38e20a
- execute_driver_check_json_sha256: b812df63df4bc87692f8c28bf64eb73f67c23a6aafd54e91262f2da0d5b4b64e
- frontier_recompute_json_sha256: 9552a0a9d971f257aa07f8aa881926fa28e2b3e2aafdff8548c6159c33b8ddc2
- frontier_recompute_py_sha256: 74acdb208d6e7349b7a0b07a32b0aba9a26685600ee27e7b2c29a252c0d769cf
- premium_check_json_sha256: 5a4a32cc87a311122f1d80d4834b554ee929c0ce7097d6ec22f123799034bec6
- prep_coverage_state: panel incomplete at PREP freeze by design (EXECUTE session re-verifies complete=true)
- prior_prep_advance_2_prereg_sha256: 5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0
- prior_prep_advance_prereg_sha256: c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e
- prior_prep_prereg_sha256: 2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d
- prior_prep_session: session_20261213T002048Z
- prior_session_id: session_20261213T020730Z
- prior_session_prereg_sha256: 5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0
- staging_check_json_sha256: 62b3bd887b2b45c0db0d64e344d27f9ca08b3f9317f2342d295539dadfcdc70e

PREP-advance-3 at 2026-12-13: remainder-only probe vs latest prior manifest session_20261213T020730Z (dynamic max-session chain; iterdir-order bug caught+fixed pre-audit, artifacts re-run), frontier recompute, premium value-check, driver+staging self-tests re-run; gate hardened (driver/staging/alias content-bound both phases, PREP outcome-JSON forbidden, EXECUTE eval prereg-sha bound to prereg file, recompute campaign bound); identical design to PREP-advance-2 prereg 5df9ea44; zero new upstream cells (Dec-12 still unpublished at probe); no December outcome computed or read
