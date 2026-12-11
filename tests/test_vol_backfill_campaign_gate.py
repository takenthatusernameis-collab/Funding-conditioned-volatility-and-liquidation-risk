#!/usr/bin/env python3
"""FCLR-VOL-BACKFILL-01 handoff heavy-work gate regression.

tmp-isolated, read-only, no network, no parquet/outcome reads, no real
research_state writes. Pins the binder for the ACTIVE rank-0 campaign: once
FCLR-VOL-BACKFILL-01 (Binance Vision backfill of the exact missing cache
cells blocking the disjoint-block frontier, frontier recompute, outcome-blind
prereg, heavy disjoint-block evaluation) starts, a post-start session cannot
dodge the heavy work with a trigger-only, prose-only, probe-only,
backfill-only, prereg-only, or verify-and-stop session. It must emit the
backfill manifest, frontier-recompute triad, prereg, evaluation triad,
independent recompute, evidence audit, gate-critical evidence_audit_ alias,
and trigger check, with no zero-byte placeholders. Also pins the bottleneck
removal: FCLR-VOL-BACKFILL-01 supersedes the FCLR-NEXT-SOURCE-DISCOVERY-02
binder, whose sweep already executed (0/8 pass), so a successor session is
no longer forced to re-probe the same dead endpoints. Sessions predating the
campaign are grandfathered so the refresh that announces it stays green.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL / "scripts"))

import check_handoff_heavywork_gate as gate  # noqa: E402


class TestVolBackfillCampaignGate(unittest.TestCase):
    START = "20261210T140000Z"
    DISC02_START = "20261210T125815Z"

    def _repo(self, latest_sid="session_20261210T150000Z", mention_disc02=False,
              handoff_ts=None, grandfather_expires=None):
        tmp = Path(tempfile.mkdtemp(prefix="fclrvolbackfill_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        disc02 = (
            f"Supersedes FCLR-NEXT-SOURCE-DISCOVERY-02-{self.DISC02_START}\n"
            if mention_disc02 else ""
        )
        ts_line = f"**Timestamp:** {handoff_ts}\n" if handoff_ts else ""
        exp_line = (
            f"VOL_BACKFILL_GRANDFATHER_EXPIRES_{grandfather_expires}\n"
            if grandfather_expires else ""
        )
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"{ts_line}{exp_line}"
            f"Campaign FCLR-VOL-BACKFILL-01-{self.START}\n"
            f"{disc02}"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_family(self, sdir, sid, skip=(), empty=()):
        for prefix, suffix in gate.VOL_BACKFILL_REQUIRED:
            if any(prefix == s for s in skip):
                continue
            path = sdir / f"{prefix}{sid}{suffix}"
            if any(prefix == s for s in empty):
                path.write_text("")
                continue
            if suffix != ".json":
                path.write_text("x")
                continue
            common = {
                "experiment_id": "FCLR-VOL-BACKFILL-01",
                "session_id": f"session_{sid}",
            }
            if prefix == "fclr_volbackfill01_eval_":
                payload = {**common, "status": "COMPLETE", "verdict": "NOT_SUPPORTED"}
            elif prefix == "fclr_volbackfill01_recompute_":
                payload = {**common, "all_checks_match": True}
            elif prefix == "trigger_check_":
                payload = {**common, "fired": False}
            else:
                payload = common
            path.write_text(json.dumps(payload))

    def test_binder_pins_backfill_frontier_eval_recompute(self):
        prefixes = [p for p, _ in gate.VOL_BACKFILL_REQUIRED]
        for want in (
            "fclr_volbackfill01_backfill_manifest_",
            "fclr_volbackfill01_frontier_recompute_",
            "fclr_volbackfill01_prereg_",
            "fclr_volbackfill01_eval_",
            "fclr_volbackfill01_recompute_",
        ):
            self.assertIn(want, prefixes)

    def test_binder_requires_gate_alias_and_trigger_check(self):
        prefixes = [p for p, _ in gate.VOL_BACKFILL_REQUIRED]
        self.assertIn("evidence_audit_", prefixes)
        self.assertIn("trigger_check_", prefixes)

    def test_prestart_session_grandfathered_green(self):
        repo, sdir = self._repo(
            latest_sid="session_20261210T125815Z",
            handoff_ts="2026-12-11T05:00:00Z",
            grandfather_expires="20261211T060000Z",
        )
        self._write_family(sdir, "20261210T125815Z")
        res = gate.check(repo)
        self.assertFalse(res["vol_backfill"]["required"])
        self.assertTrue(res["vol_backfill"]["pass"])

    def test_prestart_missing_expiry_marker_fails_closed(self):
        # Deleting the VOL_BACKFILL_GRANDFATHER_EXPIRES marker must not
        # restore an unbounded grandfather: no marker = expired = required.
        repo, sdir = self._repo(
            latest_sid="session_20261210T125815Z",
            handoff_ts="2026-12-11T05:00:00Z",
        )
        res = gate.check(repo)
        vbf = res["vol_backfill"]
        self.assertIsNone(vbf["grandfather_expires_utc"])
        self.assertTrue(vbf["grandfather_expired"])
        self.assertTrue(vbf["required"], vbf)
        self.assertFalse(vbf["pass"], vbf)
        self.assertTrue(any(f.startswith("VOL_BACKFILL_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_prestart_grandfather_not_yet_expired_green(self):
        repo, sdir = self._repo(
            latest_sid="session_20261210T125815Z",
            handoff_ts="2026-12-11T05:00:00Z",
            grandfather_expires="20261211T060000Z",
        )
        res = gate.check(repo)
        vbf = res["vol_backfill"]
        self.assertEqual(vbf["grandfather_expires_utc"], "20261211T060000Z")
        self.assertFalse(vbf["grandfather_expired"])
        self.assertFalse(vbf["required"])
        self.assertTrue(vbf["pass"])

    def test_prestart_grandfather_expired_fails_closed(self):
        # The refresh-loop escape hatch: successive handoff refreshes that
        # never create a post-start session must stop passing once the
        # announced grandfather expiry has passed.
        repo, sdir = self._repo(
            latest_sid="session_20261210T125815Z",
            handoff_ts="2026-12-11T07:00:00Z",
            grandfather_expires="20261211T060000Z",
        )
        res = gate.check(repo)
        vbf = res["vol_backfill"]
        self.assertTrue(vbf["grandfather_expired"])
        self.assertTrue(vbf["required"], vbf)
        self.assertFalse(vbf["pass"], vbf)
        self.assertTrue(vbf["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("VOL_BACKFILL_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_poststart_after_expiry_full_heavy_set_passes(self):
        repo, sdir = self._repo(
            handoff_ts="2026-12-11T07:00:00Z",
            grandfather_expires="20261211T060000Z",
        )
        self._write_family(sdir, "20261210T150000Z")
        res = gate.check(repo)
        vbf = res["vol_backfill"]
        self.assertTrue(vbf["required"], vbf)
        self.assertTrue(vbf["pass"], vbf)
        self.assertFalse(any(f.startswith("VOL_BACKFILL") for f in res["failures"]))

    def test_post_start_full_heavy_set_passes(self):
        repo, sdir = self._repo()
        self._write_family(sdir, "20261210T150000Z")
        res = gate.check(repo)
        self.assertTrue(res["vol_backfill"]["required"], res["vol_backfill"])
        self.assertTrue(res["vol_backfill"]["pass"], res["vol_backfill"])
        self.assertFalse(any(f.startswith("VOL_BACKFILL") for f in res["failures"]))
        # Generic new-style path: evidence_audit_ alias + fclr_volbackfill01_*
        # quant artifacts must satisfy the Phase-B/C alternative, so a
        # complete vol-backfill session needs no cargo-culted rca011_* bundle.
        self.assertTrue(res["pass"], res["failures"])
        self.assertFalse(any(f.startswith("HEAVY_SESSION") for f in res["failures"]))

    def test_post_start_backfill_only_fails_closed(self):
        # The exact escape hatch this campaign removes: download the backfill,
        # then stop before frontier recompute / prereg / evaluation.
        repo, sdir = self._repo()
        self._write_family(
            sdir, "20261210T150000Z",
            skip=("fclr_volbackfill01_frontier_recompute_",
                  "fclr_volbackfill01_prereg_",
                  "fclr_volbackfill01_eval_",
                  "fclr_volbackfill01_recompute_"),
        )
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["vol_backfill"]["required"])
        missing = res["vol_backfill"]["missing_required_artifacts"]
        self.assertTrue(any("fclr_volbackfill01_eval_" in m for m in missing))
        self.assertTrue(any("fclr_volbackfill01_frontier_recompute_" in m for m in missing))
        self.assertTrue(any(f.startswith("VOL_BACKFILL_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_check_fails_closed(self):
        repo, sdir = self._repo()
        self._write_family(sdir, "20261210T150000Z", skip=("trigger_check_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertFalse(res["vol_backfill"]["has_trigger_check"])
        self.assertTrue(any(f.startswith("VOL_BACKFILL_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_zero_byte_eval_fails_closed(self):
        repo, sdir = self._repo()
        self._write_family(sdir, "20261210T150000Z",
                           empty=("fclr_volbackfill01_eval_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["vol_backfill"]["empty_required_artifacts"])

    def test_vol_backfill_supersedes_discovery_02(self):
        # Handoff mentions both campaigns; a post-DISC02-start session that
        # carries the VOL-BACKFILL set must NOT be failed for lacking the
        # already-executed discovery-02 re-probe set.
        repo, sdir = self._repo(mention_disc02=True)
        self._write_family(sdir, "20261210T150000Z")
        res = gate.check(repo)
        nsd2 = res["next_source_discovery_02"]
        self.assertTrue(nsd2["superseded_by"].startswith("FCLR-VOL-BACKFILL-01-"))
        self.assertFalse(nsd2["required"])
        self.assertTrue(nsd2["pass"])
        self.assertTrue(res["vol_backfill"]["required"])
        self.assertFalse(any(f.startswith("NEXT_SOURCE_DISCOVERY_02")
                             for f in res["failures"]))


if __name__ == "__main__":
    unittest.main()
