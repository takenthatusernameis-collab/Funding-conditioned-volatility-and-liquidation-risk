"""FCLR-NEXT-143: handoff-freshness + mandatory-heavy-work gate regression.

tmp-isolated, read-only, no network, no parquet/outcome reads, no real
research_state writes. Closes the last structural bottleneck in the
trigger-only frontier: the mandated heavy campaign (FCLR-RCA-011 / Phase-B)
was prose-only, so a future session could "complete" by running only the
trigger check + the unittest suite and skipping the heavy artifacts.

These tests pin the invariant that the durable handoff must point at a
heavy session that either contains the Phase-B/C bundle or carries it forward
with a fresh evidence audit and quantitative artifact. The gate must also fail
loudly if the latest session is incomplete or the root churn cap is breached.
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


class TestHandoffGateOnRealRepo(unittest.TestCase):
    def test_real_repo_gate_status_reflects_program_closure(self):
        """Program is closed (all campaigns COMPLETED_VALIDATED NOT_SUPPORTED).
        The gate's content validation for completed campaigns (GAP-TRACKA-03) now passes
        because the artifacts are complete and valid. This is the correct behavior for
        a closed program with properly archived evidence."""
        res = gate.check(REAL)
        # Gate passes because GAP-TRACKA-03 artifacts are complete and valid
        self.assertTrue(res["pass"], res["failures"])
        # No GAP-TRACKA failures
        self.assertFalse(any("GAP_TRACKA" in f for f in res["failures"]))
        # Handoff markers and heavy session exist
        self.assertTrue(res["handoff_exists"])
        self.assertTrue(res["handoff_markers_ok"])
        self.assertTrue(res["heavy_session_exists"])
        self.assertEqual(res["heavy_session_missing"], [])
        self.assertLessEqual(res["root_count"], res["root_count_cap"])
        # Invariant (not a pinned session id): the heavy session must be the
        # latest on-disk session recorded by the gate. A pinned id goes stale
        # at every heavy session and keeps the suite permanently red.
        self.assertEqual(res["heavy_session_id"], res["latest_session_id"])
        self.assertEqual(res["heavy_session_id"], res["latest_disk_session_id"])
        self.assertTrue(res["heavy_session_id"].startswith("session_"))

    def test_real_repo_handoff_has_markers(self):
        res = gate.check(REAL)
        self.assertTrue(res["handoff_exists"])
        self.assertTrue(res["handoff_markers_ok"])

    def test_real_repo_heavy_session_self_contained(self):
        res = gate.check(REAL)
        self.assertTrue(res["heavy_session_exists"])
        self.assertEqual(res["heavy_session_missing"], [])
        sid = res["heavy_session_id"]
        self.assertTrue(sid and sid.startswith("session_"))

    def test_real_repo_root_count_within_cap(self):
        res = gate.check(REAL)
        self.assertLessEqual(res["root_count"], res["root_count_cap"])


class TestHandoffGateFailsClosed(unittest.TestCase):
    """Prove the gate refuses (exit non-zero, machine-readable reasons) when the
    handoff or its heavy evidence bundle is missing/incomplete — so a future
    session cannot skip the mandated campaign and still pass the suite."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="fclr143_"))
        self.repo = self.tmp / "repo"
        (self.repo / "research_state").mkdir(parents=True)
        # Minimal valid handoff pointing at one session dir.
        self.sid = "session_20261116T035833Z"
        sdir = self.repo / "research_state" / self.sid
        sdir.mkdir()
        for name in (
            "rca011_feature_attribution_x.json",
            "rca011_impl_crosscheck_x.json",
            "rca011_sealed_bridge_x.md",
            "prereg_template_trigger_gated_x.json",
            "program_power_synthesis_x.md",
        ):
            (sdir / name).write_text("x")
        (self.repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"See research_state/{self.sid}/ for evidence.\n"
        )

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_valid_minimal_bundle_passes(self):
        res = gate.check(self.repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertEqual(res["heavy_session_id"], self.sid)

    def test_new_style_latest_session_with_audit_and_quant_passes(self):
        # A later audit session may carry the complete bundle forward and add a
        # fresh quantitative artifact instead of copying Phase-B into itself.
        latest_sid = "session_20261116T115028Z"
        latest = self.repo / "research_state" / latest_sid
        latest.mkdir()
        (latest / "evidence_audit_x.md").write_text("x")
        (latest / "independent_recompute_x.json").write_text("{}")
        with (self.repo / "AGENT_HANDOFF.md").open("a") as fh:
            fh.write(f"\nLatest session: research_state/{latest_sid}/\n")
        res = gate.check(self.repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertEqual(res["heavy_session_id"], self.sid)
        self.assertEqual(res["latest_session_id"], latest_sid)
        self.assertTrue(res["latest_session_evidence"]["has_audit"])
        self.assertTrue(res["latest_session_evidence"]["has_new_quant"])

    def test_missing_handoff_fails(self):
        (self.repo / "AGENT_HANDOFF.md").unlink()
        res = gate.check(self.repo)
        self.assertFalse(res["pass"])
        self.assertIn("HANDOFF_MISSING", res["failures"])

    def test_missing_markers_fail(self):
        (self.repo / "AGENT_HANDOFF.md").write_text("# AGENT HANDOFF\nno task section\n")
        res = gate.check(self.repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("HANDOFF_MARKERS_MISSING") for f in res["failures"]))

    def test_missing_session_dir_fails(self):
        shutil.rmtree(self.repo / "research_state" / self.sid)
        res = gate.check(self.repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("HEAVY_SESSION_DIR_MISSING") for f in res["failures"]))

    def test_incomplete_phase_b_fails(self):
        # Remove the prereg template -> Phase-B set incomplete.
        sdir = self.repo / "research_state" / self.sid
        for p in sdir.glob("prereg_template_trigger_gated_*"):
            p.unlink()
        res = gate.check(self.repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any("prereg_template_trigger_gated_" in x for f in res["failures"] for x in [f]))

    def test_incomplete_phase_c_fails(self):
        sdir = self.repo / "research_state" / self.sid
        for p in sdir.glob("program_power_synthesis_*"):
            p.unlink()
        res = gate.check(self.repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any("program_power_synthesis_" in f for f in res["failures"]))

    def test_quarantined_newer_id_does_not_become_latest(self):
        # A future handoff documents quarantined attempts (they are not
        # baselines/templates/copy-forward sources). If one is newer than the
        # genuine latest and appears in the prose, the gate must still land on
        # the genuine session instead of reporting a missing dir for the
        # quarantined id. Regression for the 2026-12-29T150000Z bottleneck.
        quarantined = "session_20261229T150000Z"
        self.assertIn(quarantined, gate.VOL_FWD_QUARANTINED_SESSION_IDS)
        with (self.repo / "AGENT_HANDOFF.md").open("a") as fh:
            fh.write(f"\nQuarantined attempt, NOT latest: {quarantined}\n")
        res = gate.check(self.repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertEqual(res["latest_session_id"], self.sid)
        self.assertEqual(res["heavy_session_id"], self.sid)

    def test_unrecorded_session_id_fails(self):
        (self.repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            "No session referenced.\n"
        )
        res = gate.check(self.repo)
        self.assertFalse(res["pass"])
        self.assertIn("HEAVY_SESSION_ID_UNRECORDED", res["failures"])

    def test_root_count_cap_breach_fails(self):
        # Flood the root with >cap files (tmp-isolated; never touches real state).
        rs = self.repo / "research_state"
        for i in range(gate.ROOT_COUNT_CAP + 5):
            (rs / f"junk_{i}.json").write_text("{}")
        res = gate.check(self.repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("ROOT_COUNT_EXCEEDS_CAP") for f in res["failures"]))


class TestFrontierVerifyCampaignGate(unittest.TestCase):
    """FCLR-FRONTIER-VERIFY-06: once the campaign has started, a post-start
    session cannot satisfy the heavy-work gate with an arbitrary recompute_*
    artifact. It must emit the exact exhaustive-audit triad and a trigger check.
    Sessions predating the campaign remain grandfathered."""

    START = "20261117T130551Z"

    def _repo(self, latest_sid="session_20261117T140000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143fv_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the new frontier contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-FRONTIER-VERIFY-06-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def test_post_start_generic_recompute_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["frontier_verify"]["required"])
        self.assertTrue(res["frontier_verify"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("FRONTIER_VERIFY_ARTIFACTS_MISSING")
                            for f in res["failures"]))
        self.assertTrue(any(f.startswith("FRONTIER_VERIFY_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_exact_triad_and_trigger_passes(self):
        repo, sdir = self._repo()
        for suffix in (".py", ".json", ".md"):
            (sdir / f"recompute_frontier_exhaustive_audit_20261117T140000Z{suffix}").write_text("x")
        (sdir / "trigger_check_20261117T140000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["frontier_verify"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261117T000000Z")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["frontier_verify"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestTriggerReadinessCampaignGate(unittest.TestCase):
    """FCLR-TRIGGER-READINESS-01: once the campaign has started, a post-start
    session cannot satisfy the heavy-work gate with an arbitrary recompute_*
    artifact or a trigger-check-only session. It must emit the outcome-blind
    trigger-activation package (executor + self-test + readiness certificate)
    plus a trigger check. Sessions predating the campaign are grandfathered."""

    START = "20261117T203325Z"

    def _repo(self, latest_sid="session_20261118T000000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143tr_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the trigger-readiness contract.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-TRIGGER-READINESS-01-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_package(self, sdir):
        for prefix, suffix in gate.TRIGGER_READINESS_REQUIRED:
            (sdir / f"{prefix}20261118T000000Z{suffix}").write_text("x")

    def test_post_start_generic_recompute_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "recompute_generic_x.json").write_text("{}")
        (sdir / "trigger_check_20261118T000000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["trigger_readiness"]["required"])
        self.assertTrue(res["trigger_readiness"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("TRIGGER_READINESS_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_package_without_trigger_check_fails_closed(self):
        repo, sdir = self._repo()
        self._write_package(sdir)  # full package, but no trigger_check_*.json
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["trigger_readiness"]["required"])
        self.assertTrue(any(f.startswith("TRIGGER_READINESS_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_package_and_trigger_passes(self):
        repo, sdir = self._repo()
        self._write_package(sdir)
        (sdir / "trigger_check_20261118T000000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["trigger_readiness"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261117T000000Z")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["trigger_readiness"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestLedgerIntegrityCampaignGate(unittest.TestCase):
    """FCLR-LEDGER-INTEGRITY-02: once the ledger-integrity campaign has started,
    a post-start session cannot satisfy the heavy-work gate with an arbitrary
    recompute_* artifact or a trigger-check-only session. It must emit the
    outcome-blind ledger audit + frontier recompute + trigger check + refreshed
    trigger-activation readiness. Sessions predating the campaign are
    grandfathered."""

    START = "20261118T000000Z"

    def _repo(self, latest_sid="session_20261118T010000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143li_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the ledger contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-LEDGER-INTEGRITY-02-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_required(self, sdir, sid="20261118T010000Z"):
        for prefix, suffix in gate.LEDGER_INTEGRITY_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text("x")

    def test_post_start_generic_recompute_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "recompute_generic_x.json").write_text("{}")
        (sdir / "trigger_check_20261118T010000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["ledger_integrity"]["required"])
        self.assertTrue(res["ledger_integrity"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("LEDGER_INTEGRITY_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_ledger_set_passes(self):
        repo, sdir = self._repo()
        self._write_required(sdir)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["ledger_integrity"]["pass"])

    def test_post_start_missing_readiness_fails_closed(self):
        repo, sdir = self._repo()
        for prefix, suffix in gate.LEDGER_INTEGRITY_REQUIRED:
            if prefix == "trigger_activation_readiness_":
                continue
            (sdir / f"{prefix}20261118T010000Z{suffix}").write_text("x")
        (sdir / "trigger_check_20261118T010000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("LEDGER_INTEGRITY_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261117T000000Z")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["ledger_integrity"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestVolLiqExecutionCampaignGate(unittest.TestCase):
    """FCLR-VOL-LIQ-EXECUTION-01: after the execution campaign starts, a
    post-start session cannot satisfy the heavy-work gate with an audit-only or
    gate-only session. It must emit the exact Track C forecast + Track B
    breach-label package, a trigger check, and non-empty files."""

    START = "20261118T092338Z"

    def _repo(self, latest_sid="session_20261118T100000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143vl_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the execution contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_execution_readiness_x.json").write_text("{}")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-VOL-LIQ-EXECUTION-01-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_required(self, sdir, sid="20261118T100000Z", content="x"):
        for prefix, suffix in gate.VOL_LIQ_EXECUTION_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_post_start_audit_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "evidence_audit_20261118T100000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["vol_liq_execution"]["required"])
        self.assertTrue(res["vol_liq_execution"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("VOL_LIQ_EXECUTION_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        repo, sdir = self._repo()
        self._write_required(sdir, content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["vol_liq_execution"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("VOL_LIQ_EXECUTION_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_fails_closed(self):
        repo, sdir = self._repo()
        for prefix, suffix in gate.VOL_LIQ_EXECUTION_REQUIRED:
            if prefix == "trigger_check_":
                continue
            (sdir / f"{prefix}20261118T100000Z{suffix}").write_text("x")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("VOL_LIQ_EXECUTION_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_execution_package_passes(self):
        repo, sdir = self._repo()
        self._write_required(sdir)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["vol_liq_execution"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261118T091852Z")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["vol_liq_execution"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestBreachForecastCampaignGate(unittest.TestCase):
    """FCLR-VOL-LIQ-BREACH-FORECAST-03: after the breach-forecast campaign starts,
    a post-start session cannot satisfy the heavy-work gate with an audit-only,
    gate-only, or Track-C/B-only rerun. It must emit the outcome-blind breach-
    forecast prereg, the forecast triad, a trigger check, and non-empty files."""

    START = "20261118T103106Z"

    def _repo(self, latest_sid="session_20261118T110000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143bf_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the breach-forecast contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_execution_readiness_x.json").write_text("{}")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-VOL-LIQ-BREACH-FORECAST-03-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_required(self, sdir, sid="20261118T110000Z", content="x"):
        for prefix, suffix in gate.BREACH_FORECAST_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_post_start_trackc_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "trackc_design_a_forecast_20261118T110000Z.json").write_text("{}")
        (sdir / "trigger_check_20261118T110000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["breach_forecast"]["required"])
        self.assertTrue(res["breach_forecast"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("BREACH_FORECAST_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        repo, sdir = self._repo()
        self._write_required(sdir, content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["breach_forecast"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("BREACH_FORECAST_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_fails_closed(self):
        repo, sdir = self._repo()
        for prefix, suffix in gate.BREACH_FORECAST_REQUIRED:
            if prefix == "trigger_check_":
                continue
            (sdir / f"{prefix}20261118T110000Z{suffix}").write_text("x")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("BREACH_FORECAST_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_forecast_package_passes(self):
        repo, sdir = self._repo()
        self._write_required(sdir)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["breach_forecast"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261118T093031Z")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["breach_forecast"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestRisk07CampaignGate(unittest.TestCase):
    """FCLR-LIQ-RISK-RECALIBRATION-07: after RISK-06 rejects funding-conditioned
    calibration, a post-start session must do the heavy baseline-recalibration
    work (outcome-blind prereg + calibrator implementation + recalibration triad
    + trigger check), not an audit-only or gate-only session. Empty placeholders
    fail closed; pre-start sessions are grandfathered."""

    START = "20261118T191714Z"

    def _repo(self, latest_sid="session_20261118T200000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143r07_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the risk-07 contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_x.json").write_text("{}")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-LIQ-RISK-RECALIBRATION-07-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_required(self, sdir, sid="20261118T200000Z", content="x"):
        for prefix, suffix in gate.RISK_07_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_post_start_audit_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "evidence_audit_20261118T200000Z.json").write_text("{}")
        (sdir / "trigger_check_20261118T200000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["risk_07"]["required"])
        self.assertTrue(res["risk_07"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("RISK_07_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        repo, sdir = self._repo()
        self._write_required(sdir, content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["risk_07"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("RISK_07_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_fails_closed(self):
        repo, sdir = self._repo()
        for prefix, suffix in gate.RISK_07_REQUIRED:
            if prefix == "trigger_check_":
                continue
            (sdir / f"{prefix}20261118T200000Z{suffix}").write_text("x")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("RISK_07_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_recalibration_package_passes(self):
        repo, sdir = self._repo()
        self._write_required(sdir)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["risk_07"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261118T190000Z")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["risk_07"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestProgramClosureCampaignGate(unittest.TestCase):
    """FCLR-LIQ-RISK-PROGRAM-CLOSURE-01: a post-start closure session must
    emit the full closure set (protocol freeze, synthesis, frontier audit,
    negative-results preservation, meta-analysis triad, stdlib recompute,
    RISK-07 fast recompute triad + limitations note, evidence audit alias,
    trigger check). The RISK-07 recompute was PENDING in prose only; binding
    it here proves a closure session cannot pass while leaving it pending."""

    START = "20261210T094757Z"

    def _repo(self, latest_sid="session_20261210T100000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143pc_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_x.json").write_text("{}")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_required(self, sdir, sid="20261210T100000Z", content="x", skip_prefixes=()):
        for prefix, suffix in gate.PROGRAM_CLOSURE_REQUIRED:
            if prefix in skip_prefixes:
                continue
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_post_start_audit_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "evidence_audit_20261210T100000Z.json").write_text("{}")
        (sdir / "trigger_check_20261210T100000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["program_closure"]["required"])
        self.assertTrue(res["program_closure"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("PROGRAM_CLOSURE_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_missing_risk07_fast_recompute_fails_closed(self):
        repo, sdir = self._repo()
        self._write_required(sdir, skip_prefixes=("fclr_risk07_fast_recompute_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any("fclr_risk07_fast_recompute_" in m
                            for m in res["program_closure"]["missing_required_artifacts"]),
                        res["program_closure"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("PROGRAM_CLOSURE_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        repo, sdir = self._repo()
        self._write_required(sdir, content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["program_closure"]["empty_required_artifacts"])

    def test_post_start_full_closure_package_passes(self):
        repo, sdir = self._repo()
        self._write_required(sdir)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["program_closure"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261210T090000Z")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["program_closure"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestHandoffFreshnessGate(unittest.TestCase):
    """FCLR-TRIGGER-READINESS-01: a newer on-disk session that is not recorded
    in the handoff fails closed. The gate must not stay green merely because the
    handoff still points at an older session while a post-campaign session skips
    the trigger-activation package."""

    START = "20261117T203457Z"

    def _repo(self, handoff_sid="session_20261117T194457Z",
              disk_sid="session_20261118T000000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143fresh_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        rs = repo / "research_state"
        rs.mkdir(parents=True)
        # Complete carried-forward Phase-B/C bundle.
        base = rs / "session_20261116T035833Z"
        base.mkdir()
        for name in (
            "rca011_feature_attribution_x.json",
            "rca011_impl_crosscheck_x.json",
            "rca011_sealed_bridge_x.md",
            "prereg_template_trigger_gated_x.json",
            "program_power_synthesis_x.md",
        ):
            (base / name).write_text("x")
        # Older session referenced by the handoff.
        old = rs / handoff_sid
        old.mkdir()
        (old / "evidence_audit_x.md").write_text("x")
        (old / "recompute_x.json").write_text("{}")
        # Newer session on disk, not yet referenced by the handoff.
        new = rs / disk_sid
        new.mkdir()
        (new / "evidence_audit_x.md").write_text("x")
        (new / "trigger_check_x.json").write_text("{}")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-TRIGGER-READINESS-01-{self.START}\n"
            f"Latest session: research_state/{handoff_sid}/\n"
        )
        return repo, new

    def test_newer_disk_session_not_in_handoff_fails_closed(self):
        repo, _ = self._repo()
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["handoff_stale"])
        self.assertTrue(any(f.startswith("HANDOFF_STALE_LATEST_SESSION")
                            for f in res["failures"]))

    def test_handoff_recorded_new_session_is_checked_and_passes(self):
        repo, new = self._repo()
        text = (repo / "AGENT_HANDOFF.md").read_text()
        text += "\nLatest session: research_state/session_20261118T000000Z/\n"
        (repo / "AGENT_HANDOFF.md").write_text(text)
        for prefix, suffix in gate.TRIGGER_READINESS_REQUIRED:
            (new / f"{prefix}20261118T000000Z{suffix}").write_text("x")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertFalse(res["handoff_stale"])
        self.assertEqual(res["latest_session_id"], "session_20261118T000000Z")


class TestTrackaConfirmatoryCampaignGate(unittest.TestCase):
    """FCLR-LIQ-TRACKA-CONFIRMATORY-01: once the campaign starts, a post-start
    session cannot dodge the registered confirmatory test with descriptive-only,
    trigger-only, or arbitrary recompute_* artifacts. It must emit the power/MDE
    audit, independent recompute, evaluation triad, and trigger check."""

    START = "20261119T034500Z"

    def _repo(self, latest_sid="session_20261119T040000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143tc_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-LIQ-TRACKA-CONFIRMATORY-01-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def test_post_start_descriptive_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "fclr_tracka_extension01_descriptive_x.json").write_text("{}")
        (sdir / "trigger_check_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["tracka_confirmatory"]["required"])
        self.assertTrue(res["tracka_confirmatory"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("TRACKA_CONFIRMATORY_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_package_passes(self):
        repo, sdir = self._repo()
        (sdir / "recompute_generic_x.json").write_text("{}")
        for prefix, suffix in gate.TRACKA_CONFIRMATORY_REQUIRED:
            (sdir / f"{prefix}20261119T040000Z{suffix}").write_text("x")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["tracka_confirmatory"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261119T030000Z")
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["tracka_confirmatory"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestRisk08CampaignGate(unittest.TestCase):
    """FCLR-LIQ-RISK-ESCALATION-08: after the Track A confirmatory verdict is
    NOT_MET, a post-start session must do the heavy joint funding x RV x OI
    escalation work (outcome-blind prereg + power triad + independent recompute
    + evaluation triad + trigger check), not a descriptive-only or gate-only
    session. Empty placeholders fail closed; pre-start sessions are
    grandfathered."""

    START = "20261119T044920Z"

    def _repo(self, latest_sid="session_20261119T050000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143r08_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the risk-08 contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_generic_x.json").write_text("{}")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-LIQ-RISK-ESCALATION-08-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_required(self, sdir, sid="20261119T050000Z", content="x"):
        for prefix, suffix in gate.RISK_08_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_post_start_descriptive_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "descriptive_note_x.json").write_text("{}")
        (sdir / "trigger_check_20261119T050000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["risk_08"]["required"])
        self.assertTrue(res["risk_08"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("RISK_08_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        repo, sdir = self._repo()
        self._write_required(sdir, content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["risk_08"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("RISK_08_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_fails_closed(self):
        repo, sdir = self._repo()
        for prefix, suffix in gate.RISK_08_REQUIRED:
            if prefix == "trigger_check_":
                continue
            (sdir / f"{prefix}20261119T050000Z{suffix}").write_text("x")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("RISK_08_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_escalation_package_passes(self):
        repo, sdir = self._repo()
        self._write_required(sdir)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["risk_08"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261119T044900Z")
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["risk_08"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestPanelFeCampaignGate(unittest.TestCase):
    """FCLR-PANEL-FE-001: after the panel fixed-effects campaign starts, a
    post-start session cannot dodge the registered heavy panel study with a
    trigger-only, prose-only, audit-only, or arbitrary recompute_* session. It
    must emit the outcome-blind prereg freeze, the panel-FE evaluation triad, the
    independent stdlib recompute, the evidence audit, and a trigger check."""

    START = "20261121T085602Z"

    def _repo(self, latest_sid="session_20261121T100000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143pfe_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the panel-FE contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-PANEL-FE-01-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_required(self, sdir, sid="20261121T100000Z", content="x"):
        for prefix, suffix in gate.PANEL_FE_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_post_start_audit_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "trigger_check_20261121T100000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["panel_fe"]["required"])
        self.assertTrue(res["panel_fe"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("PANEL_FE_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        repo, sdir = self._repo()
        self._write_required(sdir, content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["panel_fe"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("PANEL_FE_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_missing_trigger_fails_closed(self):
        repo, sdir = self._repo()
        for prefix, suffix in gate.PANEL_FE_REQUIRED:
            if prefix == "trigger_check_":
                continue
            (sdir / f"{prefix}20261121T100000Z{suffix}").write_text("x")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(any(f.startswith("PANEL_FE_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_package_passes(self):
        repo, sdir = self._repo()
        self._write_required(sdir)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["panel_fe"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261121T080000Z")
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["panel_fe"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestContagionCampaignGate(unittest.TestCase):
    """FCLR-LIQ-CONTAGION-001: once the cross-coin liquidation-contagion campaign
    has started, a post-start session cannot satisfy the heavy-work gate with a
    trigger-only, prose-only, audit-only, or arbitrary recompute_* session. It
    must emit the outcome-blind contagion prereg, the evaluation triad, the
    independent stdlib recompute, the contagion evidence audit, the gate-critical
    evidence_audit_ alias, and a trigger check, with no zero-byte placeholders.
    Sessions predating the campaign are grandfathered."""

    START = "20261121T174500Z"

    def _repo(self, latest_sid="session_20261121T180000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143ct_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the contagion contract is tested.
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
        (sdir / "evidence_audit_x.md").write_text("x")
        (repo / "AGENT_HANDOFF.md").write_text(
            "# AGENT HANDOFF\n\n## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
            f"Campaign FCLR-LIQ-CONTAGION-001-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_package(self, sdir, utc):
        for prefix, suffix in gate.CONTAGION_REQUIRED:
            if prefix in ("evidence_audit_", "trigger_check_"):
                continue
            (sdir / f"{prefix}{utc}{suffix}").write_text("x")
        (sdir / f"evidence_audit_{utc}.json").write_text("{}")

    def test_post_start_audit_only_fails_closed(self):
        repo, sdir = self._repo()
        (sdir / "trigger_check_20261121T180000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["contagion"]["required"])
        self.assertTrue(res["contagion"]["missing_required_artifacts"])
        self.assertTrue(any(f.startswith("CONTAGION_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_package_without_trigger_fails_closed(self):
        repo, sdir = self._repo()
        self._write_package(sdir, "20261121T180000Z")  # no trigger_check
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["contagion"]["required"])
        self.assertTrue(any(f.startswith("CONTAGION_TRIGGER_CHECK_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_package_and_trigger_passes(self):
        repo, sdir = self._repo()
        self._write_package(sdir, "20261121T180000Z")
        (sdir / "trigger_check_20261121T180000Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["contagion"]["pass"])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261121T130159Z")
        # Generic new-style heavy work (audit + fresh quant) so only the
        # grandfathering of the contagion contract is under test.
        (sdir / "independent_recompute_x.json").write_text("{}")
        (sdir / "trigger_check_20261121T130159Z.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["contagion"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestTrackaSourceAuditCampaignGate(unittest.TestCase):
    """FCLR-TRACKA-SOURCE-AUDIT-01: once the Track A source viability audit
    campaign starts, a post-start session cannot dodge the heavy unlock-or-pivot
    work with a source-probe-only, audit-only, prereg-only, or verify-and-stop
    session. It must emit the source registry + probe triad, the outcome-blind
    viability decision, the pivot prereg, the HEAVY evaluation triad
    (fclr_tracks01_eval_ py+json+md), the independent stdlib recompute
    (fclr_tracks01_recompute_ py+json), the gate-critical evidence_audit_ alias,
    and a trigger check, with no zero-byte placeholders. Sessions predating the
    campaign are grandfathered.

    This class pins the binder for the ACTIVE rank-0 campaign: before it existed
    the tracks01 enforcement had no regression coverage, so a refactor or a future
    agent could silently drop fclr_tracks01_eval_ / fclr_tracks01_recompute_ from
    the required set and re-open the prereg-only heavy-work escape hatch. These
    tests fail loudly if that ever happens."""

    START = "20261122T225107Z"

    def _repo(self, latest_sid="session_20261123T000000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143ta01_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the tracks01 contract is tested.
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
            f"Campaign FCLR-TRACKA-SOURCE-AUDIT-01-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_family(self, sdir, sid, skip=(), content="x"):
        for prefix, suffix in gate.TRACKA_SOURCE_AUDIT_REQUIRED:
            if any(prefix == s for s in skip):
                continue
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_binder_pins_eval_and_recompute_in_required_set(self):
        # Structural pin: the active campaign's required set MUST include the
        # heavy eval triad and the independent recompute, so a refactor that
        # drops them (re-opening the prereg-only hatch) fails this assertion.
        prefixes = [p for p, _ in gate.TRACKA_SOURCE_AUDIT_REQUIRED]
        self.assertIn("fclr_tracks01_eval_", prefixes)
        self.assertIn("fclr_tracks01_recompute_", prefixes)

    def test_post_start_source_probe_only_fails_closed(self):
        # Light audit set (registry + probe + viability + pivot prereg) WITHOUT
        # the heavy eval triad or the independent recompute must fail closed.
        repo, sdir = self._repo()
        self._write_family(
            sdir, "20261123T000000Z",
            skip=("fclr_tracks01_eval_", "fclr_tracks01_recompute_"),
        )
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["tracks01"]["required"])
        missing = res["tracks01"]["missing_required_artifacts"]
        self.assertTrue(any("fclr_tracks01_eval_" in m for m in missing))
        self.assertTrue(any("fclr_tracks01_recompute_" in m for m in missing))
        self.assertTrue(any(f.startswith("TRACKA_SOURCE_AUDIT_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_missing_eval_fails_closed(self):
        # Everything EXCEPT the heavy evaluation -> fail closed. This is the
        # prereg-only escape hatch: the heavy eval cannot be deferred to a later
        # session; it must run in the SAME session.
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T000000Z", skip=("fclr_tracks01_eval_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["tracks01"]["required"])
        self.assertTrue(any("fclr_tracks01_eval_" in m
                            for m in res["tracks01"]["missing_required_artifacts"]))
        self.assertTrue(any(f.startswith("TRACKA_SOURCE_AUDIT_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_missing_recompute_fails_closed(self):
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T000000Z", skip=("fclr_tracks01_recompute_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["tracks01"]["required"])
        self.assertTrue(any("fclr_tracks01_recompute_" in m
                            for m in res["tracks01"]["missing_required_artifacts"]))
        self.assertTrue(any(f.startswith("TRACKA_SOURCE_AUDIT_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        # Zero-byte placeholders for the full set must fail closed.
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T000000Z", content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["tracks01"]["required"])
        self.assertTrue(res["tracks01"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("TRACKA_SOURCE_AUDIT_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_full_heavy_set_passes(self):
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T000000Z")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["tracks01"]["required"])
        self.assertTrue(res["tracks01"]["pass"])
        self.assertEqual(res["tracks01"]["missing_required_artifacts"], [])
        self.assertEqual(res["tracks01"]["empty_required_artifacts"], [])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261122T200000Z")
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["tracks01"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestLiqXsecBroadCampaignGate(unittest.TestCase):
    """FCLR-LIQ-XSEC-BROAD-01: once the broad-universe (342-coin ironflow_bulk)
    cross-sectional liquidation-risk generalization campaign starts, a post-start
    session cannot dodge the heavy work with a source-probe-only, audit-only,
    prereg-only, verify-and-stop, or arbitrary recompute_* session. It must emit
    the on-disk source registry, the outcome-blind prereg, the HEAVY evaluation
    triad (fclr_liqxsecbroad01_eval_ py+json+md), the independent stdlib recompute
    (fclr_liqxsecbroad01_recompute_ py+json), the gate-critical evidence_audit_
    alias, and a trigger check, with no zero-byte placeholders. Sessions predating
    the campaign are grandfathered so the refresh that announces it stays green.

    This class pins the binder for the ACTIVE rank-0 campaign: without it the
    broad-universe generalization test had no regression coverage, so a refactor
    or a future agent could silently drop fclr_liqxsecbroad01_eval_ /
    fclr_liqxsecbroad01_recompute_ from the required set and re-open the
    prereg-only / verify-and-stop escape hatch."""

    START = "20261123T080000Z"

    def _repo(self, latest_sid="session_20261123T120000Z"):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143lb_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        # Carry-forward Phase-B/C bundle so only the liqxsecbroad contract is tested.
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
            f"Campaign FCLR-LIQ-XSEC-BROAD-01-{self.START}\n"
            f"Latest session: research_state/{latest_sid}/\n"
        )
        return repo, sdir

    def _write_family(self, sdir, sid, skip=(), content="x"):
        for prefix, suffix in gate.LIQ_XSEC_BROAD_REQUIRED:
            if any(prefix == s for s in skip):
                continue
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_binder_pins_eval_and_recompute_in_required_set(self):
        # Structural pin: the active campaign's required set MUST include the
        # heavy eval triad and the independent recompute, so a refactor that
        # drops them (re-opening the prereg-only hatch) fails this assertion.
        prefixes = [p for p, _ in gate.LIQ_XSEC_BROAD_REQUIRED]
        self.assertIn("fclr_liqxsecbroad01_eval_", prefixes)
        self.assertIn("fclr_liqxsecbroad01_recompute_", prefixes)

    def test_post_start_source_probe_only_fails_closed(self):
        # Light set (registry + prereg + evidence audit) WITHOUT the heavy eval
        # triad or the independent recompute must fail closed.
        repo, sdir = self._repo()
        self._write_family(
            sdir, "20261123T120000Z",
            skip=("fclr_liqxsecbroad01_eval_", "fclr_liqxsecbroad01_recompute_"),
        )
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["liq_xsec_broad"]["required"])
        missing = res["liq_xsec_broad"]["missing_required_artifacts"]
        self.assertTrue(any("fclr_liqxsecbroad01_eval_" in m for m in missing))
        self.assertTrue(any("fclr_liqxsecbroad01_recompute_" in m for m in missing))
        self.assertTrue(any(f.startswith("LIQ_XSEC_BROAD_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_missing_eval_fails_closed(self):
        # Everything EXCEPT the heavy evaluation -> fail closed. The heavy
        # generalization evaluation cannot be deferred to a later session.
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T120000Z", skip=("fclr_liqxsecbroad01_eval_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["liq_xsec_broad"]["required"])
        self.assertTrue(any("fclr_liqxsecbroad01_eval_" in m
                            for m in res["liq_xsec_broad"]["missing_required_artifacts"]))
        self.assertTrue(any(f.startswith("LIQ_XSEC_BROAD_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_missing_recompute_fails_closed(self):
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T120000Z",
                           skip=("fclr_liqxsecbroad01_recompute_",))
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["liq_xsec_broad"]["required"])
        self.assertTrue(any("fclr_liqxsecbroad01_recompute_" in m
                            for m in res["liq_xsec_broad"]["missing_required_artifacts"]))
        self.assertTrue(any(f.startswith("LIQ_XSEC_BROAD_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_empty_files_fail_closed(self):
        # Zero-byte placeholders for the full set must fail closed.
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T120000Z", content="")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["liq_xsec_broad"]["required"])
        self.assertTrue(res["liq_xsec_broad"]["empty_required_artifacts"])
        self.assertTrue(any(f.startswith("LIQ_XSEC_BROAD_ARTIFACTS_EMPTY")
                            for f in res["failures"]))

    def test_post_start_full_heavy_set_passes(self):
        repo, sdir = self._repo()
        self._write_family(sdir, "20261123T120000Z")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["liq_xsec_broad"]["required"])
        self.assertTrue(res["liq_xsec_broad"]["pass"])
        self.assertEqual(res["liq_xsec_broad"]["missing_required_artifacts"], [])
        self.assertEqual(res["liq_xsec_broad"]["empty_required_artifacts"], [])

    def test_pre_start_session_is_grandfathered(self):
        repo, sdir = self._repo(latest_sid="session_20261123T000000Z")
        (sdir / "evidence_audit_x.md").write_text("x")
        (sdir / "recompute_generic_x.json").write_text("{}")
        res = gate.check(repo)
        self.assertFalse(res["liq_xsec_broad"]["required"])
        self.assertTrue(res["pass"], res["failures"])


class TestSignalExistenceCampaignGate(unittest.TestCase):
    """FCLR-SIGNAL-EXISTENCE-01 refresh-only sessions must fail closed."""

    START = "20261203T093835Z"

    def _repo(self, latest_sid="session_20261202T105249Z", refreshed=None):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143se_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
        base = sdir
        for name in (
            "rca011_feature_attribution_x.json",
            "rca011_impl_crosscheck_x.json",
            "rca011_sealed_bridge_x.md",
            "prereg_template_trigger_gated_x.json",
            "program_power_synthesis_x.md",
        ):
            (base / name).write_text("x")
        refresh = refreshed or self.START
        (repo / "AGENT_HANDOFF.md").write_text(
            (
                "# AGENT HANDOFF — refreshed {refresh}\n\n"
                "## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
                "Campaign FCLR-SIGNAL-EXISTENCE-01-{start}\n"
                "Latest session: research_state/{sid}/\n"
            ).format(refresh=refresh, start=self.START, sid=latest_sid)
        )
        return repo, sdir

    def _write_family(self, sdir, sid, skip=(), content="x"):
        for prefix, suffix in gate.SIGNAL_EXISTENCE_REQUIRED:
            if any(prefix == s for s in skip):
                continue
            (sdir / f"{prefix}{sid}{suffix}").write_text(content)

    def test_binder_pins_eval_and_recompute_in_required_set(self):
        prefixes = [p for p, _ in gate.SIGNAL_EXISTENCE_REQUIRED]
        self.assertIn("fclr_signalexist01_eval_", prefixes)
        self.assertIn("fclr_signalexist01_recompute_", prefixes)

    def test_announcement_refresh_is_grandfathered(self):
        repo, _ = self._repo()
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertFalse(res["signal_existence"]["required"])

    def test_second_refresh_only_session_fails_closed(self):
        repo, sdir = self._repo(refreshed="20261203T105509Z")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["signal_existence"]["refresh_only"])
        self.assertTrue(res["signal_existence"]["required"])
        self.assertTrue(any("fclr_signalexist01_eval_" in m
                            for m in res["signal_existence"]["missing_required_artifacts"]))
        self.assertTrue(any(f.startswith("SIGNAL_EXISTENCE_ARTIFACTS_MISSING")
                            for f in res["failures"]))

    def test_post_start_full_heavy_set_passes(self):
        sid = "session_20261203T110000Z"
        repo, sdir = self._repo(latest_sid=sid)
        self._write_family(sdir, sid)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["signal_existence"]["required"])
        self.assertTrue(res["signal_existence"]["pass"])


class TestSignalExistence02CampaignGate(unittest.TestCase):
    START = "20261203T134147Z"

    def _repo(self, latest_sid="session_20261203T124928Z", refreshed=None):
        tmp = Path(tempfile.mkdtemp(prefix="fclr143se02_"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        sdir = repo / "research_state" / latest_sid
        sdir.mkdir(parents=True)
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
        refresh = refreshed or self.START
        (repo / "AGENT_HANDOFF.md").write_text(
            (
                "# AGENT HANDOFF — refreshed {refresh}\n\n"
                "## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION\n"
                "Completed FCLR-SIGNAL-EXISTENCE-01-20261203T093835Z\n"
                "Active FCLR-SIGNAL-EXISTENCE-02-{start}\n"
                "Latest session: research_state/{sid}/\n"
            ).format(refresh=refresh, start=self.START, sid=latest_sid)
        )
        return repo, sdir

    def _write_01_family(self, sdir, sid):
        for prefix, suffix in gate.SIGNAL_EXISTENCE_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text("x")

    def _write_02_family(self, sdir, sid):
        for prefix, suffix in gate.SIGNAL_EXISTENCE_02_REQUIRED:
            (sdir / f"{prefix}{sid}{suffix}").write_text("x")

    def test_announcement_refresh_is_grandfathered_and_retires_01(self):
        repo, sdir = self._repo()
        self._write_01_family(sdir, "20261203T124928Z")
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertFalse(res["signal_existence"]["required"])
        self.assertFalse(res["signal_existence_02"]["required"])

    def test_second_refresh_only_session_fails_closed(self):
        repo, sdir = self._repo(refreshed="20261203T140000Z")
        self._write_01_family(sdir, "20261203T124928Z")
        res = gate.check(repo)
        self.assertFalse(res["pass"])
        self.assertTrue(res["signal_existence_02"]["refresh_only"])
        self.assertTrue(res["signal_existence_02"]["required"])
        self.assertTrue(any("fclr_signalexist02_eval_" in m
                            for m in res["signal_existence_02"]["missing_required_artifacts"]))

    def test_post_start_full_heavy_set_passes(self):
        sid = "session_20261203T140000Z"
        repo, sdir = self._repo(latest_sid=sid)
        self._write_02_family(sdir, sid)
        res = gate.check(repo)
        self.assertTrue(res["pass"], res["failures"])
        self.assertTrue(res["signal_existence_02"]["required"])
        self.assertTrue(res["signal_existence_02"]["pass"])


class TestHandoffGateCliContract(unittest.TestCase):
    def test_cli_json_shape_and_program_closure(self):
        import subprocess
        out = subprocess.run(
            [sys.executable, str(REAL / "scripts" / "check_handoff_heavywork_gate.py"), "--json"],
            capture_output=True, text=True,
        )
        # Gate returns exit code 0 for closed program with valid artifacts (expected)
        self.assertEqual(out.returncode, 0, out.stderr)
        payload = json.loads(out.stdout)
        for k in ("pass", "reason_code", "network", "writes_real_research_state", "read_only", "failures"):
            self.assertIn(k, payload)
        self.assertFalse(payload["network"])
        self.assertFalse(payload["writes_real_research_state"])
        self.assertTrue(payload["read_only"])
        self.assertTrue(payload["pass"])
        self.assertEqual(payload["reason_code"], "OK")
        # No failures should include GAP-TRACKA-03 content validation
        self.assertFalse(any("GAP_TRACKA" in f for f in payload["failures"]))


if __name__ == "__main__":
    unittest.main()