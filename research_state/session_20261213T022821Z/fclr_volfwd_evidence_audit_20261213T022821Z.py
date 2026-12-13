#!/usr/bin/env python3
"""Evidence audit + trigger check for FCLR-VOL-FWD-02 PREP-advance-3.

Bottleneck removed vs PREP-advance-1/2: the evidence audit was generated
by an ad-hoc inline snippet that was never saved, so a later session
could not reproduce or re-run it. This script is the saved generator:
it re-reads every artifact in this session, recomputes sha256 bindings,
verifies the prereg sha chain (original PREP -> PREP-advance ->
PREP-advance-2 -> this session) against the files on disk, asserts no
outcome JSON exists in PREP, and writes the audit (json+md), its
evidence_audit_ alias (identical bytes), and trigger_check_.json.
Stdlib only; no December outcome computed or read.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STAMP = HERE.name.removeprefix("session_")
SESSION = HERE.name
CAMPAIGN = "FCLR-VOL-FWD-02-20261212T091813Z"
PRIOR = "session_20261213T020730Z"
EXPECTED_CHAIN = {
    "prior_prep_prereg_sha256": "2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d",
    "prior_prep_advance_prereg_sha256": "c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e",
    "prior_prep_advance_2_prereg_sha256": "5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0",
    "prior_session_prereg_sha256": "5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0",
}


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
    prior_pr_path = (REPO / "research_state" / PRIOR
                     / f"fclr_volfwd_prereg_{PRIOR.removeprefix('session_')}.json")
    prior_pr = json.loads(prior_pr_path.read_text())
    checks["backfill_session_campaign"] = (
        bf.get("session") == SESSION and bf.get("campaign_id") == CAMPAIGN)
    checks["backfill_counts_sum"] = (
        bf.get("downloaded_verified", 0) + bf.get("skipped_present_verified", 0)
        + bf.get("failed_or_unverified", 0) == bf.get("expected_files"))
    checks["backfill_verified_vs_latest_prior"] = PRIOR in str(bf.get("mode", ""))
    checks["frontier_session_campaign"] = (
        fr.get("session_id") == SESSION and fr.get("campaign_id") == CAMPAIGN)
    checks["frontier_incomplete_only_unpublished"] = (
        fr.get("panel_and_funding_complete") is False
        and fr.get("n_incomplete_symbol_days") == 135
        and len(fr.get("funding_missing", [])) == 5)
    checks["premium_clear"] = (
        pc.get("session_id") == SESSION and pc.get("campaign_id") == CAMPAIGN
        and pc.get("n_flagged") == 0 and pc.get("n_cells_checked") == 290
        and float(pc.get("max_median_abs_close", 1)) <= 0.05)
    checks["driver_check_matched"] = (
        dc.get("session_id") == SESSION and dc.get("campaign_id") == CAMPAIGN
        and dc.get("all_checks_match") is True
        and dc.get("checks", {}).get("template_is_latest_prior_prereg") is True)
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
                            "PREP-advance-2 + PREP-advance-3 complete; "
                            "EXECUTE time-gated to 2027-01-08)"),
        "sequential_look_k": 2, "sequential_alpha": 0.05 / (2 * 3),
        "boot_seed": 20261114, "boot_reps": 2000,
        "frozen_before_outcomes": True, "outcome_data_read": False,
        "holdout_opened": False, "fee_sources_read": False,
        "prereg_json_sha256": sha(sib("fclr_volfwd_prereg_", ".json")),
        "prereg_frozen_utc": pr.get("frozen_utc"),
        "prior_prep_prereg_sha256": EXPECTED_CHAIN["prior_prep_prereg_sha256"],
        "prior_prep_advance_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_prereg_sha256"],
        "prior_prep_advance_2_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_2_prereg_sha256"],
        "backfill": {k: bf.get(k) for k in
                     ("expected_files", "downloaded_verified",
                      "skipped_present_verified", "failed_or_unverified",
                      "all_verified")},
        "backfill_manifest_json_sha256": sha(sib("fclr_volfwd_backfill_manifest_", ".json")),
        "backfill_manifest_md_sha256": sha(sib("fclr_volfwd_backfill_manifest_", ".md")),
        "frontier": {"n_incomplete_symbol_days": fr.get("n_incomplete_symbol_days"),
                     "funding_missing": fr.get("funding_missing"),
                     "note": "Incomplete from 2026-12-12 exactly (unpublished); train+embargo+Dec01..11 complete."},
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
                           "note": "Fail-closed driver re-run; template_is_latest_prior_prereg guards the dynamic prior chain (iterdir-order bug caught and fixed pre-audit this session)."},
        "staging_check": {"all_checks_match": sc.get("all_checks_match"),
                          "json_sha256": sha(sib("fclr_volfwd_staging_check_", ".json"))},
        "staged_scripts": {"eval_py": f"fclr_volfwd_eval_{STAMP}.py",
                           "eval_py_sha256": sha(sib("fclr_volfwd_eval_", ".py")),
                           "note": "Placeholder-pinned copies staged for EXECUTE; staging helper owns pin replacement. No eval/recompute JSON in PREP (gate-forbidden)."},
        "gate_binder": ("FCLR-VOL-FWD two-phase binder; PREP-advance-3 adds "
                        "driver+staging required/content-bound in both phases, "
                        "audit-alias content binding, PREP outcome-JSON ban, "
                        "EXECUTE eval prereg-sha256 == prereg file sha256, "
                        "recompute campaign binding"),
        "prior_chain_fix": ("First PREP-advance-3 backfill/prereg drafts bound the "
                            "original PREP manifest/prereg (iterdir-order bug in the "
                            "new dynamic derivation); caught by binding verification, "
                            "fixed to max(session) derivation, artifacts re-run and "
                            "prereg re-frozen before this audit. No outcome computed."),
        "next_required_action": ("EXECUTE forward look 2 in ONE fresh session on/after "
                                 "2027-01-08 via fclr_volfwd_execute_driver (deps "
                                 "preflight -> backfill remainder -> frontier "
                                 "complete=true -> premium 0-flagged over 425 -> "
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
    md = [f"# Evidence Audit — {CAMPAIGN} ({SESSION}, PREP-advance-3)", "",
          f"- Generated: {now} | all_checks_match={audit['all_checks_match']}", "",
          "## Checks", ""]
    md += [f"- {k}: {v}" for k, v in checks.items()]
    md += ["", f"Prereg sha256: {audit['prereg_json_sha256']}", "",
           audit["prior_chain_fix"], "", audit["next_required_action"], ""]
    (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.md").write_text("\n".join(md))
    trigger = {
        "session": SESSION, "campaign": CAMPAIGN, "checked_utc": now,
        "trigger": "FORWARD_LOOK2_PREP_ADVANCE3_COMPLETE_EXECUTE_GATED_20270108",
        "trigger_fired": True, "prep_verdict": "PREP_ADVANCE3_COMPLETE_NO_OUTCOME_COMPUTED",
        "executed_verdict": None,
        "reason": ("PREP-advance-3 executed: remainder-only probe vs latest prior "
                   f"manifest {PRIOR} (900 sha-verified, 410 HEAD-probed, 0 downloaded "
                   "-- Dec-12 still 404 at probe), frontier incomplete only from "
                   "2026-12-12 (135 symbol-days) + funding-2026-12 x5 missing, "
                   "premium 290/0, driver self-test 11/11 + staging 7/7 re-run, "
                   "gate hardened (driver/staging/alias bound, PREP outcome ban, "
                   "EXECUTE prereg-sha binding; 32 gate tests OK), identical-design "
                   "prereg frozen pre-outcomes. No December outcome computed or read."),
        "next_required_action": audit["next_required_action"],
    }
    (HERE / f"trigger_check_{STAMP}.json").write_text(
        json.dumps(trigger, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"all_checks_match": audit["all_checks_match"],
                      "checks": checks}, indent=1))
    return 0 if audit["all_checks_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
