"""FCLR-HANDOFF-146: FCLR-GAP-TRACKA-03-CALIBRATION-DECISION heavy-work gate
regression.

FCLR-GAP-TRACKA-03 is TERMINAL PROMOTED on DISCRIMINATION (C-index), but C2
calibration DEGRADES vs B1 in BOTH implementations (candidate log-loss and Brier
are WORSE). The 2026-12-07T00:51:45Z handoff announced the deployment-readiness
calibration / decision-curve follow-up in prose only and did NOT bind it in
scripts/check_handoff_heavywork_gate.py, so a future session could satisfy the
gate with a trigger-only, audit-only, or arbitrary recompute_* session and skip
the heavy calibration work forever.

These tmp-isolated tests pin the invariant that once the calibration-decision
campaign starts, a post-start session must emit the outcome-blind calibration
prereg freeze, the heavy calibration + decision-curve evaluation triad, the
independent stdlib recompute (all_checks_match=true), the calibration evidence
audit, the gate-critical evidence_audit_ alias, and a trigger check, with no
zero-byte placeholders and conforming content. Pre-start sessions are
grandfathered. The parent FCLR-GAP-TRACKA-03 family is seeded so only the
calibration contract is under test.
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


class TestGapTracka03CalibCampaignGate(unittest.TestCase):
    GAPT03 = "FCLR-GAP-TRACKA-03-20261203T150907Z"
    START = "20261207T000000Z"
    CALIB = f"FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-{START}"

    def _repo(self, latest_sid="session_20261207T010000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr146cal_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the two contracts are tested.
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
            f"Campaign {self.GAPT03}\n"
            f"Campaign {self.CALIB}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_gapt03_family(self, sdir, utc):
        """Seed a fully valid parent FCLR-GAP-TRACKA-03 family so the parent
        binder passes and only the calibration contract is isolated."""
        sid = f"session_{utc}"
        campaign_id = self.GAPT03
        (sdir / f"fclr_gapt03_source_registry_{utc}.json").write_text(json.dumps({
            "experiment_id": campaign_id, "session_id": sid,
            "campaign_id": campaign_id,
            "datasets": {"candles_1h": "x", "funding": "x", "liquidations": "x", "open_interest": "x"},
            "input_integrity": {"sha256_all_match": True, "sha256_verified_bad": 0},
            "files": [{"sha256": "a" * 64, "sha_match": True}] * 60,
        }))
        (sdir / f"fclr_gapt03_source_registry_{utc}.md").write_text("x")
        import hashlib
        src_sha = hashlib.sha256(
            (sdir / f"fclr_gapt03_source_registry_{utc}.json").read_bytes()
        ).hexdigest()
        (sdir / f"fclr_gapt03_prereg_{utc}.json").write_text(json.dumps({
            "experiment_id": campaign_id, "session_id": sid,
            "frozen_before_outcomes": True,
            "outcome_data_inspected_before_freeze": False,
            "design": {"kind": "walk_forward_3block"},
            "materiality_floor_rel": 0.02,
            "source_registry_sha256": src_sha,
        }))
        (sdir / f"fclr_gapt03_prereg_{utc}.md").write_text("x")
        (sdir / f"fclr_gapt03_eval_{utc}.py").write_text("x")
        (sdir / f"fclr_gapt03_eval_{utc}.json").write_text(json.dumps({
            "experiment_id": campaign_id, "session_id": sid,
            "status": "PROMOTED", "holdout_opened": True,
            "verdict": "PROMOTED", "materiality_met": True,
            "n_events": 100,
            "metrics": {"baseline": {"brier": 0.1}, "candidate": {"brier": 0.09}},
        }))
        (sdir / f"fclr_gapt03_eval_{utc}.md").write_text("x")
        (sdir / f"fclr_gapt03_recompute_{utc}.py").write_text("x")
        (sdir / f"fclr_gapt03_recompute_{utc}.json").write_text(json.dumps({
            "experiment_id": campaign_id, "session_id": sid,
            "all_checks_match": True,
        }))
        (sdir / f"fclr_gapt03_evidence_audit_{utc}.json").write_text(json.dumps({
            "experiment_id": campaign_id, "session_id": sid,
            "audit_pass": True, "unresolved_blockers": [], "verdict": "PROMOTED",
        }))
        (sdir / f"fclr_gapt03_evidence_audit_{utc}.md").write_text("x")
        (sdir / f"evidence_audit_{utc}.json").write_text(json.dumps({
            "experiment_id": campaign_id, "session_id": sid,
            "audit_pass": True, "verdict": "PROMOTED",
        }))
        (sdir / f"trigger_check_{utc}.json").write_text(json.dumps({
            "experiment_id": campaign_id, "session_id": sid,
            "external_trigger_required": False, "fired": False,
            "trigger_source": "FROZEN_IRONFLOW_BULK",
        }))

    def _write_calib_family(self, sdir, utc, content="x"):
        sid = f"session_{utc}"
        cid = self.CALIB
        (sdir / f"fclr_gapt03_calib_prereg_{utc}.json").write_text(json.dumps({
            "experiment_id": cid, "session_id": sid,
            "frozen_before_outcomes": True,
            "outcome_data_inspected_before_freeze": False,
            "design": {"kind": "walk_forward_block_bootstrap"},
            "materiality_floor_rel": 0.02,
            "recalibrators": ["platt_logistic", "pava_isotonic", "base_rate_offset"],
            "decision_rule": "deploy_as_is_if_oos_net_benefit_positive_else_recalibrate_else_fallback_to_b1",
        }))
        (sdir / f"fclr_gapt03_calib_prereg_{utc}.md").write_text(content)
        (sdir / f"fclr_gapt03_calib_eval_{utc}.py").write_text(content)
        (sdir / f"fclr_gapt03_calib_eval_{utc}.json").write_text(json.dumps({
            "experiment_id": cid, "session_id": sid,
            "status": "DEPLOY_WITH_RECALIBRATION",
            "verdict": "DEPLOY_WITH_RECALIBRATION",
            "decision": "DEPLOY_WITH_RECALIBRATION",
            "n_events": 100,
            "metrics": {
                "baseline": {"brier": 0.056, "log_loss": 0.225, "ece": 0.02},
                "candidate": {"brier": 0.061, "log_loss": 0.343, "ece": 0.05},
            },
            "decision_curve": {"net_benefit": [0.01, 0.02, 0.03]},
        }))
        (sdir / f"fclr_gapt03_calib_eval_{utc}.md").write_text(content)
        (sdir / f"fclr_gapt03_calib_recompute_{utc}.py").write_text(content)
        (sdir / f"fclr_gapt03_calib_recompute_{utc}.json").write_text(json.dumps({
            "experiment_id": cid, "session_id": sid, "all_checks_match": True,
        }))
        (sdir / f"fclr_gapt03_calib_evidence_audit_{utc}.json").write_text(json.dumps({
            "experiment_id": cid, "session_id": sid,
            "audit_pass": True, "unresolved_blockers": [],
            "verdict": "DEPLOY_WITH_RECALIBRATION",
        }))
        (sdir / f"fclr_gapt03_calib_evidence_audit_{utc}.md").write_text(content)

    def test_post_start_audit_only_fails_closed(self):
        repo, sdir = self._repo()
        self._write_gapt03_family(sdir, "20261207T010000Z")
        (sdir / "evidence_audit_20261207T010000Z.json").write_text("{}")
        (sdir / "trigger_check_20261207T010000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["gap_tracka_03_calib"]["required"])
        self.assertTrue(res["gap_tracka_03_calib"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_03_CALIB_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        repo, sdir = self._repo()
        self._write_gapt03_family(sdir, "20261207T010000Z")
        self._write_calib_family(sdir, "20261207T010000Z", content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["gap_tracka_03_calib"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_03_CALIB_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_fails_closed(self):
        repo, sdir = self._repo()
        self._write_gapt03_family(sdir, "20261207T010000Z")
        self._write_calib_family(sdir, "20261207T010000Z")
        # Remove the shared trigger check -> both binders require it.
        (sdir / "trigger_check_20261207T010000Z.json").unlink()
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_03_CALIB_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_placeholder_content_fails_closed(self):
        repo, sdir = self._repo()
        self._write_gapt03_family(sdir, "20261207T010000Z")
        self._write_calib_family(sdir, "20261207T010000Z")
        # Corrupt the calibration prereg: not frozen before outcomes.
        (sdir / "fclr_gapt03_calib_prereg_20261207T010000Z.json").write_text(json.dumps({
            "experiment_id": self.CALIB, "session_id": "session_20261207T010000Z",
            "frozen_before_outcomes": False,
            "outcome_data_inspected_before_freeze": False,
            "design": {"kind": "walk_forward_block_bootstrap"},
            "materiality_floor_rel": 0.02,
            "recalibrators": ["platt_logistic"],
            "decision_rule": "x",
        }))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_03_CALIB_CONTENT_INVALID")
                            for f in res["failures"]))

    def test_post_start_missing_decision_fails_closed(self):
        repo, sdir = self._repo()
        self._write_gapt03_family(sdir, "20261207T010000Z")
        self._write_calib_family(sdir, "20261207T010000Z")
        # Drop the deployment decision field from the eval -> fail closed.
        (sdir / "fclr_gapt03_calib_eval_20261207T010000Z.json").write_text(json.dumps({
            "experiment_id": self.CALIB, "session_id": "session_20261207T010000Z",
            "status": "DEPLOY_WITH_RECALIBRATION",
            "verdict": "DEPLOY_WITH_RECALIBRATION",
            "n_events": 100,
            "metrics": {
                "baseline": {"brier": 0.056, "log_loss": 0.225, "ece": 0.02},
                "candidate": {"brier": 0.061, "log_loss": 0.343, "ece": 0.05},
            },
            "decision_curve": {"net_benefit": [0.01]},
        }))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("GAP_TRACKA_03_CALIB_CONTENT_INVALID")
                            for f in res["failures"]))

    def test_post_start_full_package_passes(self):
        repo, sdir = self._repo()
        self._write_gapt03_family(sdir, "20261207T010000Z")
        self._write_calib_family(sdir, "20261207T010000Z")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["gap_tracka_03_calib"]["required"])
        self.assertTrue(res["gap_tracka_03_calib"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261206T185618Z")
        # Parent gapt03 family only (pre-calib-start) -> calib not required.
        self._write_gapt03_family(sdir, "20261206T185618Z")
        res = gate.check(repo)
        self.assertFalse(res["gap_tracka_03_calib"]["required"])
        self.assertTrue(res["pass"], res["failures"])


if __name__ == "__main__":
    unittest.main()