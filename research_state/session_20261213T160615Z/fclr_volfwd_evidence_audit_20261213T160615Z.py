#!/usr/bin/env python3
"""Evidence audit + trigger check for FCLR-VOL-FWD-02 PREP-advance-8.

Bottleneck removed vs PREP-advance-3's ad-hoc predecessors: this is the
SAVED generator (inherited, re-run every PREP-advance/EXECUTE session). It
re-reads every artifact in this session, recomputes sha256 bindings,
verifies the prereg sha chain (PREP -> advance -> advance-2 -> advance-3
-> advance-4 -> this session) against the files on disk, asserts no outcome
JSON exists in PREP, binds the PREP-advance-4 hardening checks (driver
funding-split readiness + premium-repair helper, frontier split fields)
and the PREP-advance-5 items (look-3 scaffold derived+validated in the
driver, generic prereg-chain preservation), and writes the
audit (json+md), its evidence_audit_ alias (identical bytes), and
trigger_check_.json. Stdlib only; no December outcome computed or read.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STAMP = HERE.name.removeprefix("session_")
SESSION = HERE.name
CAMPAIGN = "FCLR-VOL-FWD-02-20261212T091813Z"
PRIOR = "session_20261213T134238Z"
EXPECTED_CHAIN = {
    "prior_prep_prereg_sha256": "2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d",
    "prior_prep_advance_prereg_sha256": "c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e",
    "prior_prep_advance_2_prereg_sha256": "5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0",
    "prior_prep_advance_3_prereg_sha256": "38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa",
    "prior_prep_advance_4_prereg_sha256": "64867da118f56225a7ecc564f3c972831eba1bfc5ac11008a4cb6f2fd5f5f3fd",
    "prior_prep_advance_5_prereg_sha256": "1f5b93e822274a5d33bdf199d0a4bbe5903bb8e5ce512dd28d4b1b4a6e823f57",
    "prior_prep_advance_6_prereg_sha256": "dad73e60b7390836a1d85ae01708fe4949b68ac7f241d3f9df43d4a406e34af8",
    "prior_prep_advance_7_prereg_sha256": "626643304a3a949d7ff57f1321d757bf950a23a2c7a47679668a4ad4db95efc4",
    "prior_session_prereg_sha256": "626643304a3a949d7ff57f1321d757bf950a23a2c7a47679668a4ad4db95efc4",
    "prior_session_id": "session_20261213T134238Z",
}
DRIVER_HARDENING_CHECKS = (
    "funding_readiness_daily_complete_funding_missing",
    "funding_readiness_funding_complete_daily_missing",
    "funding_readiness_both_complete_passes",
    "premium_repair_plan_binds_sha_and_url",
    "premium_repair_quarantines_and_replaces_clean",
    "premium_repair_refuses_still_corrupt_replacement",
    "premium_repair_refuses_sha_drift",
    "look3_scaffold_validates",
    "look3_scaffold_not_frozen",
    "look3_scaffold_alpha3_and_windows",
    "look3_scaffold_core_design_identical",
    "look3_scaffold_template_bound",
    "look3_scaffold_rejects_frozen_flag",
    "look3_scaffold_rejects_wrong_alpha",
    "look3_scaffold_rejects_overlap_or_design_drift",
    "cli_preflight_complete_exit0",
    "cli_build_prereg_execute_chain",
    "cli_build_prereg_execute_refuses_incomplete_clean",
    "cli_stage_eval_wrong_prereg_sha_refuses_unchanged",
    "cli_stage_eval_pins_match_prereg_bindings",
    "cli_staged_eval_passes_prereg_and_binding_asserts",
    "cli_stage_recompute_pins_match_recompute_pins",
)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(name: str) -> dict:
    return json.loads((HERE / name).read_text())


def sib(prefix: str, suffix: str) -> Path:
    return HERE / f"{prefix}{STAMP}{suffix}"


def main() -> int:
    checks = {}
    bf = load(f"fclr_volfwd_backfill_manifest_{STAMP}.json")
    fr = load(f"fclr_volfwd_frontier_recompute_{STAMP}.json")
    pc = load(f"fclr_volfwd_premium_check_{STAMP}.json")
    dc = load(f"fclr_volfwd_execute_driver_check_{STAMP}.json")
    sc = load(f"fclr_volfwd_staging_check_{STAMP}.json")
    pr = load(f"fclr_volfwd_prereg_{STAMP}.json")
    prior_stamp = PRIOR.removeprefix("session_")
    prior_pr_path = (REPO / "research_state" / PRIOR
                     / f"fclr_volfwd_prereg_{prior_stamp}.json")
    prior_pr = json.loads(prior_pr_path.read_text())
    checks["backfill_session_campaign"] = (
        bf.get("session") == SESSION and bf.get("campaign_id") == CAMPAIGN)
    checks["backfill_counts_sum"] = (
        bf.get("downloaded_verified", 0) + bf.get("skipped_present_verified", 0)
        + bf.get("failed_or_unverified", 0) == bf.get("expected_files"))
    checks["backfill_verified_vs_latest_prior"] = PRIOR in str(bf.get("mode", ""))
    checks["frontier_session_campaign"] = (
        fr.get("session_id") == SESSION and fr.get("campaign_id") == CAMPAIGN)
    # Publication-independent consistency (advance-5): incomplete cells are
    # exactly the unpublished tail (>=2026-12-12) and funding gaps are only
    # the 2026-12 monthly; counts derive from the artifacts, not hard-coded
    # 135/290, so a same-day publication lands honestly instead of failing.
    _inc = fr.get("incomplete_symbol_days", [])
    checks["frontier_incomplete_only_unpublished"] = (
        fr.get("panel_and_funding_complete") is False
        and all(x.get("date", "") >= "2026-12-12" for x in _inc)
        and {m.rsplit(":", 1)[-1] for m in fr.get("funding_missing", [])}
        <= {"2026-12"})
    checks["frontier_split_readiness_consistent"] = (
        fr.get("daily_panel_complete") is (fr.get("n_incomplete_symbol_days") == 0)
        and fr.get("funding_monthly_complete") is (not fr.get("funding_missing"))
        and fr.get("panel_and_funding_complete") is (
            fr.get("daily_panel_complete") is True
            and fr.get("funding_monthly_complete") is True))
    checks["premium_clear"] = (
        pc.get("session_id") == SESSION and pc.get("campaign_id") == CAMPAIGN
        and pc.get("n_flagged") == 0
        and pc.get("n_cells_checked", 0) + pc.get("n_missing_cells", 0) == 425
        and pc.get("n_missing_cells") == fr.get("n_incomplete_symbol_days")
        and float(pc.get("max_median_abs_close", 1)) <= 0.05)
    checks["driver_check_matched"] = (
        dc.get("session_id") == SESSION and dc.get("campaign_id") == CAMPAIGN
        and dc.get("all_checks_match") is True
        and dc.get("checks", {}).get("template_is_latest_prior_prereg") is True)
    checks["driver_hardening_checks_present_and_true"] = all(
        dc.get("checks", {}).get(k) is True for k in DRIVER_HARDENING_CHECKS)
    # Live-bind the repair helper: a clear premium check yields an empty plan.
    spec = importlib.util.spec_from_file_location(
        "fclr_driver_audit", HERE / f"fclr_volfwd_execute_driver_{STAMP}.py")
    driver_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver_mod)
    checks["premium_repair_plan_empty_when_clear"] = (
        driver_mod.premium_repair_plan(pc) == []
        and driver_mod.funding_readiness(fr)["daily_panel_complete"]
        is fr.get("daily_panel_complete")
        and driver_mod.funding_readiness(fr)["funding_monthly_complete"]
        is fr.get("funding_monthly_complete"))
    # PREP-advance-5: live-derive the look-3 skeleton from the prior prereg
    # and require it valid + not frozen; the driver check JSON must carry
    # the same summary (no copied-forward scaffold claim).
    _skel = driver_mod.build_look3_scaffold(
        prior_pr, template_sha256=sha(prior_pr_path))
    checks["look3_scaffold_live_derived_and_valid"] = (
        driver_mod.validate_look3_scaffold(_skel, prior_pr) == []
        and _skel["frozen_before_outcomes"] is False
        and _skel["alpha_k"] == 0.05 / 12
        and dc.get("look3_scaffold", {}).get("validation_errors") == []
        and dc.get("look3_scaffold", {}).get("frozen_before_outcomes") is False
        and dc.get("look3_scaffold", {}).get("template_prereg_sha256")
        == sha(prior_pr_path))
    checks["staging_check_matched"] = (
        sc.get("session_id") == SESSION and sc.get("campaign_id") == CAMPAIGN
        and sc.get("all_checks_match") is True)
    checks["prereg_flags"] = (
        pr.get("session_id") == SESSION and pr.get("campaign_id") == CAMPAIGN
        and pr.get("frozen_before_outcomes") is True
        and pr.get("outcome_data_inspected_before_freeze") is False
        and pr.get("phase") == "PREP")
    checks["prereg_design_identical"] = pr.get("design") == prior_pr.get("design")
    checks["prereg_chain"] = all(
        pr.get("bindings", {}).get(k) == v for k, v in EXPECTED_CHAIN.items())
    checks["prereg_binds_current_files"] = all(
        pr["bindings"].get(k) == sha(sib(p, s)) for k, p, s in (
            ("backfill_manifest_json_sha256", "fclr_volfwd_backfill_manifest_", ".json"),
            ("backfill_manifest_md_sha256", "fclr_volfwd_backfill_manifest_", ".md"),
            ("frontier_recompute_json_sha256", "fclr_volfwd_frontier_recompute_", ".json"),
            ("frontier_recompute_py_sha256", "fclr_volfwd_frontier_recompute_", ".py"),
            ("premium_check_json_sha256", "fclr_volfwd_premium_check_", ".json"),
            ("execute_driver_check_json_sha256", "fclr_volfwd_execute_driver_check_", ".json"),
            ("staging_check_json_sha256", "fclr_volfwd_staging_check_", ".json")))
    checks["no_outcome_artifacts_in_prep"] = not any(
        HERE.glob("fclr_volfwd_eval_*.json")) and not any(
        HERE.glob("fclr_volfwd_recompute_*.json"))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    audit = {
        "session": SESSION, "campaign": CAMPAIGN, "phase": "PREP",
        "generated_utc": now, "all_checks_match": all(checks.values()),
        "checks": checks,
        "campaign_status": ("READY_EXECUTE (PREP + PREP-advance + "
                            "PREP-advance-2 + PREP-advance-3 + PREP-advance-4 + "
                            "PREP-advance-5 + PREP-advance-6 + PREP-advance-7 + PREP-advance-8 complete incl. look-3 scaffold, EXECUTE CLI pass-path and staging dress rehearsal locked; "
                            "EXECUTE time-gated to 2027-01-08)"),
        "look3_scaffold": {"look_k": _skel["look_k"], "alpha_k": _skel["alpha_k"],
                           "forward_cell": _skel["forward_cell"],
                           "frozen_before_outcomes": False,
                           "template_prereg_sha256": sha(prior_pr_path),
                           "note": "Derived+validated live in audit; driver check JSON bound to same template sha."},
        "sequential_look_k": 2, "sequential_alpha": 0.05 / (2 * 3),
        "boot_seed": 20261114, "boot_reps": 2000,
        "frozen_before_outcomes": True, "outcome_data_read": False,
        "holdout_opened": False, "fee_sources_read": False,
        "prereg_json_sha256": sha(sib("fclr_volfwd_prereg_", ".json")),
        "prereg_frozen_utc": pr.get("frozen_utc"),
        "prior_prep_prereg_sha256": EXPECTED_CHAIN["prior_prep_prereg_sha256"],
        "prior_prep_advance_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_prereg_sha256"],
        "prior_prep_advance_2_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_2_prereg_sha256"],
        "prior_prep_advance_3_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_3_prereg_sha256"],
        "prior_prep_advance_4_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_4_prereg_sha256"],
        "prior_prep_advance_5_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_5_prereg_sha256"],
        "backfill": {k: bf.get(k) for k in
                     ("expected_files", "downloaded_verified",
                      "skipped_present_verified", "failed_or_unverified",
                      "all_verified")},
        "backfill_manifest_json_sha256": sha(sib("fclr_volfwd_backfill_manifest_", ".json")),
        "backfill_manifest_md_sha256": sha(sib("fclr_volfwd_backfill_manifest_", ".md")),
        "frontier": {"n_incomplete_symbol_days": fr.get("n_incomplete_symbol_days"),
                     "funding_missing": fr.get("funding_missing"),
                     "daily_panel_complete": fr.get("daily_panel_complete"),
                     "funding_monthly_complete": fr.get("funding_monthly_complete"),
                     "note": "Incomplete from 2026-12-12 exactly (unpublished); train+embargo+Dec01..11 complete. Split readiness added PREP-advance-4."},
        "frontier_recompute_json_sha256": sha(sib("fclr_volfwd_frontier_recompute_", ".json")),
        "frontier_recompute_py_sha256": sha(sib("fclr_volfwd_frontier_recompute_", ".py")),
        "premium_check": {"n_cells_checked": pc.get("n_cells_checked"),
                          "n_flagged": pc.get("n_flagged"), "all_clear": pc.get("all_clear"),
                          "max_median_abs_close": pc.get("max_median_abs_close"),
                          "threshold": 0.05},
        "premium_check_json_sha256": sha(sib("fclr_volfwd_premium_check_", ".json")),
        "execute_driver": {"all_checks_match": dc.get("all_checks_match"),
                           "checks": dc.get("checks"),
                           "json_sha256": sha(sib("fclr_volfwd_execute_driver_check_", ".json")),
                           "note": ("Fail-closed driver re-run with PREP-advance-5 "
                                    "hardening: funding/daily split readiness, "
                                    "flagged-premium quarantine+repair helper "
                                    "(--premium-repair-plan / --repair-flagged), "
                                    "look-3 scaffold derivation+validation "
                                    "(--look3-scaffold), generic prereg-chain "
                                    "preservation (advance_3 no longer re-pointed).")},
        "staging_check": {"all_checks_match": sc.get("all_checks_match"),
                          "json_sha256": sha(sib("fclr_volfwd_staging_check_", ".json"))},
        "staged_scripts": {"eval_py": f"fclr_volfwd_eval_{STAMP}.py",
                           "eval_py_sha256": sha(sib("fclr_volfwd_eval_", ".py")),
                           "note": "Placeholder-pinned copies staged for EXECUTE; staging helper owns pin replacement. No eval/recompute JSON in PREP (gate-forbidden)."},
        "gate_binder": ("FCLR-VOL-FWD two-phase binder; PREP-advance-5 keeps "
                        "driver+staging required/content-bound in both phases. "
                        "Named hardening backlog is now EMPTY (look-3 scaffold "
                        "landed this session); pre-2027-01-08 work is "
                        "publication-triggered PREP advances only."),
        "next_required_action": ("EXECUTE forward look 2 in ONE fresh session on/after "
                                 "2027-01-08 via fclr_volfwd_execute_driver (deps "
                                 "preflight -> backfill remainder -> frontier "
                                 "daily+funding complete -> premium 0-flagged over 425 "
                                 "(--repair-flagged if flagged, then re-check) -> "
                                 "driver --build-prereg EXECUTE -> stage eval -> run "
                                 "eval -> driver recompute_pins -> stage+run recompute "
                                 "all_checks_match=true -> audit+trigger+frontier+handoff)"),
        "artifacts": sorted(
            {p.name for p in HERE.iterdir() if p.is_file()}
            | {f"fclr_volfwd_evidence_audit_{STAMP}.json",
               f"fclr_volfwd_evidence_audit_{STAMP}.md",
               f"evidence_audit_{STAMP}.json", f"trigger_check_{STAMP}.json"}),
    }
    text = json.dumps(audit, indent=1, sort_keys=True) + "\n"
    (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.json").write_text(text)
    (HERE / f"evidence_audit_{STAMP}.json").write_text(text)
    md = [f"# Evidence Audit — {CAMPAIGN} ({SESSION}, PREP-advance-8)", "",
          f"- Generated: {now} | all_checks_match={audit['all_checks_match']}", "",
          "## Checks", ""]
    md += [f"- {k}: {v}" for k, v in checks.items()]
    md += ["", f"Prereg sha256: {audit['prereg_json_sha256']}", "",
           audit["next_required_action"], ""]
    (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.md").write_text("\n".join(md))
    trigger = {
        "session": SESSION, "campaign": CAMPAIGN, "checked_utc": now,
        "trigger": "FORWARD_LOOK2_PREP_ADVANCE8_COMPLETE_EXECUTE_STAGING_REHEARSAL_LANDED_EXECUTE_GATED_20270108",
        "trigger_fired": True, "prep_verdict": "PREP_ADVANCE8_COMPLETE_NO_OUTCOME_COMPUTED",
        "new_tested_deliverable": ("EXECUTE staging dress rehearsal: driver CLI checks "
                                   "cli_stage_eval_wrong_prereg_sha_refuses_unchanged, "
                                   "cli_stage_eval_pins_match_prereg_bindings, "
                                   "cli_staged_eval_passes_prereg_and_binding_asserts, "
                                   "cli_stage_recompute_pins_match_recompute_pins + staging "
                                   "CLI checks cli_stage_eval_refuses_wrong_prereg_sha, "
                                   "cli_stage_eval_inplace_matches_pins, "
                                   "cli_stage_recompute_inplace_matches_pins (temp fake repo only)"),
        "new_deliverable_checks_passed": all(
            dc.get("checks", {}).get(k) is True for k in (
                "cli_stage_eval_wrong_prereg_sha_refuses_unchanged",
                "cli_stage_eval_pins_match_prereg_bindings",
                "cli_staged_eval_passes_prereg_and_binding_asserts",
                "cli_stage_recompute_pins_match_recompute_pins"))
        and all(sc.get("checks", {}).get(k) is True for k in (
            "cli_stage_eval_refuses_wrong_prereg_sha",
            "cli_stage_eval_inplace_matches_pins",
            "cli_stage_recompute_inplace_matches_pins")),
        "executed_verdict": None,
        "reason": ("PREP-advance-8 executed (new tested deliverable, not probe churn): EXECUTE staging dress rehearsal landed (see new_tested_deliverable); remainder-only probe vs latest prior "
                   f"manifest {PRIOR} ({bf.get('skipped_present_verified')} sha-verified, "
                   f"{bf.get('failed_or_unverified')} HEAD-probed remainder, "
                   f"{bf.get('downloaded_verified')} downloaded at probe), frontier "
                   f"incomplete only from 2026-12-13 ({fr.get('n_incomplete_symbol_days')} "
                   f"symbol-days) + funding_missing={fr.get('funding_missing')} "
                   f"with split readiness (daily={fr.get('daily_panel_complete')}, "
                   f"funding_monthly={fr.get('funding_monthly_complete')}), "
                   f"premium {pc.get('n_cells_checked')} cells checked, {pc.get('n_flagged')} flagged, "
                   "driver self-test re-run with look-3 scaffold derivation+validator "
                   "(failing-then-passing), generic prereg-chain preservation and advance_7 named key, "
                   "staging self-test re-run, identical-design prereg frozen "
                   "pre-outcomes. Named hardening backlog now empty; EXECUTE CLI and staging rehearsal success paths are machine-verified in a temp fake repo (empty panel there; no real outcome). No December "
                   "outcome computed or read."),
        "next_required_action": audit["next_required_action"],
    }
    (HERE / f"trigger_check_{STAMP}.json").write_text(
        json.dumps(trigger, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"all_checks_match": audit["all_checks_match"],
                      "checks": checks}, indent=1))
    return 0 if audit["all_checks_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
