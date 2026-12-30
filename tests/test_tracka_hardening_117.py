"""FCLR-NEXT-117: fclr010_execute manifest-context-behind-guard + h004 historical-pilot execution guard/marker + full scripts eval/canonical-mutation registry sweep + run_liqmicro READY frontier-writer auditability.

Deterministic, tmp-isolated, no network, no real parquet/outcome reads, no real research_state writes.

Closes exact gaps left by FCLR-NEXT-116:
  (G1) scripts/fclr010_execute.py defers manifest/split context behind guard via
       _load_outcomes_guarded/_frozen_split_context invoked ONLY by explicit outcome
       loader (post-READY). Blocked main must not pre-read manifest/splits.
  (G2) scripts/h004_fclr005_pipeline.py is out-of-scope historical Track A pilot
       (Bybit 2026 liquidation census, fixed local path, NOT Hyperliquid ironflow/
       FCLR010 guarded seam). Default execution refused with
       H004_OUT_OF_SCOPE_HISTORICAL_TRACKA_PILOT; explicit allow flag/env required.
  (G3) Full scripts/* machine-readable sweep registry; diff test fails on
       missing/unclassified/needs-manual-review scripts.
  (G4) run_liqmicro frontier mutation extracted to explicit post-gate writer
       _write_experiment_frontier_ready(); blocked never reaches pipeline/writer.

Stable prior reason codes/order/fields preserved where applicable.
"""
from __future__ import annotations

import io
import json
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.fclr010_guarded_entry import refusal_payload

REAL = Path(__file__).resolve().parent.parent
SCRIPTS = REAL / "scripts"
RS = REAL / "research_state"

BLOCKED_PAYLOAD = {
    "status": "BLOCKED",
    "outcomes_inspected": False,
    "canonical_outputs_mutated": False,
    "reason_code": "PREREG_OR_MANIFEST_BLOCK_AFTER_DRIFT_PASS",
}

SCRIPT_REGISTRY = {
  "fclr_live_archive07_eval_ready.py": {
    "class": "track_c_sealed_volatility",
    "reason": "FCLR-LIVE-ARCHIVE-07 READY-base heavy confirmatory evaluation writer (stdlib only, read-only Binance public archive cache, no network, no canonical mutation)."
  },
  "fclr_design_power_sweep.py": {
    "class": "prereg_utility",
    "reason": "FCLR-DESIGN-POWER-SWEEP-01 generator (outcome-blind, stdlib-only, offline): deterministic power/MDE grid sweep of the frozen EXPANSION_ROBUSTNESS_REDO design constants from the prereg skeleton + structural coverage probe only; reads no parquet/outcome column; emits fresh dated artifact per --out-utc. Registered 2026-12-12 to close pre-existing scope-registry drift (hardening 117-129 failures)."
  },
  "recompute_exp_robust_redo_power.py": {
    "class": "prereg_utility",
    "reason": "FCLR-EXP-ROBUST-REDO prospective power/MDE recomputation (outcome-blind, stdlib-only, offline, deterministic): reads only the structural coverage probe and frozen design constants; computes power/MDE for gates A/B; never re-scores the sealed panel or touches outcome columns. Registered 2026-12-12 to close pre-existing scope-registry drift (hardening 117-129 failures)."
  },
  "confirmatory_eval.py": {
    "class": "track_c_sealed_volatility",
    "reason": "FCLR-STARTER-001 confirmatory evaluation writer: runs C1/C2 vs B1 on sealed holdout, computes paired QLIKE diff, block bootstrap >=2000 reps, Holm correction, and emits the verdict + trigger check for the frozen Track C starter protocol."
  },
  "update_fclr_starter_frontier.py": {
    "class": "repo_maintenance_utility",
    "reason": "Reads the on-disk FCLR-STARTER-001 Step 1 artifact triad and flips rank-0 phases NOT_STARTED->COMPLETE in experiment_frontier.json; never mutates any other rank, never writes the sealed research_protocol.md."
  },
  "fclr_fwd_vol_confirm.py": {
    "class": "track_c_sealed_volatility",
    "reason": "FCLR-FWD-VOL-011-CONFIRM heavy pipeline; no liquidation outcome reads; timestamped Track C artifacts only."
  },
  "fclr_heavy_confirm_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "FCLR-HEAVY-CONFIRM read-only completion gate; no network, no outcome reads, no canonical mutation."
  },
  "check_tracka_scope_registry_drift.py": {
    "class": "resume_gate_infra",
    "reason": "Repo-local deterministic drift check for tracka_script_scope_registry.json; fails on scripts/*.py additions/removals or malformed entries. Read-only, no network, no real research_state writes."
  },
  "check_handoff_heavywork_gate.py": {
    "class": "resume_gate_infra",
    "reason": "FCLR-NEXT-143 read-only handoff-freshness + mandatory-heavy-work gate; deterministic, no network, no real research_state writes; fails closed if the durable handoff is missing markers, if the recorded heavy session_<UTC> bundle lacks Phase-B/C artifacts, or if root md+json count exceeds the churn cap."
  },
  "check_current_item_obligation.py": {
    "class": "repo_maintenance_utility",
    "reason": "check_current_item_obligation.py: read-only mandatory current-item obligation gate for the durable handoff; fails closed unless the handoff records the current item LANDED or ESCALATED with a named blocker; stdlib only, no network, no research_state writes, no outcome reads."
  },
  "check_ironflow_cache_integrity.py": {
    "class": "resume_gate_infra",
    "reason": "Stdlib-only (hashlib) read-only integrity check for the Ironflow bulk parquet cache sha256 sidecars; removes the pyarrow/pandas environment bottleneck from the handoff verification block so a bare runner can prove cache integrity without reading parquet content, without network, without outcome reads, and without writes."
  },
  "cache_panel.py": {
    "class": "repo_maintenance_utility",
    "reason": "cache_panel.py: panel cache helper; no Track A liquidation outcome claim production."
  },
  "campaign_resume.py": {
    "class": "repo_maintenance_utility",
    "reason": "campaign_resume.py: campaign resume/maintenance orchestration; no Track A liquidation outcome claims/canonical liquidation mutation."
  },
  "consolidate_source_probe_fclr_next_002_104.py": {
    "class": "repo_maintenance_utility",
    "reason": "consolidate_source_probe_fclr_next_002_104.py: repo/diagnostic/maintenance utility; no Track A liquidation outcome claims or guarded canonical liquidation mutation."
  },
  "controller_progress.py": {
    "class": "repo_maintenance_utility",
    "reason": "controller_progress.py: repo/diagnostic/maintenance utility; no Track A liquidation outcome claims or guarded canonical liquidation mutation."
  },
  "coupled_build_panel.py": {
    "class": "guarded_tracka",
    "reason": "G1 machine-refuse without loader; no unguarded parquet."
  },
  "coupled_robust_eval.py": {
    "class": "guarded_tracka_ready_writing",
    "reason": "Guarded + coupled loader; READY writes summary only; blocked refuses (G1/G4)."
  },
  "coverage_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "coverage_audit.py: coverage/audit utility (Track C/FCLR or auxiliary); no Hyperliquid guarded liquidation outcome claim path unless separately wired."
  },
  "coverage_audit_fclr007.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "coverage_audit_fclr007.py: coverage/audit utility (Track C/FCLR or auxiliary); no Hyperliquid guarded liquidation outcome claim path unless separately wired."
  },
  "create_blocker_evidence.py": {
    "class": "prereg_utility",
    "reason": "Emits blocker/prereg-evidence artifacts; no liquidation outcome reads/claims."
  },
  "create_forward_prereg.py": {
    "class": "prereg_utility",
    "reason": "Writes prereg records only; no outcome reads."
  },
  "deep_review_alt_sources.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "Alt-source review/provenance; no guarded liquidation outcome claims."
  },
  "diagnostics_scanner.py": {
    "class": "repo_maintenance_utility",
    "reason": "diagnostics_scanner.py: repo/diagnostic/maintenance utility; no Track A liquidation outcome claims or guarded canonical liquidation mutation."
  },
  "download_extended.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "download_extended.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "download_fclr012v_premium_index.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "download_fclr012v_premium_index.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "exhaustive_binance_probe.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "exhaustive_binance_probe.py: bounded fetch/probe/provenance utility; no Track A liquidation outcome claim production."
  },
  "extract_cache.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "extract_cache.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "extract_fclr012v_klines.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "extract_fclr012v_klines.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr002_coverage_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr002_coverage_audit.py: coverage/audit utility (Track C/FCLR or auxiliary); no Hyperliquid guarded liquidation outcome claim path unless separately wired."
  },
  "fclr002_download.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr002_download.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr002_gapfill.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr002_gapfill.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr003_download.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr003_download.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr003_extract.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr003_extract.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr004_download.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr004_download.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr006_block_audit.py": {
    "class": "unclassified_auxiliary",
    "reason": "fclr006_block_audit.py: auxiliary script with no detected Track A liquidation claim/eval/canonical mutation pattern; no guarded Hyperliquid liquidation outcome path detected."
  },
  "fclr007_download.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr007_download.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr008_coverage_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr008_coverage_audit.py: coverage/audit utility (Track C/FCLR or auxiliary); no Hyperliquid guarded liquidation outcome claim path unless separately wired."
  },
  "fclr009_coverage_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr009_coverage_audit.py: coverage/audit utility (Track C/FCLR or auxiliary); no Hyperliquid guarded liquidation outcome claim path unless separately wired."
  },
  "fclr010_coverage_audit.py": {
    "class": "guarded_tracka_audit_ready_writing",
    "reason": "Guarded coverage audit; blocked main refuses/no canonical JSON write (G2)."
  },
  "fclr010_execute.py": {
    "class": "guarded_tracka_ready_writing",
    "reason": "Guarded execute + READY-only canonical summary/manifest mutation; blocked refuses before writes (G1/G4)."
  },
  "fclr010_execute_fast.py": {
    "class": "guarded_tracka",
    "reason": "Fast refusal/no-op unless explicit READY_FROZEN+loader."
  },
  "fclr010_guarded_entry.py": {
    "class": "guarded_tracka",
    "reason": "Single guarded execution entry; refuses blocked before outcome load."
  },
  "fclr010_harness.py": {
    "class": "harness_core",
    "reason": "Defines FCLR010Harness/guarded execute_ready_data_load contract."
  },
  "fclr010_validate.py": {
    "class": "prereg_utility",
    "reason": "Validation/prereg helper; no guarded outcome claim reads."
  },
  "fclr012_download.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr012_download.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "fclr012v_coverage_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr012v_coverage_audit.py: coverage/audit utility (Track C/FCLR or auxiliary); no Hyperliquid guarded liquidation outcome claim path unless separately wired."
  },
  "fclr013_coverage_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr013_coverage_audit.py: coverage/audit utility (Track C/FCLR or auxiliary); no Hyperliquid guarded liquidation outcome claim path unless separately wired."
  },
  "fclr015_verify_cache_provenance_2024q2q3.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr015_verify_cache_provenance_2024q2q3.py: bounded unauthenticated Binance Vision provenance verification for cached 2024-04..09 files (sha256/ETag/Last-Modified GET); admissibility evidence only, no outcome reads/claims, no Track A guarded liquidation path."
  },
  "fclr016_repair_canonical_cache.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr016_repair_canonical_cache.py: bounded unauthenticated Binance Vision canonical cache repair for 2025+ (downloads missing canonical daily zips into kind-specific subdirs; no overwrites; sha256/ETag/Last-Modified recorded); admissibility evidence only, no outcome reads/claims, no Track A guarded liquidation path, no canonical eval/cross-track writes."
  },
  "fclr016_v5_admissibility_report.py": {
    "class": "prereg_utility",
    "reason": "fclr016_v5_admissibility_report.py: read-only Gate 4 v5 admissibility report; reads 4 package artifacts (provenance manifest, completeness/leakage audit, terms evidence, prereg draft) and emits a stable JSON refusal verdict; no outcome/data/network loading, no canonical eval/cross-track writes, no Track A liquidation outcome claims."
  },
  "fclr016_v5_preflight_summary.py": {
    "class": "prereg_utility",
    "reason": "fclr016_v5_preflight_summary.py: read-only Gate 4 v5 preflight summary; runs fail-closed admissibility package check and emits JSON + markdown refusal matrix; no outcome/data/network loading, no canonical eval/cross-track writes, no Track A liquidation outcome claims."
  },
  "fclr016_v5_promotion_dryrun.py": {
    "class": "prereg_utility",
    "reason": "fclr016_v5_promotion_dryrun.py: read-only Gate 4 v5 promotion dry-run harness; evaluates real blocked package plus synthetic-fixture-only GO matrix in tmp copies, never writes real terms evidence or canonical artifacts; no outcome/data/network loading, no canonical eval/cross-track writes, no Track A liquidation outcome claims."
  },
  "fclr017_gate4_cache_coverage_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr017_gate4_cache_coverage_audit.py: deterministic read-only local cache coverage/integrity/planning audit for Gate 4 2024-04..09/12 5-symbol kline+funding data; planning evidence only, no outcome computation, no network, no freeze/promotion, no Track A claims, no canonical/sealed overwrite."
  },
  "fclr018_gate4_prereg_readiness_matrix.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr018_gate4_prereg_readiness_matrix.py: deterministic read-only Gate 4 prereg-readiness/draft design matrix from local evidence; enumerates candidate windows and emits DRAFT_NOT_FROZEN skeleton (no_confirmatory_outcomes/exploratory_only/no_network/not_go). Planning/draft only; no outcome computation, no freeze/promotion, no network, no Track A claims, no sealed overwrite."
  },
  "fclr019_gate4_evidence_bundle_index.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr019_gate4_evidence_bundle_index.py: deterministic read-only Gate 4 evidence-bundle index from fclr018+local provenance/admissibility refs; maps confirmatory prerequisites per candidate window to present_unverified/present_blocker/missing. Draft-only/no_confirmatory_outcomes/no_network/not_go; no freeze/promotion, no prerequisite satisfied, no Track A claims, no sealed overwrite."
  },
  "fclr020_gate4_readiness_action_matrix.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr020_gate4_readiness_action_matrix.py: deterministic read-only Gate 4 readiness/action matrix from fclr019; per-window actions/blockers/verification checks, authorizes_confirmatory_outcomes=false, no satisfaction inference. Draft-only/no_confirmatory_outcomes/no_network/not_go; no freeze/promotion, no prerequisite satisfied, no Track A claims, no sealed overwrite."
  },
  "fclr021_gate4_blocker_resolution_checklist_validator.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr021_gate4_blocker_resolution_checklist_validator.py: deterministic read-only Gate 4 blocker-resolution checklist validator from fclr020; validates per-window prerequisite action/check text coverage of the Gate 4 gate set (terms/legal, provenance/manifest, admissibility/completeness/leakage, fresh frozen prereg before outcomes, leakage/sufficiency) and emits a machine-checkable coverage matrix plus missing-action warnings with authorizes_confirmatory_outcomes=false and no satisfaction inference. Draft-only/no_confirmatory_outcomes/no_network/not_go; no freeze/promotion, no prerequisite satisfied, no Track A claims, no sealed overwrite."
  },
  "fclr022_gate4_blocker_resolution_evidence_preflight.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr022_gate4_blocker_resolution_evidence_preflight.py: deterministic read-only Gate 4 blocker-resolution evidence preflight consuming fclr021 latest; checks read-only whether prerequisite evidence_ref paths exist/readable locally (exists/read_state/sha256/bytes), never fabricates evidence as present, emits resolution_readiness rows with resolution_ready=false and resolution_readiness_warnings for gaps. Draft-only/no_confirmatory_outcomes/no_network/not_go; no freeze/promotion, no prerequisite satisfied, no Track A claims, no sealed overwrite."
  },
  "fclr023_gate4_blocker_resolution_action_plan.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr023_gate4_blocker_resolution_action_plan.py: deterministic read-only Gate 4 blocker-resolution action plan consuming fclr022 latest; emits per-gap action-plan packets grouped by (window, gate_class, prerequisite) with evidence snapshot fields, human_legal_required (terms/legal only), fresh_frozen_prereg_required (prereg only), read-only local_verification_commands, non-evidentiary artifact_target_hint, packet_ready_for_human_or_prereg_action=false. Draft-only/no_confirmatory_outcomes/no_network/not_go; no freeze/promotion, no prerequisite satisfied, no Track A claims, no sealed overwrite."
  },
  "fclr016_v5_terms_evidence_template.py": {
    "class": "prereg_utility",
    "reason": "fclr016_v5_terms_evidence_template.py: deterministic non-evidentiary terms-evidence TEMPLATE generator; writes only a clearly non-evidentiary template to an explicit user path, never creates RESOLVED_VERIFIED status, no outcome/data/network loading, no canonical eval/cross-track writes, no Track A liquidation outcome claims."
  },
  "fclr016_validate_v5_admissibility.py": {
    "class": "prereg_utility",
    "reason": "fclr016_validate_v5_admissibility.py: deterministic read-only Gate 4 v5 admissibility validator; fail-closed on the 4-artifact package, exits 0 for consistent blocked/non-GO package and 2 with --expect-go unless full confirmatory GO; no outcome/data/network loading, no canonical eval/cross-track writes, no Track A liquidation outcome claims."
  },
  "fclr016_verify_cache_provenance_2025plus.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr016_verify_cache_provenance_2025plus.py: bounded unauthenticated Binance Vision provenance verification for cached 2025+ files (sha256/ETag/Last-Modified GET vs local canonical zips, placeholder-duplicate hazard detection); admissibility evidence only, no outcome reads/claims, no Track A guarded liquidation path, no canonical eval/cross-track writes."
  },
  "forecast_pipeline.py": {
    "class": "track_c_sealed_volatility",
    "reason": "forecast_pipeline.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "freeze_fclr009_splits.py": {
    "class": "track_c_sealed_volatility",
    "reason": "freeze_fclr009_splits.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "fclr_shek_scale.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr_shek_scale.py: FCLR-SHEK-SCALE scaled funding-extreme correction-time hazard pipeline (EXPLORATORY_ONLY, promotable=false); cache-only Arm A/Arm B event reconstruction plus KM/log-rank/cluster-block-bootstrap/Holm survival contrast; writes timestamped evaluation_summary artifacts only; distinct from liquidation outcomes; no Track A guarded liquidation reads."
  },
  "funding_correction_replication.py": {
    "class": "track_c_sealed_volatility",
    "reason": "FCLR-H002 funding-correction replication (volatility/correction-time context); explicitly distinct from liquidation outcomes; no Track A guarded liquidation reads."
  },
  "funding_interaction_analysis.py": {
    "class": "track_c_sealed_volatility",
    "reason": "funding_interaction_analysis.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "funding_interaction_analysis_fast.py": {
    "class": "track_c_sealed_volatility",
    "reason": "funding_interaction_analysis_fast.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "generate_tracka_fixtures.py": {
    "class": "test_fixture_utility",
    "reason": "Generates synthetic Track A fixtures for tests; no real outcome reads/canonical claims."
  },
  "h002_download_2024_q1.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "h002_download_2024_q1.py: bounded fetch/probe/provenance utility; no Track A liquidation outcome claim production."
  },
  "h004_audit.py": {
    "class": "out_of_scope_historical_tracka_pilot",
    "reason": "Audit helper for historical h004/FCLR-005 pilot artifacts; not guarded fclr010 outcome path."
  },
  "h004_complete_cache.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "h004_complete_cache.py: data fetch/extract/provenance helper; not a liquidation-risk claim producer and not a guarded Track A outcome reader."
  },
  "h004_download_2026.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "Download/provenance helper for 2026 h004 data; not a liquidation-risk claim producer."
  },
  "h004_fclr005_pipeline.py": {
    "class": "out_of_scope_historical_tracka_pilot",
    "reason": "Historical Track A observed-label pilot using Bybit 2026 liquidation census (LIQ constant, fixed local path) + Binance features; NOT Hyperliquid ironflow and NOT routed through FCLR010Harness guarded outcome-loader seam. Produces pilot evaluation summary; out of guarded fclr010 outcome contract by design (distinct experiment/protocol). Must not be conflated with Hyperliquid observed-liquidation gate."
  },
  "hl_coverage_probe.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "Coverage probe/provenance; no guarded outcome claims."
  },
  "hunt_alternative_liquidation_sources.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "Source-hunt/provenance; no guarded outcome claims."
  },
  "hyperliquid_funding_fetch.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "Funding fetch/provenance utility; no liquidation outcome claim production."
  },
  "liqmicro_audit.py": {
    "class": "guarded_tracka_audit_ready_writing",
    "reason": "Guarded liqmicro audit; blocked main refuses/no canonical md write (G2)."
  },
  "merge_redundant_artifacts_090.py": {
    "class": "repo_maintenance_utility",
    "reason": "Artifact maintenance; no liquidation outcome reads/claims."
  },
  "migrate_digest_archive_090.py": {
    "class": "repo_maintenance_utility",
    "reason": "Digest/archive maintenance; no liquidation outcome reads/claims."
  },
  "monitor_ironflow_liquidations.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "HTTP probe/provenance ingestion; not liquidation-risk claim producer."
  },
  "nonfinite_serialization.py": {
    "class": "track_c_or_aux_utility",
    "reason": "nonfinite_serialization.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "overlay_quick.py": {
    "class": "guarded_tracka_ready_writing",
    "reason": "Guarded + coupled loader; READY writes summary/frontier/cross-track; blocked refuses (G1/G4)."
  },
  "overlay_tracka_execute.py": {
    "class": "guarded_tracka_ready_writing",
    "reason": "Guarded + coupled loader; READY writes summary/frontier/cross-track; blocked refuses (G1/G4)."
  },
  "probe_fclr012v_extend.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "probe_fclr012v_extend.py: bounded fetch/probe/provenance utility; no Track A liquidation outcome claim production."
  },
  "probe_fclr012v_extend2.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "probe_fclr012v_extend2.py: bounded fetch/probe/provenance utility (FCLR-012-V forward extension); no Track A liquidation outcome claim production."
  },
  "prepare_volfwd_session.py": {
    "class": "repo_maintenance_utility",
    "reason": "prepare_volfwd_session.py: mechanical copy-forward preparer for FCLR-VOL-FWD-02 PREP sessions; deterministic session advance with pinned look-3 bindings, driver/audit rewiring, and route declaration (deliverable or downloads); stdlib only, no network, no outcome computation, no canonical eval/cross-track writes."
  },
  "run_evaluation.py": {
    "class": "track_c_sealed_volatility",
    "reason": "Track C/FCLR volatility evaluation path (sealed); liquidation terms absent as claim target; no Track A guarded liquidation outcome reads."
  },
  "run_evaluation_fixed.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_evaluation_fixed.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "run_fi_quick.py": {
    "class": "track_c_or_aux_utility",
    "reason": "run_fi_quick.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "run_h003.py": {
    "class": "track_b_modeled_boundary",
    "reason": "Track B/FCLR-H003 modeled boundary-breach labels (synthetic); explicitly modeled != observed liquidations; out of Track A observed outcome contract."
  },
  "run_h003_ext.py": {
    "class": "track_b_modeled_boundary",
    "reason": "Track B modeled boundary extension; modeled != observed."
  },
  "run_h003_ext_fast.py": {
    "class": "track_b_modeled_boundary",
    "reason": "Track B modeled boundary extension (fast); modeled != observed."
  },
  "run_h003_ext_inference.py": {
    "class": "track_b_modeled_boundary",
    "reason": "Track B modeled boundary inference; modeled != observed."
  },
  "run_liqmicro.py": {
    "class": "guarded_tracka",
    "reason": "Guarded; blocked no loader/canonical/frontier mutation (115 G2)."
  },
  "run_liqmicro_v2.py": {
    "class": "guarded_tracka",
    "reason": "Guarded; blocked no loader/canonical/frontier mutation (115 G2)."
  },
  "run_stream_b_deep_analysis_001.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_stream_b_deep_analysis_001.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "run_stream_b_feature_extension.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_stream_b_feature_extension.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "run_stream_b_robustness_002.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_stream_b_robustness_002.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "run_trackc_deeper_validation_fclr011.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_trackc_deeper_validation_fclr011.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "run_trackb_evaluation.py": {
    "class": "track_b_modeled_boundary",
    "reason": "run_trackb_evaluation.py: Track B modeled synthetic boundary-breach evaluation (TRACKB-20251110T154307Z); modeled proxy only, explicitly != observed liquidations, out of Track A observed outcome contract."
  },
  "run_trackb_tb1_evaluation.py": {
    "class": "track_b_modeled_boundary",
    "reason": "run_trackb_tb1_evaluation.py: Track B TB1 confirmatory modeled boundary-breach evaluation (trackb_TB1_20261110T173838Z); modeled proxy only, explicitly != observed liquidations, out of Track A observed outcome contract."
  },
  "run_trackb_tb2_evaluation.py": {
    "class": "track_b_modeled_boundary",
    "reason": "run_trackb_tb2_evaluation.py: Track B TB2 confirmatory modeled boundary-breach evaluation (trackb_TB2_20261110T190405Z); modeled proxy only, explicitly != observed liquidations, out of Track A observed outcome contract."
  },
  "run_trackc_robustness_fclr011.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_trackc_robustness_fclr011.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "run_volatility_funding_eval.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_volatility_funding_eval.py: Track C sealed volatility/forecast/robustness or supporting utility; no Track A Hyperliquid guarded liquidation outcome claims."
  },
  "synthetic_boundary_labels.py": {
    "class": "track_b_modeled_boundary",
    "reason": "Synthetic/modeled boundary label construction; modeled != observed, no observed liquidation claims."
  },
  "track_c_inventory_harden.py": {
    "class": "repo_maintenance_utility",
    "reason": "track_c_inventory_harden.py: repo/diagnostic/maintenance utility; no Track A liquidation outcome claims or guarded canonical liquidation mutation."
  },
  "tracka_operator_report.py": {
    "class": "resume_gate_infra",
    "reason": "Read-only operator report composition."
  },
  "tracka_resume_check.py": {
    "class": "resume_gate_infra",
    "reason": "Read-only checks; seam wiring only; no outcome reads/claims."
  },
  "tracka_resume_gate.py": {
    "class": "resume_gate_infra",
    "reason": "Read-only fail-closed gate; no outcome reads/canonical mutation."
  },
  "tracka_rubric.py": {
    "class": "resume_gate_infra",
    "reason": "Track A admissibility rubric/GO-NO-GO logic; pure assessment, no outcome parquet reads or canonical claim mutation."
  },
  "verify_heavy_work_004i.py": {
    "class": "repo_maintenance_utility",
    "reason": "Historical campaign checklist verifier; no liquidation outcome reads/claims."
  },
  "volatility_track_progress.py": {
    "class": "track_c_sealed_volatility",
    "reason": "Track C progress/report utility (volatility); no Track A guarded liquidation outcome reads."
  },
  "write_trigger_harden_successor.py": {
    "class": "prereg_utility",
    "reason": "Trigger-hardening artifacts; no outcome reads."
  },
  "verify_fast_identify.py": {
    "class": "unclassified_auxiliary",
    "reason": "verify_fast_identify.py: local deterministic equivalence check (fast sliding-window vs canonical O(n^2) funding-extreme identifier) on cached series only; prints comparison results, no research_state writes, no liquidation outcome claims."
  }
,
  "_debug_abl.py": {
    "class": "unclassified_auxiliary",
    "reason": "_debug_abl.py: local debug/inspection utility for ablation pipeline magnitudes; no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes."
  },
  "_debug_ablations.py": {
    "class": "unclassified_auxiliary",
    "reason": "_debug_ablations.py: local debug utility for funding ablation pipeline; no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes."
  },
  "_debug_dup.py": {
    "class": "unclassified_auxiliary",
    "reason": "_debug_dup.py: local debug utility for duplicate-column checks; no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes."
  },
  "_debug_funding.py": {
    "class": "unclassified_auxiliary",
    "reason": "_debug_funding.py: local debug utility for funding ablation panel/prediction inspection; no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes."
  },
  "_debug_loghar.py": {
    "class": "unclassified_auxiliary",
    "reason": "_debug_loghar.py: local debug utility comparing log-HAR vs OLS; no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes."
  },
  "_debug_logridge.py": {
    "class": "unclassified_auxiliary",
    "reason": "_debug_logridge.py: local debug utility comparing log-ridge vs OLS HAR predictions; no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes."
  },
  "fclr_h001_extract.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr_h001_extract.py: local zip extraction/provenance helper for Binance public-archive data into data/raw; restartable/idempotent, no network required by design, no Track A liquidation outcome claim producer."
  },
  "run_funding_ablations.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_funding_ablations.py: Gate 4 funding-conditioned volatility ablations (Track C), leakage-resistant multi-split pilot, local admissible Binance data only; writes evaluation/manifest/leakage summaries as non-confirmatory pilot evidence; no Track A Hyperliquid guarded liquidation outcome reads/claims."
  },
  "gate4_v4_bootstrap_diagnostic_summary.py": {
    "class": "track_c_sealed_volatility",
    "reason": "gate4_v4_bootstrap_diagnostic_summary.py: deterministic read-only EXPLORATORY summary of saved Gate 4 v4 exploratory JSON artifacts (stab/diag/leakage_audit); emits versioned markdown risk table under results/ (eff_blocks/ci_valid/regime_flags/degenerate/inference_ok, non-degenerate CI excluding zero only when gates pass). NOT CONFIRMATORY/NOT PROMOTABLE; no recomputation, no network, no real research_state writes, no Track A outcome reads/claims."
  },
  "run_gate4_v4_exploratory_diag.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_gate4_v4_exploratory_diag.py: Gate 4 v4 EXPLORATORY diagnostic/robustness only (NOT CONFIRMATORY/NOT PROMOTABLE), local 2024-04..09 admissible cache; computes per-split/instrument diagnostics, B/D instability evidence, E vs A LOO/alignment checks; writes versioned JSON/note under research_state/results; no Track A Hyperliquid guarded liquidation outcome reads/claims, no network required."
  },
  "run_gate4_v4_exploratory_stab.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_gate4_v4_exploratory_stab.py: Gate 4 v4 EXPLORATORY stabilized-comparison runner only (NOT CONFIRMATORY/NOT PROMOTABLE), local 2024-04..09 admissible cache; evaluates principled leakage-safe modeling variants (V1-V4) as diagnostics for B/D split-3 instability and E sensitivity, never replacing prereg A-E contrasts or changing confirmatory estimands; writes versioned JSON/note under research_state/results; no Track A Hyperliquid guarded liquidation outcome reads/claims, no network required."
  },
  "run_gate4_v4_leakage_audit.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_gate4_v4_leakage_audit.py: Gate 4 v4 EXPLORATORY leakage-audit harness (NOT CONFIRMATORY/NOT PROMOTABLE), local 2024-04..09 admissible cache; verifies train-only provenance of ridge scale/winsor/target floor/normalization and bootstrap reproducibility; writes versioned JSON/note under research_state/results; no Track A Hyperliquid guarded liquidation outcome reads/claims, no network required."
  },
  "run_rv_baseline.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_rv_baseline.py: RV-only OOS baseline (Gate 3, Track C), leakage-resistant walk-forward on local Binance data; writes evaluation/manifest summaries; no Track A Hyperliquid guarded liquidation outcome reads/claims."
  },
  "build_fclr002_panel_local.py": {
    "class": "unclassified_auxiliary",
    "reason": "build_fclr002_panel_local.py: local/offline panel builder for FCLR002 Track C volatility research from admissible local cache; no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes, no network/confirmatory outcome promotion."
  },
  "fclr024_v5_scope_coherence_report.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr024_v5_scope_coherence_report.py: deterministic read-only Gate 4 v5 scope-coherence/blocker-matrix report; emits per-gate matrix including scope alignment and required artifact classes for prereg frozen_scope window, references 2024-04..09 local evidence (fclr015/fclr017) as present_unverified/bounded only; never creates/satisfies evidence, never fabricates provenance/completeness/license, never claims GO or permits confirmatory outcomes; no outcomes/network/data loading."
  },
  "reconcile_inventory.py": {
    "class": "repo_maintenance_utility",
    "reason": "reconcile_inventory.py: read-only reconciliation between local data_cache/{SYM}_YYYY_MM and data_inventory.json (sha256 from local files only); no Track A, no network, no sealed writes."
  },
  "repair_local_provenance.py": {
    "class": "repo_maintenance_utility",
    "reason": "repair_local_provenance.py: local-only provenance repair/maintenance utility (sha256 sidecars + JSON manifests for local Track C cache); no Track A liquidation outcome claims, no guarded Hyperliquid seam, no canonical eval/cross-track writes, no network."
  },
  "eval_volatility_family.py": {
     "class": "track_c_sealed_volatility",
     "reason": "eval_volatility_family.py: evaluates the sealed volatility multiplicity family (TRACKA-VOL-FAMILY-20261112T005111Z) on the frozen cached Hyperliquid volatility panel; writes only timestamped evaluation_summary/frontier/registry/run-manifest verdict artifacts for a SEALED NOT_MET campaign, no live outcomes, no new prereg, no guarded Track A liquidation claim production."
   },
   "run_alt_volatility.py": {
     "class": "track_c_sealed_volatility",
     "reason": "run_alt_volatility.py: alternate volatility design evaluation (TRACKA-ALT-VOL-20261112T015546Z) on the frozen cached volatility panel; 6h horizon/different feature set/5 test blocks; writes only timestamped evaluation_summary/frontier/registry/run-manifest verdict artifacts for a SEALED NOT_MET campaign, no live outcomes, no new prereg, no guarded Track A liquidation claim production."
   },
   "run_expansion_robustness.py": {
     "class": "track_c_sealed_volatility",
     "reason": "run_expansion_robustness.py: pre-registered robustness/falsification campaign (leave-one-instrument-out, placebo/permutation on funding features fixed seed 20261112, alternative block/bootstrap settings) for the sealed Track A Hyperliquid expansion PASS (TRACKA-HL-EXPANSION-20261111T195500Z) on the frozen cached expansion panel; writes only timestamped evaluation_summary/frontier/registry/run-manifest verdict artifacts for a SEALED PASS campaign, no live outcomes, no new prereg, no guarded Track A liquidation claim production."
   },
   "tracka_hl_build_panel_cached.py": {
     "class": "track_c_sealed_volatility",
     "reason": "tracka_hl_build_panel_cached.py: deterministic panel builder from cached admissible ironflow_events + hyperliquid_funding inputs only (no network); writes only timestamped aligned parquet + panel-build report JSON for the Track A successor/early/expansion campaigns; no outcome computation, no mark-price/RV (not cached), fail-closed on schema."
   },
   "tracka_hl_build_panel_with_rv.py": {
     "class": "track_c_sealed_volatility",
     "reason": "tracka_hl_build_panel_with_rv.py: deterministic panel builder from cached admissible ironflow_events + hyperliquid_funding + hyperliquid_candles inputs only (no network); writes only timestamped aligned-with-RV parquet + panel-build report JSON for the Track A successor campaign; no outcome computation, fail-closed on schema."
   },
   "tracka_hl_evaluate_successor.py": {
     "class": "track_c_sealed_volatility",
     "reason": "tracka_hl_evaluate_successor.py: pre-registered C2-vs-B1 evaluation on observed Hyperliquid liquidation intensity using the frozen RV-augmented aligned panel and frozen pre-registered splits (train May / val early-Jun / 3 test blocks Jul-Aug-Sep-Oct with 7d embargo); block-bootstrap paired CIs and materiality gate; writes only timestamped evaluation_summary/verdict artifacts for a SEALED campaign, deterministic fixed seed 20261111, no threshold-shopping, no outcome inspection before freeze."
   },
   "tracka_hl_expansion_funding_paginate.py": {
     "class": "raw_fetch_monitor_provenance",
     "reason": "tracka_hl_expansion_funding_paginate.py: bounded, unauthenticated, provenanced Hyperliquid fundingHistory pagination (API caps at 500 rows) for expansion candidates until full 2026-05..2026-10 coverage; skips already-fully-covered coins; no redundant polling; admissibility evidence only, no outcome reads/claims, no Track A guarded liquidation path, no canonical eval/cross-track writes."
   },
   "tracka_hl_expansion_probe.py": {
     "class": "raw_fetch_monitor_provenance",
     "reason": "tracka_hl_expansion_probe.py: bounded probe acquisition for GAP-TRACKA-SYMBOL-EXPANSION-2026M05M10 candidate symbols; ranks by ex-ante observed label notional_usd over cached ironflow_events 2026-05..2026-10 (label-only, NOT an outcome/forecast), then bounded first-time unauthenticated Hyperliquid fundingHistory + candleSnapshot 2026-05..2026-10 with .accessed.json + .sha256 provenance; skips existing valid caches; writes only a timestamped probe report JSON; no redundant polling, no outcome claims."
   },
   "tracka_hl_fetch_candles_early.py": {
     "class": "raw_fetch_monitor_provenance",
     "reason": "tracka_hl_fetch_candles_early.py: bounded first-time acquisition of Hyperliquid 1h candleSnapshot for GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1 (missing months 2025-11..2026-04 only); saves raw JSON per coin/month with .accessed.json provenance and .sha256; skips existing valid non-empty caches; retries with backoff on errors/429; never re-fetches cached 2026-05..2026-10; no redundant polling, no outcome claims."
   },
   "tracka_hl_fetch_candles_successor.py": {
     "class": "raw_fetch_monitor_provenance",
     "reason": "tracka_hl_fetch_candles_successor.py: bounded first-time acquisition of Hyperliquid 1h candleSnapshot for the Track A successor window; saves raw JSON per coin/month with .accessed.json provenance and .sha256; skips existing valid non-empty caches; retries with backoff on errors/429; no redundant polling, no outcome claims."
   },
   "tracka_hl_pathb_fetch_candles.py": {
     "class": "raw_fetch_monitor_provenance",
     "reason": "tracka_hl_pathb_fetch_candles.py: bounded, first-time Track A path-(b) mark-price candleSnapshot acquisition for the 9 funded symbols 2026-05..2026-10 via unauthenticated Hyperliquid candleSnapshot POST; saves raw responses per coin/month with .sha256 and .accessed.json provenance; first-time acquisition (no cache exists), NOT redundant polling; no outcome claims."
   },
   "tracka_hl_pathb_probe.py": {
     "class": "raw_fetch_monitor_provenance",
     "reason": "tracka_hl_pathb_probe.py: bounded, single-shot Track A path-(b) feasibility probe determining the real overlap between ironflow liquidation labels and admissible unauthenticated Hyperliquid-native decision-time predictors (funding history + mark-price candles) for the 9 funded symbols; writes ONLY a timestamped probe JSON under research_state/ (no outcomes inspected, no canonical mutation, no status-only churn); exit 0 always; no redundant polling, no outcome claims."
   },
   "extract_fclr012v_v2.py": {
    "class": "track_c_sealed_volatility",
    "reason": "extract_fclr012v_v2.py: FCLR-012-V v2 local CSV extractor for already-downloaded 2026-11 Binance zips; coverage-only, no outcome computation, no Track A liquidation claims, no canonical eval/cross-track writes."
  },
  "run_stream_b_deep_analysis_002.py": {
    "class": "track_c_sealed_volatility",
    "reason": "run_stream_b_deep_analysis_002.py: regime-stratified QLIKE ablation on frozen FCLR-002 splits (exploratory); train-only thresholds, block-bootstrap CIs, writes evaluation_summary_STREAM_B_DEEP_ANALYSIS-002 only, no holdout reuse, no Track A claims."
  },
  "trackc_funding_schema_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "trackc_funding_schema_audit.py: local-only funding month-file schema/provenance checklist audit; stdlib-only, no network, no outcomes/features/models, emits machine-checkable blocker register only."
  },
  "trackc_gap_repair_manifest.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "trackc_gap_repair_manifest.py: local-only gap/repair manifest from panel admissibility audits; stdlib-only, no network, no outcomes, no downloads, no canonical eval/cross-track writes."
  },
  "trackc_panel_admissibility_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "trackc_panel_admissibility_audit.py: local-only panel admissibility + gap/provenance audit against FCLR-014 resume trigger; stdlib-only, no network, no outcomes/features/models, emits machine-checkable gap manifests only."
  },
  "trackc_panel_deep_audit_orchestrator.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "trackc_panel_deep_audit_orchestrator.py: local-only per-candidate deep-audit orchestrator; deterministic scoped window scan, no network, no outcomes, emits consolidated machine-checkable confirmatory_resume_ready blocker JSON only."
  },
  "trackc_panel_window_planner.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "trackc_panel_window_planner.py: local-only deterministic panel-window planner/ranker; fast cached SYMBOL_YYYY_MM existence signals, no network, no outcomes/features/models, emits ranked candidate table with explicit blockers only."
  },
  "trackc_provenance_lineage.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "trackc_provenance_lineage.py: local-only provenance lineage ingestion/verification; stdlib-only, no network, no outcomes, verifies content hashes from local manifests only, never fabricates provenance."
  },
  "early4h_campaign.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "early4h_campaign.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "early4h_liq_glm.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "early4h_liq_glm.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "early4h_liq_glm_robust.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "early4h_liq_glm_robust.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_build_tracka_liq_xsec.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_build_tracka_liq_xsec.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_build_tracka_liq_xsec_forward.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_build_tracka_liq_xsec_forward.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_build_tracka_vol_forward.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_build_tracka_vol_forward.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_build_tracka_vol_fullhist.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_build_tracka_vol_fullhist.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_campaign_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_campaign_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_exp_robust_redo.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_exp_robust_redo.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_exp_robust_redo_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_exp_robust_redo_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_final_structural_closure.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_final_structural_closure.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2024_cross.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2024_cross.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2024_cross_coverage.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2024_cross_coverage.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2024_cross_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2024_cross_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2024q4_cross_coverage.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2024q4_cross_coverage.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025_cross.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025_cross.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "coverage_audit_fwd_vol_2025_disjoint_cross.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "coverage_audit_fwd_vol_2025_disjoint_cross.py: offline coverage/train-feasibility audit for the 2025 disjoint cross (finite-row counts and span arithmetic only); no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025_cross_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025_cross_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025_disjoint_cross.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025_disjoint_cross.py: exploratory disjoint 2025 volatility cross (EXPLORATORY_ONLY, promotable=false); cached-only, no liquidation outcome reads; emits timestamped Track C artifacts."
  },
  "fclr_fwd_vol_2025_disjoint_cross_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025_disjoint_cross_gate.py: read-only definition-of-done gate for the 2025 disjoint cross; no network, no outcome computation, no canonical mutation."
  },
  "fclr_fwd_vol_2025_disjoint_reconcile.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr_fwd_vol_2025_disjoint_reconcile.py: sealed-vs-corrected estimator/data reconciliation audit of the 2025 disjoint null (EXPLORATORY_ONLY, promotable=false, does_not_reopen_sealed_verdict=true); timestamped evaluation_summary artifacts only."
  },
  "fclr_fwd_vol_2024_disjoint_2024_06.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2024_disjoint_2024_06.py: singleton 2024-06 disjoint volatility diagnostic (EXPLORATORY_ONLY, promotable=false, EXPLAINED_BY_ESTIMATOR); cached-only, no liquidation outcome reads, timestamped Track C artifacts."
  },
  "fclr_fwd_vol_2025_disjoint_corrected_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025_disjoint_corrected_audit.py: corrected-estimator robustness audit of the 2025 disjoint null (EXPLORATORY_ONLY, promotable=false, does_not_reopen_sealed_verdict=true); timestamped evaluation_summary artifacts only."
  },
  "fclr_power_calibration.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_power_calibration.py: deterministic offline power/MDE calibration over persisted design quantities for concluded vol/liq nulls (EXPLORATORY_ONLY, promotable=false, does_not_reopen_sealed_verdict=true); reads frozen prereg/evals only, no model re-fit, no sealed-contrast recomputation, no network; writes timestamped evaluation artifacts only."
  },
  "fclr_design_feasibility.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_design_feasibility.py: deterministic offline required-n/decidability inversion over persisted power-calibration SEs and cached panel counts (EXPLORATORY_ONLY, promotable=false, does_not_reopen_sealed_verdict=true); no model re-fit, no SE re-derivation from raw data, no network; writes timestamped evaluation artifacts only."
  },
  "fclr_fwd_vol_2025h2_cross.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025h2_cross.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025h2_cross_coverage.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025h2_cross_coverage.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025h2_cross_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025h2_cross_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025q1q2_cross.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025q1q2_cross.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025q1q2_cross_coverage.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025q1q2_cross_coverage.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_fwd_vol_2025q1q2_cross_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_fwd_vol_2025q1q2_cross_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_ironflow_bulk.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_ironflow_bulk.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_liq_010_confirm.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_liq_010_confirm.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_liq_010_confirm_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_liq_010_confirm_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr_next_campaign_gate.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_next_campaign_gate.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "next_campaign_status.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "next_campaign_status.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "tracka_hl_build_early_4h_panel.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "tracka_hl_build_early_4h_panel.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "tracka_hl_evaluate_early_4h.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "tracka_hl_evaluate_early_4h.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "tracka_hl_fetch_candles_early_4h.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "tracka_hl_fetch_candles_early_4h.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "tracka_hl_fetch_candles_early_4h_2025h1.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "tracka_hl_fetch_candles_early_4h_2025h1.py: registered offline campaign utility; no guarded Track A liquidation outcome claim production."
  },
  "fclr011_recompute_audit.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr011_recompute_audit.py: independent sealed-recompute audit of the FCLR-011 volatility PASS (EXPLORATORY_ONLY, promotable=false, does_not_reopen_sealed_verdict=true); timestamped evaluation_summary_FCLR-011-RECOMPUTE artifacts only; no guarded Track A liquidation outcome claim production."
  },
  "fclr_liq_expansion_recompute.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr_liq_expansion_recompute.py: independent sealed-recompute audit of the sealed Track A liquidation-expansion PASS (EXPLORATORY_ONLY, promotable=false, does_not_reopen_sealed_verdict=true); timestamped evaluation_summary_TRACKA-LIQ-EXPANSION-RECOMPUTE artifacts only; no guarded Track A liquidation outcome claim production."
  },
  "fclr_liq_expansion_reconcile.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr_liq_expansion_reconcile.py: sealed-vs-recompute reconciliation audit of the Track A liquidation-expansion PASS (EXPLORATORY_ONLY, promotable=false, does_not_reopen_sealed_verdict=true); timestamped evaluation_summary_TRACKA-LIQ-EXPANSION-RECONCILIATION artifacts only; no guarded Track A liquidation outcome claim production."
  },
  "fclr_liq_combined_admissibility_audit.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_liq_combined_admissibility_audit.py: read-only §16 admissibility + integration audit of the combined metpie+ironflow Hyperliquid observed-liquidation source; reads cached liquidation parquet/csv only (no network), writes only its own timestamped admissibility_audit artifacts; no outcome/holdout reads, no forecast verdict, no sealed/canonical mutation, no Track A guarded liquidation outcome claims."
  },
  "fclr_liq_combined_fetch_context.py": {
    "class": "raw_fetch_monitor_provenance",
    "reason": "fclr_liq_combined_fetch_context.py: bounded first-time unauthenticated Hyperliquid 1h/4h candle + fundingHistory acquisition for the 15 funded coins of the combined metpie+ironflow liquidation panel over 2025-03..2025-10; per coin/month .accessed.json + .sha256 provenance, idempotent skip, bounded retry; no keys/signature/requester-pays, no paid/credentialed/manual data, no outcome reads, no sealed/canonical mutation."
  },
  "fclr_build_liq_combined_panel.py": {
    "class": "track_c_or_aux_audit_utility",
    "reason": "fclr_build_liq_combined_panel.py: offline COMBINED_PANEL_BUILD for FCLR-LIQ-COMBINED-PANEL; normalizes metpie+ironflow observed-liquidation events to one schema, dedups on (coin,timestamp,notional_usd,tx_hash), joins past-only causal funding/mark/RV features, writes its own timestamped parquet+build report; no guarded Track A liquidation outcome claim, no forecast verdict, no sealed/canonical mutation."
  },
  "fclr_liq_combined_prereg.py": {
    "class": "prereg_utility",
    "reason": "fclr_liq_combined_prereg.py: PREREG_FREEZE for FCLR-LIQ-COMBINED-PANEL; writes a NEW pre-outcomes prereg (24h observed-liquidation-intensity QLIKE, C2-vs-B1 expanding-window walk-forward) with outcome_data_inspected_before_freeze=false; does not read outcomes, compute metrics, or mutate sealed artifacts."
  },
  "fclr_liq_combined_eval.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr_liq_combined_eval.py: EVALUATION_AND_GATE for FCLR-LIQ-COMBINED-PANEL; executes the frozen pre-outcomes prereg (C2-vs-B1 expanding-window walk-forward QLIKE on 24h observed liquidation intensity) on the combined metpie+ironflow panel, block-bootstrap paired CI + Holm, materiality gate; writes only timestamped evaluation_summary_FCLR-LIQ-COMBINED artifacts and updates non-sealed experiment_frontier/hypothesis_registry; no outcome inspection before freeze, no threshold tuning, no sealed-artifact mutation, no network."
  },
  "fclr_liq_combined_xsec_prereg.py": {
    "class": "prereg_utility",
    "reason": "fclr_liq_combined_xsec_prereg.py: PREREG_FREEZE for FCLR-LIQ-XSEC-ORDERING; writes a NEW pre-outcomes prereg for daily cross-sectional ordering of next-day liquidation intensity (C2 vs B1, mean daily Spearman rank-IC, top-3 hit-rate, cross-sectional QLIKE) on the combined metpie+ironflow panel; outcome_data_inspected_before_freeze=false; no outcome reads, no sealed mutation."
  },
  "fclr_liq_combined_xsec_eval.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr_liq_combined_xsec_eval.py: EVALUATION_AND_GATE for FCLR-LIQ-XSEC-ORDERING; executes the frozen pre-outcomes prereg on the combined metpie+ironflow panel, computes daily cross-sectional Spearman rank-IC, top-3 hit-rate, and cross-sectional QLIKE with block-bootstrap CI and Holm correction; writes timestamped evaluation_summary artifacts and updates non-sealed experiment_frontier/hypothesis_registry; no outcome peeking, no threshold tuning, no sealed artifact mutation, no network."
  },
  "fclr_liq_combined_xsec_qlike_prereg.py": {
    "class": "prereg_utility",
    "reason": "fclr_liq_combined_xsec_qlike_prereg.py: PREREG_FREEZE for FCLR-LIQ-XSEC-QLIKE; writes a NEW pre-outcomes prereg for daily cross-sectional QLIKE of next-day liquidation intensity (C2 vs B1, mean daily cross-sectional QLIKE primary, rank-IC + top-3 hit-rate secondary) on the combined metpie+ironflow panel; outcome_data_inspected_before_freeze=false; no outcome reads, no sealed mutation."
  },
  "fclr_liq_combined_xsec_qlike_eval.py": {
    "class": "track_c_sealed_volatility",
    "reason": "fclr_liq_combined_xsec_qlike_eval.py: EVALUATION_AND_GATE for FCLR-LIQ-XSEC-QLIKE; executes the frozen pre-outcomes prereg on the combined metpie+ironflow panel, computes daily cross-sectional QLIKE (primary), Spearman rank-IC, and top-3 hit-rate with block-bootstrap CI and Holm correction; writes timestamped evaluation_summary artifacts and updates non-sealed experiment_frontier/hypothesis_registry; no outcome peeking, no threshold tuning, no sealed artifact mutation, no network."
  }
}

ALLOWED_CLASSES = {
    "guarded_tracka", "guarded_tracka_ready_writing", "guarded_tracka_audit_ready_writing",
    "harness_core", "resume_gate_infra", "prereg_utility", "raw_fetch_monitor_provenance",
    "track_b_modeled_boundary", "track_c_sealed_volatility", "track_c_or_aux_audit_utility",
    "track_c_or_aux_utility", "test_fixture_utility", "repo_maintenance_utility",
    "out_of_scope_historical_tracka_pilot", "unclassified_auxiliary",
}

LIQ_OUTCOME_PATTERNS = re.compile(
    r"read_parquet\s*\(|pyarrow\.parquet|pq\.read_table|pq\.read_|ironflow_events|"
    r"liquidat.*\.csv|liquidat.*\.parquet|pd\.read_csv\(.*liq|load_.*liquidat",
    re.I,
)
EVAL_SUMMARY_PATTERN = re.compile(r"evaluation_summary", re.I)
CANONICAL_RS_PATTERN = re.compile(r"experiment_frontier\.json|cross_track_decision|run_manifest\.json", re.I)
GUARDED_SEAM_PATTERN = re.compile(r"guarded_execute|fclr010_guarded_entry|FCLR010Harness")


def _loader_must_not_run(*_a, **_k):
    raise AssertionError("outcome/parquet loader must not run on blocked branch")


def _snapshot(paths):
    return {p: (p.read_bytes() if p.exists() else None) for p in paths}


class Test117G1Fclr010ExecuteManifestBehindGuard(unittest.TestCase):
    def test_main_blocked_no_pre_guard_manifest_read(self):
        from scripts import fclr010_execute
        canon = [RS / "evaluation_summary_FCLR010.md", RS / "run_manifest.json"]
        before = _snapshot(canon)
        with patch("scripts.fclr010_guarded_entry.guarded_execute", return_value=dict(BLOCKED_PAYLOAD)), \
             patch("scripts.fclr010_execute._load_outcomes", side_effect=_loader_must_not_run), \
             patch("scripts.fclr010_execute._frozen_split_context", side_effect=AssertionError("pre-guard split context read on blocked")), \
             patch("scripts.fclr010_execute.FCLR010Harness._load_json_lfs_aware", side_effect=AssertionError("pre-guard manifest read on blocked")):
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = fclr010_execute.main()
        self.assertEqual(rc, 1)
        out = buf.getvalue()
        self.assertIn("BLOCKED", out)
        self.assertNotIn("Splits:", out)
        for p, b in before.items():
            self.assertEqual(b, p.read_bytes() if p.exists() else None, p)

    def test_deferred_split_context_only_in_guarded_loader(self):
        src = (SCRIPTS / "fclr010_execute.py").read_text()
        self.assertIn("def _frozen_split_context", src)
        self.assertIn("def _load_outcomes_guarded", src)
        self.assertIn("outcome_loader=_load_outcomes_guarded", src)
        main_src = src[src.index("def main"):src.index("files = loaded")]
        before_guard = main_src.split("guarded_execute")[0]
        self.assertNotIn("_load_json_lfs_aware(RUN_MANIFEST)", before_guard)
        self.assertNotIn("split_boundaries_fclr010", before_guard)

    def test_guarded_loader_reads_splits_only_when_called(self):
        from scripts.fclr010_execute import _frozen_split_context
        import scripts.fclr010_execute as mod
        with tempfile.TemporaryDirectory() as td:
            m = Path(td) / "run_manifest.json"
            m.write_text(json.dumps({"split_boundaries_fclr010": {
                "frozen_before_outcomes": True,
                "train": {"start": "2026-01-01T00:00:00Z", "end": "2026-01-10T00:00:00Z"},
                "validation": {"start": "2026-01-11T00:00:00Z", "end": "2026-01-15T00:00:00Z"},
                "test": {"start": "2026-01-16T00:00:00Z", "end": "2026-01-20T00:00:00Z"},
            }}))
            old = mod.RUN_MANIFEST
            try:
                mod.RUN_MANIFEST = m
                ctx = _frozen_split_context()
                self.assertTrue(ctx["splits"]["frozen_before_outcomes"])
            finally:
                mod.RUN_MANIFEST = old

    def test_blocked_branch_never_mutates_manifest_or_summary(self):
        from scripts import fclr010_execute
        targets = [RS / "evaluation_summary_FCLR010.md", RS / "run_manifest.json"]
        before = _snapshot(targets)
        for payload in [dict(BLOCKED_PAYLOAD), {"status": "BLOCKED", "reason_code": "X", "outcomes_inspected": False, "canonical_outputs_mutated": False}]:
            with patch("scripts.fclr010_guarded_entry.guarded_execute", return_value=payload), \
                 patch("scripts.fclr010_execute._load_outcomes", side_effect=_loader_must_not_run), \
                 patch("scripts.fclr010_execute._frozen_split_context", side_effect=AssertionError("blocked")):
                with redirect_stdout(io.StringIO()):
                    fclr010_execute.main()
        for p, b in before.items():
            self.assertEqual(b, p.read_bytes() if p.exists() else None, p)


class Test117G2H004HistoricalPilotGuard(unittest.TestCase):
    def test_default_execution_refused_no_canonical_mutation(self):
        import importlib
        mod = importlib.import_module("scripts.h004_fclr005_pipeline")
        importlib.reload(mod)
        targets = [RS / "evaluation_summary_FCLR005.md", RS / "experiment_frontier.json",
                   RS / "hypothesis_registry.json", RS / "run_manifest.json", RS / "liqmicro_data_audit_001.md"]
        before = _snapshot(targets)
        old_argv = sys.argv[:]
        old_env = os.environ.get(mod.H004_ALLOW_ENV)
        try:
            sys.argv = ["h004_fclr005_pipeline.py"]
            os.environ.pop(mod.H004_ALLOW_ENV, None)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = mod.main()
            self.assertEqual(rc, 1)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["status"], "BLOCKED")
            self.assertEqual(payload["reason_code"], "H004_OUT_OF_SCOPE_HISTORICAL_TRACKA_PILOT")
            self.assertTrue(payload["out_of_scope_historical_tracka_pilot"])
            self.assertFalse(payload["hyperliquid_fclr010_guarded_seam"])
            self.assertFalse(payload["canonical_outputs_mutated"])
            self.assertFalse(payload["network"])
            self.assertFalse(payload["writes_real_research_state"])
        finally:
            sys.argv = old_argv
            if old_env is None:
                os.environ.pop(mod.H004_ALLOW_ENV, None)
            else:
                os.environ[mod.H004_ALLOW_ENV] = old_env
        for p, b in before.items():
            self.assertEqual(b, p.read_bytes() if p.exists() else None, p)

    def test_quarantine_markers_present(self):
        src = (SCRIPTS / "h004_fclr005_pipeline.py").read_text()
        mod = __import__("scripts.h004_fclr005_pipeline", fromlist=["x"])
        self.assertTrue(mod.H004_OUT_OF_SCOPE_HISTORICAL_TRACKA_PILOT)
        self.assertFalse(mod.H004_HYPERLIQUID_FCLR010_GUARDED_SEAM)
        self.assertNotIn("FCLR010Harness", src)
        self.assertNotIn("fclr010_guarded_entry", src)
        self.assertIn("Bybit 2026 liquidation census", src)

    def test_refusal_payload_shape_stable(self):
        from scripts.h004_fclr005_pipeline import _h004_refusal
        p = _h004_refusal()
        for k in ["status", "reason_code", "out_of_scope_historical_tracka_pilot",
                  "hyperliquid_fclr010_guarded_seam", "canonical_outputs_mutated",
                  "network", "writes_real_research_state", "script"]:
            self.assertIn(k, p)
        self.assertEqual(p["script"], "h004_fclr005_pipeline")


class Test117G3FullScriptsRegistrySweep(unittest.TestCase):
    def test_registry_covers_all_scripts(self):
        actual = sorted(p.name for p in SCRIPTS.glob("*.py"))
        missing = [n for n in actual if n not in SCRIPT_REGISTRY]
        extra = [n for n in SCRIPT_REGISTRY if n not in actual]
        self.assertEqual(missing, [], f"unregistered scripts: {missing}")
        self.assertEqual(extra, [], f"registry has removed scripts: {extra}")

    def test_registry_entries_valid(self):
        for name, meta in SCRIPT_REGISTRY.items():
            self.assertIn("class", meta, name)
            self.assertIn("reason", meta, name)
            self.assertIn(meta["class"], ALLOWED_CLASSES, f"{name}: {meta['class']}")
            self.assertNotIn("needs_manual", meta["class"], name)
            self.assertGreaterEqual(len(meta["reason"]), 15, name)

    def test_risk_scripts_have_explicit_guard_or_scope(self):
        for name, meta in SCRIPT_REGISTRY.items():
            cls = meta["class"]
            t = (SCRIPTS / name).read_text(errors="ignore")
            risk = EVAL_SUMMARY_PATTERN.search(t) or CANONICAL_RS_PATTERN.search(t) or LIQ_OUTCOME_PATTERNS.search(t)
            if not risk:
                continue
            self.assertIn(cls, ALLOWED_CLASSES, f"{name} risk flags but bad class")
            if cls.startswith("guarded_tracka"):
                self.assertTrue(GUARDED_SEAM_PATTERN.search(t) or "guard" in t.lower(), name)
            if name == "h004_fclr005_pipeline.py":
                self.assertEqual(cls, "out_of_scope_historical_tracka_pilot")
                self.assertNotIn("FCLR010Harness", t)
                self.assertNotIn("fclr010_guarded_entry", t)

    def test_no_new_unclassified_eval_summary_writers(self):
        for name, meta in SCRIPT_REGISTRY.items():
            t = (SCRIPTS / name).read_text(errors="ignore")
            if EVAL_SUMMARY_PATTERN.search(t):
                self.assertNotEqual(meta["class"], "unclassified_auxiliary", name)


class Test117G4RunLiqmicroFrontierWriterAuditability(unittest.TestCase):
    def _import_run_liqmicro(self):
        import importlib, types
        saved = {}
        def _ensure(mn, attrs=None):
            if mn in sys.modules:
                return
            m = types.ModuleType(mn)
            for k,v in (attrs or {}).items(): setattr(m,k,v)
            sys.modules[mn] = m
            saved[mn] = None
        class _R:
            def summary(self): return ''
            params = pvalues = bse = tvalues = {}
        class _OLS:
            def __init__(self,*a,**k): pass
            def fit(self,*a,**k): return _R()
        _ensure('statsmodels'); _ensure('statsmodels.api', {'OLS': _OLS, 'add_constant': lambda x:x})
        _ensure('statsmodels.formula.api')
        # liqmicro submodules: provide expected names
        for mn, name in [('analysis.liqmicro.features','LiqMicroFeatures'),
                         ('analysis.liqmicro.models','LiqMicroModels'),
                         ('analysis.liqmicro.stats','LiqMicroStats')]:
            if mn not in sys.modules:
                m = types.ModuleType(mn); setattr(m,name,type(name,(),{}))
                sys.modules[mn]=m; saved[mn]=None
        try:
            sys.modules.pop('scripts.run_liqmicro', None)
            mod = importlib.import_module('scripts.run_liqmicro')
            return mod
        finally:
            sys.modules.pop('scripts.run_liqmicro', None)
            for mn, prev in saved.items():
                if prev is None: sys.modules.pop(mn, None)
                else: sys.modules[mn]=prev

    def test_blocked_never_calls_pipeline_or_frontier_writer(self):
        mod = self._import_run_liqmicro()
        frontier = RS / "experiment_frontier.json"
        before = frontier.read_bytes() if frontier.exists() else None
        with patch("scripts.fclr010_guarded_entry.guarded_execute", return_value=dict(BLOCKED_PAYLOAD)), \
             patch.object(mod, "_run_pipeline", side_effect=AssertionError("pipeline on blocked")), \
             patch.object(mod, "_write_experiment_frontier_ready", side_effect=AssertionError("frontier writer on blocked")), \
             patch("scripts.fclr010_guarded_entry.refusal_payload", side_effect=lambda **k: {**k, "status": "BLOCKED"}):
            with redirect_stdout(io.StringIO()):
                rc = mod.main()
        self.assertEqual(rc, 1)
        self.assertEqual(before, frontier.read_bytes() if frontier.exists() else None)

    def test_explicit_frontier_writer_exists_and_is_pipeline_only(self):
        src = (SCRIPTS / "run_liqmicro.py").read_text()
        self.assertIn("def _write_experiment_frontier_ready", src)
        self.assertIn("_write_experiment_frontier_ready(any_sig, summary_path)", src)
        main_src = src[src.index("def main"):]
        self.assertNotIn("_write_experiment_frontier_ready", main_src.split("_run_pipeline")[0])

    def test_frontier_writer_isolated_tmp_no_real_rs_mutation(self):
        mod = self._import_run_liqmicro()
        real_frontier = RS / "experiment_frontier.json"
        before = real_frontier.read_bytes() if real_frontier.exists() else None
        with tempfile.TemporaryDirectory() as td:
            tfront = Path(td) / "experiment_frontier.json"
            tfront.write_text(json.dumps({"frontier": []}))
            tsum = Path(td) / "summary.md"; tsum.write_text("x")
            old = mod.RESEARCH_STATE
            try:
                mod.RESEARCH_STATE = Path(td)
                mod._write_experiment_frontier_ready(0, tsum)
                got = json.loads(tfront.read_text())
                self.assertIn("FCLR-LIQMICRO-001", got)
            finally:
                mod.RESEARCH_STATE = old
        self.assertEqual(before, real_frontier.read_bytes() if real_frontier.exists() else None)


class Test117StableContracts(unittest.TestCase):
    def test_refusal_payload_stable(self):
        p = refusal_payload(reason="x", reason_code="PREREG_OR_MANIFEST_BLOCK_AFTER_DRIFT_PASS", script="s")
        self.assertEqual(p["status"], "BLOCKED")
        self.assertFalse(p["canonical_outputs_mutated"])
        self.assertFalse(p["outcomes_inspected"])
        self.assertFalse(p["network"])


if __name__ == "__main__":
    unittest.main()
