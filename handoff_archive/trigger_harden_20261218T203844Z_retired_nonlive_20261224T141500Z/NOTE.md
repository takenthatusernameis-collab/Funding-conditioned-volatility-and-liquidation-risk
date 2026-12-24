# RETIRED NON-LIVE TRIGGER-HARDENING SNAPSHOT — 2026-12-24T14:22:00Z

The file `research_state/watch/trigger_harden_20261218T203844Z.json`
(sha256 `9e9b4604e607e72042fb8a4ebf7c1016411404adf2e762a5617adbaf5b4609ff`)
was retired from live `research_state/watch/` on 2026-12-24T14:22:00Z.

## Why

`scripts/tracka_resume_check.py` enforces the historical Track-C invariant:

```
live = len(files in research_state/watch/*trigger_harden*)
non_20261104T = live files whose names do not contain 20261104T
pass = live <= 1 and non_20261104T == 0
```

The live directory held two files:

- `trigger_harden_20261104T113550Z.json` — the allowed canonical live snapshot.
- `trigger_harden_20261218T203844Z.json` — an extra successor snapshot that
  violated `live <= 1` and `non_20261104T == 0`.

The extra snapshot caused 49 full-suite failures in
`tests/test_tracka_hardening_{101,102,103,104,105,107,108,110,126,127,128,129,130,131,132,136,137,138,140,141}.py`
because the drift preflight failed before the Track-A gate/manifest decision
(`DRIFT_PREFLIGHT_FAIL_BEFORE_PREREG` / `..._BEFORE_SEAM`). It is a stale
duplicate, not a session, template, baseline, or heavy-work deliverable.

## Disposition

- Moved (not deleted) to this `handoff_archive/` directory with its original
  bytes and sha256 preserved.
- Live `research_state/watch/` now contains only the canonical
  `trigger_harden_20261104T113550Z.json`, restoring the invariant.
- The archived file must not be copied back into `research_state/watch/`,
  promoted, or used as a template/baseline. If a future successor snapshot is
  genuinely needed, retire the canonical file in the same atomic way and
  update the invariant/test expectation deliberately, not by adding a second
  live file.

## Verification

After the move, the Track-A drift invariant passes and the previously failing
Track-A hardening tests pass. This is a handoff/cleanup action, not research
progress and not item 50.