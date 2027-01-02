#!/usr/bin/env python3
"""FCLR-VOL-FWD forward-accrual handoff heavy-work gate regression.

tmp-isolated, read-only, no network, no parquet/outcome reads, no real
research_state writes. Pins the successor binder: once a sequential
forward-look campaign (FCLR-VOL-FWD-<k>-<start>) starts, a post-start
session cannot dodge the heavy look with a trigger-only, prose-only,
backfill-only, prereg-only, or verify-and-stop session, nor with
copied-forward artifacts from an earlier look (content checks bind
eval/prereg/recompute JSONs to the latest session + campaign). Also pins
the bottleneck removals: VOL-FWD-01 supersedes the VOL-BACKFILL binder
(disjoint-block campaign executed NOT_SUPPORTED; forcing its re-emission
every forward session was the refresh-loop trap), and the VOL-FWD
grandfather is time-boxed (missing/expired marker fails closed).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL / "scripts"))

import check_handoff_heavywork_gate as gate  # noqa: E402

_DROP = object()


class TestVolFwdCampaignGate(unittest.TestCase):
    START = "20261212T082446Z"
    BACKFILL_START = "20261210T133410Z"

    def _repo(self, latest_sid="session_20261212T100000Z", mention_backfill=False,
              handoff_ts=None, grandfather_expires=None, campaign=None,
              baseline_expires=None):
        tmp = Path(tempfile.mkdtemp(prefix="fclrvolfwd_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        camp = campaign or f"FCLR-VOL-FWD-01-{self.START}"
        backfill = (
            f"Supersedes FCLR-VOL-BACKFILL-01-{self.BACKFILL_START}\n"
            if mention_backfill else ""
        )
        ts_line = f"**Timestamp:** {handoff_ts}\n" if handoff_ts else ""
        exp_line = (
            f"VOL_FWD_GRANDFATHER_EXPIRES_{grandfather_expires}\n"
            if grandfather_expires else ""
        )
        baseline_exp_line = (
            f"VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_{baseline_expires}\n"
            if baseline_expires else ""
        )
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"{ts_line}{exp_line}{baseline_exp_line}"
            f"Campaign {camp}\n"
            f"{backfill}"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir, camp

    def _write_family(self, sdir, sid, camp, skip=(), empty=(),
                      eval_session=None, recompute_match=True):
        for prefix, suffix in gate.VOL_FWD_REQUIRED:
            if any(prefix == s for s in skip):
                continue
            path = sdir / f"{prefix}{sid}{suffix}"
            if any(prefix == s for s in empty):
                path.write_text("")
                continue
            if suffix != ".json":
                path.write_text("x")
                continue
            common = {"session_id": f"session_{sid}", "campaign_id": camp}
            if prefix == "fclr_volfwd_eval_":
                payload = {**common, "session_id": eval_session or f"session_{sid}",
                           "prereg_frozen_before_outcomes": True,
                           "prereg_sha256": "0" * 64, "verdict": "NOT_SUPPORTED"}
            elif prefix == "fclr_volfwd_prereg_":
                payload = {**common, "frozen_before_outcomes": True,
                           "outcome_data_inspected_before_freeze": False,
                           "status": "FROZEN_PRE_OUTCOMES"}
            elif prefix == "fclr_volfwd_recompute_":
                payload = {**common, "all_checks_match": recompute_match}
            elif prefix == "fclr_volfwd_backfill_manifest_":
                payload = {**common, "session": f"session_{sid}",
                           "expected_files": 1310, "downloaded_verified": 410,
                           "skipped_present_verified": 900, "failed_or_unverified": 0}
            elif prefix == "fclr_volfwd_frontier_recompute_":
                payload = {**common, "panel_and_funding_complete": True}
            elif prefix == "fclr_volfwd_premium_check_":
                payload = {**common, "n_flagged": 0, "n_cells_checked": 425,
                           "all_clear": True}
            elif prefix == "fclr_volfwd_evidence_audit_":
                payload = {"session": f"session_{sid}", "campaign": camp,
                           "all_checks_match": True}
            elif prefix == "trigger_check_":
                payload = {**common, "session": f"session_{sid}", "campaign": camp,
                           "trigger_fired": True}
            elif prefix == "fclr_volfwd_execute_driver_check_":
                payload = {**common, "all_checks_match": True,
                           "checks": {n: True for n in
                                      gate.VOL_FWD_BASELINE_DRIVER_CHECKS}}
            elif prefix == "fclr_volfwd_staging_check_":
                payload = {**common, "all_checks_match": True,
                           "checks": {n: True for n in
                                      gate.VOL_FWD_BASELINE_STAGING_CHECKS}}
            elif prefix == "evidence_audit_":
                payload = {**common, "all_checks_match": True}
            else:
                payload = common
            path.write_text(json.dumps(payload))
        # EXECUTE binding: the eval must pin the session prereg file sha.
        ev_path = sdir / f"fclr_volfwd_eval_{sid}.json"
        pr_path = sdir / f"fclr_volfwd_prereg_{sid}.json"
        if ev_path.exists() and pr_path.exists():
            try:
                ev = json.loads(ev_path.read_text())
            except Exception:
                ev = None
            if isinstance(ev, dict):
                ev["prereg_sha256"] = hashlib.sha256(
                    pr_path.read_bytes()).hexdigest()
                ev_path.write_text(json.dumps(ev))

    def test_binder_pins_forward_look_set(self):
        prefixes = [p for p, _ in gate.VOL_FWD_REQUIRED]
        for want in (
            "fclr_volfwd_backfill_manifest_",
            "fclr_volfwd_frontier_recompute_",
            "fclr_volfwd_prereg_",
            "fclr_volfwd_eval_",
            "fclr_volfwd_recompute_",
            "fclr_volfwd_evidence_audit_",
            "evidence_audit_",
            "trigger_check_",
        ):
            self.assertIn(want, prefixes)

    def test_prestart_grandfathered_green(self):
        repo, sdir, camp = self._repo(
            latest_sid="session_20261212T085247Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-12T10:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        res = gate.check(repo)
        self.assertFalse(res["vol_fwd"]["required"], res["vol_fwd"])
        self.assertTrue(res["vol_fwd"]["pass"])

    def test_prestart_missing_expiry_marker_fails_closed(self):
        repo, sdir, camp = self._repo(
            latest_sid="session_20261212T085247Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-12T10:00:00Z",
        )
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertIsNone(vf["grandfather_expires_utc"])
        self.assertTrue(vf["grandfather_expired"])
        self.assertTrue(vf["required"], vf)
        self.assertFalse(vf["pass"], vf)
        self.assertTrue(any(f.startswith("VOL_FWD_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_prestart_grandfather_expired_fails_closed(self):
        # The refresh-loop escape hatch: after the announced expiry, a
        # handoff refresh that never executes the look must stop passing.
        repo, sdir, camp = self._repo(
            latest_sid="session_20261212T085247Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2027-01-09T00:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertTrue(vf["grandfather_expired"])
        self.assertTrue(vf["required"], vf)
        self.assertFalse(vf["pass"], vf)
        self.assertTrue(any(f.startswith("VOL_FWD_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_forward_set_passes(self):
        repo, sdir, camp = self._repo()
        self._write_family(sdir, "20261212T100000Z", camp)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertTrue(vf["required"], vf)
        self.assertTrue(vf["pass"], vf)
        self.assertFalse(any(f.startswith("VOL_FWD") for f in res["failures"]))
        self.assertTrue(res["pass"], res["failures"])

    def test_post_start_backfill_only_fails_closed(self):
        repo, sdir, camp = self._repo()
        self._write_family(
            sdir, "20261212T100000Z", camp,
            skip=("fclr_volfwd_frontier_recompute_", "fclr_volfwd_prereg_",
                  "fclr_volfwd_eval_", "fclr_volfwd_recompute_"),
        )
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        missing = res["vol_fwd"]["missing_required_artifacts"]
        self.assertTrue(any("fclr_volfwd_eval_" in m for m in missing))
        self.assertTrue(any(f.startswith("VOL_FWD_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_check_fails_closed(self):
        repo, sdir, camp = self._repo()
        self._write_family(sdir, "20261212T100000Z", camp, skip=("trigger_check_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertFalse(res["vol_fwd"]["has_trigger_check"])
        self.assertTrue(any(f.startswith("VOL_FWD_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_zero_byte_eval_fails_closed(self):
        repo, sdir, camp = self._repo()
        self._write_family(sdir, "20261212T100000Z", camp,
                           empty=("fclr_volfwd_eval_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["vol_fwd"]["empty_required_artifacts"])

    def test_copied_forward_eval_session_mismatch_fails_closed(self):
        # An earlier look's artifacts copied into a later session must not
        # satisfy the later look: content binds session_id to latest.
        repo, sdir, camp = self._repo(
            latest_sid="session_20270110T100000Z",
            campaign="FCLR-VOL-FWD-02-20270108T090000Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_family(sdir, "20270110T100000Z", camp,
                           eval_session="session_20261212T085247Z")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("EVAL_SESSION_MISMATCH", res["vol_fwd"]["content_failures"])
        self.assertTrue(any(f.startswith("VOL_FWD_CONTENT_INVALID")
                            for f in res["failures"]))

    def test_recompute_not_matched_fails_closed(self):
        repo, sdir, camp = self._repo()
        self._write_family(sdir, "20261212T100000Z", camp, recompute_match=False)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("RECOMPUTE_NOT_MATCHED", res["vol_fwd"]["content_failures"])

    def test_vol_fwd_supersedes_vol_backfill(self):
        repo, sdir, camp = self._repo(mention_backfill=True)
        self._write_family(sdir, "20261212T100000Z", camp)
        res = gate.check(repo)
        vbf = res["vol_backfill"]
        self.assertTrue((vbf["superseded_by"] or "").startswith("FCLR-VOL-FWD-01-"))
        self.assertFalse(vbf["required"])
        self.assertTrue(vbf["pass"])
        self.assertTrue(res["vol_fwd"]["required"], res["vol_fwd"])
        self.assertFalse(any(f.startswith("VOL_BACKFILL") for f in res["failures"]))

    # --- FCLR-VOL-FWD-02 two-phase (PREP now / EXECUTE after expiry) ------

    def _write_prep_family(self, sdir, sid, camp, premium_flagged=0,
                           prereg_frozen=True):
        for prefix, suffix in gate.VOL_FWD_PREP_REQUIRED:
            path = sdir / f"{prefix}{sid}{suffix}"
            if suffix != ".json":
                path.write_text("x")
                continue
            common = {"session_id": f"session_{sid}", "campaign_id": camp}
            if prefix == "fclr_volfwd_prereg_":
                payload = {**common, "frozen_before_outcomes": prereg_frozen,
                           "outcome_data_inspected_before_freeze": False,
                           "status": "FROZEN_PRE_OUTCOMES"}
            elif prefix == "fclr_volfwd_premium_check_":
                payload = {**common, "n_flagged": premium_flagged,
                           "n_cells_checked": 290, "all_clear": premium_flagged == 0}
            elif prefix == "fclr_volfwd_backfill_manifest_":
                _records = (
                    [{"action": "DOWNLOADED_VERIFIED",
                      "zip_sha256": f"{i:064x}",
                      "url": ("https://data.binance.vision/data/futures/um/"
                              f"daily/markPriceKlines/BTCUSDT/1h/"
                              f"BTCUSDT-1h-2026-12-{i:02d}.zip")}
                     for i in range(1, 6)]
                    + [{"action": "SKIP_PRESENT_VERIFIED"} for _ in range(900)]
                    + [{"action": "FAILED"} for _ in range(405)])
                payload = {**common, "session": f"session_{sid}",
                           "expected_files": 1310, "downloaded_verified": 5,
                           "skipped_present_verified": 900,
                           "failed_or_unverified": 405, "records": _records}
            elif prefix == "fclr_volfwd_frontier_recompute_":
                payload = {**common, "panel_and_funding_complete": False}
            elif prefix == "fclr_volfwd_evidence_audit_":
                payload = {"session": f"session_{sid}", "campaign": camp,
                           "all_checks_match": True}
            elif prefix == "trigger_check_":
                payload = {**common, "session": f"session_{sid}", "campaign": camp,
                           "trigger_fired": True}
            elif prefix == "fclr_volfwd_execute_driver_check_":
                payload = {**common, "all_checks_match": True,
                           "checks": {n: True for n in
                                      gate.VOL_FWD_BASELINE_DRIVER_CHECKS}}
            elif prefix == "fclr_volfwd_staging_check_":
                payload = {**common, "all_checks_match": True,
                           "checks": {n: True for n in
                                      gate.VOL_FWD_BASELINE_STAGING_CHECKS}}
            elif prefix == "evidence_audit_":
                payload = {**common, "all_checks_match": True}
            else:
                payload = common
            path.write_text(json.dumps(payload))

    def test_binder_pins_prep_set_and_premium_check(self):
        prep = [p for p, _ in gate.VOL_FWD_PREP_REQUIRED]
        full = [p for p, _ in gate.VOL_FWD_REQUIRED]
        for want in ("fclr_volfwd_backfill_manifest_",
                     "fclr_volfwd_frontier_recompute_",
                     "fclr_volfwd_prereg_",
                     "fclr_volfwd_premium_check_",
                     "fclr_volfwd_evidence_audit_",
                     "evidence_audit_", "trigger_check_"):
            self.assertIn(want, prep)
        # The Nov-2026 corrupt-premium incident must be inside the EXECUTE set.
        self.assertIn("fclr_volfwd_premium_check_", full)
        # Prep must never owe (or claim) an outcome evaluation.
        self.assertNotIn("fclr_volfwd_eval_", prep)
        self.assertNotIn("fclr_volfwd_recompute_", prep)

    def test_post_start_prep_set_passes_before_expiry(self):
        repo, sdir, camp = self._repo(
            latest_sid="session_20261225T030000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-25T02:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_prep_family(sdir, "20261225T030000Z", camp)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(vf["phase"], "PREP", vf)
        self.assertTrue(vf["required"], vf)
        self.assertTrue(vf["pass"], vf)
        self.assertTrue(res["pass"], res["failures"])

    def test_post_start_prep_only_fails_after_expiry(self):
        # Prep cannot become a permanent substitute for the heavy look: once
        # the handoff timestamp passes expiry, the full EXECUTE set is owed.
        repo, sdir, camp = self._repo(
            latest_sid="session_20261229T050000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2027-01-09T00:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_prep_family(sdir, "20261229T050000Z", camp)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(vf["phase"], "EXECUTE", vf)
        self.assertFalse(vf["pass"], vf)
        self.assertTrue(any("fclr_volfwd_eval_" in m
                            for m in vf["missing_required_artifacts"]))

    def test_post_start_backdated_handoff_still_executes(self):
        # A post-expiry session cannot extend PREP by backdating the handoff:
        # effective UTC takes the max(session UTC, handoff timestamp).
        repo, sdir, camp = self._repo(
            latest_sid="session_20270110T100000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-25T02:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_prep_family(sdir, "20270110T100000Z", camp)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(vf["phase"], "EXECUTE", vf)
        self.assertFalse(vf["pass"], vf)

    def test_prep_premium_flagged_fails_closed(self):
        repo, sdir, camp = self._repo(
            latest_sid="session_20261229T050000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-25T02:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_prep_family(sdir, "20261229T050000Z", camp,
                                premium_flagged=3)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("PREMIUM_CHECK_FLAGGED_UNRESOLVED",
                      res["vol_fwd"]["content_failures"])

    def test_prep_prereg_not_frozen_fails_closed(self):
        repo, sdir, camp = self._repo(
            latest_sid="session_20261229T050000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-25T02:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_prep_family(sdir, "20261229T050000Z", camp,
                                prereg_frozen=False)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("PREREG_FROZEN_FLAG",
                      res["vol_fwd"]["content_failures"])

    # --- PREP-advance-2 hardening: copy-forward dodge fails closed --------

    def _mutate_json(self, sdir, name, **updates):
        p = sdir / name
        d = json.loads(p.read_text())
        for k, v in updates.items():
            if v is _DROP:
                d.pop(k, None)
            else:
                d[k] = v
        p.write_text(json.dumps(d))

    def _prep_repo(self):
        repo, sdir, camp = self._repo(
            latest_sid="session_20261229T170000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-27T03:00:00Z",
            grandfather_expires="20270108T000000Z",
            baseline_expires="20270101T000000Z",
        )
        self._write_prep_family(sdir, "20261229T170000Z", camp)
        return repo, sdir, camp

    def test_prep_copied_forward_premium_session_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "fclr_volfwd_premium_check_20261229T170000Z.json",
                          session_id="session_20261213T002048Z")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("PREMIUM_CHECK_SESSION_MISMATCH",
                      res["vol_fwd"]["content_failures"])

    def test_prep_backfill_counts_inconsistent_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "fclr_volfwd_backfill_manifest_20261229T170000Z.json",
                          failed_or_unverified=999)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("BACKFILL_COUNTS_INCONSISTENT",
                      res["vol_fwd"]["content_failures"])

    def test_prep_frontier_without_session_id_fails_closed(self):
        # Pre-hardening frontier scripts emitted no session_id: a copied-
        # forward frontier must not satisfy a later session.
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "fclr_volfwd_frontier_recompute_20261229T170000Z.json",
                          session_id=_DROP)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("FRONTIER_SESSION_MISMATCH",
                      res["vol_fwd"]["content_failures"])

    def test_prep_audit_not_matched_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "fclr_volfwd_evidence_audit_20261229T170000Z.json",
                          all_checks_match=False)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("AUDIT_NOT_MATCHED", res["vol_fwd"]["content_failures"])

    def test_prep_trigger_not_fired_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "trigger_check_20261229T170000Z.json",
                          trigger_fired=False)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("TRIGGER_NOT_FIRED", res["vol_fwd"]["content_failures"])

    def test_prep_prereg_campaign_mismatch_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "fclr_volfwd_prereg_20261229T170000Z.json",
                          campaign_id="FCLR-VOL-FWD-01-20261212T082446Z")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("PREREG_CAMPAIGN_MISMATCH",
                      res["vol_fwd"]["content_failures"])

    def test_execute_incomplete_frontier_and_partial_premium_fail_closed(self):
        repo, sdir, camp = self._repo(
            latest_sid="session_20270110T100000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2027-01-10T10:00:00Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_family(sdir, "20270110T100000Z", camp)
        self._mutate_json(sdir, "fclr_volfwd_frontier_recompute_20270110T100000Z.json",
                          panel_and_funding_complete=False)
        self._mutate_json(sdir, "fclr_volfwd_premium_check_20270110T100000Z.json",
                          n_cells_checked=290)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("FRONTIER_INCOMPLETE_EXECUTE",
                      res["vol_fwd"]["content_failures"])
        self.assertIn("PREMIUM_CHECK_INCOMPLETE_PANEL",
                      res["vol_fwd"]["content_failures"])

    # --- PREP-advance-3 hardening: driver/staging/alias binding, PREP
    # no-outcome rule, EXECUTE prereg-sha + recompute-campaign binding ---

    def test_binder_pins_driver_and_staging_in_both_phases(self):
        for required in (gate.VOL_FWD_REQUIRED, gate.VOL_FWD_PREP_REQUIRED):
            prefixes = [p for p, _ in required]
            for want in ("fclr_volfwd_backfill_",
                         "fclr_volfwd_execute_driver_",
                         "fclr_volfwd_execute_driver_check_",
                         "fclr_volfwd_staging_check_"):
                self.assertIn(want, prefixes)

    def test_prep_missing_driver_check_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        (sdir / "fclr_volfwd_execute_driver_check_20261229T170000Z.json").unlink()
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any("fclr_volfwd_execute_driver_check_" in m
                            for m in res["vol_fwd"]["missing_required_artifacts"]))

    def test_prep_driver_check_not_matched_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "fclr_volfwd_execute_driver_check_20261229T170000Z.json",
                          all_checks_match=False)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("DRIVER_CHECK_NOT_MATCHED",
                      res["vol_fwd"]["content_failures"])

    def test_prep_staging_check_session_mismatch_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "fclr_volfwd_staging_check_20261229T170000Z.json",
                          session_id="session_20261213T020730Z")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("STAGING_CHECK_SESSION_MISMATCH",
                      res["vol_fwd"]["content_failures"])

    def test_prep_audit_alias_not_matched_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(sdir, "evidence_audit_20261229T170000Z.json",
                          all_checks_match=False)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("AUDIT_ALIAS_NOT_MATCHED",
                      res["vol_fwd"]["content_failures"])

    def test_prep_outcome_eval_present_fails_closed(self):
        # A truncated-December outcome computed during PREP must not pass,
        # even when the full PREP set is otherwise present.
        repo, sdir, camp = self._prep_repo()
        (sdir / "fclr_volfwd_eval_20261229T170000Z.json").write_text(json.dumps(
            {"session_id": "session_20261229T170000Z", "campaign_id": camp,
             "verdict": "NOT_SUPPORTED"}))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("PREP_OUTCOME_ARTIFACT_PRESENT:fclr_volfwd_eval_",
                      res["vol_fwd"]["content_failures"])

    def test_execute_eval_prereg_sha_mismatch_fails_closed(self):
        repo, sdir, camp = self._repo()
        self._write_family(sdir, "20261212T100000Z", camp)
        self._mutate_json(sdir, "fclr_volfwd_eval_20261212T100000Z.json",
                          prereg_sha256="0" * 64)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("EVAL_PREREG_SHA_MISMATCH",
                      res["vol_fwd"]["content_failures"])

    def test_execute_recompute_campaign_mismatch_fails_closed(self):
        repo, sdir, camp = self._repo()
        self._write_family(sdir, "20261212T100000Z", camp)
        self._mutate_json(sdir, "fclr_volfwd_recompute_20261212T100000Z.json",
                          campaign_id="FCLR-VOL-FWD-01-20260101T000000Z")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("RECOMPUTE_CAMPAIGN_MISMATCH",
                      res["vol_fwd"]["content_failures"])

    # --- Anti-churn hardening (2026-12-13): post-advance-7 PREP sessions
    # must land new cells or carry a new tested deliverable ---

    def _zero_download(self, sdir, stamp="20261229T170000Z"):
        self._mutate_json(
            sdir, f"fclr_volfwd_backfill_manifest_{stamp}.json",
            downloaded_verified=0, failed_or_unverified=410)

    def test_prep_zero_download_no_new_deliverable_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        vf = res["vol_fwd"]
        self.assertIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                      vf["content_failures"])
        self.assertEqual(vf["prep_downloaded_verified"], 0)
        self.assertEqual(vf["prep_new_check_names"], [])

    def _add_check(self, sdir, fname, name, value=True):
        p = sdir / fname
        d = json.loads(p.read_text())
        d.setdefault("checks", {})[name] = value
        p.write_text(json.dumps(d))

    def test_prep_zero_download_with_new_deliverable_passes(self):
        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        self._add_check(
            sdir, "fclr_volfwd_execute_driver_check_20261229T170000Z.json",
            "prep_advance69_new_gate_check")
        # Source-backed with a real (non-comment, non-constant) assignment.
        fn = "_check_prep_advance69_new_gate_check"
        (sdir / "fclr_volfwd_execute_driver_20261229T170000Z.py").write_text(
            f"def {fn}():\n"
            "    return True\n\n"
            'checks["prep_advance69_new_gate_check"] = ' + fn + '()\n')
        self._mutate_json(
            sdir, "trigger_check_20261229T170000Z.json",
            new_tested_deliverable="new gate check landed",
            new_deliverable_checks_passed=True)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(vf["prep_new_check_names"],
                         ["prep_advance69_new_gate_check"], vf)
        self.assertEqual(vf["prep_unbacked_new_check_names"], [], vf)
        self.assertEqual(vf["prep_missing_baseline_checks"], [], vf)
        self.assertTrue(vf["pass"], vf)
        self.assertTrue(res["pass"], res["failures"])

    def test_prep_comment_only_new_check_fails_closed(self):
        # A comment mentioning the new check is not a real implementation:
        # the gate must fail closed and mark the check unbacked.
        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        self._add_check(
            sdir, "fclr_volfwd_execute_driver_check_20261229T170000Z.json",
            "prep_advance69_new_gate_check")
        (sdir / "fclr_volfwd_execute_driver_20261229T170000Z.py").write_text(
            '# prep_advance69_new_gate_check implemented + tested\n')
        self._mutate_json(
            sdir, "trigger_check_20261229T170000Z.json",
            new_tested_deliverable="new gate check landed",
            new_deliverable_checks_passed=True)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertFalse(res["pass"], vf)
        self.assertIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                      vf["content_failures"])
        self.assertEqual(vf["prep_new_check_names"], [], vf)
        self.assertEqual(vf["prep_unbacked_new_check_names"],
                         ["prep_advance69_new_gate_check"], vf)

    def test_prep_new_check_without_trigger_flag_fails_closed(self):
        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        self._add_check(
            sdir, "fclr_volfwd_execute_driver_check_20261229T170000Z.json",
            "prep_advance69_new_gate_check")
        fn = "_check_prep_advance69_new_gate_check"
        (sdir / "fclr_volfwd_execute_driver_20261229T170000Z.py").write_text(
            f"def {fn}():\n"
            "    return True\n\n"
            'checks["prep_advance69_new_gate_check"] = ' + fn + '()\n')
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                      res["vol_fwd"]["content_failures"])

    def test_prep_json_only_fake_new_check_fails_closed(self):
        # Hand-edited JSON check name with unchanged driver code must not
        # qualify as a new tested deliverable (unbacked).
        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        self._add_check(
            sdir, "fclr_volfwd_execute_driver_check_20261229T170000Z.json",
            "prep_advance69_new_gate_check")
        self._mutate_json(
            sdir, "trigger_check_20261229T170000Z.json",
            new_tested_deliverable="new gate check landed",
            new_deliverable_checks_passed=True)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertFalse(res["pass"], vf)
        self.assertIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                      vf["content_failures"])
        self.assertEqual(vf["prep_new_check_names"], [], vf)
        self.assertEqual(vf["prep_unbacked_new_check_names"],
                         ["prep_advance69_new_gate_check"], vf)

    def test_prep_new_check_in_wrong_source_fails_closed(self):
        # A driver check name appearing only in the staging .py is unbacked.
        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        self._add_check(
            sdir, "fclr_volfwd_execute_driver_check_20261229T170000Z.json",
            "prep_advance69_new_gate_check")
        (sdir / "fclr_volfwd_staging_check_20261229T170000Z.py").write_text(
            '# prep_advance69_new_gate_check\n')
        self._mutate_json(
            sdir, "trigger_check_20261229T170000Z.json",
            new_tested_deliverable="new gate check landed",
            new_deliverable_checks_passed=True)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertFalse(res["pass"], vf)
        self.assertEqual(vf["prep_new_check_names"], [], vf)
        self.assertEqual(vf["prep_unbacked_new_check_names"],
                         ["prep_advance69_new_gate_check"], vf)

    def test_prep_claimed_downloads_without_records_fails_closed(self):
        # Integer downloaded_verified alone is fabricable: records must
        # evidence exactly that many DOWNLOADED_VERIFIED sha+URL records.
        repo, sdir, _ = self._prep_repo()
        self._mutate_json(
            sdir, "fclr_volfwd_backfill_manifest_20261229T170000Z.json",
            downloaded_verified=15, failed_or_unverified=395)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertFalse(res["pass"], vf)
        self.assertIn("PREP_DOWNLOAD_NOT_EVIDENCED_BY_RECORDS",
                      vf["content_failures"])
        self.assertIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                      vf["content_failures"])
        self.assertEqual(vf["prep_download_records_evidenced"], 5, vf)

    def test_prep_dropped_baseline_check_fails_closed(self):
        # Silently dropping a failing baseline check must not pass, even
        # with evidenced downloads intact.
        repo, sdir, _ = self._prep_repo()
        p = sdir / "fclr_volfwd_execute_driver_check_20261229T170000Z.json"
        d = json.loads(p.read_text())
        d["checks"].pop("cli_preflight_complete_exit0")
        p.write_text(json.dumps(d))
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertFalse(res["pass"], vf)
        self.assertIn("PREP_BASELINE_CHECKS_MISSING",
                      vf["content_failures"])
        self.assertEqual(vf["prep_missing_baseline_checks"],
                         ["cli_preflight_complete_exit0"], vf)

    def test_prep_baseline_session_exempt_from_anti_churn(self):
        # Baseline ratchets to the latest landed deliverable session
        # (advance-8); derive it from the gate constant, never hard-code.
        _base_sid = gate.VOL_FWD_ANTI_CHURN_BASELINE_SESSION
        _base_stamp = _base_sid.removeprefix("session_")
        repo, sdir, camp = self._repo(
            latest_sid=_base_sid,
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-13T14:44:16Z",
            grandfather_expires="20270108T000000Z",
        )
        self._write_prep_family(sdir, _base_stamp, camp)
        self._mutate_json(
            sdir, f"fclr_volfwd_backfill_manifest_{_base_stamp}.json",
            downloaded_verified=0, failed_or_unverified=410)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(vf["phase"], "PREP", vf)
        self.assertNotIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                         vf["content_failures"])
        self.assertTrue(vf["pass"], vf)

    def test_prep_baseline_exemption_time_boxed(self):
        # Bottleneck removal (2026-12-14): the baseline exemption used to be
        # unbounded, so a handoff-only refresh with the baseline still as
        # latest session passed forever (WAIT/verify-and-stop loop). With a
        # VOL_FWD_BASELINE_GRANDFATHER_EXPIRES marker, anti-churn applies to
        # the baseline session itself once effective UTC passes it.
        _base_sid = gate.VOL_FWD_ANTI_CHURN_BASELINE_SESSION
        _base_stamp = _base_sid.removeprefix("session_")
        camp = "FCLR-VOL-FWD-02-20261212T091813Z"
        # Before expiry: announcing refresh stays green (exempt).
        repo, sdir, _ = self._repo(
            latest_sid=_base_sid, campaign=camp,
            handoff_ts="2026-12-25T02:00:00Z",
            grandfather_expires="20270108T000000Z",
            baseline_expires="20261230T000000Z")
        self._write_prep_family(sdir, _base_stamp, camp)
        self._mutate_json(
            sdir, f"fclr_volfwd_backfill_manifest_{_base_stamp}.json",
            downloaded_verified=0, failed_or_unverified=410)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(vf["baseline_grandfather_expires_utc"],
                         "20261230T000000Z", vf)
        self.assertFalse(vf["baseline_grandfather_expired"], vf)
        self.assertNotIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                         vf["content_failures"])
        self.assertTrue(vf["pass"], vf)
        # After expiry with no new heavy session: idle refresh fails closed.
        repo, sdir, _ = self._repo(
            latest_sid=_base_sid, campaign=camp,
            handoff_ts="2026-12-26T00:00:00Z",
            grandfather_expires="20270108T000000Z",
            baseline_expires="20261225T000000Z")
        self._write_prep_family(sdir, _base_stamp, camp)
        self._mutate_json(
            sdir, f"fclr_volfwd_backfill_manifest_{_base_stamp}.json",
            downloaded_verified=0, failed_or_unverified=410)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(vf["phase"], "PREP", vf)
        self.assertTrue(vf["baseline_grandfather_expired"], vf)
        self.assertIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                      vf["content_failures"])
        self.assertFalse(vf["pass"], vf)
        self.assertFalse(res["pass"], vf)


    def _make_prep_with_new_check(self, sdir, stamp,
                                 check="prep_advance77_chain_link_and_gate_baseline_ratchet"):
        self._add_check(
            sdir, f"fclr_volfwd_execute_driver_check_{stamp}.json", check)
        fn = "_check_" + check
        # Real implementation (not a comment/constant): the gate requires a
        # non-comment checks["<name>"] = <non-literal> assignment.
        (sdir / f"fclr_volfwd_execute_driver_{stamp}.py").write_text(
            f"def {fn}():\n"
            "    # genuine chain-link / gate-baseline ratchet check\n"
            "    return True\n\n"
            f'checks["{check}"] = {fn}()\n')
        self._mutate_json(
            sdir, f"trigger_check_{stamp}.json",
            new_tested_deliverable="prep advance-75 chain link and gate baseline ratchet",
            new_deliverable_checks_passed=True)

    def test_vol_fwd_baseline_ratcheted_to_advance100(self):
        # Item 81 / PREP-advance-100 IS LANDED
        # (session_20270101T234210Z/121). The genuine anti-churn baseline
        # remains session_20261229T161500Z/112-21 (the prior ratchet), while
        # the current driver-kind baseline set is 121 including
        # prep_advance99 and excluding prep_advance100. The quarantined
        # attempts are not baselines and must not be selected. This test
        # pins the 121/99 ratchet.
        self.assertEqual(gate.VOL_FWD_ANTI_CHURN_BASELINE_SESSION,
                         "session_20261229T161500Z")
        self.assertEqual(len(gate.VOL_FWD_BASELINE_DRIVER_CHECKS), 122)
        self.assertEqual(len(gate.VOL_FWD_BASELINE_STAGING_CHECKS), 21)
        self.assertIn(
            "prep_advance89_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance90_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance91_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance92_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance93_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance94_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance95_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance96_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance97_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance98_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance99_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance100_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertNotIn(
            "prep_advance101_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn("session_20261227T220000Z",
                      gate.VOL_FWD_QUARANTINED_SESSION_IDS)
        self.assertNotIn("session_20261227T201000Z",
                         gate.VOL_FWD_QUARANTINED_SESSION_IDS)
        for name in (
            "look3_execute_preflight_boundary_all_checks_match",
            "look3_execute_staging_boundary_all_checks_match",
            "look3_execute_staging_pipeline_e2e_all_checks_match",
            "look3_execute_preflight_repair_required_at_gate",
            "look3_execute_preflight_incomplete_frontier_refuses_at_gate",
            "look3_execute_preflight_missing_premium_cells_flags_at_gate",
            "look3_execute_preflight_funding_readiness_refuses_at_gate",
            "look3_execute_preflight_budget_exhaustion_refuses_at_gate",
            "look3_execute_preflight_premium_sha_drift_refuses_at_gate",
            "look3_execute_preflight_frontier_sha_drift_refuses_at_gate",
            "look3_execute_driver_premium_sha_binding_refuses_at_gate",
            "look3_execute_driver_frontier_sha_binding_refuses_at_gate",
            "look3_execute_driver_every_prior_prep_chain_link_bound",
            "prep_newest_chain_link_bound_in_driver_and_audit",
            "prep_premium_binding_425_zero_flagged_and_pinned",
            "prep_premium_binding_425_also_pins_backfill_and_frontier",
            "prep_all_prior_advance_chain_links_bound",
            "prep_advance44_chain_link_and_gate_baseline_ratchet",
            "prep_advance45_chain_link_and_gate_baseline_ratchet",
            "prep_advance46_chain_link_and_gate_baseline_ratchet",
            "prep_advance47_chain_link_and_gate_baseline_ratchet",
            "prep_advance48_chain_link_and_gate_baseline_ratchet",
            "prep_advance49_chain_link_and_gate_baseline_ratchet",
            "prep_advance50_chain_link_and_gate_baseline_ratchet",
            "prep_advance51_chain_link_and_gate_baseline_ratchet",
            "prep_advance53_chain_link_and_gate_baseline_ratchet",
            "prep_advance54_chain_link_and_gate_baseline_ratchet",
            "prep_advance55_chain_link_and_gate_baseline_ratchet",
            "prep_advance56_chain_link_and_gate_baseline_ratchet",
            "prep_advance57_chain_link_and_gate_baseline_ratchet",
            "prep_advance58_chain_link_and_gate_baseline_ratchet",
            "prep_advance59_chain_link_and_gate_baseline_ratchet",
            "prep_advance60_chain_link_and_gate_baseline_ratchet",
            "prep_advance61_chain_link_and_gate_baseline_ratchet",
            "prep_advance62_chain_link_and_gate_baseline_ratchet",
            "prep_advance63_chain_link_and_gate_baseline_ratchet",
            "prep_advance64_chain_link_and_gate_baseline_ratchet",
            "prep_advance65_chain_link_and_gate_baseline_ratchet",
            "prep_advance66_chain_link_and_gate_baseline_ratchet",
            "prep_advance67_chain_link_and_gate_baseline_ratchet",
            "prep_advance68_chain_link_and_gate_baseline_ratchet",
            "prep_advance69_chain_link_and_gate_baseline_ratchet",
            "prep_advance70_chain_link_and_gate_baseline_ratchet",
            "prep_advance71_chain_link_and_gate_baseline_ratchet",
            "prep_advance72_chain_link_and_gate_baseline_ratchet",
            "prep_advance73_chain_link_and_gate_baseline_ratchet",
            "prep_advance74_chain_link_and_gate_baseline_ratchet",
            "prep_advance75_chain_link_and_gate_baseline_ratchet",
            "prep_advance76_chain_link_and_gate_baseline_ratchet",
            "prep_advance77_chain_link_and_gate_baseline_ratchet",
            "prep_advance78_chain_link_and_gate_baseline_ratchet",
            "prep_advance79_chain_link_and_gate_baseline_ratchet",
            "prep_advance80_chain_link_and_gate_baseline_ratchet",
            "prep_advance81_chain_link_and_gate_baseline_ratchet",
            "prep_advance82_chain_link_and_gate_baseline_ratchet",
            "prep_advance83_chain_link_and_gate_baseline_ratchet",
            "prep_advance84_chain_link_and_gate_baseline_ratchet",
            "prep_advance85_chain_link_and_gate_baseline_ratchet",
            "prep_advance86_chain_link_and_gate_baseline_ratchet",
            "prep_advance87_chain_link_and_gate_baseline_ratchet",
            "prep_advance88_chain_link_and_gate_baseline_ratchet",
        ):
            self.assertIn(name, gate.VOL_FWD_BASELINE_DRIVER_CHECKS
                          | gate.VOL_FWD_BASELINE_STAGING_CHECKS)

    def test_quarantined_111_21_copyforward_fails_closed(self):
        # The quarantined 220000Z/111-21, 001000Z/112 and
        # 133811Z/111-21 attempts carry prep_advance89 as a hardcoded JSON
        # true/false entry or a copied driver block. Even if a future agent
        # regenerates the JSON as true and adds a real function/assignment,
        # the gate must still fail closed because the session id is
        # quarantined. 133811Z is the copy-forward falsely promoted to a
        # genuine baseline by commit 197f84822; that promotion is reverted.
        for quarantined in ("20261227T220000Z", "20261228T001000Z",
                            "20261228T133811Z"):
            repo, sdir, camp = self._repo(
                latest_sid=f"session_{quarantined}",
                campaign="FCLR-VOL-FWD-02-20261212T091813Z",
                handoff_ts="2026-12-28T01:00:00Z",
                grandfather_expires="20270108T000000Z",
            )
            self._write_prep_family(sdir, quarantined, camp)
            self._zero_download(sdir, quarantined)
            self._add_check(
                sdir,
                f"fclr_volfwd_execute_driver_check_{quarantined}.json",
                "prep_advance89_chain_link_and_gate_baseline_ratchet",
            )
            fn = "_check_prep_advance89_chain_link_and_gate_baseline_ratchet"
            (sdir / f"fclr_volfwd_execute_driver_{quarantined}.py").write_text(
                f"def {fn}():\n"
                "    # genuine chain-link / gate-baseline ratchet check\n"
                "    return True\n\n"
                f'checks["prep_advance89_chain_link_and_gate_baseline_ratchet"] = {fn}()\n')
            res = gate.check(repo)
            vf = res["vol_fwd"]
            self.assertFalse(res["pass"], vf)
            self.assertIn("PREP_SESSION_QUARANTINED", vf["content_failures"])
            self.assertEqual(vf.get("quarantined_session"),
                             f"session_{quarantined}")
        self.assertIn("session_20261228T133811Z",
                      gate.VOL_FWD_QUARANTINED_SESSION_IDS)
        self.assertIn(
            "prep_advance89_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance90_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance91_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance92_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance94_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance95_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance96_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance97_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance97_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance98_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance99_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertIn(
            "prep_advance100_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertNotIn(
            "prep_advance101_chain_link_and_gate_baseline_ratchet",
            gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
        self.assertEqual(len(gate.VOL_FWD_BASELINE_DRIVER_CHECKS), 122)

    def test_copy_forward_baseline_set_fails_closed(self):
        # Copy-forward dodge: rebounding the full 57/14 baseline set with
        # zero downloads must not satisfy a later PREP session's anti-churn
        # test. Item 10 is baseline, so a copy of advance-28 that lacks it
        # must also fail with PREP_BASELINE_CHECKS_MISSING.
        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertFalse(vf["pass"], vf)
        self.assertIn("PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE",
                      vf["content_failures"])
        self.assertEqual(vf["prep_new_check_names"], [], vf)

        repo, sdir, _ = self._prep_repo()
        self._zero_download(sdir)
        self._add_check(
            sdir, "fclr_volfwd_staging_check_20261229T170000Z.json",
            "look3_execute_staging_pipeline_e2e_all_checks_match",
            value=False)
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertFalse(vf["pass"], vf)
        self.assertIn("PREP_BASELINE_CHECKS_MISSING",
                      vf["content_failures"])
        self.assertIn("look3_execute_staging_pipeline_e2e_all_checks_match",
                      vf["prep_missing_baseline_checks"])

    def test_prep_adv100_new_check_beyond_ratcheted_baseline_passes(self):
        # Item 81 / PREP-advance-100 IS LANDED
        # (session_20270101T234210Z/121). The next mandatory new check beyond
        # the genuine current baseline is prep_advance100 (check 100);
        # item 81's prep_advance99 is now IN the 121-check baseline. This
        # synthetic case uses prep_advance100 as a genuinely new driver-kind
        # check beyond the 121-check baseline in the synthetic repo, real
        # function/assignment (not a comment), source-backed and
        # trigger-named; it passes anti-churn with zero downloads.
        repo, sdir, camp = self._repo(
            latest_sid="session_20261229T170000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-28T00:00:00Z",
            grandfather_expires="20270108T000000Z",
            baseline_expires="20270101T000000Z",
        )
        self._write_prep_family(sdir, "20261229T170000Z", camp)
        self._zero_download(sdir, "20261229T170000Z")
        self._make_prep_with_new_check(sdir, "20261229T170000Z",
                                       "prep_advance101_chain_link_and_gate_baseline_ratchet")
        res = gate.check(repo)
        vf = res["vol_fwd"]
        self.assertEqual(
            vf["prep_new_check_names"],
            ["prep_advance101_chain_link_and_gate_baseline_ratchet"], vf)
        self.assertEqual(vf["prep_unbacked_new_check_names"], [], vf)
        self.assertTrue(vf["pass"], vf)
        self.assertTrue(res["pass"], res["failures"])

    def test_prep_phase_boundary_uses_20270108_not_20261221(self):
        # 2026-12-17 marker fix: a legitimate PREP on 2026-12-22 must stay
        # PREP under the 20270108 phase boundary; the old 20261221 marker
        # would wrongly flip it to EXECUTE and fail before the 2027-01-08
        # look-2 EXECUTE date.
        common = dict(
            latest_sid="session_20261222T100000Z",
            campaign="FCLR-VOL-FWD-02-20261212T091813Z",
            handoff_ts="2026-12-22T10:00:00Z",
            baseline_expires="20261221T000000Z",
        )
        repo, sdir, camp = self._repo(
            grandfather_expires="20270108T000000Z", **common)
        self._write_prep_family(sdir, "20261222T100000Z", camp)
        self._make_prep_with_new_check(sdir, "20261222T100000Z")
        res = gate.check(repo)
        self.assertEqual(res["vol_fwd"]["phase"], "PREP", res["vol_fwd"])
        self.assertTrue(res["pass"], res["failures"])

        repo, sdir, camp = self._repo(
            grandfather_expires="20261221T000000Z", **common)
        self._write_prep_family(sdir, "20261222T100000Z", camp)
        self._make_prep_with_new_check(sdir, "20261222T100000Z")
        res = gate.check(repo)
        self.assertEqual(res["vol_fwd"]["phase"], "EXECUTE", res["vol_fwd"])
        self.assertFalse(res["pass"], res["failures"])


if __name__ == "__main__":
    unittest.main()
