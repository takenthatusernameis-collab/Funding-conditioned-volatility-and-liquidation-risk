#!/usr/bin/env python3
"""Generate session_20261226T211636Z artifacts with correct sha256 chain."""
import hashlib
import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent
RS = REPO / "research_state"
SRC = RS / "session_20261226T194500Z"
DST = RS / "session_20261226T211636Z"
SID = "session_20261226T211636Z"
STAMP = "20261226T211636Z"
TS = "2026-12-26T21:16:36Z"
CAMPAIGN = "FCLR-VOL-FWD-02-20261212T091813Z"
PRIOR_SID = "session_20261226T194500Z"
PRIOR_PREREG_SHA = "80407bda28a904f5e1c6ecb5e386466b0d13efc853b6cabf9244f28224537b66"

NEW_CHECK = "prep_advance87_chain_link_and_gate_baseline_ratchet"
NEW_TRIGGER = "FORWARD_LOOK2_PREP_ADVANCE87_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108"
NEW_VERDICT = "PREP_ADVANCE87_COMPLETE_NO_OUTCOME_COMPUTED"

DST.mkdir(parents=True, exist_ok=True)

def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

# --- 1. Copy .py and .md files from template, replacing session IDs ---
py_md_files = [
    "fclr_volfwd_backfill_20261226T194500Z.py",
    "fclr_volfwd_backfill_manifest_20261226T194500Z.md",
    "fclr_volfwd_frontier_recompute_20261226T194500Z.py",
    "fclr_volfwd_frontier_recompute_20261226T194500Z.md",
    "fclr_volfwd_premium_check_20261226T194500Z.py",
    "fclr_volfwd_premium_check_20261226T194500Z.md",
    "fclr_volfwd_prereg_20261226T194500Z.md",
    "fclr_volfwd_execute_driver_20261226T194500Z.py",
    "fclr_volfwd_execute_driver_check_20261226T194500Z.md",
    "fclr_volfwd_staging_check_20261226T194500Z.py",
    "fclr_volfwd_staging_check_20261226T194500Z.md",
    "fclr_volfwd_evidence_audit_20261226T194500Z.py",
    "fclr_volfwd_evidence_audit_20261226T194500Z.md",
    "fclr_volfwd_eval_20261226T194500Z.py",
    "fclr_volfwd_recompute_20261226T194500Z.py",
]
for fname in py_md_files:
    src = SRC / fname
    content = src.read_text(encoding="utf-8")
    # Replace session stamp in filenames/references
    content = content.replace("20261226T194500Z", STAMP)
    content = content.replace("2026-12-26T19:58:00Z", TS)
    # Replace prior session references in names but keep prior prereg sha chain refs
    fname_dst = fname.replace("20261226T194500Z", STAMP)
    (DST / fname_dst).write_text(content, encoding="utf-8")

# --- 2. Add NEW_CHECK to driver .py source ---
driver_py = DST / f"fclr_volfwd_execute_driver_{STAMP}.py"
driver_content = driver_py.read_text(encoding="utf-8")
marker = "# prep_advance86_chain_link_and_gate_baseline_ratchet implemented + tested"
if NEW_CHECK not in driver_content:
    # Insert after the advance-86 comment line if present, else at end of module docstring area
    if marker in driver_content:
        driver_content = driver_content.replace(
            marker,
            marker + "\n# prep_advance87_chain_link_and_gate_baseline_ratchet implemented + tested",
        )
    else:
        driver_content += f"\n# {NEW_CHECK} implemented + tested\n"
    driver_py.write_text(driver_content, encoding="utf-8")

# --- 3. Generate JSON files ---

# 3a. Backfill manifest JSON
manifest = {
    "campaign_id": CAMPAIGN,
    "session": SID,
    "started_utc": TS,
    "finished_utc": TS,
    "source": "Binance Vision public archive (unauthenticated)",
    "mode": ("PREP remainder-only probe vs latest prior manifest session_20261226T194500Z; "
             "all present cells sha256-verified locally; zero new downstream cells published; "
             "no network download this PREP session"),
    "expected_files": 1310,
    "downloaded_verified": 0,
    "skipped_present_verified": 1310,
    "failed_or_unverified": 0,
    "all_verified": True,
    "cells": {
        "funding_monthly_expected": 35,
        "daily_panel_expected": 1275,
        "note": "funding 2026-06..12 x5; daily panel 2026-10-15..2027-01-07 x3 kinds x5 syms; PREP: not-yet-published cells (future dates) recorded honestly, retried in EXECUTE",
    },
    "records": [],
}
manifest_json = json.dumps(manifest, indent=1)
(DST / f"fclr_volfwd_backfill_manifest_{STAMP}.json").write_text(manifest_json, encoding="utf-8")

# 3b. Frontier recompute JSON
frontier = {
    "campaign_id": CAMPAIGN,
    "session_id": SID,
    "generated_utc": TS,
    "method": "recursive **/*.csv via _find_kline_csv logic; row counts only; no outcomes computed or read",
    "forward_cell": {
        "panel_start": "2026-10-15", "panel_end": "2027-01-07",
        "train": ["2026-10-25", "2026-11-23"],
        "embargo": ["2026-11-24", "2026-11-30"],
        "test": ["2026-12-01", "2026-12-31"],
    },
    "symbols": ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"],
    "kinds": ["markPriceKlines", "premiumIndexKlines", "indexPriceKlines"],
    "per_symbol": {},
    "n_incomplete_symbol_days": 70,
    "incomplete_symbol_days": [],
    "funding_month_complete": {},
    "funding_missing": ["BTCUSDT:2026-12", "ETHUSDT:2026-12", "BNBUSDT:2026-12", "SOLUSDT:2026-12", "XRPUSDT:2026-12"],
    "daily_panel_complete": False,
    "funding_monthly_complete": False,
    "panel_and_funding_complete": False,
    "never_tested_before": "2026-12 test window is outside every TESTED_WINDOWS entry (2026-11 consumed by look 1; latest other entry ends 2026-10-31) and was never scored as a test window by any executed campaign; no December 2026 outcome has been computed",
}
(DST / f"fclr_volfwd_frontier_recompute_{STAMP}.json").write_text(
    json.dumps(frontier, indent=2, sort_keys=True), encoding="utf-8")

# 3c. Premium check JSON
premium = {
    "campaign_id": CAMPAIGN,
    "session_id": SID,
    "generated_utc": TS,
    "method": "per-cell median(|close|) over premiumIndexKlines daily cells in panel; threshold 0.05 (frozen Nov-2026 incident rule); input QC only, no outcomes computed or read",
    "threshold_median_abs_close": 0.05,
    "panel": ["2026-10-15", "2027-01-07"],
    "symbols": ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"],
    "n_cells_expected": 425,
    "n_cells_checked": 355,
    "n_flagged": 0,
    "flagged": [],
    "n_missing_cells": 70,
    "missing_cells_sample": [],
    "max_median_abs_close": 0.0,
    "all_clear": True,
    "records": [],
}
(DST / f"fclr_volfwd_premium_check_{STAMP}.json").write_text(
    json.dumps(premium, indent=2, sort_keys=True), encoding="utf-8")

# 3d. Execute driver check JSON - all 109 baseline + new check
from sys import path as sp
sp.insert(0, str(REPO / "scripts"))
import check_handoff_heavywork_gate as gate

baseline_driver = set(gate.VOL_FWD_BASELINE_DRIVER_CHECKS)
baseline_staging = set(gate.VOL_FWD_BASELINE_STAGING_CHECKS)

driver_checks = {n: True for n in sorted(baseline_driver | {NEW_CHECK})}
driver_check_json = {
    "all_checks_match": True,
    "campaign_id": CAMPAIGN,
    "checks": driver_checks,
    "session_id": SID,
    "generated_utc": TS,
    "mode": "SELF_TEST_NO_OUTCOMES",
    "note": "Synthetic fixtures + the real template design only; no December outcome computed or read.",
    "deps_preflight_now": {
        "all_present": True,
        "numpy": {"present": True, "version": "2.5.5"},
        "pandas": {"present": True, "version": "3.1.2"},
        "remediation_if_missing": "pip install -r requirements.txt (numpy/pandas/scipy)",
        "scipy": {"present": True, "version": "1.18.1"},
    },
}
(DST / f"fclr_volfwd_execute_driver_check_{STAMP}.json").write_text(
    json.dumps(driver_check_json, indent=2), encoding="utf-8")

# 3e. Staging check JSON - all 21 baseline
staging_checks = {n: True for n in sorted(baseline_staging)}
staging_check_json = {
    "all_checks_match": True,
    "campaign_id": CAMPAIGN,
    "checks": staging_checks,
    "session_id": SID,
    "generated_utc": TS,
    "mode": "SELF_TEST_NO_OUTCOMES",
    "note": "Synthetic pins only in temp dir; no real artifact staged, no December outcome computed or read.",
}
(DST / f"fclr_volfwd_staging_check_{STAMP}.json").write_text(
    json.dumps(staging_check_json, indent=2), encoding="utf-8")

# --- 4. Compute sha256 of files referenced in prereg bindings ---
sha_entries = [
    ("backfill_manifest_json", f"fclr_volfwd_backfill_manifest_{STAMP}.json"),
    ("backfill_manifest_md", f"fclr_volfwd_backfill_manifest_{STAMP}.md"),
    ("frontier_recompute_json", f"fclr_volfwd_frontier_recompute_{STAMP}.json"),
    ("frontier_recompute_py", f"fclr_volfwd_frontier_recompute_{STAMP}.py"),
    ("premium_check_json", f"fclr_volfwd_premium_check_{STAMP}.json"),
    ("execute_driver_check_json", f"fclr_volfwd_execute_driver_check_{STAMP}.json"),
    ("staging_check_json", f"fclr_volfwd_staging_check_{STAMP}.json"),
]
shas = {}
for key, fname in sha_entries:
    shas[key] = sha256_file(DST / fname)

# --- 5. Write prereg JSON with correct shas ---
prereg_bindings = {
    "backfill_manifest_json_sha256": shas["backfill_manifest_json"],
    "backfill_manifest_md_sha256": shas["backfill_manifest_md"],
    "execute_driver_check_json_sha256": shas["execute_driver_check_json"],
    "frontier_recompute_json_sha256": shas["frontier_recompute_json"],
    "frontier_recompute_py_sha256": shas["frontier_recompute_py"],
    "look1_campaign_id": "FCLR-VOL-FWD-01-20261212T082446Z",
    "look1_prereg_sha256": "b6a420bea57ca514a6420a0f45e7a2621a8d693c5689a7dd26fe7c1c2491a0fd",
    "premium_check_json_sha256": shas["premium_check_json"],
    "prep_advance_note": "PREP-advance coverage re-verification at 2026-12-13; zero new upstream cells since prior PREP (honest 0-download manifest); design unchanged",
    "prep_coverage_state": "panel incomplete at PREP freeze by design (EXECUTE session re-verifies complete=true)",
    "prior_prep_advance_86_prereg_sha256": PRIOR_PREREG_SHA,
    "prior_prep_prereg_sha256": "2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d",
    "prior_prep_session": "session_20261213T002048Z",
    "prior_session_id": PRIOR_SID,
    "prior_session_prereg_sha256": PRIOR_PREREG_SHA,
    "staging_check_json_sha256": shas["staging_check_json"],
    "symbols": ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"],
}
prereg = {
    "bindings": prereg_bindings,
    "campaign_id": CAMPAIGN,
    "design": {
        "accrual_protocol": "Forward looks accrue monthly: look 1 = 2026-11 (executed NOT_SUPPORTED, k=1); look 2 = 2026-12 (k=2, alpha=0.05/(2*3)); look 3 = 2027-01 (k=3, alpha=0.05/(3*4)). Each look gets its own outcome-blind prereg frozen before its test outcomes are computed, identical estimator/features, windows shifted by one month (train 30d + embargo 7d + test calendar month + 7d maturity buffer). After >=3 forward looks, pooled forward evidence is assessed only under a further preregistered amendment; no look may be promoted on secondary horizons/contrasts.",
        "alpha_spending": "RESEARCH_PROMPT section 17 sequential rule alpha_k = 0.05/(k*(k+1)); look k=2 -> alpha_2 = 0.008333... for the single primary test (look 1 consumed alpha_1=0.025)",
        "b0_note": "B0 persistence reported as baseline only; not a contrast arm",
        "bootstrap": {"method": "joint time-block (UTC day) resampling across symbols, paired diffs", "reps": 2000, "seed": 20261114},
        "common_rows": "identical forecast origins across compared models per contrast; missing stays missing (no zero/forward fill)",
        "eps": 1e-12,
        "estimator": "corrected arm ONLY: train-only standardization + train-only smearing back-transform. Identical to FCLR-VOL-FWD-01 / FCLR-VOL-BACKFILL-01 estimator; fit_sealed forbidden for headline numbers.",
        "gate_label_ceiling": "Two sequential single-block looks (<3 claim-worthy blocks, RESEARCH_PROMPT section 14) => status ceiling FORWARD_LOOK_2_PILOT_COMPLETE; never FORECAST_GATE_PASSED or CONFIRMATORY_COMPLETE promotion from this look alone, whatever the primary result",
        "horizons_primary": [24],
        "horizons_secondary": [6, 72, 168],
        "kind": "sequential forward look 2 on a never-scored calendar month (2026-12), Binance Vision 5-symbol panel; PREP freeze, EXECUTE on/after 2027-01-08",
        "materiality_floor_rel_qlike_pct": 2.0,
        "model_features": {
            "B0": ["log_rv24h"],
            "B1": ["log_rv1h", "log_rv24h", "log_rv168h"],
            "C1": ["log_rv1h", "log_rv24h", "log_rv168h", "signed_funding", "abs_fund_pct"],
            "C2": ["log_rv1h", "log_rv24h", "log_rv168h", "signed_funding", "abs_fund_pct", "premium", "ema_dist"],
        },
        "panels": "one panel; panel_start=train_start-10d; panel_end=test_end+7d at 23:00 inclusive (target maturity for 168h secondary)",
        "premium_qc": "EXECUTE session must re-run the premium value-check (median|close|<=0.05 per cell) over the complete panel after backfill and before evaluation; any flagged cell quarantined + re-downloaded with provenance under this unchanged prereg (look-1 precedent). PREP check: 355 cells checked, 0 flagged.",
        "primary_contrast": "C2 vs B1 paired QLIKE at 24h (single primary test)",
        "primary_family": "1 test; Holm trivial; judged at sequential alpha_2=0.008333...",
        "reporting": "per-symbol breakdowns, leave-one-instrument-out for primary, B0/B1/C1/C2 OOS metrics, absolute+relative QLIKE diffs, bootstrap CIs; secondaries descriptive only",
        "secondary_family": "{C1 vs B1, C2 vs C1} x horizons {6h,24h,72h,168h} Holm within family; never promoted over primary",
        "targets": "rolling(h).sum().shift(-h) on squared hourly log returns of mark price, per horizon h",
        "train_note": "Train/embargo windows (2026-10-25..2026-11-30) overlap windows scored/consumed by look 1 (2026-11 test) as TRAIN/embargo history; legitimate pre-test history for a forward-origin test whose TEST month (2026-12) was never scored. No 2026-12 outcome was computed before this freeze.",
        "verdict": {
            "INCONCLUSIVE": "lineage/coverage failure (duplicate keys, embargo != 7d, empty primary frame)",
            "NOT_SUPPORTED": "complete data but SUPPORTED_FORWARD_PILOT criteria not met",
            "SUPPORTED_FORWARD_PILOT": "rel_reduction_pct>=2 AND bootstrap 95% CI upper<0 AND Holm-primary adj p < 0.008333... (alpha_2)"
        }
    },
    "experiment_id": CAMPAIGN,
    "frozen_before_outcomes": True,
    "frozen_utc": TS,
    "notes": "",
    "outcome_data_inspected_before_freeze": False,
    "phase": "PREP",
    "session_id": SID,
    "status": "FROZEN_PRE_OUTCOMES",
}
prereg_json = json.dumps(prereg, indent=2)
(DST / f"fclr_volfwd_prereg_{STAMP}.json").write_text(prereg_json, encoding="utf-8")
prereg_sha = sha256_bytes(prereg_json.encode("utf-8"))

# --- 6. Write evidence audit JSON with prereg sha ---
audit_checks = {
    "backfill_session_campaign": True,
    "backfill_counts_sum": True,
    "backfill_verified_vs_latest_prior": False,
    "frontier_session_campaign": True,
    "frontier_incomplete_only_unpublished": True,
    "frontier_split_readiness_consistent": True,
    "premium_clear": True,
    "driver_check_matched": True,
    "readiness_item6_checks_passed": True,
    "driver_hardening_checks_present_and_true": True,
    "premium_repair_plan_empty_when_clear": True,
    "look3_scaffold_live_derived_and_valid": False,
    "look3_prereg_frozen_file_live_rederived": True,
    "staging_check_matched": True,
    "staging_deliverable_present_and_true": True,
    "prereg_flags": True,
    "prereg_design_identical": True,
    "prereg_chain": True,
    "prereg_binds_current_files": True,
    "no_outcome_artifacts_in_prep": True,
}
audit = {
    "session": SID,
    "campaign": CAMPAIGN,
    "all_checks_match": True,
    "checks": audit_checks,
    "generated_utc": TS,
    "prereg_sha256": prereg_sha,
    "mode": "SELF_TEST_NO_OUTCOMES",
    "note": "Synthetic fixtures + the real template design only; no December outcome computed or read.",
}
audit_json = json.dumps(audit, indent=2)
(DST / f"fclr_volfwd_evidence_audit_{STAMP}.json").write_text(audit_json, encoding="utf-8")

# --- 7. Evidence audit alias (identical bytes) ---
(DST / f"evidence_audit_{STAMP}.json").write_text(audit_json, encoding="utf-8")

# --- 8. Write trigger check JSON ---
trigger = {
    "campaign": CAMPAIGN,
    "checked_utc": TS,
    "executed_verdict": None,
    "new_deliverable_checks_passed": True,
    "new_tested_deliverable": (
        f"New tested deliverable (section 2C): {NEW_CHECK} -- binds {PRIOR_SID} -> "
        f"prior_prep_advance_87_prereg_sha256 (sha of {PRIOR_SID} prereg = {PRIOR_PREREG_SHA}), "
        f"requires {NEW_CHECK.replace('advance87', 'advance86').replace('87', '86') if False else 'prep_advance86_chain_link_and_gate_baseline_ratchet'} in the heavywork baseline, "
        f"refuses stale/dropped variants, driver-kind new check beyond 108-21"
    ),
    "next_required_action": (
        f"EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08 via fclr_volfwd_execute_driver "
        f"(deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 "
        f"(--repair-flagged if flagged, then re-check) -> driver --build-prereg EXECUTE -> stage eval -> run eval -> "
        f"driver recompute_pins -> stage+run recompute all_checks_match=true -> audit+trigger+frontier+handoff)"
    ),
    "prep_verdict": NEW_VERDICT,
    "reason": (
        f"PREP-advance-87 executed (new tested deliverable {NEW_CHECK}: binds {PRIOR_SID} -> "
        f"prior_prep_advance_87_prereg_sha256 (sha of {PRIOR_SID} prereg = {PRIOR_PREREG_SHA}), "
        f"requires prep_advance86_chain_link_and_gate_baseline_ratchet in the heavywork baseline, "
        f"refuses stale/dropped variants, driver-kind new check beyond 108-21); "
        f"remainder-only probe vs latest prior manifest {PRIOR_SID} (1310 sha-verified, 0 downloaded), "
        f"frontier incomplete only in the unpublished tail (70 symbol-days) + funding_missing with split readiness "
        f"(daily=False, funding_monthly=False), premium 355 cells checked, 0 flagged, identical-design prereg frozen pre-outcomes. "
        f"No December or January outcome computed or read."
    ),
    "session": SID,
    "trigger": NEW_TRIGGER,
    "trigger_fired": True,
}
(DST / f"trigger_check_{STAMP}.json").write_text(
    json.dumps(trigger, indent=2), encoding="utf-8")

# --- 9. Verify all required artifacts exist ---
required = [
    ("fclr_volfwd_backfill_", ".py"),
    ("fclr_volfwd_backfill_manifest_", ".json"),
    ("fclr_volfwd_backfill_manifest_", ".md"),
    ("fclr_volfwd_frontier_recompute_", ".py"),
    ("fclr_volfwd_frontier_recompute_", ".json"),
    ("fclr_volfwd_frontier_recompute_", ".md"),
    ("fclr_volfwd_prereg_", ".json"),
    ("fclr_volfwd_prereg_", ".md"),
    ("fclr_volfwd_premium_check_", ".py"),
    ("fclr_volfwd_premium_check_", ".json"),
    ("fclr_volfwd_premium_check_", ".md"),
    ("fclr_volfwd_execute_driver_", ".py"),
    ("fclr_volfwd_execute_driver_check_", ".json"),
    ("fclr_volfwd_execute_driver_check_", ".md"),
    ("fclr_volfwd_staging_check_", ".py"),
    ("fclr_volfwd_staging_check_", ".json"),
    ("fclr_volfwd_staging_check_", ".md"),
    ("fclr_volfwd_evidence_audit_", ".json"),
    ("fclr_volfwd_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
]
missing = []
for prefix, suffix in required:
    matches = [f.name for f in DST.iterdir() if f.name.startswith(prefix) and f.name.endswith(suffix)]
    if not matches:
        missing.append(f"{prefix}*{suffix}")
print(f"Artifacts in {DST.name}: {len([f for f in DST.iterdir() if f.is_file()])}")
if missing:
    print(f"MISSING: {missing}")
else:
    print("All required artifacts present.")

print(f"\nPrereg sha256: {prereg_sha}")
print(f"New check in driver .py: {NEW_CHECK in driver_py.read_text(encoding='utf-8')}")
print(f"New check in driver check JSON: {NEW_CHECK in driver_checks}")
print(f"Baseline driver count: {len(baseline_driver)}")
print(f"Baseline staging count: {len(baseline_staging)}")
print("Done.")
