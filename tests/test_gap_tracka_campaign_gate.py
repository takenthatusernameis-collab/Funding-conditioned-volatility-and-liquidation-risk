"""FCLR-GAP-TRACKA-01 campaign gate regression.

tmp-isolated, read-only, no network, no parquet/outcome reads, no real
research_state writes. Pins the invariant that once FCLR-GAP-TRACKA-01 (the
rank-0 observed-liquidation confirmatory campaign) starts, a post-start session
cannot satisfy the heavy-work gate with a trigger-only, prose-only, audit-only,
prereg-only, verify-and-stop, or arbitrary recompute_* session. It must emit the
outcome-blind prereg freeze, the heavy 3-block confirmatory evaluation triad, the
independent stdlib recompute, the evidence audit, the gate-critical
evidence_audit_ alias, and a trigger check, with no zero-byte placeholders and
conforming content. Sessions predating the campaign start are grandfathered.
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


class TestGapTrackaCampaignGate(unittest.TestCase):
    START = "20261128T163300Z"
    CAMPAIGN = "FCLR-GAP-TRACKA-01-20261128T163300Z"

    def _repo(self, latest_sid="session_20261129T000000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclrgapt_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the GAP-TRACKA contract is tested.
        base = repo / "research_state" / "session_20261116T035833Z"
        base.mkdir()
        for name in (
            "rca011_feature_attribution_x.json",
            "rca011_impl_crosscheck_x.json",
            "rca011_sealed_bridge_x.md",
            "prereg_template_trigger_gated_x.json",
            "program_power_synthesis_x.md",
        ):
            (base / name).write_text("x")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign {self.CAMPAIGN}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_full_package(self, sdir, utc):
        sid = f"session_{utc}"
        # prereg
        (sdir / f"fclr_gapt01_prereg_{utc}.json").write_text(json.dumps({
            "experiment_id": "FCLR-GAP-TRACKA-01", "session_id": sid,
            "frozen_before_outcomes": True,
            "outcome_data_inspected_before_freeze": False,
            "design": {"kind": "walk_forward_3block"},
        }))
        (sdir / f"fclr_gapt01_prereg_{utc}.md").write_text("x")
        # eval
        (sdir / f"fclr_gapt01_eval_{utc}.py").write_text("x")
        (sdir / f"fclr_gapt01_eval_{utc}.json").write_text(json.dumps({
            "experiment_id": "FCLR-GAP-TRACKA-01", "session_id": sid,
            "status": "NOT_SUPPORTED", "holdout_opened": True,
            "verdict": "NOT_SUPPORTED",
        }))
        (sdir / f"fclr_gapt01_eval_{utc}.md").write_text("x")
        # recompute
        (sdir / f"fclr_gapt01_recompute_{utc}.py").write_text("x")
        (sdir / f"fclr_gapt01_recompute_{utc}.json").write_text(json.dumps({
            "experiment_id": "FCLR-GAP-TRACKA-01", "session_id": sid,
            "all_checks_match": True,
        }))
        # evidence audit + alias
        (sdir / f"fclr_gapt01_evidence_audit_{utc}.json").write_text(json.dumps({
            "experiment_id": "FCLR-GAP-TRACKA-01", "session_id": sid,
            "audit_pass": True, "unresolved_blockers": [],
            "verdict": "NOT_SUPPORTED",
        }))
        (sdir / f"fclr_gapt01_evidence_audit_{utc}.md").write_text("x")
        (sdir / f"evidence_audit_{utc}.json").write_text(json.dumps({
            "experiment_id": "FCLR-GAP-TRACKA-01", "session_id": sid,
            "audit_pass": True, "verdict": "NOT_SUPPORTED",
        }))
        # trigger
        (sdir / f"trigger_check_{utc}.json").write_text(json.dumps({
            "experiment_id": "FCLR-GAP-TRACKA-01", "session_id": sid,
            "external_trigger_required": False, "fired": False,
        }))

    def test_post_start_audit_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "evidence_audit_20261129T000000Z.json").write_text("{}")
        (sdir / "trigger_check_20261129T000000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["gap_tracka"]["required"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_verify_and_stop_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "trigger_check_20261129T000000Z.json").write_text("{}")
        (sdir / "recompute_stopgap_20261129T000000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_file_fails_closed(self):
        repo, sdir = self._repo()
        self._write_full_package(sdir, "20261129T000000Z")
        victim = next(p for p in sdir.iterdir()
                      if p.name.startswith("fclr_gapt01_eval_") and p.suffix == ".py")
        victim.write_text("")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["gap_tracka"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_placeholder_content_fails_closed(self):
        repo, sdir = self._repo()
        self._write_full_package(sdir, "20261129T000000Z")
        # Corrupt the prereg: not frozen before outcomes.
        (sdir / "fclr_gapt01_prereg_20261129T000000Z.json").write_text(json.dumps({
            "experiment_id": "FCLR-GAP-TRACKA-01",
            "session_id": "session_20261129T000000Z",
            "frozen_before_outcomes": False,
            "outcome_data_inspected_before_freeze": False,
            "design": {"kind": "walk_forward_3block"},
        }))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_CONTENT_INVALID")
                            for f in res["failures"]))

    def test_post_start_full_package_passes(self):
        repo, sdir = self._repo()
        self._write_full_package(sdir, "20261129T000000Z")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["gap_tracka"]["required"])
        self.assertTrue(res["gap_tracka"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261128T152731Z")
        (sdir / "evidence_audit_20261128T152731Z.json").write_text("{}")
        (sdir / "recompute_handoff_gate_alignment_20261128T152731Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["gap_tracka"]["required"])
        self.assertTrue(res["pass"], res["failures"])


if __name__ == "__main__":
    unittest.main()