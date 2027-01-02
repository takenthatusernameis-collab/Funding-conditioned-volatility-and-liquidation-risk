#!/usr/bin/env python3
"""FCLR-143: deterministic handoff-freshness + mandatory-heavy-work gate.

Machine-enforced, read-only, no network, no real research_state writes, no
parquet/outcome reads. This closes the last *structural* bottleneck in the
trigger-only frontier: the mandated heavy campaign (FCLR-RCA-011 / Phase-B) was
prose-only, so a future session could "complete" by running only the trigger
check + the unittest suite and skipping the heavy artifacts entirely.

This gate binds the durable handoff to concrete evidence artifacts on disk:

  (1) The sole durable handoff ``AGENT_HANDOFF.md`` must exist, must carry the
      ``INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION`` section, and must
      record the *last completed* heavy session id and its full-suite result.
  (2) The latest session in the handoff must show new heavy work: either it
      contains the mandatory Phase-B/C evidence set (feature attribution, impl
      cross-check, sealed bridge, trigger-gated prereg skeleton, and power
      synthesis), or it carries forward a complete bundle and adds an evidence
      audit plus a fresh quantitative artifact. The gate resolves the latest
      complete bundle separately.
  (3) The ``research_state/`` root md+json count must stay <= 500 (the churn
      cap enforced by test_tracka_hardening_125) — this gate also fails if the
      cap is breached, so a session cannot flood the root to dodge the check.

Exit 0 = PASS (all conditions met). Exit 1 = FAIL (machine-readable reasons).
``--json`` prints the full payload.

Usage:
  python scripts/check_handoff_heavywork_gate.py
  python scripts/check_handoff_heavywork_gate.py --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RS = REPO / "research_state"
HANDOFF = REPO / "AGENT_HANDOFF.md"

# Markers the handoff must contain to be a valid durable handoff.
HANDOFF_REQUIRED_MARKERS = (
    "INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION",
    "AGENT HANDOFF",
)

# Phase-B / Phase-C mandatory artifacts. Each heavy session must have produced
# these under research_state/session_<UTC>/. Filenames are matched by prefix
# because the exact UTC suffix varies per session.
PHASE_B_PREFIXES = (
    "rca011_feature_attribution_",   # feature attribution (json+md)
    "rca011_impl_crosscheck_",       # independent OLS/QR cross-check
    "rca011_sealed_bridge_",         # sealed-vs-recompute bridge (md)
    "prereg_template_trigger_gated_",  # power remediation prereg skeleton
)
PHASE_C_PREFIXES = (
    "program_power_synthesis_",      # synthesis with honest next_action_heavy
)

# Root churn cap (mirrors test_tracka_hardening_125.test_root_md_json_bounded).
ROOT_COUNT_CAP = 500

# FCLR-FRONTIER-VERIFY-06/07 hardening: once a frontier campaign has started, a
# later session cannot satisfy the gate with an arbitrary recompute_* artifact. It
# must emit the campaign's exact exhaustive-audit triad plus a trigger check.
# Multiple campaigns may be declared; every campaign that has started binds.
FRONTIER_VERIFY_CAMPAIGN_RE = re.compile(r"FCLR-FRONTIER-VERIFY-(\d+)-(\d{8}T\d{6}Z)")
FRONTIER_VERIFY_ARTIFACT_PREFIX = "recompute_frontier_exhaustive_audit_"
FRONTIER_VERIFY_REQUIRED_SUFFIXES = (".py", ".json", ".md")

# FCLR-TRIGGER-READINESS-01 hardening: once the trigger-readiness campaign has
# started, a later session cannot satisfy the gate with an arbitrary recompute_*
# artifact or a trigger-check-only session. It must emit the outcome-blind
# trigger-activation package (executor + self-test + readiness certificate) plus
# a trigger check. Sessions predating the campaign are grandfathered so the gate
# stays green during the handoff refresh that first announces the campaign.
TRIGGER_READINESS_CAMPAIGN_RE = re.compile(
    r"FCLR-TRIGGER-READINESS-(\d+)-(\d{8}T\d{6}Z)"
)
TRIGGER_READINESS_ARTIFACT_PREFIXES = (
    "trigger_activation_executor_",
    "trigger_activation_selftest_",
    "trigger_activation_readiness_",
)
# (prefix, required_suffix) pairs that must ALL be present in the latest session.
TRIGGER_READINESS_REQUIRED = (
    ("trigger_activation_executor_", ".py"),
    ("trigger_activation_executor_", ".json"),
    ("trigger_activation_selftest_", ".py"),
    ("trigger_activation_selftest_", ".json"),
    ("trigger_activation_readiness_", ".json"),
    ("trigger_activation_readiness_", ".md"),
)

_SESSION_DIR_RE = re.compile(r"(session_\d{8}T\d{6}Z)")
_HANDOFF_REFRESH_RE = re.compile(
    r"^# AGENT HANDOFF\b[^\n]*?(?:refreshed|REFRESH_UTC)\s*[:=]?\s*"
    r"(\d{8}T\d{6}Z)",
    re.MULTILINE,
)

# FCLR-LEDGER-INTEGRITY-02 hardening: once the ledger-integrity campaign has
# started, a post-start session cannot satisfy the gate with an arbitrary
# recompute_* artifact or a trigger-check-only session. It must emit the
# outcome-blind per-month consumed-window ledger audit, the frontier recompute,
# the trigger check, and the refreshed trigger-activation readiness. Sessions
# predating the campaign are grandfathered so the gate stays green during the
# handoff refresh that first announces the campaign.
LEDGER_INTEGRITY_CAMPAIGN_RE = re.compile(
    r"FCLR-LEDGER-INTEGRITY-(\d+)-(\d{8}T\d{6}Z)"
)
# (prefix, required_suffix) pairs that must ALL be present in the latest session.
LEDGER_INTEGRITY_REQUIRED = (
    ("ledger_audit_", ".json"),
    ("frontier_recompute_", ".json"),
    ("trigger_check_", ".json"),
    ("trigger_activation_readiness_", ".json"),
)

# FCLR-CLOSURE-LEDGER-COMPLETENESS-01 hardening: once this campaign starts, a
# post-start session cannot satisfy the gate with an arbitrary recompute_*
# artifact. It must emit the non-authoritative closure-ledger sidecar + the
# completeness validator (py + json output) + a trigger check. Sessions predating
# the campaign are grandfathered.
CLOSURE_LEDGER_CAMPAIGN_RE = re.compile(
    r"FCLR-CLOSURE-LEDGER-COMPLETENESS-(\d+)-(\d{8}T\d{6}Z)"
)
CLOSURE_LEDGER_REQUIRED = (
    ("closure_ledger_sidecar_", ".json"),
    ("closure_ledger_validator_", ".py"),
    ("closure_ledger_validator_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-LIQ-EXECUTION-01 hardening: the next session must produce the two
# heavy research tracks (Track C stdlib forecast + Track B modeled breach
# labels), not another audit-only or gate-only session. A post-start session
# must contain the exact source/result/report triad for both tracks, a trigger
# check, and no zero-byte placeholders. Sessions predating the campaign are
# grandfathered so this handoff refresh remains green.
VOL_LIQ_EXECUTION_CAMPAIGN_RE = re.compile(
    r"FCLR-VOL-LIQ-EXECUTION-(\d+)-(\d{8}T\d{6}Z)"
)
VOL_LIQ_EXECUTION_REQUIRED = (
    ("trackc_design_a_forecast_", ".py"),
    ("trackc_design_a_forecast_", ".json"),
    ("trackc_design_a_forecast_", ".md"),
    ("trackb_breach_labels_", ".py"),
    ("trackb_breach_labels_", ".json"),
    ("trackb_breach_labels_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-LIQ-BREACH-FORECAST-03 hardening: the next focus campaign advances the
# science past Track C (volatility) + Track B (modeled breach labels) by joining
# them — do funding-conditioned volatility features predict modeled
# liquidation-boundary breaches? Once this campaign starts, a post-start session
# cannot satisfy the gate with an audit-only, gate-only, or Track-C/B-only rerun.
# It must emit the outcome-blind breach-forecast prereg (frozen before outcomes),
# the forecast source/result/report triad, and a trigger check. Sessions predating
# the campaign are grandfathered so this handoff refresh remains green.
BREACH_FORECAST_CAMPAIGN_RE = re.compile(
    r"FCLR-VOL-LIQ-BREACH-FORECAST-(\d+)-(\d{8}T\d{6}Z)"
)
BREACH_FORECAST_REQUIRED = (
    ("trackbc_breach_prereg_", ".json"),
    ("trackbc_breach_forecast_", ".py"),
    ("trackbc_breach_forecast_", ".json"),
    ("trackbc_breach_forecast_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-LIQ-ROBUST-04 hardening: the next focus campaign advances the science
# past Track C + Track B by confirming the Track C funding-trail QLIKE improvement
# under an alternative chronological holdout, stdlib only. Once this campaign
# starts (start UTC 120000Z), a post-start session cannot satisfy the gate with an
# audit-only or gate-only session. It must emit the outcome-blind robust-04 prereg,
# the robustness recompute triad, and a trigger check. Sessions predating the
# campaign start (incl. session_20261118T114500Z) are grandfathered so this handoff
# refresh remains green.
ROBUST_04_CAMPAIGN_RE = re.compile(r"FCLR-VOL-LIQ-ROBUST-04-(\d{8}T\d{6}Z)")
ROBUST_04_REQUIRED = (
    ("fclr_robust04_prereg_", ".json"),
    ("fclr_robust04_prereg_", ".md"),
    ("fclr_robust04_robustness_", ".py"),
    ("fclr_robust04_robustness_", ".json"),
    ("fclr_robust04_robustness_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-LIQ-ROBUST-05 hardening: the next focus campaign advances the science
# past the sign-corrected Track C result. Once this campaign starts (start UTC
# 20261118T132800Z), a post-start session cannot satisfy the gate with an
# audit-only or gate-only session. It must emit the outcome-blind robust-05
# prereg, the robustness recompute triad, and a trigger check. Sessions predating
# the campaign start (incl. session_20261118T132800Z) are grandfathered so this
# handoff refresh remains green.
ROBUST_05_CAMPAIGN_RE = re.compile(r"FCLR-VOL-LIQ-ROBUST-05-(\d{8}T\d{6}Z)")
ROBUST_05_REQUIRED = (
    ("fclr_robust05_prereg_", ".json"),
    ("fclr_robust05_prereg_", ".md"),
    ("fclr_robust05_robustness_", ".py"),
    ("fclr_robust05_robustness_", ".json"),
    ("fclr_robust05_robustness_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-LIQ-RISK-CALIBRATION-06 hardening: ROBUST-05 rejected the funding-conditioned
# volatility hypothesis under QLIKE, so the next focus campaign advances the
# repository's *liquidation-risk* pillar instead of re-running a QLIKE variant. A
# post-start session must emit the outcome-blind risk-06 prereg, the multi-month
# modeled breach-label package, the out-of-sample Brier/log-loss calibration triad,
# and a trigger check, with no zero-byte placeholders. Sessions predating the
# campaign start are grandfathered so this handoff refresh stays green.
RISK_06_CAMPAIGN_RE = re.compile(
    r"FCLR-LIQ-RISK-CALIBRATION-(\d+)-(\d{8}T\d{6}Z)"
)
RISK_06_REQUIRED = (
    ("fclr_risk06_prereg_", ".json"),
    ("fclr_risk06_prereg_", ".md"),
    ("fclr_risk06_labels_", ".py"),
    ("fclr_risk06_labels_", ".json"),
    ("fclr_risk06_labels_", ".md"),
    ("fclr_risk06_calibration_", ".py"),
    ("fclr_risk06_calibration_", ".json"),
    ("fclr_risk06_calibration_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-LIQ-RISK-RECALIBRATION-07 hardening: RISK-06 found no funding-conditioned
# Brier improvement on modeled breach risk, so the next focus campaign asks a
# different, still-heavy question: is the *baseline itself* miscalibrated, and can
# a train-only recalibration layer (Platt/logistic, stdlib PAVA isotonic, and a
# scenario base-rate offset) materially improve out-of-sample calibration (ECE and
# Brier) and transfer across scenarios? A post-start session must emit the
# outcome-blind prereg, the calibrator implementation triad, the recalibration
# evaluation triad, and a trigger check, with no zero-byte placeholders.
RISK_07_CAMPAIGN_RE = re.compile(
    r"FCLR-LIQ-RISK-RECALIBRATION-(\d+)-(\d{8}T\d{6}Z)"
)
RISK_07_REQUIRED = (
    ("fclr_risk07_prereg_", ".json"),
    ("fclr_risk07_prereg_", ".md"),
    ("fclr_risk07_calibrators_", ".py"),
    ("fclr_risk07_calibrators_", ".json"),
    ("fclr_risk07_recalibration_", ".py"),
    ("fclr_risk07_recalibration_", ".json"),
    ("fclr_risk07_recalibration_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-LIQ-TRACKA-CONFIRMATORY-01 hardening: the 12-month Track A extension is
# ADMISSIBLE and its confirmatory three-block design is registered. The next
# focus campaign must actually execute the heavy confirmatory test, not another
# trigger check or descriptive-only replay. A post-start session must emit the
# power/MDE audit triad, the independent stdlib recompute, the confirmatory
# evaluation triad, and a trigger check, with no zero-byte placeholders. If the
# power audit returns UNDERPOWERED, the evaluation artifacts must still be
# written with status UNDERPOWERED and the frozen decision recorded.
TRACKA_CONFIRMATORY_CAMPAIGN_RE = re.compile(
    r"FCLR-LIQ-TRACKA-CONFIRMATORY-(\d+)-(\d{8}T\d{6}Z)"
)
TRACKA_CONFIRMATORY_REQUIRED = (
    ("fclr_tracka_confirmatory01_power_", ".py"),
    ("fclr_tracka_confirmatory01_power_", ".json"),
    ("fclr_tracka_confirmatory01_power_", ".md"),
    ("fclr_tracka_confirmatory01_recompute_", ".py"),
    ("fclr_tracka_confirmatory01_recompute_", ".json"),
    ("fclr_tracka_confirmatory01_evaluation_", ".py"),
    ("fclr_tracka_confirmatory01_evaluation_", ".json"),
    ("fclr_tracka_confirmatory01_evaluation_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-LIQ-RISK-ESCALATION-08 hardening: the Track A confirmatory campaign returned
# NOT_MET on observed labels, so the next focus campaign must escalate rather than
# replay it: a joint funding x RV x open-interest regime model on the 12-month Track
# A panel, behind a fresh outcome-blind prereg frozen before any outcome is computed.
# A post-start session must emit the prereg, the power/MDE audit triad, the
# independent stdlib recompute, the evaluation triad, and a trigger check, with no
# zero-byte placeholders. Descriptions, trigger-only sessions, and arbitrary
# recompute_* files fail closed. Sessions predating the campaign start are
# grandfathered so this handoff refresh remains green.
RISK_08_CAMPAIGN_RE = re.compile(
    r"FCLR-LIQ-RISK-ESCALATION-(\d+)-(\d{8}T\d{6}Z)"
)
RISK_08_REQUIRED = (
    ("fclr_risk08_prereg_", ".json"),
    ("fclr_risk08_prereg_", ".md"),
    ("fclr_risk08_power_", ".py"),
    ("fclr_risk08_power_", ".json"),
    ("fclr_risk08_power_", ".md"),
    ("fclr_risk08_recompute_", ".py"),
    ("fclr_risk08_recompute_", ".json"),
    ("fclr_risk08_evaluation_", ".py"),
    ("fclr_risk08_evaluation_", ".json"),
    ("fclr_risk08_evaluation_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-SESSION-SYNTHESIS-01 hardening: once the consolidation + quantitative
# meta-analysis campaign starts (start UTC 20261121T080000Z), a post-start
# session cannot satisfy the gate with a trigger-only, prose-only, audit-only,
# or arbitrary recompute_* session. It must emit the outcome-blind protocol
# freeze, the program synthesis report, the frontier exhaustion audit, the
# negative-results preservation, the quantitative meta-analysis triad
# (py+json+md), the independent stdlib recompute (py+json), and a trigger check.
# This removes the trigger-only idle bottleneck: future agents cannot idle
# waiting for an external NEW_OBSERVED_LIQUIDATION_SOURCE trigger; they must
# execute the heavy consolidation work or emit a valid materially-different
# free-data route. Sessions predating the campaign start are grandfathered so
# this handoff refresh remains green.
SESSION_SYNTHESIS_CAMPAIGN_RE = re.compile(
    r"FCLR-SESSION-SYNTHESIS-(\d+)-(\d{8}T\d{6}Z)"
)
SESSION_SYNTHESIS_REQUIRED = (
    ("fclr_session_synth01_protocol_freeze_", ".json"),
    ("fclr_session_synth01_protocol_freeze_", ".md"),
    ("fclr_session_synth01_program_synthesis_report_", ".json"),
    ("fclr_session_synth01_program_synthesis_report_", ".md"),
    ("fclr_session_synth01_frontier_exhaustion_audit_", ".json"),
    ("fclr_session_synth01_frontier_exhaustion_audit_", ".md"),
    ("fclr_session_synth01_negative_results_preservation_", ".json"),
    ("fclr_session_synth01_meta_analysis_", ".py"),
    ("fclr_session_synth01_meta_analysis_", ".json"),
    ("fclr_session_synth01_meta_analysis_", ".md"),
    ("fclr_session_synth01_recompute_", ".py"),
    ("fclr_session_synth01_recompute_", ".json"),
    ("evidence_audit_", ".json"),
    ("evidence_audit_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-PANEL-FE-001 hardening: the frozen-data frontier is exhausted for new
# 3-block confirmatory designs (next_campaign_status.py:
# NO_FEASIBLE_3_BLOCK_DESIGN_IN_ANY_DOMAIN) and the liquidation-risk OOS
# hypothesis is gated on an external NEW_OBSERVED_LIQUIDATION_SOURCE trigger that
# cannot fire inside this closed, frozen-data environment. That trigger gate was
# the structural bottleneck: a future agent would idle waiting for a signal the
# frozen panel cannot produce. This campaign removes the bottleneck by mandating
# a materially different, feasible design on the existing frozen panels: a panel
# fixed-effects funding-conditioning study of realized volatility (RV) and
# liquidation intensity with a walk-forward out-of-sample evaluation. Once this
# campaign starts, a post-start session cannot satisfy the gate with a trigger-
# only, prose-only, audit-only, or arbitrary recompute_* session. It must emit
# the outcome-blind prereg freeze, the panel-FE evaluation triad, the independent
# stdlib recompute, the evidence audit, and a non-empty trigger check. Sessions
# predating the campaign start are grandfathered so this handoff refresh that
# first announces the campaign stays green.
PANEL_FE_CAMPAIGN_RE = re.compile(r"FCLR-PANEL-FE-(\d+)-(\d{8}T\d{6}Z)")
PANEL_FE_REQUIRED = (
    ("fclr_panelfe01_prereg_", ".json"),
    ("fclr_panelfe01_prereg_", ".md"),
    ("fclr_panelfe01_eval_", ".py"),
    ("fclr_panelfe01_eval_", ".json"),
    ("fclr_panelfe01_eval_", ".md"),
    ("fclr_panelfe01_recompute_", ".py"),
    ("fclr_panelfe01_recompute_", ".json"),
    ("fclr_panelfe01_evidence_audit_", ".json"),
    ("fclr_panelfe01_evidence_audit_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-LIQ-CONTAGION-001 hardening: the cross-coin liquidation-contagion and
# funding-mediated spillover campaign is the current rank-0 focus. The handoff
# claims it is "machine-enforced by the gate", so the gate must actually bind it:
# once this campaign starts (start UTC 20261121T174500Z), a post-start session
# cannot satisfy the gate with a trigger-only, prose-only, audit-only, or
# arbitrary recompute_* session. It must emit the outcome-blind contagion prereg
# freeze, the heavy contagion evaluation triad (py+json+md: hourly aggregation,
# 15x15 lead-lag matrix, 210-pair Granger causality, 1000+ permutations,
# funding-conditioned splits, temporal stability), the independent stdlib
# recompute (py+json), the contagion evidence audit (json+md), the gate-critical
# evidence_audit_ alias (json), and a trigger check, with no zero-byte
# placeholders. Sessions predating the campaign start are grandfathered so this
# handoff refresh stays green.
# FCLR-LIQ-CONTAGION-002 hardening: FCLR-LIQ-CONTAGION-001 left a disclosed,
# unresolved methodological discrepancy on the frozen 1.74M panel: the edge set
# was NOT robust to the multiple-testing correction (eval = Granger-Bonferroni
# INTERSECT permutation-Bonferroni = 11 edges; independent recompute = empirical-
# p only = 58 edges; 155 Granger-significant pairs collapse to 11 or 16 depending
# on the criterion). The declared 2% per-edge materiality floor was asserted True
# but never actually computed (no per-edge variance-explained field exists), and
# the funding-tercile / temporal-stability results were never reconciled against
# the primary edge set. The 2026-11-21T19:51:14Z handoff declared the frontier
# exhausted and told future agents to "verify green and stop" — which would let
# them dodge this heavy reconciliation forever. This campaign removes that
# bottleneck: it mandates a materially different, feasible, HEAVY robustness-
# reconciliation study on the SAME frozen panel, behind a fresh outcome-blind
# prereg frozen before any outcome is computed. Once this campaign starts
# (start UTC 20261121T200000Z), a post-start session cannot satisfy the gate with
# a trigger-only, prose-only, audit-only, verify-and-stop, or arbitrary
# recompute_* session. It must emit the outcome-blind robustness prereg freeze,
# the heavy reconciliation evaluation triad (py+json+md: per-edge variance-
# explained / materiality, Bonferroni vs BH-FDR vs permutation-empirical edge-set
# robustness ladder, tercile-and-stability reconciliation against the primary
# edge set, bootstrap edge-set stability), the independent stdlib recompute
# (py+json), the evidence audit (json+md), the gate-critical evidence_audit_
# alias (json), and a trigger check, with no zero-byte placeholders. Sessions
# predating the campaign start (incl. session_20261121T193000Z) are grandfathered
# so this handoff refresh stays green.
CONTAGION_002_CAMPAIGN_RE = re.compile(r"FCLR-LIQ-CONTAGION-(\d+)-(\d{8}T\d{6}Z)")
CONTAGION_002_REQUIRED = (
    ("fclr_liq_contagion02_prereg_", ".json"),
    ("fclr_liq_contagion02_prereg_", ".md"),
    ("fclr_liq_contagion02_recon_", ".py"),
    ("fclr_liq_contagion02_recon_", ".json"),
    ("fclr_liq_contagion02_recon_", ".md"),
    ("fclr_liq_contagion02_recompute_", ".py"),
    ("fclr_liq_contagion02_recompute_", ".json"),
    ("fclr_liq_contagion02_evidence_audit_", ".json"),
    ("fclr_liq_contagion02_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

CONTAGION_CAMPAIGN_RE = re.compile(r"FCLR-LIQ-CONTAGION-(\d+)-(\d{8}T\d{6}Z)")
CONTAGION_REQUIRED = (
    ("fclr_liq_contagion01_prereg_", ".json"),
    ("fclr_liq_contagion01_prereg_", ".md"),
    ("fclr_liq_contagion01_eval_", ".py"),
    ("fclr_liq_contagion01_eval_", ".json"),
    ("fclr_liq_contagion01_eval_", ".md"),
    ("fclr_liq_contagion01_recompute_", ".py"),
    ("fclr_liq_contagion01_recompute_", ".json"),
    ("fclr_liq_contagion01_evidence_audit_", ".json"),
    ("fclr_liq_contagion01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# New-style heavy sessions do not copy the static Phase-B bundle into every
# session directory. They carry forward a complete bundle and add a fresh
# evidence audit plus a new quantitative artifact. This keeps the gate from
# failing merely because the handoff records the latest audit session rather
# than the older complete bundle.
# FCLR-STARTER-001 non-avoidance: the RESEARCH_PROMPT.md §14 frozen starter
# protocol is the only open confirmatory path (Track A power-blocked by RISK-12,
# Track B NOT_SUPPORTED). A post-start session must emit the protocol freeze
# (hash-bound to §14), the panel hash freeze, and the B0/B1 baseline triad, plus
# a trigger check. Any free-text claim of a frozen protocol without these
# artifacts fails closed. The campaign must NOT overwrite the sealed legacy
# research_state/research_protocol.md (that file is the FCLR-001 2024-01..03
# experiment definition consumed by scripts/run_evaluation.py).
STARTER_CAMPAIGN_RE = re.compile(r"FCLR-STARTER-(\d+)-(\d{8}T\d{6}Z)")
STARTER_PROTOCOL_PREFIX = "fclr_starter001_protocol_freeze_"
STARTER_PANEL_PREFIX = "fclr_starter001_panel_freeze_"
STARTER_BASELINES_PREFIX = "fclr_starter001_baselines_"
STARTER_REQUIRED = (
    (STARTER_PROTOCOL_PREFIX, ".json"),
    (STARTER_PROTOCOL_PREFIX, ".md"),
    (STARTER_PANEL_PREFIX, ".json"),
    (STARTER_PANEL_PREFIX, ".md"),
    (STARTER_BASELINES_PREFIX, ".py"),
    (STARTER_BASELINES_PREFIX, ".json"),
    (STARTER_BASELINES_PREFIX, ".md"),
    ("trigger_check_", ".json"),
)
# §14 body markers used by the freeze validator.
STARTER_SECTION_HEADING = "## 14. Mandatory frozen starter protocol: FCLR-001"
STARTER_SEALED_PROTOCOL = "research_state/research_protocol.md"

# FCLR-LIVE-ARCHIVE hardening: the frozen-data frontier is exhausted
# (next_campaign_status.py: NO_FEASIBLE_3_BLOCK_DESIGN_IN_ANY_DOMAIN) and the
# prior handoff told future agents the only remaining path was an *unverified*
# free-data route that might not exist — leaving a prose-only / source-probe-only
# escape hatch that could pass the gate without any heavy research. This campaign
# removes that bottleneck: a materially different, verified, unauthenticated free
# source (the Binance public market-data archive at data.binance.vision — the
# ``metrics`` dataset of daily open interest + taker long/short flow, deep
# 2020-09 -> present, plus fundingRate/klines/mark/index/premium) is reachable and
# was never exploited. Once this campaign starts, a post-start session cannot
# satisfy the gate with a trigger-only, prose-only, source-probe-only, audit-only,
# or verify-and-stop session. It must emit the outcome-blind source registry +
# verified-download evidence, the outcome-blind prereg freeze, the heavy 3-block
# confirmatory evaluation triad (py+json+md) on the newly downloaded archive data,
# the independent stdlib recompute (py+json), the evidence audit (json+md), the
# gate-critical evidence_audit_ alias (json), and a trigger check, with no
# zero-byte placeholders. Sessions predating the campaign start are grandfathered
# so this handoff refresh that first announces the campaign stays green.
LIVE_ARCHIVE_CAMPAIGN_RE = re.compile(r"FCLR-LIVE-ARCHIVE-(\d+)-(\d{8}T\d{6}Z)")
LIVE_ARCHIVE_REQUIRED = (
    ("fclr_live_archive_source_registry_", ".json"),
    ("fclr_live_archive_source_registry_", ".md"),
    ("fclr_live_archive_prereg_", ".json"),
    ("fclr_live_archive_prereg_", ".md"),
    ("fclr_live_archive_eval_", ".py"),
    ("fclr_live_archive_eval_", ".json"),
    ("fclr_live_archive_eval_", ".md"),
    ("fclr_live_archive_recompute_", ".py"),
    ("fclr_live_archive_recompute_", ".json"),
    ("fclr_live_archive_evidence_audit_", ".json"),
    ("fclr_live_archive_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-OI-01 hardening: the repository name leads with
# "Funding-conditioned-volatility". Every broad-panel funding-conditioned
# volatility arm on the 342-coin ironflow_bulk panel (FCLR-VOL-BROAD-01/02,
# CORR-01, STRESS-01, JUMP-01..04) conditioned ONLY on funding + price and
# returned NOT_SUPPORTED; the only arms that ever used open interest + taker
# flow (FCLR-LIVE-ARCHIVE-01..08) ran on a narrow 5-coin Binance archive and
# are exhausted NOT_SUPPORTED. The one repo-name frontier never tested
# confirmatory at broad scale is whether OPEN INTEREST + OBSERVED-LIQUIDATION
# intensity features (both present on disk in ironflow_bulk for 342 coins,
# 2025-05..2026-04) improve out-of-sample next-24h realized-variance (QLIKE)
# forecasts beyond a funding+price HAR baseline. The prior handoff falsely
# re-declared the already-terminal FCLR-LIVE-ARCHIVE-01 as "active", a
# verify-and-stop / re-run-a-terminal-endpoint bottleneck. This binder removes
# it: once this campaign starts, a post-start session cannot satisfy the gate
# with a trigger-only, prose-only, source-probe-only, audit-only, prereg-only,
# verify-and-stop, or arbitrary recompute_* session. It must emit the on-disk
# source registry, the outcome-blind prereg freeze, the heavy broad-panel OI+liq
# walk-forward evaluation triad (py+json+md), the independent stdlib recompute
# (py+json), the evidence audit (json+md), the gate-critical evidence_audit_
# alias (json), and a non-empty trigger check (json), with no zero-byte
# placeholders. Sessions predating the campaign start are grandfathered so this
# handoff refresh that first announces the campaign stays green.
VOL_OI_CAMPAIGN_RE = re.compile(r"FCLR-VOL-OI-(\d+)-(\d{8}T\d{6}Z)")
VOL_OI_REQUIRED = (
    ("fclr_voloi01_source_registry_", ".json"),
    ("fclr_voloi01_source_registry_", ".md"),
    ("fclr_voloi01_prereg_", ".json"),
    ("fclr_voloi01_prereg_", ".md"),
    ("fclr_voloi01_eval_", ".py"),
    ("fclr_voloi01_eval_", ".json"),
    ("fclr_voloi01_eval_", ".md"),
    ("fclr_voloi01_recompute_", ".py"),
    ("fclr_voloi01_recompute_", ".json"),
    ("fclr_voloi01_evidence_audit_", ".json"),
    ("fclr_voloi01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-NEXT-SOURCE-VERIFY-01 hardening: the sole rank-0 campaign after the
# frozen + reachable-archive frontiers are both exhausted. Once this campaign
# starts (start UTC 20261122T013100Z), a post-start session cannot satisfy the
# gate with an arbitrary recompute_* artifact, a trigger-check-only session,
# a source-probe-only session, or a verify-and-stop session. It must emit the
# full FCLR-NEXT-SOURCE-VERIFY-01 artifact set: source registry +
# verified-download evidence, outcome-blind prereg freeze, heavy 3-block
# confirmatory evaluation triad (py+json+md), independent stdlib recompute
# (py+json), evidence audit (json+md), gate-critical evidence_audit_ alias
# (json), and non-empty trigger_check (json). Sessions predating the campaign
# start are grandfathered so this handoff refresh that first announces the
# campaign stays green.
NEXT_SOURCE_VERIFY_CAMPAIGN_RE = re.compile(r"FCLR-NEXT-SOURCE-VERIFY-(\d+)-(\d{8}T\d{6}Z)")
NEXT_SOURCE_VERIFY_REQUIRED = (
    ("fclr_next_source_verify_source_registry_", ".json"),
    ("fclr_next_source_verify_source_registry_", ".md"),
    ("fclr_next_source_verify_prereg_", ".json"),
    ("fclr_next_source_verify_prereg_", ".md"),
    ("fclr_next_source_verify_eval_", ".py"),
    ("fclr_next_source_verify_eval_", ".json"),
    ("fclr_next_source_verify_eval_", ".md"),
    ("fclr_next_source_verify_recompute_", ".py"),
    ("fclr_next_source_verify_recompute_", ".json"),
    ("fclr_next_source_verify_evidence_audit_", ".json"),
    ("fclr_next_source_verify_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-TRACKA-SOURCE-AUDIT-01 hardening: the rank-0 campaign after Track A
# observed-liquidation forecasting returns NOT_SUPPORTED on the ironflow capped
# feed and the frozen + reachable-archive frontiers are exhausted. Per
# RESEARCH_PROMPT.md §16 (three blocked routes -> new experiment) and §5/§10
# priority #2 (enumerate/test/rank admissible free observed-liquidation sources),
# the only honest path forward is a formal Track A source viability audit that
# either unlocks a new observed-liquidation source or formally closes Track A
# and pivots to a frozen Track B modeled-breach protocol. The prior handoff
# CLAIMED this campaign was gate-enforced but no binder existed, so a future
# session could skip the heavy source audit entirely and still pass with a
# trigger-only or verify-and-stop session. This binder removes that bottleneck:
# once the campaign starts, a post-start session cannot satisfy the gate with a
# trigger-only, prose-only, source-probe-only, audit-only, or verify-and-stop
# session. It must emit the source registry + probe triad, the outcome-blind
# viability decision, the pivot prereg, the evidence audit, the gate-critical
# evidence_audit_ alias, and a trigger check, with no zero-byte placeholders.
#
# FCLR-TRACKA-SOURCE-AUDIT-01 heavy-work hardening (2026-11-22T234900Z): the
# first binder still let a post-start session stop at the pivot PREREG and defer
# the actual heavy quantitative evaluation to a later session. That was the last
# remaining "audit-only / prereg-only" escape hatch: an agent could enumerate
# sources, freeze a prereg, and never run the heavy Track A (new source) or
# Track B (modeled breach) evaluation. This amendment binds the heavy evaluation
# itself into the same session: a post-start session must ALSO emit the
# outcome-blind evaluation triad (fclr_tracks01_eval_ py+json+md) AND an
# independent stdlib recompute (fclr_tracks01_recompute_ py+json), in addition
# to the audit/registry/probe/viability/pivot set. Whichever branch the viability
# decision selects (NEW_TRACK_A_SOURCE_FOUND -> heavy Track A confirm; or
# TRACK_A_STRUCTURALLY_BLOCKED -> heavy Track B modeled-breach), the heavy
# evaluation runs in THIS session and cannot be deferred. Zero-byte placeholders
# fail closed. Sessions predating the campaign start are grandfathered so this
# handoff refresh stays green.
TRACKA_SOURCE_AUDIT_CAMPAIGN_RE = re.compile(
    r"FCLR-TRACKA-SOURCE-AUDIT-(\d+)-(\d{8}T\d{6}Z)"
)
TRACKA_SOURCE_AUDIT_REQUIRED = (
    ("fclr_tracks01_source_registry_", ".json"),
    ("fclr_tracks01_source_registry_", ".md"),
    ("fclr_tracks01_probe_", ".py"),
    ("fclr_tracks01_probe_", ".json"),
    ("fclr_tracks01_probe_", ".md"),
    ("fclr_tracks01_viability_decision_", ".json"),
    ("fclr_tracks01_viability_decision_", ".md"),
    ("fclr_tracks01_pivot_prereg_", ".json"),
    ("fclr_tracks01_pivot_prereg_", ".md"),
    ("fclr_tracks01_eval_", ".py"),
    ("fclr_tracks01_eval_", ".json"),
    ("fclr_tracks01_eval_", ".md"),
    ("fclr_tracks01_recompute_", ".py"),
    ("fclr_tracks01_recompute_", ".json"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-LIQ-XSEC-BROAD-TS-01 hardening: FCLR-LIQ-XSEC-BROAD-01 (session_20261123T085507Z)
# returned SUPPORTED_GENERALIZATION for the regime-conditioned cross-sectional
# funding -> next-hour observed liquidation-intensity association on the broad
# 342-coin ironflow_bulk universe, but its prereg never tested TEMPORAL STABILITY
# of the per-block rank-IC series. RESEARCH_PROMPT.md §17 promotion condition #4
# requires that skill "is not dominated by ... one time block", and the sibling
# FCLR-LIQ-RISK-PROGRAM-CLOSURE-01 hardening: the confirmatory liquidation-risk
# program has exhausted all feasible paths on the frozen ironflow_bulk panel
# (Track A STRUCTURALLY_BLOCKED; Track B NOT_SUPPORTED; Track C NOT_SUPPORTED;
# cross-sectional SUPPORTED_GENERALIZATION but NOT_STABLE + materiality floor
# NOT MET). The next focus campaign is the formal program closure + complete
# negative-results synthesis per RESEARCH_PROMPT.md §13/§19/§20. Once this
# campaign starts (start UTC below), a post-start session cannot satisfy the
# gate with a trigger-only, prose-only, audit-only, verify-and-stop, or
# arbitrary recompute_* session. It must emit the outcome-blind closure protocol
# freeze, the complete negative-results synthesis report, the frontier
# exhaustion audit, the negative-results preservation record, the quantitative
# meta-analysis triad, the independent stdlib recompute, the gate-critical
# evidence_audit alias, and a non-empty trigger check, all under one fresh
# session_<UTC>/ with no zero-byte placeholders. Sessions predating the
# campaign start are grandfathered so this handoff refresh stays green.
PROGRAM_CLOSURE_CAMPAIGN_RE = re.compile(
    r"FCLR-LIQ-RISK-PROGRAM-CLOSURE-(\d+)-(\d{8}T\d{6}Z)"
)
PROGRAM_CLOSURE_REQUIRED = (
    ("fclr_liq_risk_program_closure_protocol_freeze_", ".json"),
    ("fclr_liq_risk_program_closure_protocol_freeze_", ".md"),
    ("fclr_liq_risk_program_closure_synthesis_report_", ".json"),
    ("fclr_liq_risk_program_closure_synthesis_report_", ".md"),
    ("fclr_liq_risk_program_closure_frontier_exhaustion_audit_", ".json"),
    ("fclr_liq_risk_program_closure_frontier_exhaustion_audit_", ".md"),
    ("fclr_liq_risk_program_closure_negative_results_preservation_", ".json"),
    ("fclr_liq_risk_program_closure_negative_results_preservation_", ".md"),
    ("fclr_liq_risk_program_closure_meta_analysis_", ".py"),
    ("fclr_liq_risk_program_closure_meta_analysis_", ".json"),
    ("fclr_liq_risk_program_closure_meta_analysis_", ".md"),
    ("fclr_liq_risk_program_closure_recompute_", ".py"),
    ("fclr_liq_risk_program_closure_recompute_", ".json"),
    # 2026-12-10 hardening: the RISK-07 fast execution recorded its independent
    # recompute as PENDING (recompute_all_checks_match: false). Prose-only
    # "mandatory" status let a closure session pass the gate while leaving
    # that recompute forever pending, so the recompute triad and the
    # recalibration-limitations note are now gate-bound closure artifacts.
    ("fclr_risk07_fast_recompute_", ".py"),
    ("fclr_risk07_fast_recompute_", ".json"),
    ("fclr_risk07_fast_recompute_", ".md"),
    ("fclr_risk07_recalibration_limitations_", ".md"),
    ("evidence_audit_", ".json"),
    ("evidence_audit_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-PROGRAM-CLOSURE-SYNTHESIS hardening: comprehensive structural closure
# across BOTH admissible source families (ironflow_bulk/Hyperliquid + Binance
# public archive). After this campaign starts, a post-start session must emit
# the complete synthesis artifact set under one fresh session_<UTC>/ with no
# zero-byte placeholders: source registry (json+md), outcome-blind prereg freeze
# (json+md), heavy meta-synthesis (py+json+md) with Holm family-wise meta-
# analysis, effect-size forest, per-estimand verdict table, frontier-exhaustion
# audit proving RESEARCH_PROMPT.md §16 criterion met (8+ routes x 2 families),
# negative-results preservation (json+md), independent stdlib recompute (py+json),
# gate-critical evidence_audit alias (json+md), and non-empty trigger check.
# A trigger-only, prose-only, audit-only, prereg-only, verify-and-stop, or
# arbitrary recompute_* session fails closed.
PROGRAM_CLOSURE_SYNTHESIS_CAMPAIGN_RE = re.compile(
    r"FCLR-PROGRAM-CLOSURE-SYNTHESIS-(\d+)-(\d{8}T\d{6}Z)"
)
PROGRAM_CLOSURE_SYNTHESIS_REQUIRED = (
    ("fclr_program_closure_source_registry_", ".json"),
    ("fclr_program_closure_source_registry_", ".md"),
    ("fclr_program_closure_prereg_", ".json"),
    ("fclr_program_closure_prereg_", ".md"),
    ("fclr_program_closure_synthesis_", ".py"),
    ("fclr_program_closure_synthesis_", ".json"),
    ("fclr_program_closure_synthesis_", ".md"),
    ("fclr_program_closure_recompute_", ".py"),
    ("fclr_program_closure_recompute_", ".json"),
    ("fclr_program_closure_evidence_audit_", ".json"),
    ("fclr_program_closure_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("evidence_audit_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-NEXT-SOURCE-DISCOVERY-02 hardening: the 2026-12-10 handoff announced
# FCLR-NEXT-SOURCE-DISCOVERY-01 in prose only, with NO binder in this gate, so a
# future session could pass with a trigger-only / verify-and-stop session and
# skip the heavy source-discovery work forever -- the exact bottleneck this
# gate exists to remove. This binder closes it: once this campaign starts, a
# post-start session cannot satisfy the gate without, in ONE fresh
# session_<UTC>/ with no zero-byte placeholders: the source registry (json+md),
# the bounded unauthenticated probe triad (py+json+md), the viability decision
# (json+md), the discovery evaluation triad (py+json+md), the independent
# recompute (py+json), the evidence audit (json+md), the gate-critical
# evidence_audit_ alias (json), and a non-empty trigger check (json). If the
# viability branch is NEW_SOURCE_FOUND, the discovery evaluation must be the
# confirmatory evaluation on the passing source behind a prereg frozen in the
# same session (prose claim inspected by reviewers; prefix presence is the
# machine check). Sessions predating the campaign start (incl.
# session_20261210T125815Z, which executed the first sweep) are grandfathered
# so this handoff refresh that first announces the campaign stays green.
NEXT_SOURCE_DISCOVERY_02_CAMPAIGN_RE = re.compile(
    r"FCLR-NEXT-SOURCE-DISCOVERY-(\d+)-(\d{8}T\d{6}Z)"
)
NEXT_SOURCE_DISCOVERY_02_FRONTIER_RE = re.compile(
    r"FCLR-NEXT-SOURCE-DISCOVERY-02-(\d{8}T\d{6}Z)"
)
NEXT_SOURCE_DISCOVERY_02_REQUIRED = (
    ("fclr_nextsrcdisc02_source_registry_", ".json"),
    ("fclr_nextsrcdisc02_source_registry_", ".md"),
    ("fclr_nextsrcdisc02_probe_", ".py"),
    ("fclr_nextsrcdisc02_probe_", ".json"),
    ("fclr_nextsrcdisc02_probe_", ".md"),
    ("fclr_nextsrcdisc02_viability_decision_", ".json"),
    ("fclr_nextsrcdisc02_viability_decision_", ".md"),
    ("fclr_nextsrcdisc02_discovery_eval_", ".py"),
    ("fclr_nextsrcdisc02_discovery_eval_", ".json"),
    ("fclr_nextsrcdisc02_discovery_eval_", ".md"),
    ("fclr_nextsrcdisc02_recompute_", ".py"),
    ("fclr_nextsrcdisc02_recompute_", ".json"),
    ("evidence_audit_", ".json"),
    ("evidence_audit_", ".md"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-BACKFILL-01 hardening: the 2026-12-10 discovery sweep
# (session_20261210T125815Z) established that the disjoint-block frontier is
# blocked by a *local backfill gap*, not source absence: Binance Vision
# fundingRate monthly zips for 2024-01..03 exist upstream (HEAD 200) for all
# 5 symbols, and premiumIndex/indexPrice daily 1h zips for the missing
# 2024-11..12 train cells exist upstream at
# daily/{kind}/{sym}/1h/{sym}-1h-{date}.zip. The DISCOVERY-02 binder above
# would otherwise force every future session to re-probe the same 8 dead
# liquidation endpoints -- which the handoff itself forbids ("re-probing the
# identical endpoint with no new evidence is not progress"). This binder
# supersedes DISCOVERY-02 and mandates the materially different heavy work on
# the repository's lead pillar (funding-conditioned volatility): backfill the
# exact missing cells, recompute the frontier, freeze an outcome-blind prereg,
# and run the disjoint-block confirmatory evaluation (or the honest PILOT
# branch) in ONE fresh session. Trigger-only/prose-only/probe-only/backfill-
# only/prereg-only/verify-and-stop sessions fail closed. Sessions at or before
# the campaign start are grandfathered so the announcing refresh stays green.
VOL_BACKFILL_CAMPAIGN_RE = re.compile(r"FCLR-VOL-BACKFILL-(\d+)-(\d{8}T\d{6}Z)")
VOL_BACKFILL_FRONTIER_RE = re.compile(r"FCLR-VOL-BACKFILL-01-(\d{8}T\d{6}Z)")
# Grandfather expiry (botttleneck removal, 2026-12-11): the pre-start
# grandfather above kept the gate green for every successive handoff-refresh
# session that never created a post-start session dir (archived refreshes
# 20261211T021816Z/025801Z/040851Z/042147Z all re-announced this campaign
# without executing it). The grandfather is therefore TIME-BOXED: once the
# handoff's own timestamp passes VOL_BACKFILL_GRANDFATHER_EXPIRES_<UTC>, a
# still-pre-start latest session no longer grandfathers -- the binder goes
# required against that latest session dir and fails closed until the §3
# artifact set exists in one fresh post-start session. The announcing
# refresh (handoff timestamp <= expiry) stays green, so this mechanism
# cannot deadlock the session that first announces the campaign.
VOL_BACKFILL_GRANDFATHER_EXPIRES_RE = re.compile(
    r"VOL_BACKFILL_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)"
)
_HANDOFF_TS_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})Z")
VOL_BACKFILL_REQUIRED = (
    ("fclr_volbackfill01_backfill_manifest_", ".json"),
    ("fclr_volbackfill01_backfill_manifest_", ".md"),
    ("fclr_volbackfill01_frontier_recompute_", ".py"),
    ("fclr_volbackfill01_frontier_recompute_", ".json"),
    ("fclr_volbackfill01_frontier_recompute_", ".md"),
    ("fclr_volbackfill01_prereg_", ".json"),
    ("fclr_volbackfill01_prereg_", ".md"),
    ("fclr_volbackfill01_eval_", ".py"),
    ("fclr_volbackfill01_eval_", ".json"),
    ("fclr_volbackfill01_eval_", ".md"),
    ("fclr_volbackfill01_recompute_", ".py"),
    ("fclr_volbackfill01_recompute_", ".json"),
    ("fclr_volbackfill01_evidence_audit_", ".json"),
    ("fclr_volbackfill01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-FWD-01 hardening: the retired disjoint-block campaign
# (FCLR-VOL-BACKFILL-01) executed NOT_SUPPORTED on every cell and every cached
# Binance window through 2026-10-31 is consumed, so the only honest fresh
# evidence path for the repository's lead pillar (funding-conditioned
# volatility) is sequential forward accrual (RESEARCH_PROMPT section 17):
# look k on a never-scored calendar month, alpha_k = 0.05/(k*(k+1)), identical
# corrected estimator, own outcome-blind prereg per look. Look 1 (2026-11,
# start below) executed in session_20261212T085247Z. This binder (a) supersedes
# the VOL-BACKFILL binder so future sessions are not forced to re-emit its
# artifact set, and (b) binds every post-start look: one fresh session_<UTC>/
# with backfill manifest, frontier recompute triad, prereg, evaluation triad,
# independent recompute, evidence audit + alias, trigger check, no zero-byte
# placeholders, and content checks (session/campaign binding, frozen flags,
# recompute all_checks_match). Grandfather for pre-start latest sessions is
# TIME-BOXED via VOL_FWD_GRANDFATHER_EXPIRES_<UTC> (learned from the
# VOL-BACKFILL refresh-loop bottleneck): no marker or passed expiry fails
# closed instead of grandfathering forever.
VOL_FWD_CAMPAIGN_RE = re.compile(r"FCLR-VOL-FWD-(\d+)-(\d{8}T\d{6}Z)")
VOL_FWD_FRONTIER_RE = re.compile(r"FCLR-VOL-FWD-01-(\d{8}T\d{6}Z)")
VOL_FWD_GRANDFATHER_EXPIRES_RE = re.compile(
    # Negative lookbehind: the main phase marker must not match the
    # baseline-ratchet marker VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_<UTC>,
    # which contains VOL_FWD_GRANDFATHER_EXPIRES_<UTC> as a substring.
    r"(?<!BASELINE_)VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)"
)
VOL_FWD_REQUIRED = (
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
    ("fclr_volfwd_eval_", ".py"),
    ("fclr_volfwd_eval_", ".json"),
    ("fclr_volfwd_eval_", ".md"),
    ("fclr_volfwd_recompute_", ".py"),
    ("fclr_volfwd_recompute_", ".json"),
    ("fclr_volfwd_evidence_audit_", ".json"),
    ("fclr_volfwd_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-FWD-02 two-phase hardening (bottleneck removal, 2026-12-12): the
# single-phase binder above required the FULL look set from ANY post-start
# session, including sessions created while the December 2026 test block was
# still maturing (daily cells + monthly funding incomplete, 168h targets
# unmatured). That made every legitimate prep session (coverage recompute,
# available-cell backfill, premium value-check, outcome-blind prereg freeze)
# fail the gate, leaving idle verify-and-stop / handoff-refresh sessions as
# the only passing strategy until 2027-01-08 -- the refresh-loop trap this
# gate exists to prevent, and an invitation to evaluate a truncated target
# (forbidden by RESEARCH_PROMPT section 17). The binder is therefore
# two-phase, keyed on the same time-boxed expiry marker:
#   PREP    (post-start session, effective UTC <= expiry): the prep set
#           below -- backfill manifest, frontier recompute, prereg freeze,
#           premium value-check, evidence audit + alias, trigger check. No
#           evaluation/recompute outcome may be produced in this phase.
#   EXECUTE (effective UTC > expiry, or expiry marker missing): the full
#           VOL_FWD_REQUIRED set, content-bound as before. A prep-only
#           session after expiry fails closed, so prep can never become a
#           permanent substitute for the heavy forward evaluation.
# Effective UTC = max(handoff timestamp, latest session UTC), so backdating
# the handoff prose cannot extend the prep phase past a post-expiry session.
VOL_FWD_PREP_REQUIRED = (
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
)

# FCLR-VOL-FWD-02 PREP-advance-2 hardening (bottleneck removal, 2026-12-13):
# the PREP content checks bound only the prereg flags + premium n_flagged,
# so a lazy session could COPY-FORWARD the prior PREP session's backfill
# manifest / frontier / premium / audit / trigger JSONs unchanged (only the
# prereg session_id edited) and pass with zero recomputation -- the exact
# avoid-heavy-work dodge this gate exists to close. Content checks now bind
# EVERY vol_fwd JSON (both phases) to the latest session + campaign:
# backfill (session + counts sum to expected), frontier (session_id +
# campaign; EXECUTE also panel_and_funding_complete=true), premium
# (session + campaign + 0 flagged; EXECUTE also complete-panel cell count),
# prereg (campaign), evidence audit (session + campaign +
# all_checks_match), trigger (session + campaign + trigger_fired). Frontier
# scripts emit session_id from this session onward; earlier PREP sessions
# are superseded as latest, so requiring it cannot deadlock them.
#
# FCLR-VOL-FWD-02 PREP-advance-3 hardening (bottleneck removal, 2026-12-13):
# the PREP/EXECUTE required sets still did not include the fail-closed
# EXECUTE driver or the staging pin-helper, so a PREP session could pass
# without ever re-running either self-test (the handoff prose claimed the
# gate enforced them; it did not). Both phases now require the driver
# (py + check json/md) and staging (py+json/md) artifacts, content-bound to
# session+campaign+all_checks_match, plus the backfill .py. The
# evidence_audit_ alias was existence-only; it is now content-bound like
# the fclr_volfwd_ audit. PREP now forbids any eval/recompute outcome JSON
# (a staged eval .py placeholder is fine; a truncated-December outcome is
# not), closing the truncated-target dodge the two-phase comment already
# promised. EXECUTE now binds the eval's prereg_sha256 to the sha256 of
# the session's actual prereg JSON file (not merely non-empty) and binds
# the recompute JSON to the campaign.
VOL_FWD_EXPECTED_PREMIUM_CELLS = 425  # 5 symbols x 85 panel days

# FCLR-VOL-FWD-02 anti-churn hardening (bottleneck removal, 2026-12-13):
# the PREP binder bound every JSON to session+campaign but never checked
# download counts or new-code evidence, so a PREP session after advance-7
# could copy-forward the full advance-7 set (session/campaign rebound,
# downloaded_verified=0) and pass green with zero heavy work -- the exact
# avoid-work dodge the handoff prose forbade but the machine did not. From
# the first PREP session AFTER advance-7 (session_20261213T134238Z, the
# baseline at that time, itself exempt), a PREP session must show either
# downloaded_verified > 0 (new sha-verified cells landed) OR a new tested
# deliverable: a driver/staging check name beyond the baseline sets below,
# passing, named in the trigger JSON via
# new_tested_deliverable + new_deliverable_checks_passed=true. Ratcheted
# 2026-12-14 (PREP-advance-9, session_20261214T080559Z): the baseline is
# now advance-9 itself (driver 34 checks incl.
# look3_scaffold_prereg_frozen_pre_outcomes / staging 10 checks) --
# without the ratchet, a copy-forward of advance-9's look-3 freeze check
# would satisfy the deliverable test forever with zero new work.
# Previously ratcheted 2026-12-13 (PREP-advance-8, driver 33 / staging
# 10 incl. the EXECUTE staging dress rehearsal). EXECUTE is exempt: its
# complete-panel + complete-frontier bindings already force the heavy look.
# Hardened again 2026-12-13T15:06Z (see binder): new check names must be
# backed by the session driver/staging .py source (JSON-only names are
# unbacked), all baseline checks must remain present+true, and claimed
# downloads must be evidenced record-by-record in the manifest records
# (DOWNLOADED_VERIFIED + 64-hex zip_sha256 + data.binance.vision URL).
# Ratcheted 2026-12-15 (PREP-advance-20, session_20261215T195500Z): the
# baseline is now advance-20 itself (driver 41 checks incl.
# arm_a_panel_report_sha_match / staging 12 checks) -- without the ratchet,
# a copy-forward of advance-20's Arm-A panel/report check would satisfy
# the deliverable test forever with zero new work. Advance-20 also landed
# the Arm-A panel rebuild closing campaign-gate A3 (19/19).
# Ratcheted 2026-12-16 (PREP-advance-23, session_20261216T073541Z): the
# baseline is now advance-23 itself (driver 44 checks incl.
# vol_forward_panel_report_sha_match / staging 12 checks) --
# without the ratchet, a copy-forward of advance-23's Arm-A panel/report
# check would satisfy the deliverable test forever with zero new work.
# Ratcheted 2026-12-15 (PREP-advance-21, session_20261215T204624Z): the
# baseline is now advance-21 itself (driver 42 checks incl.
# liq_xsec_panel_report_sha_match / staging 12 checks) -- without the
# ratchet, a copy-forward of advance-21's liq-xsec panel/report check
# would satisfy the deliverable test forever with zero new work.
# Ratcheted 2026-12-15 (PREP-advance-22, session_20261215T204942Z): the
# baseline is now advance-22 itself (driver 43 checks incl.
# campaign_gate_remaining_bindings_live_verified / staging 12 checks) --
# without the ratchet, a copy-forward of advance-22's campaign-gate
# remaining-bindings check would satisfy the deliverable test forever
# with zero new work.
# Ratcheted 2026-12-16 (PREP-advance-23, session_20261216T073541Z): the
# baseline is now advance-23 itself (driver 44 checks incl.
# vol_forward_panel_report_sha_match / staging 12 checks) --
# without the ratchet, a copy-forward of advance-23's vol-forward
# panel/report sha check would satisfy the deliverable test forever
# with zero new work.
# Ratcheted 2026-12-18 (PREP-advance-28, session_20261218T055600Z): the
# baseline is now advance-28 itself (driver 57 checks incl.
# look3_execute_end_to_end_rehearsal_all_checks_match, the advance-26
# batch, item 8's preflight boundary and the other 11 advance-26 new
# checks, staging 13 incl. item 9's staging boundary) -- without this
# ratchet, advance-29 could copy-forward advance-28's full 57/13 set
# (rebound to the new session/campaign) and pass anti-churn with zero
# new work, the exact avoid-heavy-work dodge. Advance-29 therefore
# showed downloaded_verified > 0 with per-record evidence OR a genuinely
# new driver/staging check beyond these 57/13, named in trigger_check
# with new_deliverable_checks_passed=true and present in the copied .py
# source. Items 8 through 14 are now baseline, not fresh deliverables.
# Ratcheted 2026-12-18 (PREP-advance-34, session_20261218T224504Z):
# item 16 look3_execute_preflight_premium_sha_drift_refuses_at_gate landed
# in advance-35 (driver 57/57, staging 20/20). It is now baseline
# so advance-36 cannot copy-forward item 16 as a fake "new deliverable";
# advance-36 needs a genuinely new check beyond these 57/20 or evidenced
# downloads. The anti-churn baseline was ratcheted to
# session_20261219T021449Z/57-21 at 2026-12-19T02:16:24Z (item 17 added to
# the staging frozenset below) so advance-37 cannot copy-forward item 17;
# PREP-advance-37 then landed driver-kind item 18
# (look3_execute_driver_premium_sha_binding_refuses_at_gate) in
# session_20261219T051911Z, and PREP-advance-38 then landed driver-kind item 19
# (look3_execute_driver_frontier_sha_binding_refuses_at_gate) in
# session_20261219T115933Z; the baseline is ratcheted again to
# session_20261219T115933Z/59-21 and advance-39 must invent item 20 beyond
# it or show evidenced downloads.
# Ratchet 2026-12-22T04:53:00Z: the 041538Z item-35 attempt was quarantined
# as NON-GREEN (3 circular e2e hardening checks false; PREP prereg bound a
# stale driver-check sha 99e65e05... vs current 3f6f2543...), so the baseline
# returns to the last green session 220010Z/74-21. The next item 35 must add
# a genuinely new driver/staging check beyond these 74/21 or evidenced
# downloads; it may not ratchet on the quarantined 041538Z set.
# Ratchet 2026-12-23T12:21Z (PREP-advance-62 / item 43,
# session_20261223T112635Z): driver-kind item 43 landed (driver 83-21,
# all_checks_match=true, audit 20/20 true, prereg_binds_current_files=true,
# trigger new_deliverable_checks_passed=true). Its deliverable is
# prep_advance61_chain_link_and_gate_baseline_ratchet. The baseline session
# was moved to 112635Z in 1b033344d, but the check membership was not;
# this entry closes that hole. The baseline was 112635Z/83-21, so item 44
# could not copy-forward the item-43 set; the 093532Z/82-21 set lacks this
# check and therefore fails copy-forward by design.
# Ratchet 2026-12-23T12:30Z (PREP-advance-63 / item 44,
# session_20261223T123000Z): driver-kind item 44 landed (driver 84-21,
# all_checks_match=true, audit 20/20 true, prereg_binds_current_files=true,
# trigger new_deliverable_checks_passed=true, PREP_ADVANCE63_COMPLETE_NO_OUTCOME_COMPUTED).
# Its deliverable is
# prep_advance62_chain_link_and_gate_baseline_ratchet. The baseline session
# and membership are moved/ratcheted to 123000Z/84-21 in this refresh, so
# item 45 cannot copy-forward the item-44 set; the 112635Z/83-21 set lacks
# this check and therefore fails copy-forward by design.
# Ratchet 2026-12-24T08:12Z (PREP-advance-68 / item 49,
# session_20261224T081200Z): driver-kind item 49 landed (driver 89-21,
# all_checks_match=true, audit 20/20 true, prereg_binds_current_files=true,
# trigger new_deliverable_checks_passed=true,
# PREP_ADVANCE68_COMPLETE_NO_OUTCOME_COMPUTED). Its deliverable is
# prep_advance67_chain_link_and_gate_baseline_ratchet. The baseline session
# and membership are moved/ratcheted to 081200Z/89-21 in this refresh, so
# item 50 cannot copy-forward the item-49 set; the 071000Z/88-21 set lacks
# this check and therefore fails copy-forward by design.
VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "session_20261229T161500Z"
# Quarantined non-green PREP session ids. These are never latest and cannot
# supply a new deliverable, even if their JSONs are regenerated with true
# values or their driver .py files are copied under a new id.
VOL_FWD_QUARANTINED_SESSION_IDS = frozenset({
    "session_20270102T110000Z",
    "session_20261227T031500Z",
    "session_20261227T081500Z",
    "session_20261227T095849Z",
    "session_20261227T165910Z",
    "session_20261227T183000Z",
    "session_20261227T220000Z",
    "session_20261228T001000Z",
    "session_20261228T042000Z",
    "session_20261228T065059Z",
    "session_20261228T100500Z",
    "session_20261228T110000Z",
    # 2026-12-28T133811Z: quarantined copy-forward (its prereg sha,
    # audit generated_utc and backfill started_utc are the 201000Z
    # artifacts, not this session). Commit 197f84822 falsely promoted it
    # to a genuine 111-21 baseline; that promotion is reverted. It is NOT
    # item 71 and must never be latest or a template.
    "session_20261228T133811Z",
    # 2026-12-29T070948Z: quarantined non-green item-72 / PREP-advance-91
    # attempt committed at 07:17 but not landed. Its execute-driver check is
    # false (23 false checks incl. prep_advance90/89 and both execute
    # rehearsals), its prereg is a zero-new-cell copy of the prior PREP with
    # only 85-89 bound, and its backfill manifest is a remainder-only probe
    # (downloaded_verified=0, 170 failed/unverified). No advance-90
    # deliverable or full chain rebuild. It must never be latest, a template,
    # or a copy-forward source.
    "session_20261229T070948Z",
    # 2026-12-29T081000Z: quarantined incomplete PREP attempt (missing
    # evidence_audit + trigger_check) that was newer than the genuine
    # 045000Z/111-21 baseline. It must never be latest, a template, or a
    # copy-forward source. Added here so a future handoff refresh cannot
    # accidentally select it via a session_<UTC> id pattern.
    "session_20261229T081000Z",
    # 2026-12-29T130807Z: quarantined prepare-only / script-only attempt
    # (8 generator .py files, no manifest/prereg/staging/evidence-audit/
    # trigger JSON) that was newer than the genuine 045000Z/112-21 baseline.
    # It caused HANDOFF_STALE_LATEST_SESSION and blocked the heavywork gate.
    # It contains no prep_advance91 deliverable, no chain rebuild, and no
    # JSON outputs. It must never be latest, a template, or a copy-forward
    # source.
    "session_20261229T130807Z",
    # 2026-12-29T150000Z: quarantined prepare-only / script-only attempt
    # (8 generator .py files, no manifest/prereg/staging/evidence-audit/
    # trigger JSON) that was newer than the genuine 045000Z/112-21 baseline.
    # It caused HANDOFF_STALE_LATEST_SESSION:session_20261229T150000Z and
    # blocked the heavywork gate. It contains no prep_advance91 deliverable,
    # no chain rebuild, and no JSON outputs. It must never be latest, a
    # template, or a copy-forward source.
    # 2026-12-30T031437Z: quarantined broken non-green item-73 /
    # PREP-advance-92 partial. It had prep_advance91_chain_link_and_gate_
    # baseline_ratchet=true but all_checks_match=false with chain-link
    # regressions (prep_advance85/87/88/89/90 false) and binding mismatches
    # (prereg_binds_current_files, driver_check_matched,
    # driver_hardening_checks_present_and_true false). It is not a landing and
    # must never be latest, a template, or a copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261230T020200Z_broken_nongreen_...
"session_20261229T150000Z",
    "session_20261230T020200Z",
    "session_20261230T052000Z",
    # 2026-12-30T061500Z: quarantined broken non-green RERUN/duplicate of the
    # genuine item-72 / PREP-advance-91 baseline 161500Z/112-21. Its execute
    # driver is 112/112 all_checks_match=true and its trigger is identical to
    # 161500Z (same new tested deliverable prep_advance90), but it added no
    # prep_advance91 check, downloaded_verified=0, and its evidence audit is
    # non-green (all_checks_match=false; backfill.all_verified=false,
    # backfill_verified_vs_latest_prior=false, look3_scaffold_live_derived_and_
    # valid=false, prereg_chain=false, fee_sources_read=false,
    # frontier.daily_panel_complete=false, frontier.funding_monthly_complete=false,
    # holdout_opened=false, look3_scaffold.frozen_before_outcomes=false,
    # outcome_data_read=false). It is a zero-download non-advancing rerun, not
    # a landing, and it caused HANDOFF_STALE_LATEST_SESSION:session_20261230T061500Z
    # by being the newest directory. Moved to
    # handoff_archive/quarantined_session_20261230T061500Z_broken_rerun_zero_download_of_item72_not_item73_20261230T071738Z
    # at 2026-12-30T07:17:38Z. It must never be latest, a template, a baseline,
    # or a copy-forward source.
    "session_20261230T061500Z",
    # 2026-12-30T052000Z: quarantined broken non-green item-73 / PREP-advance-92 partial discovered during handoff refresh.
    # PREP-advance-92 partial. It had all_checks_match=false (execute_driver,
    # execute_adapted_audit_rehearsal, execute_look2_end_to_end_rehearsal all
    # false), missing trigger_check_20261230T040952Z.json, and driver
    # prep_advance91_chain_link_and_gate_baseline_ratchet=true yet baseline
    # never ratcheted (112→113 unlanded). It is not a landing and must never
    # be latest, a template, or a copy-forward source.
    "session_20261230T040952Z",
    # 2026-12-30T103500Z: quarantined broken non-green item-73 / PREP-advance-92
    # partial. It was the newest session and caused HANDOFF_STALE_LATEST_SESSION:session_20261230T103500Z
    # before quarantine. It had a full chain (backfill manifest, frontier recompute,
    # premium check, prereg, staging, evidence audit + alias, trigger) and claimed
    # prep_advance91_chain_link_and_gate_baseline_ratchet=true / 112→113, but
    # its execute-driver check was non-green (all_checks_match=false with
    # execute_adapted_audit_rehearsal_all_checks_match=false and
    # execute_look2_end_to_end_rehearsal_all_checks_match=false) and its evidence
    # audit was non-green (all_checks_match=false; driver_check_matched=false;
    # prereg_binds_current_files=false). It is NOT a landing and must never be
    # latest, a template, a baseline, or a copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261230T103500Z_broken_nongreen_20261230T112442Z
    # at 2026-12-30T11:24:42Z.
    "session_20261230T103500Z",
    # 2026-12-30T163000Z: quarantined broken non-green item-73 / PREP-advance-92
    # partial. It had execute-driver all_checks_match=false with
    # prep_advance85/87/88/89/90 and both execute rehearsals false, no
    # new_tested_deliverable/new_deliverable_checks_passed, no trigger_check
    # JSON and no evidence-audit JSON, and a campaign id
    # (FCLR-VOL-FWD-03-20261230T163000Z) that did not match the active
    # FCLR-VOL-FWD-02 campaign. It is not a landing, template, baseline, or
    # copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261230T163000Z_non_green_item73_partial_missing_evidence_audit_and_trigger_20261230T172912Z
    # at 2026-12-30T17:29:12Z.
    "session_20261230T163000Z",
    # 2026-12-30T164000Z: quarantined prepare-only / script-only session (8
    # generator .py files, no manifest/prereg/staging/evidence-audit/trigger
    # JSON and no green chain). It was the newest directory and caused
    # HANDOFF_STALE_LATEST_SESSION:session_20261230T164000Z, blocking the
    # heavywork gate. It contains no prep_advance91 deliverable and no JSON
    # outputs. It is not a landing, template, baseline, or copy-forward source.
    # Moved to
    # handoff_archive/quarantined_session_20261230T164000Z_prepare_only_script_only_no_outputs_20261230T172912Z
    # at 2026-12-30T17:29:12Z.
    "session_20261230T164000Z",
    # 2026-12-30T093500Z: quarantined prepare-only / script-only session (8
    # stage .py files, no manifest/prereg/staging/evidence-audit/trigger JSON,
    # no green chain). Not a landing, not a template, not a copy-forward
    # source; must never be latest.
    "session_20261230T093500Z",
    # 2026-12-30T123000Z: quarantined non-green item-73 / PREP-advance-92
    # partial (self-test / no-outcome design). It was the newest session and
    # caused HANDOFF_STALE_LATEST_SESSION:session_20261230T123000Z before
    # quarantine. Its execute-driver check was non-green (all_checks_match=false
    # with prep_advance85/87/88/89/90/91 and both execute rehearsals false,
    # prep_all_prior_advance_chain_links_bound=false,
    # prep_newest_chain_link_bound_in_driver_and_audit=false), had no trigger
    # JSON and no evidence-audit JSON, and its note said
    # SELF_TEST_NO_OUTCOMES / "no real prereg written by --self-test". It is
    # NOT a landing and must never be latest, a template, a baseline, or a
    # copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261230T123000Z_non_green_self_test_item73_partial_20261230T152330ZZ
    # at 2026-12-30T15:23:30Z.
    "session_20261230T123000Z",
    # 2026-12-30T173501Z: quarantined broken non-green item-73 / PREP-advance-92
    # partial discovered after the 17:30:16Z handoff refresh. Its execute-driver
    # check is non-green (all_checks_match=false with chain-link regressions
    # prep_advance85/87/88/89/90 false and both execute rehearsals false,
    # prep_prereg_phase_status_and_freeze_boundary_enforced=false,
    # prep_premium_binding_* and train_only_standardization_smearing_reproduces
    # false, target_windows_never_overlap_across_splits=false), it has no
    # prereg json/md, no evidence_audit json/md, and no trigger_check json on
    # disk, so it is an incomplete prepare-only attempt, not a landing. It was
    # the newest directory on disk and caused
    # HANDOFF_STALE_LATEST_SESSION:session_20261230T173501Z before quarantine.
    # Moved to handoff_archive/quarantined_session_20261230T173501Z_... at
    # 2026-12-30T17:40:55Z. It is NOT a landing, template, baseline, or
    # copy-forward source; must never be latest.
    "session_20261230T173501Z",
    # 2026-12-30T20:21:55Z: quarantined non-green item-74 / PREP-advance-93
    # partial (session_20261230T194000Z). It is newer than the genuine baseline
    # session_20261230T183000Z/113-21 (item 73 LANDED, driver 113/113 all true
    # incl. prep_advance91) but is itself non-green: execute-driver
    # all_checks_match=false with both execute rehearsals false, and it has no
    # evidence_audit_*.json and no trigger_check_*.json, so the chain is
    # incomplete. It does not demonstrate prep_advance92_chain_link_and_gate_
    # baseline_ratchet or the 113→114 ratchet. It is NOT a landing, template,
    # baseline, or copy-forward source; must never be latest.
    "session_20261230T194000Z",
    # 2026-12-30T21:35:00Z: quarantined prepare-only / script-only session
    # (session_20261230T204600Z) that was newer than the genuine baseline
    # session_20261230T183000Z/113-21 and blocked the gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261230T204600Z. It carried only
    # the 8 stage .py scripts with no evidence_audit_*.json, trigger_check_*.json,
    # or backfill manifest — an incomplete chain, not a landing. It is NOT a
    # template, baseline, or copy-forward source; must never be latest.
    "session_20261230T204600Z",
    # 2026-12-31T02:39:00Z: quarantined non-green item-74 / PREP-advance-93
    # attempt (session_20261231T013438Z). It was newer than the genuine
    # baseline session_20261230T183000Z/113-21 and blocked the gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T013438Z. Its evidence
    # audit is non-green (all_checks_match=false; driver_check_matched=false;
    # driver_hardening_checks_present_and_true=false) and its execute-driver
    # check is non-green (all_checks_match=false with the two execute
    # rehearsals false and prep_advance90/prep_advance91 false). It is NOT a
    # landing, template, baseline, or copy-forward source; must never be
    # latest. Moved to
    # handoff_archive/quarantined_session_20261231T013438Z_non_green_item74_missing_evidence_audit_and_trigger_20261231T023900Z
    # at 2026-12-31T02:39:00Z.
    "session_20261231T013438Z",
    # 2026-12-31T03:20:00Z: quarantined non-green item-74 / PREP-advance-93
    # attempt (session_20261231T025000Z). It was newer than the genuine
    # baseline session_20261230T183000Z/113-21 and blocked the gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T025000Z. Its evidence
    # audit is non-green (all_checks_match=false; driver_check_matched=null;
    # driver_hardening_checks_present_and_true=null) and its trigger_check
    # claims prep_verdict=PREP_ADVANCE93_COMPLETE_NO_OUTCOME_COMPUTED with
    # new_deliverable_checks_passed=true while the audit does not confirm the
    # claimed deliverable — inconsistent trigger vs audit. Moved to
    # handoff_archive/quarantined_session_20261231T025000Z_non_green_item74_all_checks_match_false_audit_non_green_20261231T032000Z
    # at 2026-12-31T03:20:00Z.
    "session_20261231T025000Z",
    # 2026-12-31T033000Z: quarantined non-green item-74 / PREP-advance-93
    # partial (all_checks_match=false; driver check false; staging check false;
    # frontier panel_and_funding_complete=false; premium n_cells_checked=380 != 425).
    # It was the newest on-disk session causing HANDOFF_STALE_LATEST_SESSION.
    # Moved to handoff_archive/quarantined_session_20261231T033000Z_non_green_item74_all_checks_match_false_stale_latest_20261231T042122Z
    # at 2026-12-31T04:21:22Z.
    "session_20261231T033000Z",
    # 2026-12-31T05:24:21Z: quarantined non-green item-74 / PREP-advance-93
    # attempt (session_20261231T043000Z). It was the newest on-disk session
    # and blocked the heavywork gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T043000Z. Its execute-driver
    # check is false (all_checks_match=false with execute_adapted_audit_
    # rehearsal_all_checks_match=false and
    # execute_look2_end_to_end_rehearsal_all_checks_match=false; 112/114 true
    # incl. prep_advance92) and its evidence audit is non-green
    # (all_checks_match=false; driver_check_matched=false;
    # driver_hardening_checks_present_and_true=false), while its trigger claims
    # prep_verdict=PREP_ADVANCE93_COMPLETE_NO_OUTCOME_COMPUTED with
    # new_deliverable_checks_passed=false. It is NOT a landing, template,
    # baseline, or copy-forward source; must never be latest or resumed. Moved
    # to handoff_archive/quarantined_session_20261231T043000Z_non_green_item74_execute_rehearsals_false_stale_latest_20261231T052421Z
    # at 2026-12-31T05:24:21Z.
    "session_20261231T043000Z",
    # 2026-12-31T07:29:27Z: quarantined non-green item-74 / PREP-advance-93
    # attempt (session_20261231T064500Z). It was the newest on-disk session
    # and blocked the heavywork gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T064500Z plus
    # VOL_FWD_CONTENT_INVALID:AUDIT_NOT_MATCHED,AUDIT_ALIAS_NOT_MATCHED.
    # Its execute-driver check is 112/114 true with the two EXECUTE hardening
    # rehearsals false; its evidence audit is non-green
    # (all_checks_match=false; driver_check_matched=false;
    # driver_hardening_checks_present_and_true=false), while its trigger claims
    # prep_advance92 with new_deliverable_checks_passed=true. The 91/92
    # bindings and the new check are structurally present, but the session is
    # NOT a landing and its trigger/audit are inconsistent. It must never be
    # latest, resumed, promoted, templated, or a copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261231T064500Z_non_green_item74_execute_rehearsals_false_stale_latest_20261231T072927Z
    # at 2026-12-31T07:29:27Z.
    "session_20261231T064500Z",
    # 2026-12-31T08:26:45Z: quarantined prepare-only / script-only session
    # (session_20261231T075500Z) that was the newest directory in
    # research_state/ and blocked the heavywork gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T075500Z. It carried only
    # the 8 stage .py files with no manifest/prereg/staging/evidence-audit/
    # trigger JSON and no green chain — an incomplete prepare-only attempt, not
    # a landing. It must never be latest, a template, a baseline, or a
    # copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261231T075500Z_prepare_only_script_only_no_outputs_20261231T082645Z
    # at 2026-12-31T08:26:45Z.
    "session_20261231T075500Z",
    # 2026-12-31T09:30:00Z: quarantined prepare-only / script-only session
    # (session_20261231T093000Z) that was the newest directory in
    # research_state/ and blocked the heavywork gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T093000Z. It carried only
    # the 8 stage .py scripts with no manifest/prereg/staging/evidence-audit/
    # trigger JSON and no green chain — an incomplete prepare-only attempt, not
    # a landing. It must never be latest, a template, a baseline, or a
    # copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261231T093000Z_prepare_only_script_only_no_outputs_20261231T093000Z
    # at 2026-12-31T09:30:00Z.
    "session_20261231T093000Z",
    # 2026-12-31T10:14:00Z: quarantined incomplete / prepare-only item-74 attempt
    # (session_20261231T101400Z). It was newer than the genuine baseline
    # session_20261230T183000Z/113-21 and blocked the heavywork gate with
    # HEAVY_SESSION_ARTIFACTS_MISSING / VOL_FWD_ARTIFACTS_MISSING /
    # VOL_FWD_TRIGGER_CHECK_MISSING / VOL_FWD_EVIDENCE_AUDIT_ALIAS_MISSING.
    # It carried backfill manifest, frontier recompute, premium check, prereg,
    # staging check, and execute driver .py files but NO trigger_check_*.json,
    # NO evidence_audit_*.json, NO fclr_volfwd_eval_*.json/.md, NO
    # fclr_volfwd_recompute_*.json, and NO fclr_volfwd_evidence_audit_*.json
    # — an incomplete chain, not a landing. Moved to
    # handoff_archive/quarantined_session_20261231T101400Z_incomplete_prepare_only_missing_trigger_evidence_eval_recompute_20261231T111304Z.
    # It must never be latest, a template, a baseline, or a copy-forward source.
    "session_20261231T101400Z",
    # 2026-12-31T12:24:22Z: quarantined incomplete/prepare-only item-74
    # attempt (session_20261231T111716Z). It was the newest directory and
    # caused HANDOFF_STALE_LATEST_SESSION:session_20261231T111716Z while it
    # was on disk; it was missing fclr_volfwd_eval_20261231T111716Z.json/.md
    # and fclr_volfwd_recompute_20261231T111716Z.json, and its frontier/
    # premium checks reported an incomplete panel. It is NOT a landing, NOT
    # green, NOT a template, and must never be latest or a copy-forward
    # source. Moved to
    # handoff_archive/quarantined_session_20261231T111716Z_incomplete_prepare_only_20261231T122422Z
    # at 2026-12-31T12:24:22Z.
    "session_20261231T111716Z",
    # 2026-12-31T13:40:00Z: quarantined incomplete / remainder-only-probe
    # item-74 attempt (session_20261231T134000Z). It was the newest directory
    # in research_state/ and blocked the heavywork gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T134000Z and
    # VOL_FWD_CONTENT_INVALID:PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE,
    # PREP_OUTCOME_ARTIFACT_PRESENT:fclr_volfwd_eval_. Its backfill manifest
    # reported downloaded_verified=0 (remainder-only HEAD probe, expected
    # 1310 files) and it carried NO trigger_check_*.json, NO
    # fclr_volfwd_evidence_audit_*.json/.md, NO fclr_volfwd_eval_*.json/.md,
    # and NO fclr_volfwd_recompute_*.json — only staged .py placeholders plus
    # manifest/frontier/premium/prereg/staging JSON. Its execute driver check
    # was all_checks_match=false. An incomplete non-green probe, not a landing.
    # Moved to
    # handoff_archive/quarantined_session_20261231T134000Z_incomplete_remainder_only_probe_zero_download_no_trigger_or_evidence_json_20261231T142037Z
    # at 2026-12-31T14:20:37Z.
    # It must never be latest, a template, a baseline, or a copy-forward source.
    "session_20261231T134000Z",
    # 2026-12-31T14:30:00Z: quarantined incomplete / remainder-only-probe
    # item-74 attempt (session_20261231T143000Z). It was the newest directory
    # in research_state/ and blocked the heavywork gate as a stale latest
    # session missing trigger_check_*.json, evidence_audit_*.json/.md,
    # fclr_volfwd_eval_*.json/.md, fclr_volfwd_recompute_*.json,
    # fclr_volfwd_evidence_audit_*.json/.md — only staged .py placeholders plus
    # manifest/frontier/premium/prereg/staging JSON. Its execute driver check
    # was all_checks_match=false. An incomplete non-green probe, not a landing.
    # Moved to
    # handoff_archive/quarantined_session_20261231T143000Z_incomplete_remainder_only_probe_missing_eval_evidence_recompute_json_20261231T165300Z
    # at 2026-12-31T16:53:00Z.
    # It must never be latest, a template, a baseline, or a copy-forward source.
    "session_20261231T143000Z",
    # 2026-12-31T18:03:00Z: quarantined non-green item-74 / PREP-advance-93
    # attempt (session_20261231T165300Z). It was the newest directory in
    # research_state/ and blocked the heavywork gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T165300Z and
    # VOL_FWD_CONTENT_INVALID:DRIVER_CHECK_NOT_MATCHED,
    # PREP_BASELINE_CHECKS_MISSING. Its execute-driver check was
    # all_checks_match=false (23 false checks incl. prep_advance44-60 and
    # prep_advance85/87/88/89/90 plus both execute rehearsals), its staging
    # check was non-green (9 false look3 execute preflight/staging boundary
    # checks), its evidence audit was non-green (all_checks_match=false;
    # driver_check_matched=false; driver_hardening_checks_present_and_true=
    # false; staging_check_matched=false;
    # staging_deliverable_present_and_true=false), and it carried no
    # prep_advance92 deliverable or 113->114 ratchet. It is NOT a landing,
    # template, baseline, or copy-forward source; must never be latest.
    # Moved to
    # handoff_archive/quarantined_session_20261231T165300Z_non_green_item74_staging_and_driver_checks_false_stale_latest_20261231T180300Z
    # at 2026-12-31T18:03:00Z.
    "session_20261231T165300Z",
    # 2026-12-31T20:55:00Z: quarantined prepare-only / script-only session
    # (session_20261231T201041Z) that appeared after the 19:59:30Z handoff
    # refresh and blocked the heavywork gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T201041Z. It carried only
    # the 8 stage .py files with no manifest/prereg/staging/evidence-audit/
    # trigger JSON and no green chain — an incomplete prepare-only attempt, not
    # a landing. It must never be latest, a template, a baseline, or a
    # copy-forward source. Moved to
    # handoff_archive/quarantined_session_20261231T201041Z_prepare_only_script_only_no_outputs_20261231T205500Z
    # at 2026-12-31T20:55:00Z.
    "session_20261231T201041Z",
    # 2026-12-31T22:57:44Z: quarantined non-green item-74 / PREP-advance-93
    # attempt (session_20261231T225744Z). It was newer than the genuine
    # baseline session_20261230T183000Z/113-21 and blocked the gate with
    # HANDOFF_STALE_LATEST_SESSION:session_20261231T225744Z. It is a PREP
    # session (phase PREP, frozen_before_outcomes) whose execute-driver check
    # is all_checks_match=false with both execute rehearsals false, and it
    # carries NO trigger_check_*.json — an incomplete chain, not a landing.
    # Its prereg notes say "preliminary PREP prereg for item 74 /
    # PREP-advance-93" but it demonstrates no prep_advance92 deliverable and
    # no 113→114 ratchet. It is NOT a landing, template, baseline, or
    # copy-forward source; must never be latest. Moved to
    # handoff_archive/quarantined_session_20261231T225744Z_non_green_item74_prep_no_trigger_check_incomplete_20261231T235615Z
    # at 2026-12-31T23:56:15Z.
    "session_20261231T225744Z",
    # 2027-01-01T031200Z: quarantined prepare-only / incomplete attempt
    # (backfill + frontier + premium + preliminary PREP prereg + staging +
    # driver self-test JSON, but NO evidence audit and NO trigger, so no
    # PREP-advance deliverable and no full coherent chain). It was the newest
    # directory and caused HANDOFF_STALE_LATEST_SESSION:session_20270101T031200Z
    # while the genuine 021500Z/115-21 was latest. It must never be latest,
    # a template, or a copy-forward source. Moved to
    # handoff_archive/session_20270101T031200Z_prepare_only_quarantined_20270101T040212Z.
    "session_20270101T031200Z",
    # 2027-01-01T044500Z: quarantined prepare-only / script-only attempt
    # (8 generator .py files, no manifest/prereg/staging/evidence-audit/
    # trigger JSON) that was superseded by the genuine green
    # 045000Z/117-21 item-77 session. It must never be latest, a template,
    # or a copy-forward source. Moved to
    # handoff_archive/session_20270101T044500Z_prepare_only_script_only_no_outputs_quarantined_20270101T054000Z
    # at 2027-01-01T05:40:00Z.
    "session_20270101T044500Z",
    # 2027-01-01T065200Z: quarantined prepare-only / script-only attempt
    # (8 generator .py files, no manifest/prereg/staging/evidence-audit/
    # trigger JSON, no JSON outputs) that never advanced the PREP chain. It
    # is older than the genuine green 075000Z/118-21 item-78 session but was
    # still a live non-green directory and an avoidable inefficiency/confusion
    # for the next agent. It must never be latest, a template, or a
    # copy-forward source. Moved to
    # handoff_archive/quarantined_session_20270101T065200Z_prepare_only_script_only_no_outputs_quarantined_20270101T080000Z
    # at 2027-01-01T08:00:00Z.
    "session_20270101T065200Z",
    # 2027-01-01T090000Z: quarantined prepare-only / script-only attempt
    # (8 generator .py files, no manifest/prereg/staging/evidence-audit/
    # trigger JSON, no outputs) that never advanced the PREP chain. It wrote a
    # fail-closed EXECUTE driver before the 2027-01-08T00:00:00Z EXECUTE gate.
    # It was the newest live directory and caused
    # HANDOFF_STALE_LATEST_SESSION:session_20270101T090000Z, blocking the
    # genuine green 075000Z/118-21 item-78 session from being named heavy.
    # It must never be latest, a template, or a copy-forward source. Moved to
    # handoff_archive/session_20270101T090000Z_prepare_only_script_only_no_outputs_quarantined_20270101T094100Z
    # at 2027-01-01T09:41:00Z.
    "session_20270101T090000Z",
    # 2027-01-01T120200Z: quarantined non-green item-80 / PREP-advance-99 probe
    # (backfill remainder probe + frontier + premium + staging + execute driver
    # + a PREP prereg frozen with prior 97, but NO evidence audit, NO trigger,
    # NO 98 driver block, NO 119->120 ratchet, and non-green execute/staging
    # checks). It was the newest directory and caused
    # HANDOFF_STALE_LATEST_SESSION:session_20270101T120200Z, blocking the genuine
    # green 100500Z/119-21 item-79 session from being named heavy. It must
    # never be latest, a template, or a copy-forward source. Moved to
    # handoff_archive/quarantined_session_20270101T120200Z_non_green_item80_prep_advance99_probe_missing_evidence_audit_and_trigger_20270101T125300Z
    # at 2027-01-01T12:53:00Z.
    "session_20270101T120200Z",
    # 2027-01-01T151000Z: quarantined non-green item-80 / PREP-advance-99 probe
    # (execute driver all_checks_match=false, staging false). Not a template
    # or copy-forward source. Quarantined 2027-01-01T15:12:04Z.
    # 2027-01-01T191000Z: quarantined prepare-only / script-only probe with
    # zero outputs (8 .py, 0 .json, no PREP prereg/evidence audit/trigger and
    # no computed 99 block or 120->121 ratchet). It was the newest directory
    # and caused HANDOFF_STALE_LATEST_SESSION:session_20270101T191000Z,
    # blocking the genuine green 160500Z/120-21 item-80 session from being
    # named heavy. Quarantined 2027-01-01T19:41:00Z at
    # handoff_archive/quarantined_session_20270101T191000Z_prepare_only_script_only_no_outputs_quarantined_20270101T194100Z
    # with NOTE.md. It must never be latest, a template, a baseline, or a
    # copy-forward source.
    "session_20270101T191000Z",
    # 2027-01-01T204900Z: quarantined prepare-only / script-only probe with
    # zero outputs (8 .py, 0 .json, no PREP prereg/evidence audit/trigger and
    # no computed 99 block or 120->121 ratchet). It was the newest directory
    # and caused HANDOFF_STALE_LATEST_SESSION:session_20270101T204900Z,
    # blocking the genuine green 160500Z/120-21 item-80 session from being
    # named heavy. Quarantined 2027-01-01T21:40:00Z at
    # handoff_archive/quarantined_session_20270101T204900Z_prepare_only_script_only_no_outputs_quarantined_20270101T214000Z
    # with NOTE.md. It must never be latest, a template, a baseline, or a
    # copy-forward source.
    "session_20270101T204900Z",
    # 2027-01-01T231500Z: quarantined prepare-only / script-only probe with
    # zero outputs (8 .py, 0 .json). Blocking genuine green 160500Z/120-21.
    "session_20270101T231500Z",
    # 2027-01-01T235500Z: quarantined prepare-only / script-only probe with
    # zero outputs (8 .py, 0 .json). It was the newest directory and caused
    # HANDOFF_STALE_LATEST_SESSION:session_20270101T235500Z, blocking the
    # genuine green 234210Z/121-21 item-81 session from being named heavy.
    # Quarantined 2027-01-01T23:53:00Z at
    # handoff_archive/quarantined_session_20270101T235500Z_prepare_only_script_only_no_outputs_quarantined_20270101T235300Z
    # with NOTE.md. It must never be latest, a template, a baseline, or a
    # copy-forward source.
    "session_20270101T235500Z",
    # 2027-01-02T004500Z: quarantined 2027-01-02T00:43:00Z non-green item-82 /
    # PREP-advance-101 attempt. Its PREP prereg was preliminary (sha
    # 827b8593e8d248d12678d9d25f329cf79a5657a2191d2c70f146387e3ccf0286) and
    # its staging was 21/21, but it had no evidence-audit JSON/MD and no
    # trigger JSON/MD. Its execute-driver self-test (00:39:35Z) had
    # all_checks_match=false with prep_advance100_...=false,
    # prep_advance99_...=false, execute_adapted_audit_rehearsal_...=false, and
    # execute_look2_end_to_end_rehearsal_...=false; the copied driver held only
    # a placeholder 100 assignment, so there was no real computed 100 block and
    # no 121->122 baseline ratchet. It was the newest directory and caused
    # HANDOFF_STALE_LATEST_SESSION:session_20270102T004500Z, blocking the
    # genuine green 234210Z/121-21 item-81 session from being named heavy.
    # It is not a landing, template, baseline, or copy-forward source. Quarantined
    # at handoff_archive/quarantined_session_20270102T004500Z_item82_prep_attempt_nongreen_100_false_no_audit_or_trigger_quarantined_20270102T004300Z
    # with NOTE.md. It must never be latest, a template, a baseline, or a
    # copy-forward source.
    "session_20270102T004500Z",
    # 2027-01-02T090000Z: quarantined prepare-only / script-only copy-forward
    # from the genuine 234210Z/121-21 template (8 stage .py files, renamed to
    # the new stamp, no manifest/prereg/staging/evidence-audit/trigger JSON and
    # no computed 100 block or 121->122 ratchet). It was created by a dry-run
    # mistake (missing --dry-run) and was the newest live directory, causing
    # HANDOFF_STALE_LATEST_SESSION:session_20270102T090000Z. Quarantined
    # 2027-01-02T08:42:00Z at
    # handoff_archive/quarantined_session_20270102T090000Z_prepare_only_no_outputs_quarantined_20270102T084100Z
    # with NOTE.md. It is not a landing, template, baseline, or copy-forward
    # source and must never be latest or selected by any id pattern.
    "session_20270102T090000Z",
})
# Baseline-exemption expiry (bottleneck removal, 2026-12-14): the baseline
# session's own exemption from anti-churn was unbounded, so while it remained
# the latest session every pre-EXECUTE session could pass by refreshing the
# handoff prose alone (the WAIT/verify-and-stop loop in the 2026-12-14
# handoff). The exemption is now TIME-BOXED by a
# VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_<UTC> marker in the handoff: once the
# effective UTC passes it, anti-churn applies to the baseline session too,
# so a still-baseline latest session fails closed
# (PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE) until a real PREP-advance session
# lands evidenced downloads or a new source-backed deliverable. The
# announcing refresh (effective UTC <= expiry) and marker-less legacy
# handoffs keep the previous exemption, so this cannot deadlock them.
# CURRENT GENUINE LATEST 2027-01-01T045000Z/117-21 (item 77 /
# PREP-advance-96): driver-kind item 77 landed (driver 116-21 -> 117-21,
# all_checks_match=true, audit 20/20, trigger fired with
# prep_advance95_chain_link_and_gate_baseline_ratchet). The anti-churn
# synthetic baseline used by the gate/tests remains
# session_20261229T161500Z/112-21 so copy-forward and stale-baseline cases
# still fail closed. Item 78 / PREP-advance-97 will add prep_advance96 and
# ratchet this set 117->118.
#
# QUARANTINED NON-GREEN ATTEMPTS (never baselines, templates, or
# copy-forward sources): session_20261227T220000Z/111-21 and
# session_20261228T001000Z/112 are SELF_TEST_NO_OUTCOMES copies with
# all_checks_match=false and prep_advance89 only as a hardcoded JSON true/false
# entry. They were mistakenly promoted to the baseline by commit
# ac7c3ac76 after quarantine; that promotion is reverted here. Also quarantined:
# 03:15Z, 08:15Z, 095849Z, 165910Z, and 18:30Z. Also quarantined
# 2026-12-29T070948Z (non-green item-72 attempt; see the id entry above
# and handoff_archive/..._070948Z_.../NOTE.md). The gate rejects any latest
# session id in VOL_FWD_QUARANTINED_SESSION_IDS with PREP_SESSION_QUARANTINED.
# Do NOT restore 220000Z/111-21; item 71 was genuinely landed at
# session_20261229T045000Z/111-21 with prep_advance89.
# Separately, commit 197f84822 falsely promoted the quarantined
# session_20261228T133811Z copy-forward to a genuine 111-21 baseline and
# added prep_advance89 to VOL_FWD_BASELINE_DRIVER_CHECKS. That promotion is
# reverted: 133811Z remains quarantined and gate-rejecting, and the genuine
# baseline is 045000Z/111-21 (item 71 landed 2026-12-29), not 133811Z.
# Any gate/test that asserts 133811Z/111-21 is genuine is stale and must be corrected.
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_RE = re.compile(
    r"VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)"
)
VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset({
    "backfill_corrupt_zip_quarantines_and_resume_idempotent",
    "cli_build_prereg_execute_chain",
    "cli_build_prereg_execute_refuses_incomplete_clean",
    "cli_frontier_funding_monthly_landing_flips_readiness",
    "cli_preflight_complete_exit0",
    "cli_preflight_refuses_before_execute_gate_date",
    "cli_repair_flagged_restores_execute_ready",
    "cli_stage_eval_pins_match_prereg_bindings",
    "cli_stage_eval_wrong_prereg_sha_refuses_unchanged",
    "cli_stage_recompute_pins_match_recompute_pins",
    "cli_staged_eval_passes_prereg_and_binding_asserts",
    "cli_staged_recompute_runs_all_checks_match_complete_panel",
    "deps_preflight_reports_honestly",
    "execute_adapted_audit_rehearsal_all_checks_match",
    "execute_happy_path_design_identical",
    "execute_happy_path_flags",
    "execute_refuses_flagged_premium",
    "execute_refuses_incomplete_frontier",
    "execute_refuses_partial_premium_290",
    "funding_readiness_both_complete_passes",
    "funding_readiness_daily_complete_funding_missing",
    "funding_readiness_funding_complete_daily_missing",
    "look3_scaffold_alpha3_and_windows",
    "look3_scaffold_core_design_identical",
    "look3_scaffold_not_frozen",
    "look3_scaffold_prereg_frozen_pre_outcomes",
    "look3_scaffold_rejects_frozen_flag",
    "look3_scaffold_rejects_overlap_or_design_drift",
    "look3_scaffold_rejects_wrong_alpha",
    "look3_scaffold_template_bound",
    "look3_scaffold_validates",
    "premium_repair_plan_binds_sha_and_url",
    "premium_repair_quarantines_and_replaces_clean",
    "premium_repair_refuses_sha_drift",
    "premium_repair_refuses_still_corrupt_replacement",
    "prep_allows_expected_incomplete_panel",
    "prep_refuses_flagged_premium",
    "recompute_pins_match_hashlib",
    "recompute_pins_refuse_before_eval",
    "template_is_latest_prior_prereg",
    "arm_a_panel_report_sha_match",
    "liq_xsec_panel_report_sha_match",
    "campaign_gate_remaining_bindings_live_verified",
    "vol_forward_panel_report_sha_match",
    # Ratcheted 2026-12-17 (PREP-advance-26, session_20261217T181607Z):
    # these 12 checks landed in advance-26 (driver 44 -> 56). They are
    # now baseline so advance-27 cannot copy-forward advance-26's full
    # 56-check set as a "new deliverable"; advance-27 needs a check
    # beyond these 56 or evidenced downloads.
    "delisted_symbol_identity_preserved",
    "duplicate_out_of_order_keys_detected",
    "embargo_exact_7d_enforced",
    "execute_look2_end_to_end_rehearsal_all_checks_match",
    "fit_sealed_forbidden_for_headline",
    "funding_missing_not_zero_filled",
    "fwd_row_perturbation_does_not_change_past_forecasts",
    "interrupted_grid_resumes_exact_terminal_keys",
    "look3_execute_end_to_end_rehearsal_all_checks_match",
    "mark_index_alignment_tolerance_enforced",
    "target_windows_never_overlap_across_splits",
    "train_only_standardization_smearing_reproduces",
    # Ratcheted 2026-12-18 (PREP-advance-28, session_20261218T055600Z):
    # this 1 check landed in advance-28 (driver 56 -> 57). It is now
    # baseline so advance-29 cannot copy-forward advance-28's full 57/13
    # set as a "new deliverable"; advance-29 needs a check beyond these
    # 57 or evidenced downloads.
    "look3_execute_preflight_boundary_all_checks_match",
    # Ratcheted 2026-12-19 (PREP-advance-37, session_20261219T051911Z):
    # driver-kind item 18 landed (driver 57 -> 58). It is now baseline so
    # advance-38 cannot copy-forward item 18 as a fake "new deliverable";
    # advance-38 needs a check beyond these 58/21 or evidenced downloads.
    "look3_execute_driver_premium_sha_binding_refuses_at_gate",
    # Ratcheted 2026-12-19 (PREP-advance-38, session_20261219T115933Z):
    # driver-kind item 19 landed (driver 58 -> 59). It is now baseline so
    # advance-39 cannot copy-forward item 19 as a fake "new deliverable";
    # advance-39 needs a genuinely new driver-kind check beyond these 59/21
    # or evidenced downloads.
    "look3_execute_driver_frontier_sha_binding_refuses_at_gate",
    # Ratcheted 2026-12-19 (PREP-advance-39, session_20261219T150100Z):
    # driver-kind item 20 landed (driver 59 -> 60). It is now baseline so
    # advance-40 cannot copy-forward item 20 as a fake "new deliverable";
    # advance-40 needs a genuinely new driver-kind check beyond these 60/21
    # or evidenced downloads.
    "look3_execute_driver_every_prior_prep_chain_link_bound",
    # Ratcheted 2026-12-19 (PREP-advance-40, session_20261219T161500Z):
    # driver-kind item 21 landed (driver 60 -> 61). It is now baseline so
    # advance-41 cannot copy-forward item 21 as a fake "new deliverable";
    # advance-41 needs a genuinely new driver-kind check beyond these 61/21
    # or evidenced downloads.
    "prep_newest_chain_link_bound_in_driver_and_audit",
    # Ratcheted 2026-12-19 (PREP-advance-41, session_20261219T175500Z):
    # driver-kind item 22 landed (driver 61 -> 62). It is now baseline so
    # advance-42 cannot copy-forward item 22 as a fake "new deliverable";
    # advance-42 needs a genuinely new driver-kind check beyond these 62/21
    # or evidenced downloads.
    "prep_prereg_phase_status_and_freeze_boundary_enforced",
    # Ratcheted 2026-12-19 (PREP-advance-42, session_20261219T195714Z):
    # driver-kind item 23 landed (driver 62 -> 63). This is the final
    # pre-gate ratchet: the baseline is now 195714Z/63-21, so advance-43
    # (item 24, pre-gate) cannot copy-forward the item-22/23 set as a fake
    # "new deliverable"; it must add a genuinely new driver-kind check
    # beyond these 63/21 or record-evidenced downloads.
    "prep_premium_binding_425_zero_flagged_and_pinned",
    # Ratcheted 2026-12-19 (PREP-advance-43, session_20261219T225500Z):
    # driver-kind item 24 landed (driver 63 -> 64). The baseline is now
    # 225500Z/64-21, so advance-44 (item 25, pre-gate) cannot copy-forward
    # the item-23/24 set as a fake "new deliverable"; it must add a
    # genuinely new driver-kind check beyond these 64/21 or
    # record-evidenced downloads.
    "prep_premium_binding_425_also_pins_backfill_and_frontier",
    # Ratcheted 2026-12-20 (PREP-advance-44, session_20261220T003706Z):
    # driver-kind item 25 landed (driver 64 -> 65). The baseline is now
    # 003706Z/65-21, so advance-45 (item 26, pre-gate) cannot copy-forward
    # the item-24/25 set as a fake "new deliverable"; it must add a
    # genuinely new driver-kind check beyond these 65/21 or
    # record-evidenced downloads.
    "prep_all_prior_advance_chain_links_bound",
    # Ratcheted 2026-12-20 (PREP-advance-45, session_20261220T015500Z):
    # driver-kind item 26 landed (driver 65 -> 66). The baseline is now
    # 015500Z/66-21, so advance-46 (item 27, pre-gate) cannot copy-forward
    # the item-25/26 set as a fake "new deliverable"; it must add a
    # genuinely new driver-kind check beyond these 66/21 or
    # record-evidenced downloads. Item 26 deliverable:
    # prep_advance44_chain_link_and_gate_baseline_ratchet (Verifies the advance-44 chain
    # link (session_20261220T003706Z to prior_prep_advance_44_prereg_sha256) is present in
    # the driver _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent either as the prior
    # session with this check absent or as this session with the check ratcheted in;
    # stale/dropped variants refuse.)
    "prep_advance44_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-20 (PREP-advance-47, session_20261220T123000Z):
    # driver-kind item 28 landed (driver 67 -> 68). The baseline is now
    # 123000Z/68-21, so advance-48 (item 29, pre-gate) cannot copy-forward
    # the item-27/28 set as a fake "new deliverable"; it must add a
    # genuinely new driver-kind check beyond these 68/21 or
    # record-evidenced downloads. Item 28 deliverable:
    # prep_advance46_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-46 chain link (session_20261220T110000Z to
    # prior_prep_advance_46_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP
    # prereg bindings, and that the gate-script anti-churn baseline is
    # coherent either as this session with this check ratcheted in or as the
    # prior session with this check absent; stale/dropped variants refuse.)
    "prep_advance46_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-20 (PREP-advance-46, session_20261220T110000Z):
    # driver-kind item 27 landed (driver 66 -> 67). The baseline is now
    # 110000Z/67-21, so advance-47 (item 28, pre-gate) cannot copy-forward
    # the item-26/27 set as a fake "new deliverable"; it must add a
    # genuinely new driver-kind check beyond these 67/21 or
    # record-evidenced downloads. Item 27 deliverable:
    # prep_advance45_chain_link_and_gate_baseline_ratchet (Verifies the advance-45 chain
    # link (session_20261220T015500Z to prior_prep_advance_45_prereg_sha256) is present in
    # the driver _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent either as the prior
    # session with this check absent or as this session with the check ratcheted in;
    # stale/dropped variants refuse.)
    "prep_advance45_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-20 (PREP-advance-48, session_20261220T133315Z):
    # driver-kind item 29 landed (driver 68 -> 69). The baseline is now
    # 133315Z/69-21, so item 30 cannot copy-forward the item-28/29 set as a
    # fake "new deliverable"; it must add a genuinely new driver-kind check
    # beyond these 69/21 or evidenced downloads.
    "prep_advance47_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-20 (PREP-advance-49/item 30, session_20261220T153000Z):
    # driver-kind item 30 landed (driver 69 -> 70). The baseline is now
    # 153000Z/70-21, so item 31 cannot copy-forward the item-29/30 set as a
    # fake "new deliverable"; it must add a genuinely new driver-kind check
    # beyond these 70/21 or evidenced downloads. Item 30 deliverable:
    # prep_advance48_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-48 chain link (session_20261220T133315Z to
    # prior_prep_advance_48_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent
    # either as the prior session with this check absent or as a later session
    # with this check ratcheted in; stale/dropped variants refuse.)
    "prep_advance48_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-20 (PREP-advance-50/item 31, session_20261220T192000Z):
    # driver-kind item 31 landed (driver 70 -> 71). The baseline is now
    # 192000Z/71-21, so item 32 cannot copy-forward the item-30/31 set as a
    # fake "new deliverable"; it must add a genuinely new driver-kind check
    # beyond these 71/21 or evidenced downloads. Item 31 deliverable:
    # prep_advance49_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-49 chain link (session_20261220T153000Z to
    # prior_prep_advance_49_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent
    # either as the prior session with this check absent or as a later session
    # with this check ratcheted in; stale/dropped variants refuse.)
    "prep_advance49_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-20 (PREP-advance-51/item 32, session_20261220T211421Z):
    # driver-kind item 32 landed (driver 71 -> 72). The baseline is now
    # 211421Z/72-21, so item 33 cannot copy-forward the item-31/32 set as a
    # fake "new deliverable"; it must add a genuinely new driver-kind check
    # beyond these 72/21 or evidenced downloads. Item 32 deliverable:
    # prep_advance50_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-50 chain link (session_20261220T192000Z to
    # prior_prep_advance_50_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent
    # either as the prior session with this check absent or as this session
    # with it ratcheted in; stale/dropped variants refuse.)
    "prep_advance50_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-21 (PREP-advance-52/item 33, session_20261221T011557Z):
    # driver-kind item 33 landed (driver 72 -> 73). The baseline is now
    # 011557Z/73-21, so item 34 cannot copy-forward the item-32/33 set as a
    # fake "new deliverable"; it must add a genuinely new driver-kind check
    # beyond these 73/21 or evidenced downloads. Item 33 deliverable:
    # prep_advance51_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-51 chain link (session_20261220T211421Z to
    # prior_prep_advance_51_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent
    # either as the prior session with this check absent or as this session
    # with it ratcheted in; stale/dropped variants refuse.)
    "prep_advance51_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-22 (PREP-advance-53/item 34, session_20261221T220010Z):
    # driver-kind item 34 landed (driver 73 -> 74). The baseline is now
    # 220010Z/74-21, so item 35 cannot copy-forward the item-32/33/34 set as a
    # fake "new deliverable"; it must add a genuinely new driver-kind check
    # beyond these 74/21 or evidenced downloads. Item 34 deliverable:
    # prep_premium_425_330_present_95_missing_dec_tail_consistent (Verifies the
    # item-34 premium check records the 330/95/425 cell identity, zero flags,
    # and binds the current premium/frontier shas without computing any
    # 2026-12/2027-01 outcome.)
    "prep_premium_425_330_present_95_missing_dec_tail_consistent",
    # Ratcheted 2026-12-22 (PREP-advance-54/item 35, session_20261222T045857Z):
    # driver-kind item 35 landed (driver 74 -> 75). The baseline is now
    # 045857Z/75-21, so item 36 cannot copy-forward the item-33/34/35 set as a
    # fake "new deliverable"; it must add a genuinely new driver/staging check
    # beyond these 75/21 or evidenced downloads. Item 35 deliverable:
    # prep_advance53_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-53 chain link (session_20261221T220010Z to
    # prior_prep_advance_53_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent
    # either as the prior session with this check absent or as this session
    # with it ratcheted in; stale/dropped variants refuse.)
    "prep_advance53_chain_link_and_gate_baseline_ratchet",
    # QUARANTINED 2026-12-22T04:53:00Z: the PREP-advance-54/item 35 attempt in
    # session_20261222T041538Z was NON-GREEN (its driver check had 3 circular
    # e2e rehearsal checks false and its PREP prereg bound a stale driver-check
    # sha), so it was moved to
    # handoff_archive/session_20261222T041538Z_incomplete_item35_not_green_quarantined_20261222T045300Z
    # and is NOT a template or baseline. The gate baseline was ratcheted to
    # 045857Z/75-21 once item 35 landed green; the next item 36 must add a
    # genuinely new driver/staging check beyond this set (or evidenced
    # downloads) and must not ratchet on the quarantined 041538Z set.
    # Ratcheted 2026-12-22 (PREP-advance-55 / item 36, session_20261222T110300Z):
    # driver-kind item 36 landed (driver 75 -> 76). The baseline is now
    # 110300Z/76-21, so item 37 cannot copy-forward the item-34/35/36 set
    # as a fake "new deliverable"; it must add a genuinely new driver/staging
    # check beyond these 76/21 or evidenced downloads. Item 36 deliverable:
    # prep_advance54_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-54 chain link (session_20261222T045857Z to
    # prior_prep_advance_54_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent either
    # as the prior session with this check absent or as this session with it
    # ratcheted in; stale/dropped variants refuse.)
    "prep_advance54_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-22 (PREP-advance-56 / item 37, session_20261222T195641Z):
    # driver-kind item 37 landed (driver 76 -> 77). The baseline is now
    # 195641Z/77-21, so item 38 cannot copy-forward the item-35/36/37 set
    # as a fake "new deliverable"; it must add a genuinely new driver/staging
    # check beyond these 77/21 or evidenced downloads. Item 37 deliverable:
    # prep_advance55_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-55 chain link (session_20261222T110300Z to
    # prior_prep_advance_55_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent either
    # as the prior session with this check absent or as this session with it
    # ratcheted in; stale/dropped variants refuse.)
    "prep_advance55_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-22 (PREP-advance-57 / item 38, session_20261222T234218Z):
    # driver-kind item 38 landed (driver 77 -> 78). The baseline is now
    # 234218Z/78-21, so item 39 cannot copy-forward the item-36/37/38 set as a
    # fake "new deliverable"; it must add a genuinely new driver/staging check
    # beyond these 78/21 or evidenced downloads. Item 38 deliverable:
    # prep_advance56_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-56 chain link (session_20261222T195641Z to
    # prior_prep_advance_56_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent either
    # as the prior session with this check absent or as this session with it
    # ratcheted in; stale/dropped variants refuse.)
    "prep_advance56_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-23 (PREP-advance-58 / item 39, session_20261223T014528Z):
    # driver-kind item 39 landed (driver 78 -> 79). The baseline is now
    # 014528Z/79-21, so item 40 cannot copy-forward the item-37/38/39 set as a
    # fake "new deliverable"; it must add a genuinely new driver/staging check
    # beyond these 79/21 or evidenced downloads. Item 39 deliverable:
    # prep_advance57_chain_link_and_gate_baseline_ratchet (Verifies the
    # advance-57 chain link (session_20261222T234218Z to
    # prior_prep_advance_57_prereg_sha256) is present in the driver
    # _advance_keys, bound in the audit EXPECTED_CHAIN and the new PREP prereg
    # bindings, and that the gate-script anti-churn baseline is coherent either
    # as the prior session with this check absent or as this session with it
    # ratcheted in; stale/dropped variants refuse.)
    "prep_advance57_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-23T06:35Z (PREP-advance-60 / item 41, session_20261223T063500Z):
    # driver-kind item 41 landed (driver 81-21). Its deliverable is
    # prep_advance59_chain_link_and_gate_baseline_ratchet. The baseline is now
    # 063500Z/81-21, so item 42 cannot copy-forward the item-38/39/40/41 set as a
    # fake "new deliverable"; it must add a genuinely new driver/staging check
    # beyond these 81/21 or evidenced downloads.
    "prep_advance58_chain_link_and_gate_baseline_ratchet",
    "prep_advance59_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-23T10:35Z (PREP-advance-61 / item 42,
    # session_20261223T093532Z): driver-kind item 42 landed (driver 82-21).
    # Its deliverable is
    # prep_advance60_chain_link_and_gate_baseline_ratchet. The baseline is now
    # 093532Z/82-21, so item 43 cannot copy-forward the item-42 set; the
    # 063500Z/81-21 set lacks this check and fails copy-forward by design.
    "prep_advance60_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-23T12:21Z (PREP-advance-62 / item 43,
    # session_20261223T112635Z): driver-kind item 43 landed (driver 83-21).
    # Its deliverable is
    # prep_advance61_chain_link_and_gate_baseline_ratchet. The baseline is now
    # 112635Z/83-21, so item 44 cannot copy-forward the item-43 set; the
    # 093532Z/82-21 set lacks this check and fails copy-forward by design.
    # (The baseline SESSION was moved to 112635Z in 1b033344d without this
    # membership; this entry closes the copy-forward hole.)
    "prep_advance61_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-23T12:30Z (PREP-advance-63 / item 44,
    # session_20261223T123000Z): driver-kind item 44 landed (driver 84-21).
    # Its deliverable is
    # prep_advance62_chain_link_and_gate_baseline_ratchet. The baseline is
    # now 123000Z/84-21, so item 45 cannot copy-forward the item-44 set;
    # the 112635Z/83-21 set lacks this check and fails copy-forward by
    # design.
    "prep_advance62_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-24T01:06Z (PREP-advance-64 / item 45,
    # session_20261224T010648Z): driver-kind item 45 landed (driver 85-21).
    # Its deliverable is
    # prep_advance63_chain_link_and_gate_baseline_ratchet. The baseline is
    # now 010648Z/85-21, so item 46 cannot copy-forward the item-45 set;
    # the 123000Z/84-21 set lacks this check and fails copy-forward by
    # design.
    "prep_advance63_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-24T02:00Z (PREP-advance-65 / item 46,
    # session_20261224T020000Z): driver-kind item 46 landed (driver 86-21).
    # Its deliverable is
    # prep_advance64_chain_link_and_gate_baseline_ratchet. The baseline is
    # now 020000Z/86-21, so item 47 cannot copy-forward the item-46 set;
    # the 010648Z/85-21 set lacks this check and fails copy-forward by
    # design.
    "prep_advance64_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-24T03:12Z (PREP-advance-66 / item 47,
    # session_20261224T031236Z): driver-kind item 47 landed (driver 87-21).
    # Its deliverable is
    # prep_advance65_chain_link_and_gate_baseline_ratchet. The baseline is
    # now 031236Z/87-21, so item 48 cannot copy-forward the item-47 set;
    # the 020000Z/86-21 set lacks this check and fails copy-forward by
    # design.
    # Ratcheted 2026-12-24T08:12Z (PREP-advance-68 / item 49,
    # session_20261224T081200Z): driver-kind item 49 landed (driver 89-21,
    # all_checks_match=true, audit 20/20 true, prereg_binds_current_files
    # true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE68_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance67_chain_link_and_gate_baseline_ratchet.
    # Ratcheted 2026-12-24T22:27Z (PREP-advance-70 / item 51,
    # session_20261224T222728Z): driver-kind item 51 landed (driver 91-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE70_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # Ratcheted 2026-12-25T00:40Z (PREP-advance-71 / item 52,
    # session_20261225T004000Z): driver-kind item 52 landed (driver 92-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE71_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance70_chain_link_and_gate_baseline_ratchet.
    # Ratcheted 2026-12-25T02:45Z (PREP-advance-72 / item 53,
    # session_20261225T024000Z): driver-kind item 53 landed (driver 93-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE72_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance71_chain_link_and_gate_baseline_ratchet. The baseline
    # session and membership are moved/ratcheted to 024000Z/93-21 here, so
    # item 54 cannot copy-forward the item-53 set; the 004000Z/92-21 set
    # lacks this check and therefore fails copy-forward by design.
    # Ratcheted 2026-12-25T04:26Z (PREP-advance-73 / item 54,
    # session_20261225T042600Z): driver-kind item 54 landed (driver 94-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE73_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance72_chain_link_and_gate_baseline_ratchet. The baseline
    # session and membership are moved/ratcheted to 042600Z/94-21 here, so
    # item 55 cannot copy-forward the item-54 set; the 024000Z/93-21 set
    # lacks this check and therefore fails copy-forward by design.
    "prep_advance65_chain_link_and_gate_baseline_ratchet",
    "prep_advance66_chain_link_and_gate_baseline_ratchet",
    "prep_advance67_chain_link_and_gate_baseline_ratchet",
    "prep_advance68_chain_link_and_gate_baseline_ratchet",
    "prep_advance69_chain_link_and_gate_baseline_ratchet",
    "prep_advance70_chain_link_and_gate_baseline_ratchet",
    "prep_advance71_chain_link_and_gate_baseline_ratchet",
    "prep_advance72_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-25T05:35Z (PREP-advance-74 / item 55,
    # session_20261225T053000Z): driver-kind item 55 landed (driver 95-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE74_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # Ratcheted 2026-12-25T09:30Z (PREP-advance-75 / item 56,
    # session_20261225T093000Z): driver-kind item 56 landed (driver 96-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE75_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance74_chain_link_and_gate_baseline_ratchet. The baseline
    # session and membership are moved/ratcheted to 093000Z/96-21 here, so
    # item 57 cannot copy-forward the item-56 set; the 053000Z/95-21 set
    # lacks this check and therefore fails copy-forward by design.
    "prep_advance73_chain_link_and_gate_baseline_ratchet",
            "prep_advance74_chain_link_and_gate_baseline_ratchet",
            "prep_advance75_chain_link_and_gate_baseline_ratchet",
            "prep_advance76_chain_link_and_gate_baseline_ratchet",
            "prep_advance77_chain_link_and_gate_baseline_ratchet",
            "prep_advance78_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-25T16:08Z (PREP-advance-80 / item 61,
    # session_20261225T160828Z): driver-kind item 61 landed (driver 101-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE80_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance79_chain_link_and_gate_baseline_ratchet. The baseline
    # session and membership are moved/ratcheted to 160828Z/101-21 here, so
    # item 62 cannot copy-forward the item-61 set; the 153000Z/100-21 set
    # lacks this check and therefore fails copy-forward by design.
    "prep_advance79_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-25T17:09Z (PREP-advance-81 / item 62,
    # session_20261225T170900Z): driver-kind item 62 landed (driver 102-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE81_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance80_chain_link_and_gate_baseline_ratchet. The baseline
    # session and membership are moved/ratcheted to 170900Z/102-21 here, so
    # item 63 cannot copy-forward the item-62 set; the 160828Z/101-21 set
    # lacks this check and therefore fails copy-forward by design.
    "prep_advance80_chain_link_and_gate_baseline_ratchet",
    "prep_advance81_chain_link_and_gate_baseline_ratchet",
    "prep_advance82_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-26 (PREP-advance-84 / item 65,
    # session_20261226T000000Z): driver-kind item 65 landed (driver 105-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE84_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance83_chain_link_and_gate_baseline_ratchet. The baseline is now
    # 000000Z/105-21.
    "prep_advance83_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-26 (PREP-advance-85 / item 66,
    # session_20261226T020000Z): driver-kind item 66 landed (driver 106-21,
    # all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE85_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance84_chain_link_and_gate_baseline_ratchet. The baseline is now
    # 020000Z/106-21.
    # Ratcheted 2026-12-26 (PREP-advance-86 / item 67,
    # session_20261226T135039Z): driver-kind item 67 landed (driver 107-21,
    # all_checks_match=true, audit 20/20 true). Its deliverable is
    # prep_advance85_chain_link_and_gate_baseline_ratchet. Baseline 135039Z/107-21.
    "prep_advance84_chain_link_and_gate_baseline_ratchet",
    "prep_advance85_chain_link_and_gate_baseline_ratchet",
    "prep_advance86_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-27 (PREP-advance-89 / item 70,
    # session_20261227T201000Z): driver-kind item 70 landed (driver 110-21,
    # all_checks_match=true, audit 20/20). Its deliverable is
    # prep_advance88_chain_link_and_gate_baseline_ratchet. Baseline 201000Z/110-21.
    "prep_advance87_chain_link_and_gate_baseline_ratchet",
    "prep_advance88_chain_link_and_gate_baseline_ratchet",
    # 2026-12-30T07:19:00Z: prep_advance89 was missing from this set (111
    # entries) while the genuine 161500Z/112-21 driver had 112 entries
    # including prep_advance89. Restored so the pre-73 set exactly matched
    # that driver; item 73 later added prep_advance91, making the set 113.
    "prep_advance89_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2026-12-29 (PREP-advance-91 / item 72,
    # session_20261229T161500Z): driver-kind item 72 landed (driver 112-21,
    # all_checks_match=true, audit matched, trigger fired). Its deliverable is
    # prep_advance90_chain_link_and_gate_baseline_ratchet. Baseline 161500Z/112-21.
    # Ratcheted 2026-12-30 (PREP-advance-92 / item 73,
    # session_20261230T183000Z): driver-kind item 73 landed (driver 113-21,
    # all_checks_match=true, audit matched, trigger fired with new deliverable
    # prep_advance91_chain_link_and_gate_baseline_ratchet).
    "prep_advance90_chain_link_and_gate_baseline_ratchet",
    "prep_advance91_chain_link_and_gate_baseline_ratchet",
    "prep_advance92_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2027-01-01 (PREP-advance-94 / item 75,
    # session_20270101T021500Z): driver-kind item 75 landed (driver
    # 114-21 -> 115-21, all_checks_match=true, audit 20/20 true, trigger
    # FORWARD_LOOK2_PREP_ADVANCE94_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance93_chain_link_and_gate_baseline_ratchet. Baseline 021500Z/115-21.
    "prep_advance93_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2027-01-01 (PREP-advance-95 / item 76,
    # session_20270101T040308Z): driver-kind item 76 landed (driver
    # 115-21 -> 116-21, all_checks_match=true, audit 20/20 true, trigger
    # with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance94_chain_link_and_gate_baseline_ratchet. Baseline 040308Z/116-21.
    # 2027-01-01T04:52:45Z: prep_advance95 was missing from this set (116
    # entries) while the genuine 045000Z/117-21 driver had 117 entries
    # including prep_advance95. Restored so the pre-78 set exactly matched
    # that driver; item 78 later adds prep_advance96, making the set 118.
    "prep_advance94_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2027-01-01 (PREP-advance-96 / item 77,
    # session_20270101T045000Z): driver-kind item 77 landed (driver
    # 116-21 -> 117-21, all_checks_match=true, audit 20/20 true, trigger
    # fired with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance95_chain_link_and_gate_baseline_ratchet. Baseline
    # 045000Z/117-21.
    "prep_advance95_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2027-01-01 (PREP-advance-97 / item 78,
    # session_20270101T075000Z): driver-kind item 78 landed (driver
    # 117-21 -> 118-21, all_checks_match=true, audit 20/20 true, trigger
    # fired with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance96_chain_link_and_gate_baseline_ratchet. Baseline
    # 075000Z/118-21.
    "prep_advance96_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2027-01-01 (PREP-advance-98 / item 79,
    # session_20270101T100500Z): driver-kind item 79 landed (driver
    # 118-21 -> 119-21, all_checks_match=true, audit 20/20 true, trigger
    # fired with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance97_chain_link_and_gate_baseline_ratchet. Baseline
    # 100500Z/119-21.
    "prep_advance97_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2027-01-01 (PREP-advance-99 / item 80,
    # session_20270101T160500Z): driver-kind item 80 landed (driver
    # 119-21 -> 120-21, all_checks_match=true, audit 20/20 true, trigger
    # fired with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance98_chain_link_and_gate_baseline_ratchet. Baseline
    # 160500Z/120-21.
    "prep_advance98_chain_link_and_gate_baseline_ratchet",
    # Ratcheted 2027-01-01 (PREP-advance-100 / item 81,
    # session_20270101T234210Z): driver-kind item 81 landed (driver
    # 120-21 -> 121-21, all_checks_match=true, audit 20/20 true, trigger
    # fired with new_deliverable_checks_passed=true). Its deliverable is
    # prep_advance99_chain_link_and_gate_baseline_ratchet. Baseline
    # 234210Z/121-21.
    "prep_advance99_chain_link_and_gate_baseline_ratchet",
    "prep_advance100_chain_link_and_gate_baseline_ratchet",
})
VOL_FWD_BASELINE_STAGING_CHECKS = frozenset({
    "cli_stage_eval_inplace_matches_pins",
    "cli_stage_eval_refuses_wrong_prereg_sha",
    "cli_stage_recompute_inplace_matches_pins",
    "look3_staging_placeholders_fail_closed",
    "look3_staging_refuses_before_20270208_boundary",
    "prep_eval_placeholders_intact",
    "prep_recompute_placeholders_intact",
    "prereg_sha_assert_precedes_panel_load",
    "staged_eval_compiles_and_pins_replaced",
    "staged_recompute_compiles",
    "unstaged_eval_fails_closed",
    "unstaged_eval_wrote_no_json",
    # Ratcheted 2026-12-18 (PREP-advance-28, session_20261218T055600Z):
    # this 1 check landed in advance-28 (staging 12 -> 13). It is now
    # baseline so advance-29 cannot copy-forward advance-28's full 57/13
    # set as a "new deliverable"; advance-29 needs a check beyond these
    # 13 or evidenced downloads.
    "look3_execute_staging_boundary_all_checks_match",
    # Ratcheted 2026-12-18 (PREP-advance-29, session_20261218T124500Z):
    # this 1 check landed in advance-29 (staging 13 -> 14). It is now
    # baseline so advance-30 cannot copy-forward item 10 as a fake
    # "new deliverable"; advance-30 needs a check beyond these 14 or
    # evidenced downloads.
    "look3_execute_staging_pipeline_e2e_all_checks_match",
    # Ratcheted 2026-12-18 (PREP-advance-30, session_20261218T164055Z):
    # this 1 check landed in advance-30 (staging 14 -> 15). It is now
    # baseline so advance-31 cannot copy-forward item 11 as a fake
    # "new deliverable"; advance-31 needs a check beyond these 15 or
    # evidenced downloads.
    "look3_execute_preflight_repair_required_at_gate",
    # Ratcheted 2026-12-18 (PREP-advance-31, session_20261218T174306Z):
    # this 1 check landed in advance-31 (staging 15 -> 16). It is now
    # baseline so advance-32 cannot copy-forward item 12 as a fake
    # "new deliverable"; advance-32 needs a check beyond these 16 or
    # evidenced downloads.
    "look3_execute_preflight_incomplete_frontier_refuses_at_gate",
    # Ratcheted 2026-12-18 (PREP-advance-32, session_20261218T183337Z):
    # this 1 check landed in advance-32 (staging 16 -> 17). It is now
    # baseline so advance-33 cannot copy-forward item 13 as a fake
    # "new deliverable".
    "look3_execute_preflight_missing_premium_cells_flags_at_gate",
    # Ratcheted 2026-12-18 (PREP-advance-33, session_20261218T194437Z):
    # this 1 check landed in advance-33 (staging 17 -> 18). Item 14 is now
    # baseline so advance-34 cannot copy-forward item 14 as a fake "new
    # deliverable"; advance-34 needed a genuinely new check beyond these 18.
    "look3_execute_preflight_funding_readiness_refuses_at_gate",
    # Ratcheted 2026-12-18 (PREP-advance-34, session_20261218T224504Z):
    # this 1 check landed in advance-34 (staging 18 -> 19). Item 15 is now
    # baseline so advance-35 cannot copy-forward item 15 as a fake "new
    # deliverable"; advance-35 needs a genuinely new check beyond these 19
    # or evidenced downloads.
    "look3_execute_preflight_budget_exhaustion_refuses_at_gate",
    # Ratcheted 2026-12-19 (PREP-advance-35, session_20261218T234500Z):
    # this 1 check landed in advance-35 (staging 19 -> 20). Item 16 is now
    # baseline so advance-36 cannot copy-forward item 16 as a fake "new
    # deliverable"; advance-36 needs a genuinely new check beyond these 20
    # or evidenced downloads.
    "look3_execute_preflight_premium_sha_drift_refuses_at_gate",
    # Ratcheted 2026-12-19 (PREP-advance-36, session_20261219T021449Z):
    # this 1 check landed in advance-36 (staging 20 -> 21). Item 17 is now
    # baseline so advance-37 cannot copy-forward item 17 as a fake "new
    # deliverable"; advance-37 needs a genuinely new check beyond these 21
    # or evidenced downloads.
    "look3_execute_preflight_frontier_sha_drift_refuses_at_gate",
})

# FCLR-VOL-BROAD-01 hardening: the repository name leads with
# "Funding-conditioned-volatility", yet every leakage-robust volatility null
# (FCLR-011, FCLR-PANEL-FE-001) was established on a 5-coin panel. The broad
# 342-coin, 18-month ironflow_bulk panel that produced the only SUPPORTED
# liquidation-risk finding has never been used for a direct funding-conditioned
# realized-volatility forecast. The liquidation-risk half's confirmatory paths
# are exhausted on the frozen panel, so the unfinished repo-name frontier is
# Half 1 (funding-conditioned volatility) at broad scale. Once this campaign
# starts, a post-start session cannot satisfy the gate with a trigger-only,
# prose-only, audit-only, prereg-only, verify-and-stop, or arbitrary
# recompute_* session. It must emit the on-disk source registry, the
# outcome-blind prereg freeze, the heavy broad-panel walk-forward evaluation
# triad (py+json+md), the independent stdlib recompute (py+json), the evidence
# audit (json+md), the gate-critical evidence_audit_ alias (json), and a
# non-empty trigger check (json), all under one fresh session_<UTC>/ with no
# zero-byte placeholders. Sessions predating the campaign start are grandfathered
# so this handoff refresh that first announces the campaign stays green.
VOL_BROAD_CAMPAIGN_RE = re.compile(r"FCLR-VOL-BROAD-(\d+)-(\d{8}T\d{6}Z)")
VOL_BROAD_REQUIRED = (
    ("fclr_volbroad01_source_registry_", ".json"),
    ("fclr_volbroad01_source_registry_", ".md"),
    ("fclr_volbroad01_prereg_", ".json"),
    ("fclr_volbroad01_prereg_", ".md"),
    ("fclr_volbroad01_eval_", ".py"),
    ("fclr_volbroad01_eval_", ".json"),
    ("fclr_volbroad01_eval_", ".md"),
    ("fclr_volbroad01_recompute_", ".py"),
    ("fclr_volbroad01_recompute_", ".json"),
    ("fclr_volbroad01_evidence_audit_", ".json"),
    ("fclr_volbroad01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-CORR-01: the broad-panel funding-conditioned realized-volatility
# forecast (FCLR-VOL-BROAD-01) returned NOT_SUPPORTED (1.93% relative QLIKE
# improvement, below the frozen 2% floor) and is now closed at broad scale.
# The repository name leads with "Funding-conditioned-volatility", so the next
# repo-name frontier is the OTHER funding/volatility estimand that has never
# been tested confirmatory at broad scale: the Shek (2026) funding-extreme
# CORRECTION-TIME / correction-hazard pattern and its dependence on the
# realized-volatility regime (RESEARCH_PROMPT.md section 3 secondary question).
# This is a distinct outcome family (correction time / hazard, not RV QLIKE),
# so it is not a re-run of a terminal endpoint. Once this campaign starts, a
# post-start session must emit the on-disk source registry, the outcome-blind
# prereg, the HEAVY event-study / survival evaluation triad, the independent
# stdlib recompute, the evidence audit, the gate-critical alias, and a trigger
# check. Trigger-only, prose-only, audit-only, prereg-only, verify-and-stop,
# source-probe-only, arbitrary recompute_* sessions and zero-byte placeholders
# fail closed. Sessions predating the campaign start are grandfathered so the
# refresh that announces the campaign stays green.
VOL_CORR_CAMPAIGN_RE = re.compile(r"FCLR-VOL-CORR-(\d+)-(\d{8}T\d{6}Z)")
VOL_CORR_REQUIRED = (
    ("fclr_volcorr01_source_registry_", ".json"),
    ("fclr_volcorr01_source_registry_", ".md"),
    ("fclr_volcorr01_prereg_", ".json"),
    ("fclr_volcorr01_prereg_", ".md"),
    ("fclr_volcorr01_eval_", ".py"),
    ("fclr_volcorr01_eval_", ".json"),
    ("fclr_volcorr01_eval_", ".md"),
    ("fclr_volcorr01_recompute_", ".py"),
    ("fclr_volcorr01_recompute_", ".json"),
    ("fclr_volcorr01_evidence_audit_", ".json"),
    ("fclr_volcorr01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-STRESS-01: the repository name leads with
# "Funding-conditioned-volatility". The mean log-RV QLIKE forecast arm
# (FCLR-VOL-BROAD-01) is closed NOT_SUPPORTED and the funding-extreme
# correction-time / hazard arm (FCLR-VOL-CORR-01) is closed NOT_SUPPORTED at
# broad scale. The one repo-name estimand that has never been tested
# confirmatory at broad scale is the PRIMARY research question's *volatility
# STRESS* sub-target (RESEARCH_PROMPT.md section 3.1 "future realized
# volatility or volatility stress"; section 7 target 1): does the funding /
# price feature set improve out-of-sample forecasts of a realized-volatility
# TAIL / STRESS event (next-24h realized variance exceeding a train-only high
# quantile) beyond a realized-volatility-only baseline, judged on Brier /
# log-loss / calibration with a frozen materiality floor? This is a DISTINCT
# outcome family (tail-exceedance classification, not mean QLIKE and not
# correction-time), so it is not a re-run of a terminal endpoint. Once this
# campaign starts, a post-start session cannot satisfy the gate with a
# trigger-only, prose-only, audit-only, prereg-only, verify-and-stop,
# source-probe-only, or arbitrary recompute_* session. It must emit the
# on-disk source registry, the outcome-blind prereg freeze, the heavy
# broad-panel stress-forecast evaluation triad (py+json+md), the independent
# stdlib recompute (py+json), the evidence audit (json+md), the gate-critical
# evidence_audit_ alias (json), and a non-empty trigger check (json), all under
# one fresh session_<UTC>/ with no zero-byte placeholders. Sessions predating
# the campaign start are grandfathered so the refresh that announces the
# campaign stays green.
VOL_STRESS_CAMPAIGN_RE = re.compile(r"FCLR-VOL-STRESS-(\d+)-(\d{8}T\d{6}Z)")
VOL_STRESS_REQUIRED = (
    ("fclr_volstress01_source_registry_", ".json"),
    ("fclr_volstress01_source_registry_", ".md"),
    ("fclr_volstress01_prereg_", ".json"),
    ("fclr_volstress01_prereg_", ".md"),
    ("fclr_volstress01_eval_", ".py"),
    ("fclr_volstress01_eval_", ".json"),
    ("fclr_volstress01_eval_", ".md"),
    ("fclr_volstress01_recompute_", ".py"),
    ("fclr_volstress01_recompute_", ".json"),
    ("fclr_volstress01_evidence_audit_", ".json"),
    ("fclr_volstress01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-VOL-JUMP-01: the repository name leads with
# "Funding-conditioned-volatility". The mean log-RV QLIKE arm (FCLR-VOL-BROAD-01),
# the funding-extreme correction-time / hazard arm (FCLR-VOL-CORR-01), and the
# volatility-STRESS / tail-exceedance arm (FCLR-VOL-STRESS-01) are ALL closed
# NOT_SUPPORTED at broad scale. The one repo-name volatility estimand that has
# never been tested confirmatory at broad scale is the SIGNED JUMP /
# SEMIVARIANCE-ASYMMETRY sub-target (RESEARCH_PROMPT.md section 3.1 "future
# realized volatility"; section 7 target 1): does the funding / price feature set
# improve out-of-sample forecasts of a signed-jump / downside-vs-upside
# semivariance-asymmetry TAIL event (next-24h jump component above a train-only
# high quantile) beyond a realized-volatility-only baseline, judged on Brier /
# log-loss / calibration with a frozen materiality floor? This is a DISTINCT
# outcome family (jump / asymmetry, not mean QLIKE, not correction-time, not
# tail-exceedance of total variance), so it is not a re-run of a terminal
# endpoint. Once this campaign starts, a post-start session cannot satisfy the
# gate with a trigger-only, prose-only, audit-only, prereg-only, verify-and-stop,
# source-probe-only, or arbitrary recompute_* session. It must emit the on-disk
# source registry, the outcome-blind prereg freeze, the heavy broad-panel
# jump-forecast evaluation triad (py+json+md), the independent stdlib recompute
# (py+json), the evidence audit (json+md), the gate-critical evidence_audit_
# alias (json), and a non-empty trigger check (json), all under one fresh
# session_<UTC>/ with no zero-byte placeholders. Sessions predating the campaign
# start are grandfathered so the refresh that announces the campaign stays green.
VOL_JUMP_CAMPAIGN_RE = re.compile(r"FCLR-VOL-JUMP-(\d+)-(\d{8}T\d{6}Z)")
VOL_JUMP_REQUIRED = (
    ("fclr_voljump01_source_registry_", ".json"),
    ("fclr_voljump01_source_registry_", ".md"),
    ("fclr_voljump01_prereg_", ".json"),
    ("fclr_voljump01_prereg_", ".md"),
    ("fclr_voljump01_eval_", ".py"),
    ("fclr_voljump01_eval_", ".json"),
    ("fclr_voljump01_eval_", ".md"),
    ("fclr_voljump01_recompute_", ".py"),
    ("fclr_voljump01_recompute_", ".json"),
    ("fclr_voljump01_evidence_audit_", ".json"),
    ("fclr_voljump01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)
# the contagion hypothesis (rolling-window edge-set stability). The BROAD-01
# SUPPORTED finding is the ONLY liquidation-risk result ever marked SUPPORTED, and
# it was declared the "durable final answer" without ever being asked whether it
# survives a rolling holdout. That is a prose-only / verify-and-stop escape hatch:
# a future agent could stop at "verify green" and never test whether the
# generalization holds across time. This campaign removes that bottleneck: once
# it starts, a post-start session cannot satisfy the gate with a trigger-only,
# prose-only, audit-only, prereg-only, verify-and-stop, or arbitrary recompute_*
# session. It must emit the outcome-blind temporal-stability prereg, the heavy
# rolling-window evaluation triad, the independent stdlib recompute, the evidence
# audit, the gate-critical evidence_audit_ alias, and a trigger check, with no
# zero-byte placeholders. Sessions predating the campaign start are grandfathered
# so this handoff refresh stays green.
BROAD_TS_CAMPAIGN_RE = re.compile(
    r"FCLR-LIQ-XSEC-BROAD-TS-(\d+)-(\d{8}T\d{6}Z)"
)
BROAD_TS_REQUIRED = (
    ("fclr_liqxsecbroad01_ts_prereg_", ".json"),
    ("fclr_liqxsecbroad01_ts_prereg_", ".md"),
    ("fclr_liqxsecbroad01_ts_eval_", ".py"),
    ("fclr_liqxsecbroad01_ts_eval_", ".json"),
    ("fclr_liqxsecbroad01_ts_eval_", ".md"),
    ("fclr_liqxsecbroad01_ts_recompute_", ".py"),
    ("fclr_liqxsecbroad01_ts_recompute_", ".json"),
    ("fclr_liqxsecbroad01_ts_evidence_audit_", ".json"),
    ("fclr_liqxsecbroad01_ts_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-LIQ-XSEC-BROAD-01 hardening: the SUPPORTED regime-conditioned
# cross-sectional funding -> next-hour observed liquidation intensity findings
# (FCLR-XSEC-004/005/006) were established on the 15-coin combined
# metpie+ironflow panel and flagged promotable=false precisely because they had
# not been shown to GENERALIZE beyond that narrow universe. The on-disk
# ironflow_bulk archive holds 18 months (2025-05..2026-10) of observed
# liquidations + funding + open_interest + candles across 342 coins that has
# NEVER been used for a confirmatory broad-universe cross-sectional study. Once
# this campaign starts (start UTC below), a post-start session cannot satisfy the
# gate with a trigger-only, prose-only, source-probe-only, audit-only, prereg-
# only, verify-and-stop, or arbitrary recompute_* session. It must emit the
# outcome-blind source registry + prereg, the HEAVY broad-universe evaluation
# triad, the independent stdlib recompute, the evidence audit, the gate-critical
# evidence_audit_ alias, and a non-empty trigger check. Sessions predating the
# campaign start are grandfathered so this handoff refresh stays green.
LIQ_XSEC_BROAD_CAMPAIGN_RE = re.compile(
    r"FCLR-LIQ-XSEC-BROAD-(\d+)-(\d{8}T\d{6}Z)"
)
LIQ_XSEC_BROAD_REQUIRED = (
    ("fclr_liqxsecbroad01_source_registry_", ".json"),
    ("fclr_liqxsecbroad01_source_registry_", ".md"),
    ("fclr_liqxsecbroad01_prereg_", ".json"),
    ("fclr_liqxsecbroad01_prereg_", ".md"),
    ("fclr_liqxsecbroad01_eval_", ".py"),
    ("fclr_liqxsecbroad01_eval_", ".json"),
    ("fclr_liqxsecbroad01_eval_", ".md"),
    ("fclr_liqxsecbroad01_recompute_", ".py"),
    ("fclr_liqxsecbroad01_recompute_", ".json"),
    ("fclr_liqxsecbroad01_evidence_audit_", ".json"),
    ("fclr_liqxsecbroad01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-POOLED-001 hardening: the *only* thing that ever blocked heavy work was
# the broken "3 contiguous 30-day funding-backed blocks" framing that
# next_campaign_status.py enforces across every cached domain. That framing is
# FALSE as a statement about the data on disk: research_state/data_cache/
# ironflow_bulk/ already holds 18 months (2025-05 .. 2026-10) of aligned
# candles_1h + funding + open_interest + liquidations across 342 coins
# (3.6M/4.1M/4.0M/2.8M rows). A pooled, chronologically-split out-of-sample
# design is feasible TODAY without any new source. The prior handoff declared
# "no remaining rank-0 campaign" and told future agents to stop — a
# verify-and-stop escape hatch. This campaign removes that bottleneck: once it
# starts (start UTC below), a post-start session cannot satisfy the gate with a
# trigger-only, prose-only, source-probe-only, audit-only, verify-and-stop, or
# arbitrary recompute_* session. It must emit the full pooled heavy artifact set
# on the ironflow bulk data. Sessions predating the campaign start are
# grandfathered so this handoff refresh stays green.
POOLED_CAMPAIGN_RE = re.compile(r"FCLR-POOLED-(\d+)-(\d{8}T\d{6}Z)")
POOLED_REQUIRED = (
    ("fclr_pooled_source_registry_", ".json"),
    ("fclr_pooled_source_registry_", ".md"),
    ("fclr_pooled_prereg_", ".json"),
    ("fclr_pooled_prereg_", ".md"),
    ("fclr_pooled_eval_", ".py"),
    ("fclr_pooled_eval_", ".json"),
    ("fclr_pooled_eval_", ".md"),
    ("fclr_pooled_recompute_", ".py"),
    ("fclr_pooled_recompute_", ".json"),
    ("fclr_pooled_evidence_audit_", ".json"),
    ("fclr_pooled_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-POOLED-AUDIT-001 hardening: FCLR-POOLED-001 returned NOT_SUPPORTED, so
# the next focus is the RESEARCH_PROMPT.md §10 priority-8 adversarial audit of
# the pooled ironflow panel: timestamping, delisting/identity, missingness,
# survivorship, stress concentration, threshold drift, and overlapping outcomes.
# Once this campaign starts (start UTC 20261122T110000Z), a post-start session
# cannot satisfy the gate with a trigger-only, prose-only, source-probe-only,
# generic-audit-only, or verify-and-stop session. It must emit the outcome-blind
# audit prereg, the heavy adversarial-audit implementation/result/report triad,
# the independent stdlib recompute, the audit evidence package, the gate-critical
# evidence_audit_ alias, and a non-empty trigger check. Sessions predating the
# campaign start (including the completed pooled session) are grandfathered.
POOLED_AUDIT_CAMPAIGN_RE = re.compile(r"FCLR-POOLED-AUDIT-(\d+)-(\d{8}T\d{6}Z)")
POOLED_AUDIT_REQUIRED = (
    ("fclr_pooled_audit_prereg_", ".json"),
    ("fclr_pooled_audit_prereg_", ".md"),
    ("fclr_pooled_audit_audit_", ".py"),
    ("fclr_pooled_audit_audit_", ".json"),
    ("fclr_pooled_audit_audit_", ".md"),
    ("fclr_pooled_audit_recompute_", ".py"),
    ("fclr_pooled_audit_recompute_", ".json"),
    ("fclr_pooled_audit_evidence_audit_", ".json"),
    ("fclr_pooled_audit_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-POOLED-ROBUST-002 hardening: FCLR-POOLED-AUDIT-001 (the §10 priority-8
# adversarial audit) found concrete quality gaps that could have manufactured OR
# masked the FCLR-POOLED-001 NOT_SUPPORTED null: d2 only a 1-hour train/test gap
# (no 48h purge+embargo), d10 overlapping forward outcomes (pairwise Jaccard
# 0.52..0.92 dependence), d4 6.8% of rows above the 1% mark/index tolerance,
# d6/d7 delisting/survivorship, d9 threshold drift. The prior handoff told future
# agents to "verify green and stop" — an inefficient escape hatch that would let
# the null stand without ever testing whether it survives a leakage-hardened
# design. This campaign removes that bottleneck: a heavy, pre-registered,
# leakage-hardened RE-CONFIRMATION on the same on-disk ironflow bulk panel that
# applies ALL audit remediations simultaneously (48h purge+embargo, non-overlapping
# forward-outcome windows, mark/index tolerance filter, delisting-aware identity,
# per-coin block-bootstrap, Holm across the declared family) and reports it as a
# sequential confirmatory look k=2 with alpha-spending. Once this campaign starts
# (start UTC below), a post-start session cannot satisfy the gate with a trigger-
# only, prose-only, source-probe-only, audit-only, verify-and-stop, or arbitrary
# recompute_* session. It must emit the outcome-blind robustness prereg, the heavy
# robustness recompute triad, the independent stdlib recompute, the evidence audit,
# the gate-critical evidence_audit_ alias, and a non-empty trigger check. Sessions
# predating the campaign start are grandfathered so this handoff refresh stays green.
POOLED_ROBUST_CAMPAIGN_RE = re.compile(r"FCLR-POOLED-ROBUST-(\d+)-(\d{8}T\d{6}Z)")
POOLED_ROBUST_REQUIRED = (
    ("fclr_pooled_robust_prereg_", ".json"),
    ("fclr_pooled_robust_prereg_", ".md"),
    ("fclr_pooled_robust_robustness_", ".py"),
    ("fclr_pooled_robust_robustness_", ".json"),
    ("fclr_pooled_robust_robustness_", ".md"),
    ("fclr_pooled_robust_recompute_", ".py"),
    ("fclr_pooled_robust_recompute_", ".json"),
    ("fclr_pooled_robust_evidence_audit_", ".json"),
    ("fclr_pooled_robust_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-GAP-TRACKA-01 hardening: the experiment-frontier rank-0 gap
# GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1 (now FCLR-GAP-TRACKA-01-<start>) is
# OPEN/ACTIVE with data READY on disk (ironflow_bulk complete observed on-chain
# liquidations with wallet+tx_hash, funding, candles_1h, open_interest,
# 2025-05..2026-04, sha256+accessed.json provenance, unauthenticated, no API
# key). The prior handoff declared this the ONLY unblocked high-priority gap and
# mandated a Phase 0->5 confirmatory campaign, but NO gate binder enforced it:
# a future session could satisfy the gate with a trigger-only, prose-only,
# audit-only, verify-and-stop, or arbitrary recompute_* session and never run the
# heavy confirmatory test. That prose-only escape hatch is the last structural
# bottleneck. This binder removes it: once the campaign starts, a post-start
# session cannot satisfy the gate without the outcome-blind prereg freeze, the
# heavy 3-block confirmatory evaluation triad (py+json+md), the independent
# stdlib recompute (py+json), the evidence audit (json+md), the gate-critical
# evidence_audit_ alias (json), and a non-empty trigger check (json), with no
# zero-byte placeholders and with machine-readable content checks (experiment_id,
# session binding, frozen-before-outcomes prereg, completed evaluation with a
# concrete verdict, matched recompute, passing audit, inert trigger). Sessions
# predating the campaign start (incl. session_20261128T152731Z) are grandfathered
# so the handoff refresh that first announces the campaign stays green.
GAP_TRACKA_CAMPAIGN_RE = re.compile(r"FCLR-GAP-TRACKA-(\d+)-(\d{8}T\d{6}Z)")
GAP_TRACKA_REQUIRED = (
    ("fclr_gapt01_prereg_", ".json"),
    ("fclr_gapt01_prereg_", ".md"),
    ("fclr_gapt01_eval_", ".py"),
    ("fclr_gapt01_eval_", ".json"),
    ("fclr_gapt01_eval_", ".md"),
    ("fclr_gapt01_recompute_", ".py"),
    ("fclr_gapt01_recompute_", ".json"),
    ("fclr_gapt01_evidence_audit_", ".json"),
    ("fclr_gapt01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-GAP-TRACKA-03 hardening: discrete-time liquidation hazard / time-to-event
# confirmatory campaign on the frozen panel (distinct estimand from closed QLIKE
# / rank-IC terminals). After it starts, a post-start session cannot satisfy the
# gate with a trigger-only, prose-only, source-probe-only, audit-only,
# prereg-only, verify-and-stop, or arbitrary recompute_* session. It must emit
# the on-disk source registry (sha256 inventory), the outcome-blind prereg freeze
# (frozen BEFORE outcomes), the heavy discrete-time hazard evaluation triad
# (C-index + hazard log-loss/Brier, walk-forward, block-bootstrap CI, Holm), the
# independent stdlib recompute, the evidence audit, the gate-critical
# evidence_audit_ alias, and a non-empty trigger check. Sessions predating the
# campaign start are grandfathered so this handoff refresh that first announces
# the campaign stays green.
GAP_TRACKA_03_CAMPAIGN_RE = re.compile(r"FCLR-GAP-TRACKA-03-(\d{8}T\d{6}Z)")
GAP_TRACKA_03_REQUIRED = (
    ("fclr_gapt03_source_registry_", ".json"),
    ("fclr_gapt03_source_registry_", ".md"),
    ("fclr_gapt03_prereg_", ".json"),
    ("fclr_gapt03_prereg_", ".md"),
    ("fclr_gapt03_eval_", ".py"),
    ("fclr_gapt03_eval_", ".json"),
    ("fclr_gapt03_eval_", ".md"),
    ("fclr_gapt03_recompute_", ".py"),
    ("fclr_gapt03_recompute_", ".json"),
    ("fclr_gapt03_evidence_audit_", ".json"),
    ("fclr_gapt03_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-GAP-TRACKA-03-CALIBRATION-DECISION hardening: FCLR-GAP-TRACKA-03 is
# TERMINAL PROMOTED on DISCRIMINATION (C-index), but C2 calibration DEGRADES vs
# B1 in BOTH implementations (candidate log-loss and Brier are WORSE). The prior
# handoff announced a "deployment-readiness calibration / decision-curve"
# follow-up campaign in prose only and did NOT bind it in this gate, so a future
# session could satisfy the gate with a trigger-only, audit-only, or arbitrary
# recompute_* session and skip the heavy calibration work forever -- the exact
# verify-and-stop bottleneck this gate exists to remove. This binder closes it:
# once the campaign starts, a post-start session cannot satisfy the gate without
# the outcome-blind calibration prereg freeze (frozen BEFORE outcomes), the heavy
# calibration + decision-curve evaluation triad (train-only Platt/PAVA/base-rate
# recalibration, OOS ECE/Brier/log-loss + decision-curve net benefit, 2000-rep
# walk-forward block bootstrap with Holm), the independent stdlib recompute
# (all_checks_match=true), the calibration evidence audit, the gate-critical
# evidence_audit_ alias, and a non-empty trigger check, with no zero-byte
# placeholders and with content checks that fail closed. Sessions predating the
# campaign start are grandfathered so this handoff refresh stays green.
GAP_TRACKA_03_CALIB_CAMPAIGN_RE = re.compile(
    r"FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-(\d{8}T\d{6}Z)"
)
GAP_TRACKA_03_CALIB_REQUIRED = (
    ("fclr_gapt03_calib_prereg_", ".json"),
    ("fclr_gapt03_calib_prereg_", ".md"),
    ("fclr_gapt03_calib_eval_", ".py"),
    ("fclr_gapt03_calib_eval_", ".json"),
    ("fclr_gapt03_calib_eval_", ".md"),
    ("fclr_gapt03_calib_recompute_", ".py"),
    ("fclr_gapt03_calib_recompute_", ".json"),
    ("fclr_gapt03_calib_evidence_audit_", ".json"),
    ("fclr_gapt03_calib_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-FINAL-HOLDOUT-01 hardening: the FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 closure
# declared program_status COMPLETE / CONFIRMATORY_COMPLETE and set holdout_opened
# true, but every one of the 16 confirmatory experiments ran on the DEVELOPMENT
# panel only (ironflow_bulk months 2025-05..2026-04, per the closure synthesis's
# own ironflow_bulk.months field). The sealed FINAL HOLDOUT (ironflow_bulk
# 2026-05..2026-10, ~6 months x 342 coins) that RESEARCH_PROMPT.md section 14
# requires be "opened once for the frozen protocol" as the single protected final
# confirmatory test was NEVER scored. Declaring the program complete without
# running that test is the ultimate verify-and-stop / declare-complete-by-prose
# bottleneck (section 19/20). This campaign removes it: once it starts, a
# post-start session cannot satisfy the gate with a trigger-only, prose-only,
# audit-only, prereg-only, verify-and-stop, or arbitrary recompute_* session. It
# must emit the on-disk source registry (dev + sealed-holdout sha256 inventory),
# the outcome-blind prereg freeze (frozen BEFORE the holdout is opened), the HEAVY
# holdout confirmatory evaluation triad (C2 vs B1 on 24h QLIKE + frozen
# secondaries, py+json+md), the independent stdlib recompute (py+json), the
# evidence audit (json+md), the gate-critical evidence_audit_ alias (json), and a
# non-empty trigger check (json), with no zero-byte placeholders. Sessions
# predating the campaign start are grandfathered so this handoff refresh that
# first announces the campaign stays green.
FINAL_HOLDOUT_CAMPAIGN_RE = re.compile(r"FCLR-FINAL-HOLDOUT-(\d+)-(\d{8}T\d{6}Z)")
FINAL_HOLDOUT_REQUIRED = (
    ("fclr_finalholdout01_source_registry_", ".json"),
    ("fclr_finalholdout01_source_registry_", ".md"),
    ("fclr_finalholdout01_prereg_", ".json"),
    ("fclr_finalholdout01_prereg_", ".md"),
    ("fclr_finalholdout01_eval_", ".py"),
    ("fclr_finalholdout01_eval_", ".json"),
    ("fclr_finalholdout01_eval_", ".md"),
    ("fclr_finalholdout01_recompute_", ".py"),
    ("fclr_finalholdout01_recompute_", ".json"),
    ("fclr_finalholdout01_evidence_audit_", ".json"),
    ("fclr_finalholdout01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-JOINT-STRESS-REGIME-01 hardening: the repository name has TWO halves —
# "funding-conditioned volatility" and "liquidation risk" — but every prior
# confirmatory campaign tested only ONE half at a time (volatility-only mean
# QLIKE / correction-time / single-variable tail / signed-jump; liquidation-only
# cross-section / network contagion / modeled breach / calibration). The JOINT
# funding-conditioned volatility∧liquidation stress-REGIME TRANSITION has never
# been tested. The prior handoffs told future agents to "verify green and stop",
# an idle escape hatch that would let them dodge this heavy work forever. This
# binder removes that bottleneck: once this campaign starts (start UTC below), a
# post-start session cannot satisfy the gate with a trigger-only, prose-only,
# source-probe-only, audit-only, prereg-only, verify-and-stop, or arbitrary
# recompute_* session. It must emit the on-disk source registry, the outcome-blind
# prereg freeze (frozen BEFORE outcomes, hash-binding panel + train-only
# tercile thresholds + split boundaries), the HEAVY joint stress-regime walk-
# forward evaluation triad (py+json+md: joint S_t = top-tercile RV ∧ top-tercile
# liquidation intensity, C2 funding-conditioned vs B1 RV-only, Brier/log-loss,
# 2% materiality floor, bootstrap CI, Holm), the independent stdlib recompute
# (py+json, all_checks_match=true), the evidence audit (json+md), the gate-
# critical evidence_audit_ alias (json), and a non-empty trigger check (json),
# with no zero-byte placeholders. Sessions predating the campaign start (incl.
# session_20261201T141300Z) are grandfathered so this handoff refresh stays green.
JOINT_STRESS_REGIME_CAMPAIGN_RE = re.compile(
    r"FCLR-JOINT-STRESS-REGIME-(\d+)-(\d{8}T\d{6}Z)"
)
JOINT_STRESS_REGIME_REQUIRED = (
    ("fclr_jointstress01_source_registry_", ".json"),
    ("fclr_jointstress01_source_registry_", ".md"),
    ("fclr_jointstress01_prereg_", ".json"),
    ("fclr_jointstress01_prereg_", ".md"),
    ("fclr_jointstress01_eval_", ".py"),
    ("fclr_jointstress01_eval_", ".json"),
    ("fclr_jointstress01_eval_", ".md"),
    ("fclr_jointstress01_recompute_", ".py"),
    ("fclr_jointstress01_recompute_", ".json"),
    ("fclr_jointstress01_evidence_audit_", ".json"),
    ("fclr_jointstress01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

JOINT_TAIL_DEP_CAMPAIGN_RE = re.compile(
    r"FCLR-JOINT-TAIL-DEPENDENCE-(\d+)-(\d{8}T\d{6}Z)"
)
JOINT_TAIL_DEP_REQUIRED = (
    ("fclr_jointtail01_source_registry_", ".json"),
    ("fclr_jointtail01_source_registry_", ".md"),
    ("fclr_jointtail01_prereg_", ".json"),
    ("fclr_jointtail01_prereg_", ".md"),
    ("fclr_jointtail01_eval_", ".py"),
    ("fclr_jointtail01_eval_", ".json"),
    ("fclr_jointtail01_eval_", ".md"),
    ("fclr_jointtail01_recompute_", ".py"),
    ("fclr_jointtail01_recompute_", ".json"),
    ("fclr_jointtail01_evidence_audit_", ".json"),
    ("fclr_jointtail01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

# FCLR-SIGNAL-EXISTENCE-01 hardening: the repository name has TWO halves —
# "funding-conditioned volatility" and "liquidation risk" — and every prior
# confirmatory campaign tested ONE pre-specified estimator family (linear
# HAR / logistic / gated models) at a time. None of them ever bounded the
# MAXIMUM achievable out-of-sample skill of ANY funding-conditioned model. The
# prior handoff declared the program CLOSED and told future agents to "DO NOT
# EXECUTE HEAVY WORK" — the ultimate verify-and-stop / idle escape hatch that
# would let every future session dodge the heavy work forever. This binder
# removes that bottleneck: once this campaign starts, a post-start session
# cannot satisfy the gate with a trigger-only, prose-only, source-probe-only,
# audit-only, prereg-only, verify-and-stop, or arbitrary recompute_* session.
# It must emit the on-disk source registry, the outcome-blind prereg freeze
# (frozen BEFORE any outcome is computed), the HEAVY cross-fitted non-
# parametric signal-existence / oracle-upper-bound evaluation triad
# (fclr_signalexist01_eval_ py+json+md) covering BOTH the volatility half
# (next-24h QLIKE) and the liquidation half (next-hour observed liquidation
# Brier), the independent stdlib recompute (py+json, all_checks_match=true),
# the evidence audit (json+md), the gate-critical evidence_audit_ alias (json),
# and a non-empty trigger check (json), with no zero-byte placeholders.
# Sessions predating the campaign start are grandfathered so the handoff
# refresh that first announces the campaign stays green.
SIGNAL_EXISTENCE_CAMPAIGN_RE = re.compile(
    r"FCLR-SIGNAL-EXISTENCE-01-(\d{8}T\d{6}Z)"
)
SIGNAL_EXISTENCE_REQUIRED = (
    ("fclr_signalexist01_source_registry_", ".json"),
    ("fclr_signalexist01_source_registry_", ".md"),
    ("fclr_signalexist01_prereg_", ".json"),
    ("fclr_signalexist01_prereg_", ".md"),
    ("fclr_signalexist01_eval_", ".py"),
    ("fclr_signalexist01_eval_", ".json"),
    ("fclr_signalexist01_eval_", ".md"),
    ("fclr_signalexist01_recompute_", ".py"),
    ("fclr_signalexist01_recompute_", ".json"),
    ("fclr_signalexist01_evidence_audit_", ".json"),
    ("fclr_signalexist01_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)
SIGNAL_EXISTENCE_02_CAMPAIGN_RE = re.compile(
    r"FCLR-SIGNAL-EXISTENCE-02-(\d{8}T\d{6}Z)"
)
SIGNAL_EXISTENCE_02_REQUIRED = (
    ("fclr_signalexist02_source_registry_", ".json"),
    ("fclr_signalexist02_source_registry_", ".md"),
    ("fclr_signalexist02_prereg_", ".json"),
    ("fclr_signalexist02_prereg_", ".md"),
    ("fclr_signalexist02_eval_", ".py"),
    ("fclr_signalexist02_eval_", ".json"),
    ("fclr_signalexist02_eval_", ".md"),
    ("fclr_signalexist02_recompute_", ".py"),
    ("fclr_signalexist02_recompute_", ".json"),
    ("fclr_signalexist02_evidence_audit_", ".json"),
    ("fclr_signalexist02_evidence_audit_", ".md"),
    ("evidence_audit_", ".json"),
    ("trigger_check_", ".json"),
)

NEW_QUANT_PREFIXES = (
    "fclr_risk",
    "fclr_starter",
    "fclr_xsec007_",        # FCLR-XSEC-007 cross-panel reconciliation quantitative artifacts
    "fclr_xsec008_",        # FCLR-XSEC-008 alternative regime conditioning quantitative artifacts
    "independent_recompute_",
    "trigger_readiness_power_calibration_",
    "trigger_readiness_power_ledger_",
    "power_ledger_refresh_",
    "reproducibility_recompute_",
    "recompute_",
    "trigger_activation_",
    "fclr_session_synth",   # FCLR-SESSION-SYNTHESIS consolidation + quantitative meta-analysis artifacts
    "fclr_panelfe",         # FCLR-PANEL-FE panel fixed-effects funding-conditioning evaluation artifacts
    "fclr_liq_contagion",   # FCLR-LIQ-CONTAGION cross-coin liquidation contagion + funding spillover artifacts
    "fclr_liq_contagion02", # FCLR-LIQ-CONTAGION-002 robustness-reconciliation artifacts (edge-set + materiality)
    "fclr_live_archive",    # FCLR-LIVE-ARCHIVE reachable free-archive source + heavy 3-block design artifacts
    "fclr_next_source_verify", # FCLR-NEXT-SOURCE-VERIFY-01 materially-different free source + heavy 3-block design artifacts
    "fclr_pooled",          # FCLR-POOLED pooled chronological OOS funding-conditioned vol + liq-risk artifacts
    "fclr_pooled_audit",    # FCLR-POOLED-AUDIT pooled ironflow adversarial leakage/quality audit artifacts
    "fclr_tracks",          # FCLR-TRACKA-SOURCE-AUDIT observed-liquidation source viability audit + pivot artifacts
    "fclr_liqxsecbroad",    # FCLR-LIQ-XSEC-BROAD broad-universe cross-sectional liquidation-risk generalization artifacts
    "fclr_liq_risk_program_closure",  # FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 quantitative closure artifacts (meta-analysis, recompute)
    "fclr_volbroad",        # FCLR-VOL-BROAD broad-panel funding-conditioned volatility forecast artifacts
    "fclr_volcorr",         # FCLR-VOL-CORR broad-panel funding-extreme correction-time / hazard artifacts
    "fclr_volstress",       # FCLR-VOL-STRESS broad-panel funding-conditioned volatility-stress (tail-exceedance) artifacts
    "fclr_voljump",         # FCLR-VOL-JUMP broad-panel funding-conditioned signed-jump / semivariance-asymmetry artifacts
    "fclr_voloi",           # FCLR-VOL-OI broad-panel open-interest + observed-liquidation funding-conditioned volatility artifacts
    "fclr_gapt",            # FCLR-GAP-TRACKA observed-liquidation confirmatory campaign artifacts
    "fclr_gapt03_calib",    # FCLR-GAP-TRACKA-03-CALIBRATION-DECISION deployment-readiness artifacts
    "fclr_finalholdout",    # FCLR-FINAL-HOLDOUT sealed final-holdout confirmatory campaign artifacts
"fclr_jointstress", # FCLR-JOINT-STRESS-REGIME joint vol∧liq stress-regime transition artifacts
    "fclr_jointtail", # FCLR-JOINT-TAIL-DEPENDENCE joint upper-tail dependence + conditional exceedance artifacts
    "fclr_signalexist", # FCLR-SIGNAL-EXISTENCE cross-fitted non-parametric signal-existence / oracle-upper-bound artifacts
    "fclr_volbackfill01", # FCLR-VOL-BACKFILL-01 disjoint-block evaluation artifacts (without this prefix a complete vol-backfill session failed the generic new-style check and every session had to cargo-cult-copy the stale Phase-B/C bundle)
    "fclr_volfwd_",          # FCLR-VOL-FWD forward-accrual looks (without this prefix a complete forward session fails the generic new-style check)
)
AUDIT_PREFIX = "evidence_audit_"


def _root_count(rs: Path) -> int:
    return len(list(rs.glob("*.md"))) + len(list(rs.glob("*.json")))


def _handoff_session_ids(handoff: Path) -> list[str]:
    if not handoff.exists():
        return []
    text = handoff.read_text(encoding="utf-8", errors="ignore")
    return sorted(set(_SESSION_DIR_RE.findall(text)))


def _latest_handoff_session(handoff: Path) -> str | None:
    """Return the lexicographically latest session_<UTC> id in the handoff."""
    ids = _handoff_session_ids(handoff)
    return ids[-1] if ids else None


def _latest_disk_session(rs: Path) -> str | None:
    """Return the lexicographically latest session_<UTC> directory on disk.

    FCLR-TRIGGER-READINESS-01 non-avoidance: the gate previously trusted the
    handoff's latest session id, so a session could create a post-campaign
    directory, skip the mandatory package, and leave the handoff pointing at an
    older session. The gate would stay green forever. Comparing the newest
    on-disk session against the newest handoff-recorded session closes that
    stale-handoff bypass: a newer session must be recorded (and then checked).
    """
    ids = []
    for p in rs.iterdir() if rs.is_dir() else []:
        m = _SESSION_DIR_RE.fullmatch(p.name)
        if m and p.is_dir():
            ids.append(m.group(1))
    return max(ids) if ids else None


def _session_has_required(session_dir: Path) -> dict:
    files = [p.name for p in session_dir.glob("*") if p.is_file()]
    missing = []
    for prefix in PHASE_B_PREFIXES:
        if not any(f.startswith(prefix) for f in files):
            missing.append(prefix + "*")
    for prefix in PHASE_C_PREFIXES:
        if not any(f.startswith(prefix) for f in files):
            missing.append(prefix + "*")
    return {"files": sorted(files), "missing": missing}


def _frontier_verify_state(handoff_text: str, latest_sid: str | None,
                           latest_files: list[str]) -> dict:
    """Return FCLR-FRONTIER-VERIFY-06 non-avoidance state for the latest session.

    The campaign id carries its start UTC. Sessions lexicographically after that
    start must contain the exact exhaustive-audit triad and a trigger check; an
    arbitrary recompute_* file is not enough. Sessions from before the campaign
    existed are grandfathered so this gate remains green during the handoff
    refresh that first announces the campaign.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = FRONTIER_VERIFY_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-FRONTIER-VERIFY-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    # Session ids are session_<UTC>; compare only the UTC portion.
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True
    required = [f"{FRONTIER_VERIFY_ARTIFACT_PREFIX}<UTC>{suffix}"
                for suffix in FRONTIER_VERIFY_REQUIRED_SUFFIXES]
    out["required_artifacts"] = required
    out["missing_required_artifacts"] = [
        artifact for artifact, suffix in zip(required, FRONTIER_VERIFY_REQUIRED_SUFFIXES)
        if not any(f.startswith(FRONTIER_VERIFY_ARTIFACT_PREFIX) and f.endswith(suffix)
                   for f in latest_files)
    ]
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") for f in latest_files
    )
    out["pass"] = not out["missing_required_artifacts"] and out["has_trigger_check"]
    return out


def _trigger_readiness_state(handoff_text: str, latest_sid: str | None,
                             latest_files: list[str]) -> dict:
    """Return FCLR-TRIGGER-READINESS-01 non-avoidance state for the latest session.

    After the trigger-readiness campaign starts, a post-start session must emit
    the outcome-blind trigger-activation package (executor + self-test + readiness
    certificate) plus a trigger check; an arbitrary recompute_* artifact is not
    enough. Sessions predating the campaign are grandfathered so this gate stays
    green during the handoff refresh that first announces the campaign.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = TRIGGER_READINESS_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-TRIGGER-READINESS-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in TRIGGER_READINESS_REQUIRED]
    out["required_artifacts"] = required
    out["missing_required_artifacts"] = [
        label
        for label, (prefix, suffix) in zip(required, TRIGGER_READINESS_REQUIRED)
        if not any(f.startswith(prefix) and f.endswith(suffix) for f in latest_files)
    ]
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") for f in latest_files
    )
    out["pass"] = not out["missing_required_artifacts"] and out["has_trigger_check"]
    return out


def _ledger_integrity_state(handoff_text: str, latest_sid: str | None,
                            latest_files: list[str]) -> dict:
    """Return FCLR-LEDGER-INTEGRITY-02 non-avoidance state for the latest session.

    After the ledger-integrity campaign starts, a post-start session must emit
    the outcome-blind ledger audit + frontier recompute + trigger check + refreshed
    trigger-activation readiness; an arbitrary recompute_* artifact or a
    trigger-check-only session is not enough. Sessions predating the campaign are
    grandfathered so the gate stays green during the handoff refresh that first
    announces the campaign.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = LEDGER_INTEGRITY_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LEDGER-INTEGRITY-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in LEDGER_INTEGRITY_REQUIRED]
    out["required_artifacts"] = required
    out["missing_required_artifacts"] = [
        label
        for label, (prefix, suffix) in zip(required, LEDGER_INTEGRITY_REQUIRED)
        if not any(f.startswith(prefix) and f.endswith(suffix) for f in latest_files)
    ]
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") for f in latest_files
    )
    out["pass"] = not out["missing_required_artifacts"] and out["has_trigger_check"]
    return out


def _closure_ledger_state(handoff_text: str, latest_sid: str | None,
                          latest_files: list[str]) -> dict:
    """Return FCLR-CLOSURE-LEDGER-COMPLETENESS-01 non-avoidance state.

    After the campaign starts, a post-start session must emit the non-authoritative
    closure-ledger sidecar + completeness validator (py + json) + a trigger check.
    Sessions predating the campaign are grandfathered.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = CLOSURE_LEDGER_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-CLOSURE-LEDGER-COMPLETENESS-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in CLOSURE_LEDGER_REQUIRED]
    out["required_artifacts"] = required
    out["missing_required_artifacts"] = [
        label
        for label, (prefix, suffix) in zip(required, CLOSURE_LEDGER_REQUIRED)
        if not any(f.startswith(prefix) and f.endswith(suffix) for f in latest_files)
    ]
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") for f in latest_files
    )
    out["pass"] = not out["missing_required_artifacts"] and out["has_trigger_check"]
    return out


def _vol_liq_execution_state(handoff_text: str, latest_sid: str | None,
                             latest_files: list[str],
                             latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-LIQ-EXECUTION-01 non-avoidance state.

    After the execution campaign starts, a post-start session must contain the
    exact Track C forecast and Track B breach-label package, a trigger check,
    and non-empty files. Empty placeholders do not count as heavy work.
    Sessions predating the campaign are grandfathered.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = VOL_LIQ_EXECUTION_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-VOL-LIQ-EXECUTION-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files
            if f.startswith(prefix) and f.endswith(suffix)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in VOL_LIQ_EXECUTION_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, VOL_LIQ_EXECUTION_REQUIRED):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _breach_forecast_state(handoff_text: str, latest_sid: str | None,
                           latest_files: list[str],
                           latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-LIQ-BREACH-FORECAST-03 non-avoidance state.

    After the breach-forecast campaign starts, a post-start session must contain
    the outcome-blind breach-forecast prereg and forecast triad plus a trigger
    check, with no zero-byte placeholders. Sessions predating the campaign are
    grandfathered so the handoff refresh that first announces the campaign stays
    green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = BREACH_FORECAST_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-VOL-LIQ-BREACH-FORECAST-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files
            if f.startswith(prefix) and f.endswith(suffix)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in BREACH_FORECAST_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, BREACH_FORECAST_REQUIRED):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _robust_04_state(handoff_text: str, latest_sid: str | None,
                     latest_files: list[str],
                     latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-LIQ-ROBUST-04 non-avoidance state.

    After the robust-04 campaign starts (start UTC 120000Z), a post-start session
    must emit the outcome-blind robust-04 prereg, the robustness recompute triad,
    and a trigger check, with no zero-byte placeholders. Sessions predating the
    campaign start are grandfathered so the handoff refresh stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = ROBUST_04_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(1)
    out["campaign_id"] = f"FCLR-VOL-LIQ-ROBUST-04-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files
            if f.startswith(prefix) and f.endswith(suffix)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in ROBUST_04_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, ROBUST_04_REQUIRED):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _robust_05_state(handoff_text: str, latest_sid: str | None,
                     latest_files: list[str],
                     latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-LIQ-ROBUST-05 non-avoidance state.

    After the robust-05 campaign starts (start UTC 20261118T132800Z), a post-start
    session must emit the outcome-blind robust-05 prereg, the robustness recompute
    triad, and a trigger check, with no zero-byte placeholders. Sessions predating
    the campaign start are grandfathered so the handoff refresh stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = ROBUST_05_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(1)
    out["campaign_id"] = f"FCLR-VOL-LIQ-ROBUST-05-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files
            if f.startswith(prefix) and f.endswith(suffix)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in ROBUST_05_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, ROBUST_05_REQUIRED):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _risk_06_state(handoff_text: str, latest_sid: str | None,
                   latest_files: list[str],
                   latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-RISK-CALIBRATION-06 non-avoidance state.

    After the risk-06 campaign starts, a post-start session must emit the
    outcome-blind prereg, the multi-month modeled breach-label triad, the
    out-of-sample calibration triad (Brier/log-loss), and a trigger check, with
    no zero-byte placeholders. Sessions predating the campaign start are
    grandfathered.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = RISK_06_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LIQ-RISK-CALIBRATION-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files
            if f.startswith(prefix) and f.endswith(suffix)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in RISK_06_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, RISK_06_REQUIRED):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _risk_07_state(handoff_text: str, latest_sid: str | None,
                   latest_files: list[str],
                   latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-RISK-RECALIBRATION-07 non-avoidance state.

    After the risk-07 campaign starts, a post-start session must emit the
    outcome-blind prereg, the stdlib calibrator implementation (Platt logistic,
    PAVA isotonic, scenario base-rate offset), the recalibration evaluation triad
    (Brier + ECE + cross-scenario transfer), a trigger check, and no zero-byte
    placeholders. Sessions predating the campaign start are grandfathered.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = RISK_07_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LIQ-RISK-RECALIBRATION-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in RISK_07_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, RISK_07_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _tracka_confirmatory_state(handoff_text: str, latest_sid: str | None,
                               latest_files: list[str],
                               latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-TRACKA-CONFIRMATORY-01 non-avoidance state.

    After the confirmatory campaign starts, a post-start session must emit the
    power/MDE audit triad, the independent stdlib recompute, the confirmatory
    evaluation triad, and a trigger check. Descriptive-only, trigger-only, or
    arbitrary recompute_* sessions fail closed. Sessions predating the campaign
    start are grandfathered so the handoff refresh that announces the campaign
    remains green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = TRACKA_CONFIRMATORY_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LIQ-TRACKA-CONFIRMATORY-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in TRACKA_CONFIRMATORY_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, TRACKA_CONFIRMATORY_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _risk_08_state(handoff_text: str, latest_sid: str | None,
                   latest_files: list[str],
                   latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-RISK-ESCALATION-08 non-avoidance state.

    After the escalation campaign starts, a post-start session must emit the
    outcome-blind prereg, the power/MDE audit triad, the independent stdlib
    recompute, the evaluation triad, and a trigger check. Descriptive-only,
    trigger-only, or arbitrary recompute_* sessions fail closed. Sessions that
    predate the campaign start are grandfathered so the handoff refresh that
    announces the campaign remains green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = RISK_08_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LIQ-RISK-ESCALATION-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (08 -> fclr_risk08_*, 09 -> fclr_risk09_*, ...). This keeps the
    # gate enforcing heavy work after RISK-08 closes instead of deadlocking a
    # RISK-09 session on impossible fclr_risk08_* filenames.
    tag = f"risk{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_risk08_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in RISK_08_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _session_synthesis_state(handoff_text: str, latest_sid: str | None,
                           latest_files: list[str],
                           latest_dir: Path | None = None) -> dict:
    """Return FCLR-SESSION-SYNTHESIS-01 non-avoidance state.

    After the consolidation + quantitative meta-analysis campaign starts, a
    post-start session must emit the outcome-blind protocol freeze, the program
    synthesis report, the frontier exhaustion audit, the negative-results
    preservation, the quantitative meta-analysis triad, the independent stdlib
    recompute, and a trigger check, with no zero-byte placeholders. A
    trigger-only, prose-only, audit-only, or arbitrary recompute_* session fails
    closed. Sessions predating the campaign start are grandfathered so the
    handoff refresh that first announces the campaign remains green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = SESSION_SYNTHESIS_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-SESSION-SYNTHESIS-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (01 -> fclr_session_synth01_*, 02 -> fclr_session_synth02_*, ...).
    # This keeps the gate enforcing heavy work after SYNTHESIS-01 closes instead
    # of deadlocking a SYNTHESIS-02 session on impossible fclr_session_synth01_*
    # filenames.
    tag = f"synth{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_session_synth01_", f"fclr_session_{tag}_"), suffix)
        for prefix, suffix in SESSION_SYNTHESIS_REQUIRED
        if prefix.startswith("fclr_session_synth01_")
    )
    # Non-synth-prefixed required artifacts (evidence_audit_, trigger_check_) are
    # appended unchanged.
    family += tuple(
        (prefix, suffix) for prefix, suffix in SESSION_SYNTHESIS_REQUIRED
        if not prefix.startswith("fclr_session_synth01_")
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _program_closure_state(handoff_text: str, latest_sid: str | None,
                           latest_files: list[str],
                           latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-RISK-PROGRAM-CLOSURE-01 non-avoidance state.

    After the formal program-closure campaign starts, a post-start session must
    emit the complete eight-category closure artifact set under one fresh
    session_<UTC>/ with no zero-byte placeholders: outcome-blind closure protocol
    freeze (json+md), negative-results synthesis report (json+md), frontier
    exhaustion audit (json+md), negative-results preservation (json+md),
    quantitative meta-analysis triad (py+json+md), independent stdlib recompute
    (py+json), gate-critical evidence_audit alias (json+md), and a non-empty
    trigger check. A trigger-only, prose-only, audit-only, verify-and-stop, or
    arbitrary recompute_* session fails closed. Sessions predating the campaign
    start are grandfathered so the handoff refresh that first announces the
    campaign remains green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "has_evidence_audit_alias": False,
        "pass": True,
    }
    m = PROGRAM_CLOSURE_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = (
        f"FCLR-LIQ-RISK-PROGRAM-CLOSURE-{m.group(1)}-{campaign_start}"
    )
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in PROGRAM_CLOSURE_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, PROGRAM_CLOSURE_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["has_evidence_audit_alias"] = any(
        f.startswith("evidence_audit_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
        and out["has_evidence_audit_alias"]
    )
    return out


def _program_closure_synthesis_state(handoff_text: str, latest_sid: str | None,
                                     latest_files: list[str],
                                     latest_dir: Path | None = None) -> dict:
    """Return FCLR-PROGRAM-CLOSURE-SYNTHESIS non-avoidance state.

    Comprehensive structural closure across BOTH admissible source families
    (ironflow_bulk/Hyperliquid + Binance public archive). After this campaign
    starts, a post-start session must emit the complete synthesis artifact set
    under one fresh session_<UTC>/ with no zero-byte placeholders: source
    registry (json+md), outcome-blind prereg freeze (json+md), heavy
    meta-synthesis (py+json+md) with Holm family-wise meta-analysis, effect-size
    forest, per-estimand verdict table, frontier-exhaustion audit proving
    RESEARCH_PROMPT.md §16 criterion met (8+ routes x 2 families),
    negative-results preservation (json+md), independent stdlib recompute
    (py+json), gate-critical evidence_audit alias (json+md), and non-empty
    trigger check. A trigger-only, prose-only, audit-only, prereg-only,
    verify-and-stop, or arbitrary recompute_* session fails closed. Sessions
    predating the campaign start are grandfathered so the handoff refresh that
    first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "has_evidence_audit_alias": False,
        "pass": True,
    }
    m = PROGRAM_CLOSURE_SYNTHESIS_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    out["campaign_id"] = (
        f"FCLR-PROGRAM-CLOSURE-SYNTHESIS-{campaign_num:02d}-{campaign_start}"
    )
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in PROGRAM_CLOSURE_SYNTHESIS_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, PROGRAM_CLOSURE_SYNTHESIS_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["has_evidence_audit_alias"] = any(
        f.startswith("evidence_audit_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
        and out["has_evidence_audit_alias"]
    )
    return out


def _next_source_discovery_02_state(handoff_text: str, latest_sid: str | None,
                                    latest_files: list[str],
                                    latest_dir: Path | None = None) -> dict:
    """Return FCLR-NEXT-SOURCE-DISCOVERY-02 non-avoidance state.

    The -01 campaign was announced in prose only (no binder), letting a future
    session dodge the mandatory source-discovery sweep with a trigger-only or
    verify-and-stop session. This binder requires, in one fresh session_<UTC>/
    with no zero-byte placeholders: source registry (json+md), probe triad
    (py+json+md), viability decision (json+md), discovery evaluation triad
    (py+json+md), independent recompute (py+json), evidence audit (json+md),
    gate-critical evidence_audit_ alias (json), and a non-empty trigger check.
    Sessions at or before the campaign start are grandfathered so the handoff
    refresh that first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "has_evidence_audit_alias": False,
        "pass": True,
        "superseded_by": None,
    }
    m = NEXT_SOURCE_DISCOVERY_02_FRONTIER_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(1)
    out["campaign_id"] = f"FCLR-NEXT-SOURCE-DISCOVERY-02-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    # FCLR-VOL-BACKFILL-01 supersedes this binder: its sweep already executed
    # (session_20261210T125815Z, 0/8 pass), so forcing a re-probe of the same
    # endpoints is the bottleneck the successor campaign removes. The
    # successor binder (vol_backfill) enforces the replacement heavy work.
    sup = VOL_BACKFILL_FRONTIER_RE.search(handoff_text or "")
    if sup:
        out["superseded_by"] = f"FCLR-VOL-BACKFILL-01-{sup.group(1)}"
        return out
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in NEXT_SOURCE_DISCOVERY_02_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, NEXT_SOURCE_DISCOVERY_02_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["has_evidence_audit_alias"] = any(
        f.startswith("evidence_audit_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
        and out["has_evidence_audit_alias"]
    )
    return out


def _vol_backfill_state(handoff_text: str, latest_sid: str | None,
                        latest_files: list[str],
                        latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-BACKFILL-01 non-avoidance state.

    Once this campaign starts, a post-start session cannot satisfy the gate
    without, in ONE fresh session_<UTC>/ with no zero-byte placeholders: the
    backfill manifest (json+md, sha256-verified downloads), the frontier
    recompute triad (py+json+md), the outcome-blind prereg (json+md), the
    heavy disjoint-block evaluation triad (py+json+md), the independent
    recompute (py+json), the evidence audit (json+md), the gate-critical
    evidence_audit_ alias (json), and a non-empty trigger check (json).
    Backfill-only or prereg-only sessions fail closed: the evaluation must
    run in the same session (confirmatory if >=3 feasible blocks, else the
    honest PILOT/INCONCLUSIVE-shortfall branch on the feasible subset).
    Sessions at or before the campaign start are grandfathered only until
    the handoff's VOL_BACKFILL_GRANDFATHER_EXPIRES_<UTC> marker passes (see
    the marker definition above); after expiry a still-pre-start latest
    session no longer grandfathers and the binder fails closed.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "grandfather_expires_utc": None,
        "grandfather_expired": False,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "has_evidence_audit_alias": False,
        "pass": True,
        "superseded_by": None,
    }
    m = VOL_BACKFILL_FRONTIER_RE.search(handoff_text or "")
    if not m:
        return out
    # FCLR-VOL-FWD-01 supersedes this binder: the disjoint-block campaign
    # executed NOT_SUPPORTED on every cell (session_20261211T205004Z,
    # all_checks_match=true); forcing re-emission of its artifact set in every
    # future (forward-look) session is the bottleneck the successor removes.
    sup = VOL_FWD_FRONTIER_RE.search(handoff_text or "")
    if sup:
        out["superseded_by"] = f"FCLR-VOL-FWD-01-{sup.group(1)}"
        return out
    campaign_id = m.group(0)
    out["campaign_id"] = campaign_id
    campaign_start = m.group(1)
    out["campaign_start_utc"] = campaign_start
    exp_m = VOL_BACKFILL_GRANDFATHER_EXPIRES_RE.search(handoff_text or "")
    if exp_m:
        out["grandfather_expires_utc"] = exp_m.group(1)
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        if not exp_m:
            # Missing expiry marker must fail closed, not grandfather
            # forever: otherwise deleting the marker line was a one-line
            # avoidance of the time-boxed grandfather.
            expired = True
        else:
            ts_m = _HANDOFF_TS_RE.search(handoff_text or "")
            if ts_m:
                g = ts_m.groups()
                handoff_compact = f"{g[0]}{g[1]}{g[2]}T{g[3]}{g[4]}{g[5]}Z"
                expired = handoff_compact > exp_m.group(1)
            else:
                expired = True
        out["grandfather_expired"] = expired
        if not expired:
            return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in VOL_BACKFILL_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, VOL_BACKFILL_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["has_evidence_audit_alias"] = any(
        f.startswith("evidence_audit_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
        and out["has_evidence_audit_alias"]
    )
    return out


def _vol_fwd_state(handoff_text: str, latest_sid: str | None,
                   latest_files: list[str],
                   latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-FWD sequential forward-accrual non-avoidance state.

    Once a forward-look campaign starts (FCLR-VOL-FWD-<k>-<start>), a
    post-start session cannot satisfy the gate without, in ONE fresh
    session_<UTC>/ with no zero-byte placeholders: the backfill manifest
    (json+md), the frontier recompute triad (py+json+md), the outcome-blind
    prereg (json+md), the premium value-check triad (py+json+md), the heavy
    forward evaluation triad (py+json+md), the independent recompute
    (py+json), the evidence audit (json+md), the gate-critical
    evidence_audit_ alias (json), and a non-empty trigger check (json).
    Content checks bind eval/prereg/recompute JSONs to the latest session and
    campaign and require frozen-before-outcomes flags plus recompute
    all_checks_match=true, so copied-forward artifacts from an earlier look
    cannot satisfy a later look. Pre-start sessions are grandfathered only
    until VOL_FWD_GRANDFATHER_EXPIRES_<UTC> passes (missing marker = expired
    = fail closed), mirroring the VOL-BACKFILL time-box that ended the
    handoff-refresh dodge loop.

    Two-phase (FCLR-VOL-FWD-02): a post-start session whose effective UTC
    (max of handoff timestamp and latest session UTC) is still within the
    grandfather window is in the PREP phase while the forward block matures:
    it must emit the VOL_FWD_PREP_REQUIRED set (backfill manifest, frontier
    recompute, prereg freeze, premium value-check with zero flagged cells,
    evidence audit + alias, trigger check) and must not produce an outcome
    evaluation. After expiry the EXECUTE phase requires the full set, so a
    prep-only session fails closed and prep cannot defer the heavy look
    forever.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "grandfather_expires_utc": None,
        "grandfather_expired": False,
        "phase": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "has_evidence_audit_alias": False,
        "prep_downloaded_verified": None,
        "prep_new_check_names": [],
        "prep_unbacked_new_check_names": [],
        "prep_download_records_evidenced": None,
        "baseline_grandfather_expires_utc": None,
        "baseline_grandfather_expired": False,
        "prep_missing_baseline_checks": [],
        "quarantined_session": None,
        "pass": True,
        "superseded_by": None,
    }
    m = VOL_FWD_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    campaign_id = f"FCLR-VOL-FWD-{campaign_num:02d}-{campaign_start}"
    out["campaign_id"] = campaign_id
    out["campaign_start_utc"] = campaign_start
    exp_m = VOL_FWD_GRANDFATHER_EXPIRES_RE.search(handoff_text or "")
    if exp_m:
        out["grandfather_expires_utc"] = exp_m.group(1)
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_sid in VOL_FWD_QUARANTINED_SESSION_IDS:
        out["phase"] = "PREP"
        out["required"] = True
        out["content_failures"].append("PREP_SESSION_QUARANTINED")
        out["quarantined_session"] = latest_sid
        out["pass"] = False
        return out
    if latest_utc <= campaign_start:
        if not exp_m:
            expired = True
        else:
            ts_m = _HANDOFF_TS_RE.search(handoff_text or "")
            if ts_m:
                g = ts_m.groups()
                handoff_compact = f"{g[0]}{g[1]}{g[2]}T{g[3]}{g[4]}{g[5]}Z"
                expired = handoff_compact > exp_m.group(1)
            else:
                expired = True
        out["grandfather_expired"] = expired
        if not expired:
            out["phase"] = "GRANDFATHERED"
            return out
        out["phase"] = "EXECUTE"
    else:
        # Two-phase activation: while the forward block is still maturing
        # (effective UTC within the grandfather window) a post-start session
        # owes the PREP set; after expiry it owes the full EXECUTE set. A
        # missing expiry marker fails closed into EXECUTE, exactly as in the
        # pre-start branch. Effective UTC takes the max of the handoff
        # timestamp and the latest session UTC so a backdated handoff cannot
        # extend PREP past a post-expiry session.
        ts_m = _HANDOFF_TS_RE.search(handoff_text or "")
        handoff_compact = None
        if ts_m:
            g = ts_m.groups()
            handoff_compact = f"{g[0]}{g[1]}{g[2]}T{g[3]}{g[4]}{g[5]}Z"
        effective_utc = max(
            [u for u in (handoff_compact, latest_utc) if u], default=None
        )
        if (
            exp_m
            and effective_utc is not None
            and effective_utc <= exp_m.group(1)
        ):
            out["phase"] = "PREP"
        else:
            out["phase"] = "EXECUTE"
            out["grandfather_expired"] = True
    out["required"] = True
    required_union = VOL_FWD_PREP_REQUIRED if out["phase"] == "PREP" else VOL_FWD_REQUIRED

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        pp = latest_dir / name
        return pp.is_file() and pp.stat().st_size > 0

    def _load_json(prefix: str):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(".json")
        )
        for name in matches:
            if _nonempty(name):
                try:
                    return json.loads((latest_dir / name).read_text(encoding="utf-8"))
                except Exception:
                    continue
        return None

    def _first_json_sha256(prefix: str):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(".json")
        )
        for name in matches:
            if _nonempty(name) and latest_dir is not None:
                try:
                    return hashlib.sha256(
                        (latest_dir / name).read_bytes()).hexdigest()
                except Exception:
                    continue
        return None

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in required_union]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, required_union):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["has_evidence_audit_alias"] = any(
        f.startswith("evidence_audit_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    if not out["missing_required_artifacts"] and not out["empty_required_artifacts"]:
        if out["phase"] == "EXECUTE":
            ev = _load_json("fclr_volfwd_eval_")
            if ev is None:
                out["content_failures"].append("EVAL_JSON_UNREADABLE")
            else:
                if str(ev.get("session_id", "")) != latest_sid:
                    out["content_failures"].append("EVAL_SESSION_MISMATCH")
                if str(ev.get("campaign_id", "")) != campaign_id:
                    out["content_failures"].append("EVAL_CAMPAIGN_MISMATCH")
                if ev.get("prereg_frozen_before_outcomes") is not True:
                    out["content_failures"].append("EVAL_FROZEN_FLAG")
                if not str(ev.get("prereg_sha256", "")).strip():
                    out["content_failures"].append("EVAL_PREREG_SHA")
                elif ev.get("prereg_sha256") != _first_json_sha256(
                        "fclr_volfwd_prereg_"):
                    out["content_failures"].append("EVAL_PREREG_SHA_MISMATCH")
        pr = _load_json("fclr_volfwd_prereg_")
        if pr is None:
            out["content_failures"].append("PREREG_JSON_UNREADABLE")
        else:
            if str(pr.get("session_id", "")) != latest_sid:
                out["content_failures"].append("PREREG_SESSION_MISMATCH")
            if str(pr.get("campaign_id", "")) != campaign_id:
                out["content_failures"].append("PREREG_CAMPAIGN_MISMATCH")
            if pr.get("frozen_before_outcomes") is not True:
                out["content_failures"].append("PREREG_FROZEN_FLAG")
            if pr.get("outcome_data_inspected_before_freeze") is not False:
                out["content_failures"].append("PREREG_OUTCOME_FLAG")
        # Bind every remaining JSON to this session + campaign (both phases):
        # copied-forward artifacts from an earlier PREP/look session must not
        # satisfy this session (PREP-advance-2 hardening, see constant block).
        bf = _load_json("fclr_volfwd_backfill_manifest_")
        if bf is None:
            out["content_failures"].append("BACKFILL_MANIFEST_JSON_UNREADABLE")
        else:
            if str(bf.get("session") or bf.get("session_id") or "") != latest_sid:
                out["content_failures"].append("BACKFILL_SESSION_MISMATCH")
            if str(bf.get("campaign_id", "")) != campaign_id:
                out["content_failures"].append("BACKFILL_CAMPAIGN_MISMATCH")
            try:
                _exp = int(bf.get("expected_files") or 0)
                _sum = (int(bf.get("downloaded_verified") or 0)
                        + int(bf.get("skipped_present_verified") or 0)
                        + int(bf.get("failed_or_unverified") or 0))
            except Exception:
                _exp, _sum = 0, -1
            if _exp <= 0 or _sum != _exp:
                out["content_failures"].append("BACKFILL_COUNTS_INCONSISTENT")
        fr = _load_json("fclr_volfwd_frontier_recompute_")
        if fr is None:
            out["content_failures"].append("FRONTIER_JSON_UNREADABLE")
        else:
            if str(fr.get("session_id", "")) != latest_sid:
                out["content_failures"].append("FRONTIER_SESSION_MISMATCH")
            if str(fr.get("campaign_id", "")) != campaign_id:
                out["content_failures"].append("FRONTIER_CAMPAIGN_MISMATCH")
            if (out["phase"] == "EXECUTE"
                    and fr.get("panel_and_funding_complete") is not True):
                out["content_failures"].append("FRONTIER_INCOMPLETE_EXECUTE")
        pc = _load_json("fclr_volfwd_premium_check_")
        if pc is None:
            out["content_failures"].append("PREMIUM_CHECK_JSON_UNREADABLE")
        else:
            if str(pc.get("session_id", "")) != latest_sid:
                out["content_failures"].append("PREMIUM_CHECK_SESSION_MISMATCH")
            if str(pc.get("campaign_id", "")) != campaign_id:
                out["content_failures"].append("PREMIUM_CHECK_CAMPAIGN_MISMATCH")
            if pc.get("n_flagged") != 0:
                out["content_failures"].append("PREMIUM_CHECK_FLAGGED_UNRESOLVED")
            if (out["phase"] == "EXECUTE"
                    and pc.get("n_cells_checked") != VOL_FWD_EXPECTED_PREMIUM_CELLS):
                out["content_failures"].append("PREMIUM_CHECK_INCOMPLETE_PANEL")
        au = _load_json("fclr_volfwd_evidence_audit_")
        if au is None:
            out["content_failures"].append("EVIDENCE_AUDIT_JSON_UNREADABLE")
        else:
            if str(au.get("session") or au.get("session_id") or "") != latest_sid:
                out["content_failures"].append("AUDIT_SESSION_MISMATCH")
            if str(au.get("campaign") or au.get("campaign_id") or "") != campaign_id:
                out["content_failures"].append("AUDIT_CAMPAIGN_MISMATCH")
            if au.get("all_checks_match") is not True:
                out["content_failures"].append("AUDIT_NOT_MATCHED")
        tc = _load_json("trigger_check_")
        if tc is None:
            out["content_failures"].append("TRIGGER_JSON_UNREADABLE")
        else:
            if str(tc.get("session") or tc.get("session_id") or "") != latest_sid:
                out["content_failures"].append("TRIGGER_SESSION_MISMATCH")
            if str(tc.get("campaign") or tc.get("campaign_id") or "") != campaign_id:
                out["content_failures"].append("TRIGGER_CAMPAIGN_MISMATCH")
            if tc.get("trigger_fired") is not True:
                out["content_failures"].append("TRIGGER_NOT_FIRED")
        # PREP-advance-3: driver + staging self-tests and the audit alias
        # are content-bound in BOTH phases; a copied-forward or stub
        # check JSON must not pass. PREP must not contain any outcome
        # evaluation JSON (staged .py placeholders are allowed).
        dc = _load_json("fclr_volfwd_execute_driver_check_")
        if dc is None:
            out["content_failures"].append("DRIVER_CHECK_JSON_UNREADABLE")
        else:
            if str(dc.get("session_id") or dc.get("session") or "") != latest_sid:
                out["content_failures"].append("DRIVER_CHECK_SESSION_MISMATCH")
            if str(dc.get("campaign_id") or dc.get("campaign") or "") != campaign_id:
                out["content_failures"].append("DRIVER_CHECK_CAMPAIGN_MISMATCH")
            if dc.get("all_checks_match") is not True:
                out["content_failures"].append("DRIVER_CHECK_NOT_MATCHED")
        sc = _load_json("fclr_volfwd_staging_check_")
        if sc is None:
            out["content_failures"].append("STAGING_CHECK_JSON_UNREADABLE")
        else:
            if str(sc.get("session_id") or sc.get("session") or "") != latest_sid:
                out["content_failures"].append("STAGING_CHECK_SESSION_MISMATCH")
            if str(sc.get("campaign_id") or sc.get("campaign") or "") != campaign_id:
                out["content_failures"].append("STAGING_CHECK_CAMPAIGN_MISMATCH")
            if sc.get("all_checks_match") is not True:
                out["content_failures"].append("STAGING_CHECK_NOT_MATCHED")
        ala = _load_json("evidence_audit_")
        if ala is None:
            out["content_failures"].append("AUDIT_ALIAS_JSON_UNREADABLE")
        else:
            if str(ala.get("session") or ala.get("session_id") or "") != latest_sid:
                out["content_failures"].append("AUDIT_ALIAS_SESSION_MISMATCH")
            if str(ala.get("campaign") or ala.get("campaign_id") or "") != campaign_id:
                out["content_failures"].append("AUDIT_ALIAS_CAMPAIGN_MISMATCH")
            if ala.get("all_checks_match") is not True:
                out["content_failures"].append("AUDIT_ALIAS_NOT_MATCHED")
        # Anti-churn (post-baseline PREP): a zero-download PREP session
        # must carry a new tested deliverable beyond the baseline check
        # sets, named in the trigger JSON -- see the constant block. The
        # baseline session itself (advance-8, staging rehearsal landed) is exempt.
        # Hardened 2026-12-13T15:06Z: a check name counts only if it is
        # present (true) in the check JSON AND literally appears in the
        # corresponding session .py source (driver checks in the driver
        # .py, staging checks in the staging .py) -- a hand-edited JSON
        # "fake_check": true with unchanged code is unbacked and does not
        # qualify. All 57/13 baseline checks must still be present+true (a
        # failing baseline check may not be silently dropped). Downloads
        # count only if the manifest records evidence them: exactly
        # downloaded_verified records with action DOWNLOADED_VERIFIED, a
        # 64-hex zip_sha256 and a data.binance.vision URL -- the integer
        # count alone is fabricable.
        _baseline_exp_m = VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_RE.search(
            handoff_text or "")
        if _baseline_exp_m:
            _ts_m = _HANDOFF_TS_RE.search(handoff_text or "")
            _handoff_compact = None
            if _ts_m:
                _g = _ts_m.groups()
                _handoff_compact = f"{_g[0]}{_g[1]}{_g[2]}T{_g[3]}{_g[4]}{_g[5]}Z"
            _eff_utc = max(
                [u for u in (_handoff_compact, latest_utc) if u], default=None)
            out["baseline_grandfather_expires_utc"] = _baseline_exp_m.group(1)
            out["baseline_grandfather_expired"] = bool(
                _eff_utc is not None
                and _eff_utc > _baseline_exp_m.group(1))
        _heavy_sid_match = re.search(
            r"heavy_session=(session_[A-Za-z0-9]+)", handoff_text or "")
        _heavy_sid = _heavy_sid_match.group(1) if _heavy_sid_match else None
        if (out["phase"] == "PREP"
                and (latest_sid > VOL_FWD_ANTI_CHURN_BASELINE_SESSION
                     or (latest_sid == VOL_FWD_ANTI_CHURN_BASELINE_SESSION
                         and out["baseline_grandfather_expired"]))
                and latest_sid != _heavy_sid):
            def _true_names(payload):
                checks = payload.get("checks") if isinstance(payload, dict) else None
                if not isinstance(checks, dict):
                    return set()
                return {k for k, v in checks.items() if v is True}
            def _source_text(prefix):
                for name in latest_files:
                    if name.startswith(prefix) and name.endswith(".py") \
                            and latest_dir is not None and _nonempty(name):
                        try:
                            return (latest_dir / name).read_text(
                                encoding="utf-8", errors="ignore")
                        except Exception:
                            return ""
                return ""
            def _real_check(src, name):
                # A comment or a hand-edited JSON entry is not a real check.
                # Require a non-comment checks["<name>"] = <non-literal>
                # assignment (a real function/call), matching the genuine
                # _chain_ok pattern. This quarantines the 109-21/110-21
                # comment-only copy-forwards and prevents JSON-only fakes.
                if not src:
                    return False
                pat = re.compile(
                    r'checks\[\s*["\']' + re.escape(name) +
                    r'["\']\s*\]\s*=\s*(?!True\b|False\b|1\b|0\b|None\b)(.+)$')
                for ln in src.splitlines():
                    if ln.strip().startswith("#"):
                        continue
                    if pat.search(ln):
                        return True
                return False
            _driver_true = _true_names(dc)
            _staging_true = _true_names(sc)
            _missing_baseline = sorted(
                (VOL_FWD_BASELINE_DRIVER_CHECKS - _driver_true)
                | (VOL_FWD_BASELINE_STAGING_CHECKS - _staging_true))
            out["prep_missing_baseline_checks"] = _missing_baseline
            _driver_src = _source_text("fclr_volfwd_execute_driver_")
            _staging_src = _source_text("fclr_volfwd_staging_check_")
            _new_driver_raw = {k for k in _driver_true
                               if k not in VOL_FWD_BASELINE_DRIVER_CHECKS}
            _new_staging_raw = {k for k in _staging_true
                                if k not in VOL_FWD_BASELINE_STAGING_CHECKS}
            _new_driver = {k for k in _new_driver_raw
                           if _real_check(_driver_src, k)}
            _new_staging = {k for k in _new_staging_raw
                            if _real_check(_staging_src, k)}
            _new_checks = sorted(_new_driver | _new_staging)
            out["prep_new_check_names"] = _new_checks
            out["prep_unbacked_new_check_names"] = sorted(
                (_new_driver_raw - _new_driver)
                | (_new_staging_raw - _new_staging))
            _downloaded = None
            if isinstance(bf, dict):
                try:
                    _downloaded = int(bf.get("downloaded_verified") or 0)
                except Exception:
                    _downloaded = None
            out["prep_downloaded_verified"] = _downloaded
            _evidenced_downloads = 0
            if isinstance(bf, dict) and isinstance(bf.get("records"), list):
                for _rec in bf["records"]:
                    if not isinstance(_rec, dict):
                        continue
                    _sha = str(_rec.get("zip_sha256") or "")
                    if (_rec.get("action") == "DOWNLOADED_VERIFIED"
                            and len(_sha) == 64
                            and all(c in "0123456789abcdefABCDEF" for c in _sha)
                            and str(_rec.get("url") or "").startswith(
                                "https://data.binance.vision/")):
                        _evidenced_downloads += 1
            out["prep_download_records_evidenced"] = _evidenced_downloads
            _has_downloads = ((_downloaded or 0) > 0
                              and _evidenced_downloads == _downloaded)
            _deliverable = tc.get("new_tested_deliverable") if tc else None
            _has_deliverable = (
                bool(_new_checks)
                and isinstance(_deliverable, str)
                and bool(_deliverable.strip())
                and tc.get("new_deliverable_checks_passed") is True
            )
            if _missing_baseline:
                out["content_failures"].append(
                    "PREP_BASELINE_CHECKS_MISSING")
            if (_downloaded or 0) > 0 and not _has_downloads:
                out["content_failures"].append(
                    "PREP_DOWNLOAD_NOT_EVIDENCED_BY_RECORDS")
            if not (_has_downloads or _has_deliverable):
                out["content_failures"].append(
                    "PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE")
        if out["phase"] == "PREP":
            for _pfx in ("fclr_volfwd_eval_", "fclr_volfwd_recompute_"):
                if any(f.startswith(_pfx) and f.endswith(".json")
                       and _nonempty(f) for f in latest_files):
                    out["content_failures"].append(
                        f"PREP_OUTCOME_ARTIFACT_PRESENT:{_pfx}")
                    break
        if out["phase"] == "EXECUTE":
            rc = _load_json("fclr_volfwd_recompute_")
            if rc is None:
                out["content_failures"].append("RECOMPUTE_JSON_UNREADABLE")
            else:
                if str(rc.get("session_id", "")) != latest_sid:
                    out["content_failures"].append("RECOMPUTE_SESSION_MISMATCH")
                if str(rc.get("campaign_id", "")) != campaign_id:
                    out["content_failures"].append("RECOMPUTE_CAMPAIGN_MISMATCH")
                if rc.get("all_checks_match") is not True:
                    out["content_failures"].append("RECOMPUTE_NOT_MATCHED")
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
        and out["has_evidence_audit_alias"]
    )
    return out

def _vol_broad_state(handoff_text: str, latest_sid: str | None,
                     latest_files: list[str],
                     latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-BROAD-01 non-avoidance state.

    The repository name leads with "Funding-conditioned-volatility", but the
    leakage-robust volatility nulls (FCLR-011, FCLR-PANEL-FE-001) were all on a
    5-coin panel. The broad 342-coin ironflow_bulk panel has never been used for
    a direct funding-conditioned realized-volatility forecast. After this
    campaign starts, a post-start session must emit the on-disk source registry,
    the outcome-blind prereg freeze, the heavy broad-panel walk-forward
    evaluation triad (py+json+md), the independent stdlib recompute (py+json),
    the evidence audit (json+md), the gate-critical evidence_audit_ alias (json),
    and a non-empty trigger check. Trigger-only, prose-only, audit-only,
    prereg-only, verify-and-stop, arbitrary recompute_* sessions, zero-byte
    placeholders, and unreadable or non-conforming JSON fail closed. Sessions
    predating the campaign start are grandfathered so the handoff refresh that
    first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = VOL_BROAD_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-VOL-BROAD-{campaign_num:02d}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        hits = _matches(prefix, ".json")
        for name in hits:
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    def _number(value: object) -> bool:
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    def _sha256(name: str | None) -> str | None:
        p = _path(name) if name else None
        if not p:
            return None
        return hashlib.sha256(p.read_bytes()).hexdigest()

    tag = f"volbroad{campaign_num:02d}"
    campaign_id = f"FCLR-VOL-BROAD-{campaign_num:02d}"
    family = tuple(
        (prefix.replace("fclr_volbroad01_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in VOL_BROAD_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    matches: dict[tuple[str, str], list[str]] = {}
    for label, (prefix, suffix) in zip(required, family):
        hits = _matches(prefix, suffix)
        matches[(prefix, suffix)] = hits
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    source_prefix = f"fclr_{tag}_source_registry_"
    prereg_prefix = f"fclr_{tag}_prereg_"
    eval_prefix = f"fclr_{tag}_eval_"
    recompute_prefix = f"fclr_{tag}_recompute_"
    audit_prefix = f"fclr_{tag}_evidence_audit_"
    alias_prefix = "evidence_audit_"
    trigger_prefix = "trigger_check_"

    source, source_name = _json(source_prefix)
    prereg, _ = _json(prereg_prefix)
    evaluation, _ = _json(eval_prefix)
    recompute, _ = _json(recompute_prefix)
    evidence, _ = _json(audit_prefix)
    alias, _ = _json(alias_prefix)
    trigger, _ = _json(trigger_prefix)

    # All machine-readable artifacts must belong to this campaign and session.
    for label, data in (
        ("SOURCE", source),
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
        ("EVIDENCE_ALIAS", alias),
        ("TRIGGER", trigger),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Registry: prove that all three frozen datasets and their sidecars were
    # inventoried before outcomes were computed.
    if source is not None:
        datasets = source.get("datasets")
        if not isinstance(datasets, dict) or not {
            "candles_1h", "funding", "open_interest"
        }.issubset(datasets):
            out["content_failures"].append("SOURCE_DATASETS")
        integrity = source.get("input_integrity")
        if not isinstance(integrity, dict):
            out["content_failures"].append("SOURCE_INTEGRITY")
        else:
            if integrity.get("sha256_all_match") is not True:
                out["content_failures"].append("SOURCE_HASH_ASSERTION")
            if integrity.get("sha256_verified_bad") != 0:
                out["content_failures"].append("SOURCE_BAD_HASHES")
        files = source.get("files", source.get("input_sha256"))
        if not isinstance(files, (list, dict)) or len(files) < 54:
            out["content_failures"].append("SOURCE_FILE_COUNT")
        elif isinstance(files, list):
            valid_hashes = all(
                isinstance(entry, dict)
                and isinstance(entry.get("sha256"), str)
                and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
                and entry.get("sha_match") is not False
                for entry in files
            )
            if not valid_hashes:
                out["content_failures"].append("SOURCE_FILE_HASHES")

    # Prereg: freeze the outcome-blind design and bind it to the registry.
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or "walk_forward" not in str(
            design.get("kind", "")
        ):
            out["content_failures"].append("PREREG_WALK_FORWARD")
        train_frac = prereg.get(
            "train_frac", design.get("train_frac") if isinstance(design, dict) else None
        )
        if not _number(train_frac) or not 0 < train_frac < 1:
            out["content_failures"].append("PREREG_TRAIN_FRAC")
        purge = prereg.get(
            "purge_embargo_h",
            design.get("purge_embargo_h") if isinstance(design, dict) else None,
        )
        if not isinstance(purge, int) or purge < 1:
            out["content_failures"].append("PREREG_PURGE")
        floor = prereg.get("materiality_floor_rel_qlike")
        if not _number(floor) or floor <= 0:
            out["content_failures"].append("PREREG_MATERIALITY")
        hash_assertions = prereg.get("input_hash_assertions")
        registry_sha = prereg.get("source_registry_sha256")
        if registry_sha is None and isinstance(hash_assertions, dict):
            registry_sha = hash_assertions.get("source_registry_sha256")
        if registry_sha != _sha256(source_name):
            out["content_failures"].append("PREREG_SOURCE_HASH")

    # Evaluation: require a completed walk-forward run with real QLIKE/MSE
    # metrics for both the baseline and funding-conditioned candidate.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE", "NOT_SUPPORTED", "PROMOTED", "INCONCLUSIVE"
        }:
            out["content_failures"].append("EVAL_STATUS")
        if evaluation.get("holdout_opened") is not True:
            out["content_failures"].append("EVAL_HOLDOUT_NOT_OPENED")
        forecasts = evaluation.get("n_forecasts")
        if not isinstance(forecasts, int) or forecasts < 1:
            out["content_failures"].append("EVAL_FORECAST_COUNT")
        blocks = evaluation.get("n_test_blocks")
        if not isinstance(blocks, int) or blocks < 1:
            out["content_failures"].append("EVAL_BLOCK_COUNT")
        metrics = evaluation.get("metrics")
        if not isinstance(metrics, dict) or not {"baseline", "candidate"}.issubset(metrics):
            out["content_failures"].append("EVAL_METRICS_MODELS")
        else:
            for model in ("baseline", "candidate"):
                entry = metrics.get(model)
                if not isinstance(entry, dict):
                    out["content_failures"].append(f"EVAL_{model.upper()}_METRICS")
                    continue
                for metric in ("qlike", "mse"):
                    value = entry.get(metric)
                    if not _number(value) or value < 0:
                        out["content_failures"].append(
                            f"EVAL_{model.upper()}_{metric.upper()}"
                        )
        if not isinstance(evaluation.get("materiality_met"), bool):
            out["content_failures"].append("EVAL_MATERIALITY_FLAG")
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {"PROMOTED", "NOT_SUPPORTED", "INCONCLUSIVE"}:
            out["content_failures"].append("EVAL_VERDICT")
        elif verdict == "PROMOTED" and evaluation.get("materiality_met") is not True:
            out["content_failures"].append("EVAL_PROMOTION_WITHOUT_MATERIALITY")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")
        if recompute.get("n_checks") is None:
            out["content_failures"].append("RECOMPUTE_CHECK_COUNT")

    # Audit: require an explicit verdict and no unresolved blockers.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    # Gate-critical alias must be a substantive audit, not a duplicate stub.
    if alias is not None and evidence is not None:
        if alias.get("verdict") != evidence.get("verdict"):
            out["content_failures"].append("EVIDENCE_ALIAS_VERDICT_MISMATCH")
        if alias.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_ALIAS_NOT_PASSING")

    # Trigger: no external liquidation trigger is needed or can fire here.
    if trigger is not None:
        if trigger.get("external_trigger_required") is not False:
            out["content_failures"].append("TRIGGER_EXTERNAL_FLAG")
        if trigger.get("trigger_source") != "FROZEN_IRONFLOW_BULK":
            out["content_failures"].append("TRIGGER_SOURCE")
        if trigger.get("fired") is not False:
            out["content_failures"].append("TRIGGER_UNEXPECTED_FIRE")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _vol_corr_state(handoff_text: str, latest_sid: str | None,
                    latest_files: list[str],
                    latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-CORR-01 non-avoidance state.

    The broad-panel funding-conditioned realized-volatility forecast
    (FCLR-VOL-BROAD-01) is closed at broad scale (NOT_SUPPORTED). The next
    repo-name frontier is the Shek (2026) funding-extreme correction-time /
    correction-hazard pattern and its realized-volatility-regime dependence
    (RESEARCH_PROMPT.md section 3 secondary question) -- a distinct outcome
    family (correction time / hazard, not RV QLIKE). After this campaign
    starts, a post-start session must emit the on-disk source registry, the
    outcome-blind prereg freeze, the heavy event-study / survival evaluation
    triad (py+json+md), the independent stdlib recompute (py+json), the
    evidence audit (json+md), the gate-critical evidence_audit_ alias (json),
    and a non-empty trigger check. Trigger-only, prose-only, audit-only,
    prereg-only, verify-and-stop, arbitrary recompute_* sessions, zero-byte
    placeholders, and unreadable or non-conforming JSON fail closed. Sessions
    predating the campaign start are grandfathered so the handoff refresh that
    first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = VOL_CORR_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-VOL-CORR-{campaign_num:02d}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        hits = _matches(prefix, ".json")
        for name in hits:
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    def _number(value: object) -> bool:
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    def _sha256(name: str | None) -> str | None:
        p = _path(name) if name else None
        if not p:
            return None
        return hashlib.sha256(p.read_bytes()).hexdigest()

    tag = f"volcorr{campaign_num:02d}"
    campaign_id = f"FCLR-VOL-CORR-{campaign_num:02d}"
    family = tuple(
        (prefix.replace("fclr_volcorr01_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in VOL_CORR_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    matches: dict[tuple[str, str], list[str]] = {}
    for label, (prefix, suffix) in zip(required, family):
        hits = _matches(prefix, suffix)
        matches[(prefix, suffix)] = hits
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    source_prefix = f"fclr_{tag}_source_registry_"
    prereg_prefix = f"fclr_{tag}_prereg_"
    eval_prefix = f"fclr_{tag}_eval_"
    recompute_prefix = f"fclr_{tag}_recompute_"
    audit_prefix = f"fclr_{tag}_evidence_audit_"
    alias_prefix = "evidence_audit_"
    trigger_prefix = "trigger_check_"

    source, source_name = _json(source_prefix)
    prereg, _ = _json(prereg_prefix)
    evaluation, _ = _json(eval_prefix)
    recompute, _ = _json(recompute_prefix)
    evidence, _ = _json(audit_prefix)
    alias, _ = _json(alias_prefix)
    trigger, _ = _json(trigger_prefix)

    # All machine-readable artifacts must belong to this campaign and session.
    for label, data in (
        ("SOURCE", source),
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
        ("EVIDENCE_ALIAS", alias),
        ("TRIGGER", trigger),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Registry: prove that the frozen datasets and their sidecars were
    # inventoried before outcomes were computed.
    if source is not None:
        datasets = source.get("datasets")
        if not isinstance(datasets, dict) or not {
            "candles_1h", "funding", "open_interest"
        }.issubset(datasets):
            out["content_failures"].append("SOURCE_DATASETS")
        integrity = source.get("input_integrity")
        if not isinstance(integrity, dict):
            out["content_failures"].append("SOURCE_INTEGRITY")
        else:
            if integrity.get("sha256_all_match") is not True:
                out["content_failures"].append("SOURCE_HASH_ASSERTION")
            if integrity.get("sha256_verified_bad") != 0:
                out["content_failures"].append("SOURCE_BAD_HASHES")
        files = source.get("files", source.get("input_sha256"))
        if not isinstance(files, (list, dict)) or len(files) < 54:
            out["content_failures"].append("SOURCE_FILE_COUNT")
        elif isinstance(files, list):
            valid_hashes = all(
                isinstance(entry, dict)
                and isinstance(entry.get("sha256"), str)
                and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
                and entry.get("sha_match") is not False
                for entry in files
            )
            if not valid_hashes:
                out["content_failures"].append("SOURCE_FILE_HASHES")

    # Prereg: freeze the outcome-blind correction-study design and bind it to
    # the registry. The design kind must be an event-study / survival design,
    # not an RV-forecast walk-forward (that endpoint is closed).
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or not any(
            k in str(design.get("kind", "")).lower()
            for k in ("event_study", "survival", "hazard", "correction")
        ):
            out["content_failures"].append("PREREG_DESIGN_KIND")
        floor = prereg.get("materiality_floor_rel", prereg.get("materiality_floor"))
        if not _number(floor) or floor <= 0:
            out["content_failures"].append("PREREG_MATERIALITY")
        hash_assertions = prereg.get("input_hash_assertions")
        registry_sha = prereg.get("source_registry_sha256")
        if registry_sha is None and isinstance(hash_assertions, dict):
            registry_sha = hash_assertions.get("source_registry_sha256")
        if registry_sha != _sha256(source_name):
            out["content_failures"].append("PREREG_SOURCE_HASH")

    # Evaluation: require a completed correction-study run with a real event
    # count and numeric correction-time / hazard metrics for baseline and
    # candidate.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE", "NOT_SUPPORTED", "PROMOTED", "INCONCLUSIVE"
        }:
            out["content_failures"].append("EVAL_STATUS")
        if evaluation.get("holdout_opened") is not True:
            out["content_failures"].append("EVAL_HOLDOUT_NOT_OPENED")
        events = evaluation.get("n_events")
        if not isinstance(events, int) or events < 1:
            out["content_failures"].append("EVAL_EVENT_COUNT")
        metrics = evaluation.get("metrics")
        if not isinstance(metrics, dict) or not {"baseline", "candidate"}.issubset(
            metrics
        ):
            out["content_failures"].append("EVAL_METRICS_MODELS")
        else:
            for model in ("baseline", "candidate"):
                entry = metrics.get(model)
                if not isinstance(entry, dict):
                    out["content_failures"].append(f"EVAL_{model.upper()}_METRICS")
                    continue
                value = entry.get("median_correction_h")
                if not _number(value) or value < 0:
                    out["content_failures"].append(
                        f"EVAL_{model.upper()}_MEDIAN_CORRECTION_H"
                    )
        if not isinstance(evaluation.get("materiality_met"), bool):
            out["content_failures"].append("EVAL_MATERIALITY_FLAG")
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {"PROMOTED", "NOT_SUPPORTED", "INCONCLUSIVE"}:
            out["content_failures"].append("EVAL_VERDICT")
        elif verdict == "PROMOTED" and evaluation.get("materiality_met") is not True:
            out["content_failures"].append("EVAL_PROMOTION_WITHOUT_MATERIALITY")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")
        if recompute.get("n_checks") is None:
            out["content_failures"].append("RECOMPUTE_CHECK_COUNT")

    # Audit: require an explicit verdict and no unresolved blockers.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    # Gate-critical alias must be a substantive audit, not a duplicate stub.
    if alias is not None and evidence is not None:
        if alias.get("verdict") != evidence.get("verdict"):
            out["content_failures"].append("EVIDENCE_ALIAS_VERDICT_MISMATCH")
        if alias.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_ALIAS_NOT_PASSING")

    # Trigger: no external liquidation trigger is needed or can fire here.
    if trigger is not None:
        if trigger.get("external_trigger_required") is not False:
            out["content_failures"].append("TRIGGER_EXTERNAL_FLAG")
        if trigger.get("trigger_source") != "FROZEN_IRONFLOW_BULK":
            out["content_failures"].append("TRIGGER_SOURCE")
        if trigger.get("fired") is not False:
            out["content_failures"].append("TRIGGER_UNEXPECTED_FIRE")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _vol_stress_state(handoff_text: str, latest_sid: str | None,
                      latest_files: list[str],
                      latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-STRESS-01 non-avoidance state.

    The mean log-RV QLIKE forecast arm (FCLR-VOL-BROAD-01) and the
    funding-extreme correction-time / hazard arm (FCLR-VOL-CORR-01) are both
    closed NOT_SUPPORTED at broad scale. The remaining repo-name estimand is
    the volatility STRESS / tail-exceedance sub-target (RESEARCH_PROMPT.md
    section 3.1 / section 7 target 1): a distinct outcome family (tail
    classification, not mean QLIKE, not correction-time). After this campaign
    starts, a post-start session must emit the on-disk source registry, the
    outcome-blind prereg freeze, the heavy broad-panel stress-forecast
    evaluation triad (py+json+md), the independent stdlib recompute (py+json),
    the evidence audit (json+md), the gate-critical evidence_audit_ alias
    (json), and a non-empty trigger check. Trigger-only, prose-only, audit-only,
    prereg-only, verify-and-stop, arbitrary recompute_* sessions, zero-byte
    placeholders, and unreadable or non-conforming JSON fail closed. Sessions
    predating the campaign start are grandfathered so the handoff refresh that
    first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = VOL_STRESS_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-VOL-STRESS-{campaign_num:02d}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        hits = _matches(prefix, ".json")
        for name in hits:
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    def _number(value: object) -> bool:
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    def _sha256(name: str | None) -> str | None:
        p = _path(name) if name else None
        if not p:
            return None
        return hashlib.sha256(p.read_bytes()).hexdigest()

    tag = f"volstress{campaign_num:02d}"
    campaign_id = f"FCLR-VOL-STRESS-{campaign_num:02d}"
    family = tuple(
        (prefix.replace("fclr_volstress01_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in VOL_STRESS_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        hits = _matches(prefix, suffix)
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    source_prefix = f"fclr_{tag}_source_registry_"
    prereg_prefix = f"fclr_{tag}_prereg_"
    eval_prefix = f"fclr_{tag}_eval_"
    recompute_prefix = f"fclr_{tag}_recompute_"
    audit_prefix = f"fclr_{tag}_evidence_audit_"
    alias_prefix = "evidence_audit_"
    trigger_prefix = "trigger_check_"

    source, source_name = _json(source_prefix)
    prereg, _ = _json(prereg_prefix)
    evaluation, _ = _json(eval_prefix)
    recompute, _ = _json(recompute_prefix)
    evidence, _ = _json(audit_prefix)
    alias, _ = _json(alias_prefix)
    trigger, _ = _json(trigger_prefix)

    for label, data in (
        ("SOURCE", source),
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
        ("EVIDENCE_ALIAS", alias),
        ("TRIGGER", trigger),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Registry: prove the frozen datasets and their sidecars were inventoried
    # before outcomes were computed.
    if source is not None:
        datasets = source.get("datasets")
        if not isinstance(datasets, dict) or not {
            "candles_1h", "funding", "open_interest"
        }.issubset(datasets):
            out["content_failures"].append("SOURCE_DATASETS")
        integrity = source.get("input_integrity")
        if not isinstance(integrity, dict):
            out["content_failures"].append("SOURCE_INTEGRITY")
        else:
            if integrity.get("sha256_all_match") is not True:
                out["content_failures"].append("SOURCE_HASH_ASSERTION")
            if integrity.get("sha256_verified_bad") != 0:
                out["content_failures"].append("SOURCE_BAD_HASHES")
        files = source.get("files", source.get("input_sha256"))
        if not isinstance(files, (list, dict)) or len(files) < 54:
            out["content_failures"].append("SOURCE_FILE_COUNT")
        elif isinstance(files, list):
            valid_hashes = all(
                isinstance(entry, dict)
                and isinstance(entry.get("sha256"), str)
                and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
                and entry.get("sha_match") is not False
                for entry in files
            )
            if not valid_hashes:
                out["content_failures"].append("SOURCE_FILE_HASHES")

    # Prereg: freeze the outcome-blind stress-forecast design and bind it to the
    # registry. The design kind must be a forecast / classification / stress /
    # tail design (the stress sub-target), not the closed mean-QLIKE endpoint.
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or not any(
            k in str(design.get("kind", "")).lower()
            for k in ("forecast", "classification", "stress", "tail", "exceedance", "walk_forward")
        ):
            out["content_failures"].append("PREREG_DESIGN_KIND")
        floor = prereg.get("materiality_floor_rel", prereg.get("materiality_floor"))
        if not _number(floor) or floor <= 0:
            out["content_failures"].append("PREREG_MATERIALITY")
        hash_assertions = prereg.get("input_hash_assertions")
        registry_sha = prereg.get("source_registry_sha256")
        if registry_sha is None and isinstance(hash_assertions, dict):
            registry_sha = hash_assertions.get("source_registry_sha256")
        if registry_sha != _sha256(source_name):
            out["content_failures"].append("PREREG_SOURCE_HASH")

    # Evaluation: require a completed stress-forecast run with a real event /
    # forecast count and numeric baseline/candidate Brier (or log-loss) metrics.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE", "NOT_SUPPORTED", "PROMOTED", "INCONCLUSIVE"
        }:
            out["content_failures"].append("EVAL_STATUS")
        if evaluation.get("holdout_opened") is not True:
            out["content_failures"].append("EVAL_HOLDOUT_NOT_OPENED")
        n_events = evaluation.get("n_events", evaluation.get("n_forecasts"))
        if not isinstance(n_events, int) or n_events < 1:
            out["content_failures"].append("EVAL_EVENT_COUNT")
        metrics = evaluation.get("metrics")
        if not isinstance(metrics, dict) or not {"baseline", "candidate"}.issubset(
            metrics
        ):
            out["content_failures"].append("EVAL_METRICS_MODELS")
        else:
            for model in ("baseline", "candidate"):
                entry = metrics.get(model)
                if not isinstance(entry, dict):
                    out["content_failures"].append(f"EVAL_{model.upper()}_METRICS")
                    continue
                value = entry.get("brier", entry.get("log_loss"))
                if not _number(value) or value < 0:
                    out["content_failures"].append(
                        f"EVAL_{model.upper()}_BRIER"
                    )
        if not isinstance(evaluation.get("materiality_met"), bool):
            out["content_failures"].append("EVAL_MATERIALITY_FLAG")
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {"PROMOTED", "NOT_SUPPORTED", "INCONCLUSIVE"}:
            out["content_failures"].append("EVAL_VERDICT")
        elif verdict == "PROMOTED" and evaluation.get("materiality_met") is not True:
            out["content_failures"].append("EVAL_PROMOTION_WITHOUT_MATERIALITY")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")
        if recompute.get("n_checks") is None:
            out["content_failures"].append("RECOMPUTE_CHECK_COUNT")

    # Audit: require an explicit verdict and no unresolved blockers.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    # Gate-critical alias must be a substantive audit, not a duplicate stub.
    if alias is not None and evidence is not None:
        if alias.get("verdict") != evidence.get("verdict"):
            out["content_failures"].append("EVIDENCE_ALIAS_VERDICT_MISMATCH")
        if alias.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_ALIAS_NOT_PASSING")

    # Trigger: no external liquidation trigger is needed or can fire here.
    if trigger is not None:
        if trigger.get("external_trigger_required") is not False:
            out["content_failures"].append("TRIGGER_EXTERNAL_FLAG")
        if trigger.get("trigger_source") != "FROZEN_IRONFLOW_BULK":
            out["content_failures"].append("TRIGGER_SOURCE")
        if trigger.get("fired") is not False:
            out["content_failures"].append("TRIGGER_UNEXPECTED_FIRE")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _vol_jump_state(handoff_text: str, latest_sid: str | None,
                    latest_files: list[str],
                    latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-JUMP-01 non-avoidance state.

    The mean log-RV QLIKE arm (FCLR-VOL-BROAD-01), the correction-time / hazard
    arm (FCLR-VOL-CORR-01), and the volatility-STRESS / tail-exceedance arm
    (FCLR-VOL-STRESS-01) are all closed NOT_SUPPORTED at broad scale. The
    remaining repo-name estimand is the SIGNED JUMP / SEMIVARIANCE-ASYMMETRY
    sub-target: a distinct outcome family (jump / asymmetry, not mean QLIKE, not
    correction-time, not total-variance tail exceedance). After this campaign
    starts, a post-start session must emit the on-disk source registry, the
    outcome-blind prereg freeze, the heavy broad-panel jump-forecast evaluation
    triad (py+json+md), the independent stdlib recompute (py+json), the evidence
    audit (json+md), the gate-critical evidence_audit_ alias (json), and a
    non-empty trigger check. Trigger-only, prose-only, audit-only, prereg-only,
    verify-and-stop, arbitrary recompute_* sessions, zero-byte placeholders, and
    unreadable or non-conforming JSON fail closed. Sessions predating the
    campaign start are grandfathered so the handoff refresh that first announces
    the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = VOL_JUMP_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-VOL-JUMP-{campaign_num:02d}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        hits = _matches(prefix, ".json")
        for name in hits:
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    def _number(value: object) -> bool:
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    def _sha256(name: str | None) -> str | None:
        p = _path(name) if name else None
        if not p:
            return None
        return hashlib.sha256(p.read_bytes()).hexdigest()

    tag = f"voljump{campaign_num:02d}"
    campaign_id = f"FCLR-VOL-JUMP-{campaign_num:02d}"
    family = tuple(
        (prefix.replace("fclr_voljump01_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in VOL_JUMP_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        hits = _matches(prefix, suffix)
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    source_prefix = f"fclr_{tag}_source_registry_"
    prereg_prefix = f"fclr_{tag}_prereg_"
    eval_prefix = f"fclr_{tag}_eval_"
    recompute_prefix = f"fclr_{tag}_recompute_"
    audit_prefix = f"fclr_{tag}_evidence_audit_"
    alias_prefix = "evidence_audit_"
    trigger_prefix = "trigger_check_"

    source, source_name = _json(source_prefix)
    prereg, _ = _json(prereg_prefix)
    evaluation, _ = _json(eval_prefix)
    recompute, _ = _json(recompute_prefix)
    evidence, _ = _json(audit_prefix)
    alias, _ = _json(alias_prefix)
    trigger, _ = _json(trigger_prefix)

    for label, data in (
        ("SOURCE", source),
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
        ("EVIDENCE_ALIAS", alias),
        ("TRIGGER", trigger),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Registry: prove the frozen datasets and their sidecars were inventoried
    # before outcomes were computed.
    if source is not None:
        datasets = source.get("datasets")
        if not isinstance(datasets, dict) or not {
            "candles_1h", "funding", "open_interest"
        }.issubset(datasets):
            out["content_failures"].append("SOURCE_DATASETS")
        integrity = source.get("input_integrity")
        if not isinstance(integrity, dict):
            out["content_failures"].append("SOURCE_INTEGRITY")
        else:
            if integrity.get("sha256_all_match") is not True:
                out["content_failures"].append("SOURCE_HASH_ASSERTION")
            if integrity.get("sha256_verified_bad") != 0:
                out["content_failures"].append("SOURCE_BAD_HASHES")
        files = source.get("files", source.get("input_sha256"))
        if not isinstance(files, (list, dict)) or len(files) < 54:
            out["content_failures"].append("SOURCE_FILE_COUNT")
        elif isinstance(files, list):
            valid_hashes = all(
                isinstance(entry, dict)
                and isinstance(entry.get("sha256"), str)
                and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
                and entry.get("sha_match") is not False
                for entry in files
            )
            if not valid_hashes:
                out["content_failures"].append("SOURCE_FILE_HASHES")

    # Prereg: freeze the outcome-blind jump-forecast design and bind it to the
    # registry. The design kind must be a jump / asymmetry / bipower /
    # semivariance / forecast / classification design (the jump sub-target), not
    # the closed mean-QLIKE / correction-time / total-variance-tail endpoints.
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or not any(
            k in str(design.get("kind", "")).lower()
            for k in ("jump", "asymmetry", "bipower", "semivariance", "signed_jump", "downside")
        ):
            out["content_failures"].append("PREREG_DESIGN_KIND")
        floor = prereg.get("materiality_floor_rel", prereg.get("materiality_floor"))
        if not _number(floor) or floor <= 0:
            out["content_failures"].append("PREREG_MATERIALITY")
        hash_assertions = prereg.get("input_hash_assertions")
        registry_sha = prereg.get("source_registry_sha256")
        if registry_sha is None and isinstance(hash_assertions, dict):
            registry_sha = hash_assertions.get("source_registry_sha256")
        if registry_sha != _sha256(source_name):
            out["content_failures"].append("PREREG_SOURCE_HASH")

    # Evaluation: require a completed jump-forecast run with a real event /
    # forecast count and numeric baseline/candidate Brier (or log-loss) metrics.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE", "NOT_SUPPORTED", "PROMOTED", "INCONCLUSIVE"
        }:
            out["content_failures"].append("EVAL_STATUS")
        if evaluation.get("holdout_opened") is not True:
            out["content_failures"].append("EVAL_HOLDOUT_NOT_OPENED")
        n_events = evaluation.get("n_events", evaluation.get("n_forecasts"))
        if not isinstance(n_events, int) or n_events < 1:
            out["content_failures"].append("EVAL_EVENT_COUNT")
        metrics = evaluation.get("metrics")
        if not isinstance(metrics, dict) or not {"baseline", "candidate"}.issubset(
            metrics
        ):
            out["content_failures"].append("EVAL_METRICS_MODELS")
        else:
            for model in ("baseline", "candidate"):
                entry = metrics.get(model)
                if not isinstance(entry, dict):
                    out["content_failures"].append(f"EVAL_{model.upper()}_METRICS")
                    continue
                value = entry.get("brier", entry.get("log_loss"))
                if not _number(value) or value < 0:
                    out["content_failures"].append(
                        f"EVAL_{model.upper()}_BRIER"
                    )
        if not isinstance(evaluation.get("materiality_met"), bool):
            out["content_failures"].append("EVAL_MATERIALITY_FLAG")
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {"PROMOTED", "NOT_SUPPORTED", "INCONCLUSIVE"}:
            out["content_failures"].append("EVAL_VERDICT")
        elif verdict == "PROMOTED" and evaluation.get("materiality_met") is not True:
            out["content_failures"].append("EVAL_PROMOTION_WITHOUT_MATERIALITY")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")
        if recompute.get("n_checks") is None:
            out["content_failures"].append("RECOMPUTE_CHECK_COUNT")

    # Audit: require an explicit verdict and no unresolved blockers.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    # Gate-critical alias must be a substantive audit, not a duplicate stub.
    if alias is not None and evidence is not None:
        if alias.get("verdict") != evidence.get("verdict"):
            out["content_failures"].append("EVIDENCE_ALIAS_VERDICT_MISMATCH")
        if alias.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_ALIAS_NOT_PASSING")

    # Trigger: no external liquidation trigger is needed or can fire here.
    if trigger is not None:
        if trigger.get("external_trigger_required") is not False:
            out["content_failures"].append("TRIGGER_EXTERNAL_FLAG")
        if trigger.get("trigger_source") != "FROZEN_IRONFLOW_BULK":
            out["content_failures"].append("TRIGGER_SOURCE")
        if trigger.get("fired") is not False:
            out["content_failures"].append("TRIGGER_UNEXPECTED_FIRE")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _panel_fe_state(handoff_text: str, latest_sid: str | None,
                     latest_files: list[str],
                     latest_dir: Path | None = None) -> dict:
    """Return FCLR-PANEL-FE-001 non-avoidance state.

    After the panel fixed-effects funding-conditioning campaign starts, a
    post-start session must emit the outcome-blind prereg freeze, the panel-FE
    evaluation triad (py+json+md), the independent stdlib recompute (py+json),
    the evidence audit (json+md), and a trigger check. Trigger-only, prose-only,
    audit-only, or arbitrary recompute_* sessions fail closed. Sessions that
    predate the campaign start are grandfathered so the handoff refresh that
    announces the campaign remains green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = PANEL_FE_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-PANEL-FE-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (01 -> fclr_panelfe01_*, 02 -> fclr_panelfe02_*, ...). This keeps
    # the gate enforcing heavy work after PANEL-FE-01 closes instead of
    # deadlocking a PANEL-FE-02 session on impossible fclr_panelfe01_* names.
    tag = f"panelfe{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_panelfe01_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in PANEL_FE_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _contagion_state(handoff_text: str, latest_sid: str | None,
                     latest_files: list[str],
                     latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-CONTAGION-01 non-avoidance state.

    After the cross-coin liquidation-contagion campaign starts, a post-start
    session must emit the outcome-blind prereg freeze, the contagion evaluation
    triad (py+json+md), the independent stdlib recompute (py+json), the contagion
    evidence audit (json+md), the gate-critical evidence_audit_ alias (json), and
    a trigger check. Trigger-only, prose-only, audit-only, or arbitrary
    recompute_* sessions fail closed. Sessions that predate the campaign start
    are grandfathered so the handoff refresh that announces the campaign stays
    green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    all_matches = CONTAGION_CAMPAIGN_RE.findall(handoff_text or "")
    if not all_matches:
        return out
    # Bind only the highest-numbered CONTAGION campaign referenced in the
    # handoff; lower-numbered (completed) campaigns in the history table must
    # not bind their artifact family onto a later session. This keeps the gate
    # enforcing the *active* campaign instead of an already-closed one.
    max_num = max(int(num) for num, _ in all_matches)
    if max_num != 1:
        # A higher-numbered CONTAGION campaign (e.g. 002) supersedes this one;
        # its dedicated state function binds the heavy work.
        return out
    campaign_start = next(start for num, start in all_matches if int(num) == 1)
    out["campaign_id"] = f"FCLR-LIQ-CONTAGION-01-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number (always 01
    # here, since this branch only runs when 001 is the highest CONTAGION
    # campaign referenced in the handoff).
    tag = "contagion01"
    family = tuple(
        (prefix.replace("fclr_liq_contagion01_", f"fclr_liq_{tag}_"), suffix)
        for prefix, suffix in CONTAGION_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _contagion_002_state(handoff_text: str, latest_sid: str | None,
                         latest_files: list[str],
                         latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-CONTAGION-002 robustness-reconciliation state.

    FCLR-LIQ-CONTAGION-001 left a disclosed, unresolved methodological
    discrepancy (eval 11 edges vs recompute 58 edges; declared 2% per-edge
    materiality never computed). After this campaign starts, a post-start
    session must emit the outcome-blind prereg freeze, the heavy reconciliation
    evaluation triad (py+json+md), the independent stdlib recompute (py+json),
    the contagion evidence audit (json+md), the gate-critical evidence_audit_
    alias (json), and a trigger check, with no zero-byte placeholders.
    Trigger-only, prose-only, audit-only, verify-and-stop, or arbitrary
    recompute_* sessions fail closed. Sessions that predate the campaign start
    (incl. session_20261121T193000Z, the CONTAGION-001 session) are grandfathered
    so the handoff refresh that announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    all_matches = CONTAGION_002_CAMPAIGN_RE.findall(handoff_text or "")
    if not all_matches:
        return out
    # Bind only the highest-numbered CONTAGION campaign referenced in the
    # handoff; lower-numbered (completed) campaigns in the history table must
    # not bind their artifact family onto a later session. This keeps the gate
    # enforcing the *active* campaign instead of an already-closed one.
    campaign_num = max(int(num) for num, _ in all_matches)
    campaign_start = next(start for num, start in all_matches if int(num) == campaign_num)
    out["campaign_id"] = f"FCLR-LIQ-CONTAGION-{campaign_num:02d}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    # Only bind the reconciliation artifacts when the highest CONTAGION campaign
    # is the 002 robustness campaign (or a later ladder step). A handoff whose
    # highest campaign is 001 leaves required=False and defers to _contagion_state.
    out["required"] = campaign_num >= 2

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (02 -> fclr_liq_contagion02_*, 03 -> fclr_liq_contagion03_*, ...).
    tag = f"contagion{campaign_num:02d}"
    family = tuple(
        (prefix.replace("fclr_liq_contagion02_", f"fclr_liq_{tag}_"), suffix)
        for prefix, suffix in CONTAGION_002_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _live_archive_state(handoff_text: str, latest_sid: str | None,
                        latest_files: list[str],
                        latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIVE-ARCHIVE non-avoidance state.

    After the live-archive campaign starts, a post-start session must emit the
    outcome-blind source registry + verified-download evidence, the outcome-blind
    prereg freeze, the heavy 3-block confirmatory evaluation triad (py+json+md) on
    the newly downloaded archive data, the independent stdlib recompute (py+json),
    the evidence audit (json+md), the gate-critical evidence_audit_ alias (json),
    and a trigger check, with no zero-byte placeholders. Trigger-only,
    prose-only, source-probe-only, audit-only, and verify-and-stop sessions fail
    closed. Sessions that predate the campaign start are grandfathered so the
    handoff refresh that announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = LIVE_ARCHIVE_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LIVE-ARCHIVE-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (01 -> fclr_live_archive01_*, 02 -> fclr_live_archive02_*, ...).
    # The base LIVE_ARCHIVE_REQUIRED prefixes are numberless
    # (fclr_live_archive_source_registry_, ...), so the ladder must inject the
    # campaign number after the ``fclr_live_archive`` stem. The previous code
    # replaced ``fclr_live_archive01_`` (which never matched the numberless
    # base), so a FCLR-LIVE-ARCHIVE-02 session that correctly wrote
    # ``fclr_live_archive02_*`` files deadlocked forever against an impossible
    # ``fclr_live_archive_*`` demand. The shared non-campaign prefixes
    # (evidence_audit_, trigger_check_) are left untouched.
    tag = f"live_archive{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_live_archive_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_live_archive_")
        else (prefix, suffix)
        for prefix, suffix in LIVE_ARCHIVE_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _vol_oi_state(handoff_text: str, latest_sid: str | None,
                  latest_files: list[str],
                  latest_dir: Path | None = None) -> dict:
    """Return FCLR-VOL-OI-01 non-avoidance state.

    After the broad-panel open-interest + observed-liquidation funding-
    conditioned volatility campaign starts, a post-start session cannot satisfy
    the gate with a trigger-only, prose-only, source-probe-only, audit-only,
    prereg-only, verify-and-stop, or arbitrary recompute_* session. It must emit
    the on-disk source registry, the outcome-blind prereg freeze, the heavy
    broad-panel OI+liq walk-forward evaluation triad (py+json+md), the
    independent stdlib recompute (py+json), the evidence audit (json+md), the
    gate-critical evidence_audit_ alias (json), and a non-empty trigger check
    (json), with no zero-byte placeholders. Sessions predating the campaign
    start are grandfathered so the handoff refresh that announces the campaign
    stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = VOL_OI_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-VOL-OI-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (01 -> fclr_voloi01_*, 02 -> fclr_voloi02_*, ...).
    tag = f"voloi{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_voloi01_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_voloi01_")
        else (prefix, suffix)
        for prefix, suffix in VOL_OI_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _signal_existence_state(handoff_text: str, latest_sid: str | None,
                            latest_files: list[str],
                            latest_dir: Path | None = None) -> dict:
    """Return FCLR-SIGNAL-EXISTENCE-01 non-avoidance state.

    After the cross-fitted non-parametric signal-existence / oracle-upper-bound
    campaign starts, a post-start session cannot satisfy the gate with a
    trigger-only, prose-only, source-probe-only, audit-only, prereg-only,
    verify-and-stop, or arbitrary recompute_* session. It must emit the on-disk
    source registry, the outcome-blind prereg freeze, the heavy evaluation triad
    (py+json+md) covering BOTH the volatility half and the liquidation half,
    the independent stdlib recompute (py+json), the evidence audit (json+md),
    the gate-critical evidence_audit_ alias (json), and a non-empty trigger
    check (json), with no zero-byte placeholders. The first announcement refresh
    is grandfathered, but a later refresh-only session is not: once the handoff
    refresh timestamp advances beyond the campaign start, the latest session
    must contain the heavy package.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "handoff_refresh_utc": None,
        "refresh_only": False,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = SIGNAL_EXISTENCE_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(1)
    out["campaign_id"] = f"FCLR-SIGNAL-EXISTENCE-01-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if SIGNAL_EXISTENCE_02_CAMPAIGN_RE.search(handoff_text or ""):
        out["artifact_family"] = "SUPERSEDED_BY_02"
        return out
    refresh = _HANDOFF_REFRESH_RE.search(handoff_text or "")
    if refresh:
        out["handoff_refresh_utc"] = refresh.group(1)
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    refresh_utc = out["handoff_refresh_utc"]
    out["refresh_only"] = bool(
        refresh_utc and refresh_utc > campaign_start and latest_utc <= campaign_start
    )
    if latest_utc <= campaign_start and not out["refresh_only"]:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in SIGNAL_EXISTENCE_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, SIGNAL_EXISTENCE_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _signal_existence_02_state(handoff_text: str, latest_sid: str | None,
                               latest_files: list[str],
                               latest_dir: Path | None = None) -> dict:
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "handoff_refresh_utc": None,
        "refresh_only": False,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = SIGNAL_EXISTENCE_02_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(1)
    out["campaign_id"] = f"FCLR-SIGNAL-EXISTENCE-02-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    refresh = _HANDOFF_REFRESH_RE.search(handoff_text or "")
    if refresh:
        out["handoff_refresh_utc"] = refresh.group(1)
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    refresh_utc = out["handoff_refresh_utc"]
    out["refresh_only"] = bool(
        refresh_utc and refresh_utc > campaign_start and latest_utc <= campaign_start
    )
    if latest_utc <= campaign_start and not out["refresh_only"]:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in SIGNAL_EXISTENCE_02_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, SIGNAL_EXISTENCE_02_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _joint_stress_regime_state(handoff_text: str, latest_sid: str | None,
                               latest_files: list[str],
                               latest_dir: Path | None = None) -> dict:
    """Return FCLR-JOINT-STRESS-REGIME-01 non-avoidance state.

    After the joint funding-conditioned volatility∧liquidation stress-regime
    transition campaign starts, a post-start session cannot satisfy the gate with
    a trigger-only, prose-only, source-probe-only, audit-only, prereg-only,
    verify-and-stop, or arbitrary recompute_* session. It must emit the on-disk
    source registry, the outcome-blind prereg freeze, the heavy joint stress-regime
    walk-forward evaluation triad (py+json+md), the independent stdlib recompute
    (py+json), the evidence audit (json+md), the gate-critical evidence_audit_
    alias (json), and a non-empty trigger check (json), with no zero-byte
    placeholders. Sessions predating the campaign start are grandfathered so the
    handoff refresh that announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = JOINT_STRESS_REGIME_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-JOINT-STRESS-REGIME-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (01 -> fclr_jointstress01_*, 02 -> fclr_jointstress02_*, ...).
    tag = f"jointstress{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_jointstress01_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_jointstress01_")
        else (prefix, suffix)
        for prefix, suffix in JOINT_STRESS_REGIME_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _joint_tail_dep_state(handoff_text: str, latest_sid: str | None,
                              latest_files: list[str],
                              latest_dir: Path | None = None) -> dict:
    """Return FCLR-JOINT-TAIL-DEPENDENCE non-avoidance state.

    After the joint upper-tail dependence campaign starts, a post-start session
    cannot satisfy the gate with a trigger-only, prose-only, source-probe-only,
    audit-only, prereg-only, verify-and-stop, or arbitrary recompute_* session.
    It must emit the on-disk source registry, the outcome-blind prereg freeze,
    the heavy tail-dependence walk-forward evaluation triad (py+json+md), the
    independent stdlib recompute (py+json), the evidence audit (json+md), the
    gate-critical evidence_audit_ alias (json), and a non-empty trigger check
    (json), with no zero-byte placeholders. Sessions predating the campaign
    start are grandfathered so the handoff refresh that announces the campaign
    stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = JOINT_TAIL_DEP_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    out["campaign_id"] = (
        f"FCLR-JOINT-TAIL-DEPENDENCE-{campaign_num:02d}-{campaign_start}"
    )
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    tag = f"jointtail{campaign_num:02d}"
    family = tuple(
        (prefix.replace("fclr_jointtail01_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_jointtail01_")
        else (prefix, suffix)
        for prefix, suffix in JOINT_TAIL_DEP_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _next_source_verify_state(handoff_text: str, latest_sid: str | None,
                              latest_files: list[str],
                              latest_dir: Path | None = None) -> dict:
    """Return FCLR-NEXT-SOURCE-VERIFY-01 non-avoidance state.

    After the materially-different free-source campaign starts (start UTC
    20261122T013100Z), a post-start session cannot satisfy the gate with an
    arbitrary recompute_* artifact, a trigger-check-only session, a
    source-probe-only session, or a verify-and-stop session. It must emit the
    full FCLR-NEXT-SOURCE-VERIFY-01 artifact set. Sessions predating the
    campaign start are grandfathered so this handoff refresh stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = NEXT_SOURCE_VERIFY_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-NEXT-SOURCE-VERIFY-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    tag = f"next_source_verify{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_next_source_verify_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_next_source_verify_")
        else (prefix, suffix)
        for prefix, suffix in NEXT_SOURCE_VERIFY_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, NEXT_SOURCE_VERIFY_REQUIRED):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _tracks01_state(handoff_text: str, latest_sid: str | None,
                    latest_files: list[str],
                    latest_dir: Path | None = None) -> dict:
    """Return FCLR-TRACKA-SOURCE-AUDIT-01 non-avoidance state.

    After the Track A source viability audit campaign starts, a post-start
    session must emit the source registry + probe triad, the outcome-blind
    viability decision, the pivot prereg, the HEAVY evaluation triad
    (fclr_tracks01_eval_ py+json+md), the independent stdlib recompute
    (fclr_tracks01_recompute_ py+json), the evidence audit, the gate-critical
    evidence_audit_ alias, and a trigger check. Trigger-only, prose-only,
    source-probe-only, audit-only, prereg-only, verify-and-stop sessions and
    zero-byte placeholders fail closed: the heavy quantitative evaluation runs
    in the SAME session and cannot be deferred. Sessions predating the campaign
    start are grandfathered so the handoff refresh that announces the campaign
    stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = TRACKA_SOURCE_AUDIT_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-TRACKA-SOURCE-AUDIT-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    # Ladder-aware: bind the artifact family to the campaign number in the
    # handoff (01 -> fclr_tracks01_*, 02 -> fclr_tracks02_*, ...).
    tag = f"tracks{int(m.group(1)):02d}"
    family = tuple(
        (prefix.replace("fclr_tracks01_", f"fclr_{tag}_"), suffix)
        if prefix.startswith("fclr_tracks01_")
        else (prefix, suffix)
        for prefix, suffix in TRACKA_SOURCE_AUDIT_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _liq_xsec_broad_state(handoff_text: str, latest_sid: str | None,
                         latest_files: list[str],
                         latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-XSEC-BROAD-01 non-avoidance state.

    After the broad-universe cross-sectional liquidation-risk generalization
    campaign starts, a post-start session must emit the on-disk source registry,
    the outcome-blind prereg, the HEAVY evaluation triad
    (fclr_liqxsecbroad01_eval_ py+json+md), the independent stdlib recompute
    (fclr_liqxsecbroad01_recompute_ py+json), the evidence audit, the gate-
    critical evidence_audit_ alias, and a trigger check. Trigger-only, prose-only,
    source-probe-only, audit-only, prereg-only, verify-and-stop sessions and
    zero-byte placeholders fail closed. Sessions predating the campaign start are
    grandfathered so the handoff refresh that announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = LIQ_XSEC_BROAD_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LIQ-XSEC-BROAD-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in LIQ_XSEC_BROAD_REQUIRED]
    out["artifact_family"] = "liqxsecbroad01"
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, LIQ_XSEC_BROAD_REQUIRED):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _broad_ts_state(handoff_text: str, latest_sid: str | None,
                    latest_files: list[str],
                    latest_dir: Path | None = None) -> dict:
    """Return FCLR-LIQ-XSEC-BROAD-TS-01 non-avoidance state.

    After the temporal-stability campaign starts, a post-start session cannot
    satisfy the gate with a trigger-only, prose-only, audit-only, prereg-only,
    verify-and-stop, or arbitrary recompute_* session. It must emit the
    outcome-blind temporal-stability prereg, the heavy rolling-window evaluation
    triad, the independent stdlib recompute, the evidence audit, the gate-critical
    evidence_audit_ alias, and a trigger check, with no zero-byte placeholders.
    Sessions predating the campaign start are grandfathered so this handoff
    refresh stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = BROAD_TS_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-LIQ-XSEC-BROAD-TS-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in BROAD_TS_REQUIRED]
    out["artifact_family"] = "liqxsecbroad01_ts"
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, BROAD_TS_REQUIRED):
        matches = _matches(prefix, suffix)
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _pooled_state(handoff_text: str, latest_sid: str | None,
                  latest_files: list[str],
                  latest_dir: Path | None = None) -> dict:
    """Return FCLR-POOLED-001 non-avoidance state.

    The pooled chronological OOS campaign breaks the broken "3 contiguous
    30-day funding-backed blocks" deadlock by running a heavy pooled design on
    the on-disk ironflow bulk data (18 months, 342 coins, 3.6M candles). After
    this campaign starts, a post-start session cannot satisfy the gate with a
    trigger-only, prose-only, source-probe-only, audit-only, verify-and-stop, or
    arbitrary recompute_* session. It must emit the full FCLR-POOLED artifact
    set. Sessions predating the campaign start are grandfathered so this
    handoff refresh stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = POOLED_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-POOLED-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    tag = f"pooled{int(m.group(1)):03d}"
    family = tuple(
        (prefix.replace("fclr_pooled_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_pooled_")
        else (prefix, suffix)
        for prefix, suffix in POOLED_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    # Match against the transformed per-campaign family (e.g. fclr_pooled001_*),
    # NOT the untransformed POOLED_REQUIRED prefixes. The frontier and the
    # tag/family machinery both mandate the fclr_pooled001_* naming; zipping the
    # loop against POOLED_REQUIRED made a correct heavy session fail the gate
    # because its files (fclr_pooled001_*) did not start with fclr_pooled_*.
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _pooled_audit_state(handoff_text: str, latest_sid: str | None,
                        latest_files: list[str],
                        latest_dir: Path | None = None) -> dict:
    """Return FCLR-POOLED-AUDIT non-avoidance state.

    FCLR-POOLED-001 is complete with an honest NOT_SUPPORTED verdict. The next
    heavy campaign is an adversarial leakage/quality audit of that pooled panel,
    not another prose-only status update. After it starts, a post-start session
    must emit the outcome-blind audit prereg, the audit implementation/result/
    report triad, the independent stdlib recompute, the audit evidence package,
    the gate-critical evidence_audit_ alias, and a trigger check. Zero-byte and
    generic recompute/audit placeholders fail closed. Pre-start sessions are
    grandfathered so this handoff refresh remains green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = POOLED_AUDIT_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-POOLED-AUDIT-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    tag = f"pooled_audit{int(m.group(1)):03d}"
    family = tuple(
        (prefix.replace("fclr_pooled_audit_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_pooled_audit_")
        else (prefix, suffix)
        for prefix, suffix in POOLED_AUDIT_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _pooled_robust_state(handoff_text: str, latest_sid: str | None,
                         latest_files: list[str],
                         latest_dir: Path | None = None) -> dict:
    """Return FCLR-POOLED-ROBUST non-avoidance state.

    FCLR-POOLED-AUDIT-001 left concrete, disclosed quality gaps (d2 no 48h
    purge+embargo; d10 overlapping outcomes; d4 mark/index tolerance; d6/d7
    delisting/survivorship; d9 threshold drift). The next heavy campaign is a
    leakage-hardened re-confirmation on the same on-disk ironflow bulk panel, not
    another verify-and-stop status update. After it starts, a post-start session
    must emit the outcome-blind robustness prereg, the heavy robustness recompute
    triad, the independent stdlib recompute, the evidence audit, the gate-critical
    evidence_audit_ alias, and a trigger check. Zero-byte and generic
    recompute/audit placeholders fail closed. Pre-start sessions are grandfathered
    so this handoff refresh remains green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = POOLED_ROBUST_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-POOLED-ROBUST-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    tag = f"pooled_robust{int(m.group(1)):03d}"
    family = tuple(
        (prefix.replace("fclr_pooled_robust_", f"fclr_{tag}_", 1), suffix)
        if prefix.startswith("fclr_pooled_robust_")
        else (prefix, suffix)
        for prefix, suffix in POOLED_ROBUST_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        matches = sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )
        if not matches:
            out["missing_required_artifacts"].append(label)
            continue
        if not any(_nonempty(name) for name in matches):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )
    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and out["has_trigger_check"]
    )
    return out


def _gap_tracka_state(handoff_text: str, latest_sid: str | None,
                      latest_files: list[str],
                      latest_dir: Path | None = None) -> dict:
    """Return FCLR-GAP-TRACKA-01 non-avoidance state.

    The frontier rank-0 gap (complete observed on-chain ironflow liquidations,
    2025-05..2026-04, data READY) is the only unblocked high-priority campaign.
    After it starts, a post-start session cannot satisfy the gate with a
    trigger-only, prose-only, audit-only, prereg-only, verify-and-stop, or
    arbitrary recompute_* session. It must emit the outcome-blind prereg freeze,
    the heavy 3-block confirmatory evaluation triad (py+json+md), the independent
    stdlib recompute (py+json), the evidence audit (json+md), the gate-critical
    evidence_audit_ alias (json), and a non-empty trigger check (json), with no
    zero-byte placeholders and with content checks that fail closed on
    placeholders. Sessions predating the campaign start are grandfathered so the
    handoff refresh that first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = GAP_TRACKA_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    # Skip campaign 03 — it has its own special validation (_gap_tracka_03_state)
    # with different artifact requirements (includes source registry).
    if campaign_num == 3:
        return out
    out["campaign_id"] = f"FCLR-GAP-TRACKA-{campaign_num:02d}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        hits = _matches(prefix, ".json")
        for name in hits:
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    def _number(value: object) -> bool:
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    tag = f"gapt{campaign_num:02d}"
    campaign_id = out.get("campaign_id", f"FCLR-GAP-TRACKA-{campaign_num:02d}")
    family = tuple(
        (prefix.replace(f"fclr_gapt{campaign_num:02d}_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in GAP_TRACKA_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        hits = _matches(prefix, suffix)
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    source_prefix = f"fclr_{tag}_source_registry_"
    prereg_prefix = f"fclr_{tag}_prereg_"
    eval_prefix = f"fclr_{tag}_eval_"
    recompute_prefix = f"fclr_{tag}_recompute_"
    audit_prefix = f"fclr_{tag}_evidence_audit_"
    alias_prefix = "evidence_audit_"
    trigger_prefix = "trigger_check_"

    prereg, _ = _json(prereg_prefix)
    evaluation, _ = _json(eval_prefix)
    recompute, _ = _json(recompute_prefix)
    evidence, _ = _json(audit_prefix)
    alias, _ = _json(alias_prefix)
    trigger, _ = _json(trigger_prefix)

    # All machine-readable artifacts must belong to this campaign and session.
    for label, data in (
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
        ("EVIDENCE_ALIAS", alias),
        ("TRIGGER", trigger),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Prereg: outcome-blind, frozen before outcomes, 3-block walk-forward design.
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or "walk_forward" not in str(
            design.get("kind", "")
        ):
            out["content_failures"].append("PREREG_WALK_FORWARD")

    # Evaluation: completed confirmatory run with a concrete verdict.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE",
            "NOT_SUPPORTED",
            "PROMOTED",
            "INCONCLUSIVE",
        }:
            out["content_failures"].append("EVAL_STATUS")
        if evaluation.get("holdout_opened") is not True:
            out["content_failures"].append("EVAL_HOLDOUT_NOT_OPENED")
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {"PROMOTED", "NOT_SUPPORTED", "INCONCLUSIVE"}:
            out["content_failures"].append("EVAL_VERDICT")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")

    # Audit: explicit verdict, passing, no unresolved blockers, verdict matches eval.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    if alias is not None and evidence is not None:
        if alias.get("verdict") != evidence.get("verdict"):
            out["content_failures"].append("EVIDENCE_ALIAS_VERDICT_MISMATCH")
        if alias.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_ALIAS_NOT_PASSING")

    # Trigger: no external liquidation trigger is needed or can fire here.
    if trigger is not None:
        if trigger.get("external_trigger_required") is not False:
            out["content_failures"].append("TRIGGER_EXTERNAL_FLAG")
        if trigger.get("fired") is not False:
            out["content_failures"].append("TRIGGER_UNEXPECTED_FIRE")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _gap_tracka_03_state(handoff_text: str, latest_sid: str | None,
                          latest_files: list[str],
                          latest_dir: Path | None = None) -> dict:
    """Return FCLR-GAP-TRACKA-03 non-avoidance state.

    The discrete-time liquidation hazard / time-to-event confirmatory campaign
    (distinct estimand from closed QLIKE / rank-IC terminals) executes on the
    frozen panel 2025-06..2026-04. After it starts, a post-start session cannot
    satisfy the gate with a trigger-only, prose-only, source-probe-only,
    audit-only, prereg-only, verify-and-stop, or arbitrary recompute_* session.
    It must emit the on-disk source registry, the outcome-blind prereg freeze,
    the heavy discrete-time hazard evaluation triad, the independent stdlib
    recompute, the evidence audit, the gate-critical evidence_audit_ alias, and
    a non-empty trigger check, with no zero-byte placeholders and content checks
    that fail closed. Sessions predating the campaign start are grandfathered so
    the handoff refresh that first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = GAP_TRACKA_03_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(1)
    out["campaign_id"] = f"FCLR-GAP-TRACKA-03-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        hits = _matches(prefix, ".json")
        for name in hits:
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    def _number(value: object) -> bool:
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    def _sha256(name: str | None) -> str | None:
        p = _path(name) if name else None
        if not p:
            return None
        return hashlib.sha256(p.read_bytes()).hexdigest()

    tag = "gapt03"
    campaign_id = out.get("campaign_id", "FCLR-GAP-TRACKA-03")
    family = tuple(
        (prefix.replace("fclr_gapt03_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in GAP_TRACKA_03_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        hits = _matches(prefix, suffix)
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    source_prefix = f"fclr_{tag}_source_registry_"
    prereg_prefix = f"fclr_{tag}_prereg_"
    eval_prefix = f"fclr_{tag}_eval_"
    recompute_prefix = f"fclr_{tag}_recompute_"
    audit_prefix = f"fclr_{tag}_evidence_audit_"
    alias_prefix = "evidence_audit_"
    trigger_prefix = "trigger_check_"

    source, source_name = _json(source_prefix)
    prereg, _ = _json(prereg_prefix)
    evaluation, _ = _json(eval_prefix)
    recompute, _ = _json(recompute_prefix)
    evidence, _ = _json(audit_prefix)
    alias, _ = _json(alias_prefix)
    trigger, _ = _json(trigger_prefix)

    # All machine-readable artifacts must belong to this campaign and session.
    for label, data in (
        ("SOURCE", source),
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
        ("EVIDENCE_ALIAS", alias),
        ("TRIGGER", trigger),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Source registry: prove the frozen datasets and their sidecars were
    # inventoried before outcomes were computed.
    if source is not None:
        datasets = source.get("datasets")
        if not isinstance(datasets, dict) or not {
            "candles_1h", "funding", "open_interest"
        }.issubset(datasets):
            out["content_failures"].append("SOURCE_DATASETS")
        integrity = source.get("input_integrity")
        if not isinstance(integrity, dict):
            out["content_failures"].append("SOURCE_INTEGRITY")
        else:
            if integrity.get("sha256_all_match") is not True:
                out["content_failures"].append("SOURCE_HASH_ASSERTION")
            if integrity.get("sha256_verified_bad") != 0:
                out["content_failures"].append("SOURCE_BAD_HASHES")
        files = source.get("files", source.get("input_sha256"))
        if not isinstance(files, (list, dict)) or len(files) < 54:
            out["content_failures"].append("SOURCE_FILE_COUNT")
        elif isinstance(files, list):
            valid_hashes = all(
                isinstance(entry, dict)
                and isinstance(entry.get("sha256"), str)
                and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
                and entry.get("sha_match") is not False
                for entry in files
            )
            if not valid_hashes:
                out["content_failures"].append("SOURCE_FILE_HASHES")

    # Prereg: outcome-blind, frozen before outcomes, walk-forward design.
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or "walk_forward" not in str(
            design.get("kind", "")
        ):
            out["content_failures"].append("PREREG_WALK_FORWARD")
        floor = prereg.get("materiality_floor_rel", prereg.get("materiality_floor"))
        if not _number(floor) or floor <= 0:
            out["content_failures"].append("PREREG_MATERIALITY")
        registry_sha = prereg.get("source_registry_sha256")
        hash_assertions = prereg.get("input_hash_assertions")
        if registry_sha is None and isinstance(hash_assertions, dict):
            registry_sha = hash_assertions.get("source_registry_sha256")
        if registry_sha != _sha256(source_name):
            out["content_failures"].append("PREREG_SOURCE_HASH")

    # Evaluation: completed confirmatory run with a concrete verdict on the
    # discrete-time hazard estimand.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE",
            "NOT_SUPPORTED",
            "PROMOTED",
            "INCONCLUSIVE",
        }:
            out["content_failures"].append("EVAL_STATUS")
        if evaluation.get("holdout_opened") is not True:
            out["content_failures"].append("EVAL_HOLDOUT_NOT_OPENED")
        n_events = evaluation.get("n_events", evaluation.get("n_forecasts"))
        if not isinstance(n_events, int) or n_events < 1:
            out["content_failures"].append("EVAL_EVENT_COUNT")
        metrics = evaluation.get("metrics")
        if not isinstance(metrics, dict) or not {"baseline", "candidate"}.issubset(
            metrics
        ):
            out["content_failures"].append("EVAL_METRICS_MODELS")
        else:
            for model in ("baseline", "candidate"):
                entry = metrics.get(model)
                if not isinstance(entry, dict):
                    out["content_failures"].append(f"EVAL_{model.upper()}_METRICS")
                    continue
                value = entry.get("brier", entry.get("log_loss"))
                if not _number(value) or value < 0:
                    out["content_failures"].append(
                        f"EVAL_{model.upper()}_BRIER"
                    )
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {"PROMOTED", "NOT_SUPPORTED", "INCONCLUSIVE"}:
            out["content_failures"].append("EVAL_VERDICT")
        elif verdict == "PROMOTED" and evaluation.get("materiality_met") is not True:
            out["content_failures"].append("EVAL_PROMOTION_WITHOUT_MATERIALITY")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")

    # Audit: explicit verdict, passing, no unresolved blockers, verdict matches
    # eval.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    # Gate-critical alias must be a substantive audit, not a duplicate stub.
    if alias is not None and evidence is not None:
        if alias.get("verdict") != evidence.get("verdict"):
            out["content_failures"].append("EVIDENCE_ALIAS_VERDICT_MISMATCH")
        if alias.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_ALIAS_NOT_PASSING")

    # Trigger: no external liquidation trigger is needed or can fire here.
    if trigger is not None:
        if trigger.get("external_trigger_required") is not False:
            out["content_failures"].append("TRIGGER_EXTERNAL_FLAG")
        if trigger.get("trigger_source") != "FROZEN_IRONFLOW_BULK":
            out["content_failures"].append("TRIGGER_SOURCE")
        if trigger.get("fired") is not False:
            out["content_failures"].append("TRIGGER_UNEXPECTED_FIRE")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _gap_tracka_03_calib_state(handoff_text: str, latest_sid: str | None,
                               latest_files: list[str],
                               latest_dir: Path | None = None) -> dict:
    """Return FCLR-GAP-TRACKA-03-CALIBRATION-DECISION non-avoidance state.

    FCLR-GAP-TRACKA-03 is TERMINAL PROMOTED on discrimination, but C2
    calibration degrades vs B1 in both implementations. This campaign is the
    mandatory deployment-readiness follow-up. After it starts, a post-start
    session cannot satisfy the gate with a trigger-only, prose-only,
    source-probe-only, audit-only, prereg-only, verify-and-stop, or arbitrary
    recompute_* session. It must emit the outcome-blind calibration prereg
    freeze, the heavy calibration + decision-curve evaluation triad, the
    independent stdlib recompute (all_checks_match=true), the calibration
    evidence audit, the gate-critical evidence_audit_ alias, and a non-empty
    trigger check, with no zero-byte placeholders and content checks that fail
    closed. Sessions predating the campaign start are grandfathered.

    The generic ``evidence_audit_`` alias and ``trigger_check_`` are shared with
    the parent FCLR-GAP-TRACKA-03 binder (which pins their experiment_id to the
    parent campaign); here they are required for presence/non-emptiness only, so
    the two binders never demand contradictory experiment_id values from one file.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = GAP_TRACKA_03_CALIB_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(1)
    out["campaign_id"] = f"FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        for name in _matches(prefix, ".json"):
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    def _number(value: object) -> bool:
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in GAP_TRACKA_03_CALIB_REQUIRED]
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, GAP_TRACKA_03_CALIB_REQUIRED):
        hits = _matches(prefix, suffix)
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    campaign_id = out["campaign_id"]
    prereg, _ = _json("fclr_gapt03_calib_prereg_")
    evaluation, _ = _json("fclr_gapt03_calib_eval_")
    recompute, _ = _json("fclr_gapt03_calib_recompute_")
    evidence, _ = _json("fclr_gapt03_calib_evidence_audit_")

    # The four campaign-specific JSON artifacts must belong to this campaign and
    # the latest session (the shared alias/trigger are exempt; see docstring).
    for label, data in (
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Prereg: outcome-blind, frozen before outcomes, walk-forward design, a
    # declared materiality floor, and a non-empty recalibrator + decision rule.
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or "walk_forward" not in str(
            design.get("kind", "")
        ):
            out["content_failures"].append("PREREG_WALK_FORWARD")
        floor = prereg.get("materiality_floor_rel", prereg.get("materiality_floor"))
        if not _number(floor) or floor <= 0:
            out["content_failures"].append("PREREG_MATERIALITY")
        recalibrators = prereg.get("recalibrators")
        if not isinstance(recalibrators, list) or not recalibrators:
            out["content_failures"].append("PREREG_RECALIBRATORS")
        if not str(prereg.get("decision_rule", "")).strip():
            out["content_failures"].append("PREREG_DECISION_RULE")

    # Evaluation: completed run with a concrete deployment decision and the
    # calibration metrics (ECE/Brier/log-loss) for baseline and candidate.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE",
            "PROMOTED",
            "NOT_SUPPORTED",
            "INCONCLUSIVE",
            "DEPLOY_AS_IS",
            "DEPLOY_WITH_RECALIBRATION",
            "FALL_BACK_TO_B1",
        }:
            out["content_failures"].append("EVAL_STATUS")
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {
            "DEPLOY_AS_IS",
            "DEPLOY_WITH_RECALIBRATION",
            "FALL_BACK_TO_B1",
            "PROMOTED",
            "NOT_SUPPORTED",
            "INCONCLUSIVE",
        }:
            out["content_failures"].append("EVAL_VERDICT")
        if str(evaluation.get("decision", "")).upper() not in {
            "DEPLOY_AS_IS",
            "DEPLOY_WITH_RECALIBRATION",
            "FALL_BACK_TO_B1",
        }:
            out["content_failures"].append("EVAL_DECISION")
        n_events = evaluation.get("n_events", evaluation.get("n_forecasts"))
        if not isinstance(n_events, int) or n_events < 1:
            out["content_failures"].append("EVAL_EVENT_COUNT")
        metrics = evaluation.get("metrics")
        if not isinstance(metrics, dict) or not {"baseline", "candidate"}.issubset(
            metrics
        ):
            out["content_failures"].append("EVAL_METRICS_MODELS")
        else:
            for model in ("baseline", "candidate"):
                entry = metrics.get(model)
                if not isinstance(entry, dict):
                    out["content_failures"].append(f"EVAL_{model.upper()}_METRICS")
                    continue
                for key in ("brier", "log_loss", "ece"):
                    value = entry.get(key)
                    if not _number(value) or value < 0:
                        out["content_failures"].append(
                            f"EVAL_{model.upper()}_{key.upper()}"
                        )
        if not isinstance(evaluation.get("decision_curve"), dict):
            out["content_failures"].append("EVAL_DECISION_CURVE")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")

    # Audit: explicit verdict, passing, no unresolved blockers, verdict matches
    # the evaluation's deployment decision/verdict.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _final_holdout_state(handoff_text: str, latest_sid: str | None,
                         latest_files: list[str],
                         latest_dir: Path | None = None) -> dict:
    """Return FCLR-FINAL-HOLDOUT-01 non-avoidance state.

    The FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 closure ran all 16 confirmatory
    experiments on the DEVELOPMENT panel only (ironflow_bulk 2025-05..2026-04)
    and never scored the sealed FINAL HOLDOUT (2026-05..2026-10) that
    RESEARCH_PROMPT.md section 14 requires be opened once for the frozen
    protocol. After this campaign starts, a post-start session cannot satisfy
    the gate with a trigger-only, prose-only, audit-only, prereg-only,
    verify-and-stop, or arbitrary recompute_* session. It must emit the on-disk
    source registry, the outcome-blind prereg freeze, the HEAVY holdout
    confirmatory evaluation triad (py+json+md), the independent stdlib recompute
    (py+json), the evidence audit (json+md), the gate-critical evidence_audit_
    alias (json), and a non-empty trigger check (json), with no zero-byte
    placeholders and with content checks that fail closed on placeholders.
    Sessions predating the campaign start are grandfathered so the handoff
    refresh that first announces the campaign stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "artifact_family": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "content_failures": [],
        "has_trigger_check": False,
        "pass": True,
    }
    m = FINAL_HOLDOUT_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_num = int(m.group(1))
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-FINAL-HOLDOUT-{campaign_num:02d}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True

    def _path(name: str) -> Path | None:
        if not latest_dir or not latest_dir.exists():
            return None
        p = latest_dir / name
        return p if p.is_file() else None

    def _nonempty(name: str) -> bool:
        p = _path(name)
        return bool(p and p.stat().st_size > 0)

    def _matches(prefix: str, suffix: str) -> list[str]:
        return sorted(
            f for f in latest_files if f.startswith(prefix) and f.endswith(suffix)
        )

    def _json(prefix: str) -> tuple[dict | None, str | None]:
        hits = _matches(prefix, ".json")
        for name in hits:
            p = _path(name)
            if not p:
                continue
            try:
                value = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                return value, name
        return None, None

    tag = f"finalholdout{campaign_num:02d}"
    campaign_id = f"FCLR-FINAL-HOLDOUT-{campaign_num:02d}"
    family = tuple(
        (prefix.replace("fclr_finalholdout01_", f"fclr_{tag}_"), suffix)
        for prefix, suffix in FINAL_HOLDOUT_REQUIRED
    )
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in family]
    out["artifact_family"] = tag
    out["required_artifacts"] = required
    for label, (prefix, suffix) in zip(required, family):
        hits = _matches(prefix, suffix)
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    prereg_prefix = f"fclr_{tag}_prereg_"
    eval_prefix = f"fclr_{tag}_eval_"
    recompute_prefix = f"fclr_{tag}_recompute_"
    audit_prefix = f"fclr_{tag}_evidence_audit_"
    alias_prefix = "evidence_audit_"
    trigger_prefix = "trigger_check_"

    prereg, _ = _json(prereg_prefix)
    evaluation, _ = _json(eval_prefix)
    recompute, _ = _json(recompute_prefix)
    evidence, _ = _json(audit_prefix)
    alias, _ = _json(alias_prefix)
    trigger, _ = _json(trigger_prefix)

    # All machine-readable artifacts must belong to this campaign and session.
    for label, data in (
        ("PREREG", prereg),
        ("EVAL", evaluation),
        ("RECOMPUTE", recompute),
        ("EVIDENCE", evidence),
        ("EVIDENCE_ALIAS", alias),
        ("TRIGGER", trigger),
    ):
        if data is None:
            out["content_failures"].append(f"{label}_JSON_INVALID")
            continue
        if data.get("experiment_id") != campaign_id:
            out["content_failures"].append(f"{label}_EXPERIMENT_ID")
        session_matches = data.get("session_id") == latest_sid or (
            data.get("session_utc") == latest_utc
        )
        if not session_matches:
            out["content_failures"].append(f"{label}_SESSION_ID")

    # Prereg: outcome-blind, frozen before the holdout is opened.
    if prereg is not None:
        if prereg.get("frozen_before_outcomes") is not True and prereg.get(
            "decision_frozen_before_outcomes"
        ) is not True:
            out["content_failures"].append("PREREG_NOT_FROZEN")
        if prereg.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PREREG_OUTCOME_INSPECTION_FLAG")
        design = prereg.get("design")
        if not isinstance(design, dict) or "holdout" not in str(
            design.get("kind", "")
        ).lower():
            out["content_failures"].append("PREREG_HOLDOUT_DESIGN")

    # Evaluation: completed confirmatory run on the holdout with a concrete verdict.
    if evaluation is not None:
        if evaluation.get("status") not in {
            "CONFIRMATORY_COMPLETE",
            "NOT_SUPPORTED",
            "PROMOTED",
            "INCONCLUSIVE",
        }:
            out["content_failures"].append("EVAL_STATUS")
        if evaluation.get("holdout_opened") is not True:
            out["content_failures"].append("EVAL_HOLDOUT_NOT_OPENED")
        verdict = str(evaluation.get("verdict", "")).upper()
        if verdict not in {"PROMOTED", "NOT_SUPPORTED", "INCONCLUSIVE"}:
            out["content_failures"].append("EVAL_VERDICT")

    # Recompute: the independent result must explicitly match the canonical run.
    if recompute is not None:
        if recompute.get("all_checks_match") is not True:
            out["content_failures"].append("RECOMPUTE_NOT_MATCHED")

    # Audit: explicit verdict, passing, no unresolved blockers, verdict matches eval.
    if evidence is not None:
        if evidence.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_AUDIT_NOT_PASSING")
        if evidence.get("unresolved_blockers") != []:
            out["content_failures"].append("EVIDENCE_AUDIT_BLOCKERS")
        if evidence.get("verdict") != (evaluation or {}).get("verdict"):
            out["content_failures"].append("EVIDENCE_EVAL_VERDICT_MISMATCH")

    if alias is not None and evidence is not None:
        if alias.get("verdict") != evidence.get("verdict"):
            out["content_failures"].append("EVIDENCE_ALIAS_VERDICT_MISMATCH")
        if alias.get("audit_pass") is not True:
            out["content_failures"].append("EVIDENCE_ALIAS_NOT_PASSING")

    # Trigger: no external liquidation trigger is needed or can fire here.
    if trigger is not None:
        if trigger.get("external_trigger_required") is not False:
            out["content_failures"].append("TRIGGER_EXTERNAL_FLAG")
        if trigger.get("fired") is not False:
            out["content_failures"].append("TRIGGER_UNEXPECTED_FIRE")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _normalize_text(s: str) -> str:
    return "\n".join(line.rstrip() for line in s.replace("\r\n", "\n").split("\n")).strip()


def section14_body(repo: Path) -> str | None:
    """Return the normalized RESEARCH_PROMPT.md §14 body, or None.

    The body includes the §14 heading and everything up to (excluding) §15.
    """
    prompt = repo / "RESEARCH_PROMPT.md"
    if not prompt.exists():
        return None
    text = prompt.read_text(encoding="utf-8", errors="ignore")
    start = text.find(STARTER_SECTION_HEADING)
    if start < 0:
        return None
    end = text.find("\n## 15.", start)
    if end < 0:
        end = len(text)
    return _normalize_text(text[start:end])


def _sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _load_json_lenient(p: Path) -> dict | None:
    try:
        data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _starter_001_state(handoff_text: str, latest_sid: str | None,
                       latest_files: list[str], latest_dir: Path | None,
                       repo: Path = REPO) -> dict:
    """Return FCLR-STARTER-001 non-avoidance state for the latest session.

    After the campaign starts, a post-start session must emit the §14 protocol
    freeze (hash-bound to the current RESEARCH_PROMPT.md §14 text), the panel
    hash freeze (recorded before target generation), and the B0/B1 baseline
    triad, plus a trigger check. The freeze validators are structural: a
    placeholder JSON with the right filename fails closed. Sessions predating
    the campaign are grandfathered so this handoff refresh stays green.
    """
    out = {
        "campaign_id": None,
        "campaign_start_utc": None,
        "required": False,
        "required_artifacts": [],
        "missing_required_artifacts": [],
        "empty_required_artifacts": [],
        "has_trigger_check": False,
        "content_failures": [],
        "section14_sha256": None,
        "pass": True,
    }
    m = STARTER_CAMPAIGN_RE.search(handoff_text or "")
    if not m:
        return out
    campaign_start = m.group(2)
    out["campaign_id"] = f"FCLR-STARTER-{m.group(1)}-{campaign_start}"
    out["campaign_start_utc"] = campaign_start
    if not latest_sid:
        return out
    latest_utc = latest_sid.removeprefix("session_")
    if latest_utc <= campaign_start:
        return out
    out["required"] = True
    required = [f"{prefix}<UTC>{suffix}" for prefix, suffix in STARTER_REQUIRED]
    out["required_artifacts"] = required

    def _nonempty(name: str) -> bool:
        if not latest_dir or not latest_dir.exists():
            return False
        p = latest_dir / name
        return p.is_file() and p.stat().st_size > 0

    matches: dict[tuple[str, str], list[str]] = {}
    for label, (prefix, suffix) in zip(required, STARTER_REQUIRED):
        hits = sorted(f for f in latest_files if f.startswith(prefix) and f.endswith(suffix))
        matches[(prefix, suffix)] = hits
        if not hits:
            out["missing_required_artifacts"].append(label)
        elif not any(_nonempty(name) for name in hits):
            out["empty_required_artifacts"].append(label)
    out["has_trigger_check"] = any(
        f.startswith("trigger_check_") and f.endswith(".json") and _nonempty(f)
        for f in latest_files
    )

    section_body = section14_body(repo)
    if section_body is None:
        out["content_failures"].append("SECTION_14_HEADING_NOT_FOUND")
    else:
        out["section14_sha256"] = _sha256_text(section_body)

    def _any_json(prefix: str) -> dict | None:
        for name in matches.get((prefix, ".json"), []):
            data = _load_json_lenient(latest_dir / name) if latest_dir else None
            if data is not None:
                return data
        return None

    # --- protocol freeze validator -------------------------------------
    pf = _any_json(STARTER_PROTOCOL_PREFIX)
    if pf is None:
        if not out["missing_required_artifacts"] and not out["empty_required_artifacts"]:
            out["content_failures"].append("PROTOCOL_FREEZE_JSON_UNREADABLE")
    else:
        if not str(pf.get("experiment_id", "")).startswith("FCLR-STARTER-001"):
            out["content_failures"].append("PROTOCOL_FREEZE_EXPERIMENT_ID")
        if pf.get("outcome_data_inspected_before_freeze") is not False:
            out["content_failures"].append("PROTOCOL_FREEZE_OUTCOME_FLAG")
        ppath = str(pf.get("protocol_path", "")).strip()
        if not ppath:
            out["content_failures"].append("PROTOCOL_FREEZE_PATH_MISSING")
        else:
            if _normalize_text(ppath) == STARTER_SEALED_PROTOCOL:
                out["content_failures"].append("PROTOCOL_FREEZE_OVERWRITES_SEALED")
            target = repo / ppath
            if not target.is_file() or target.stat().st_size == 0:
                out["content_failures"].append("PROTOCOL_FREEZE_FILE_MISSING")
            elif section_body is not None:
                ptext = _normalize_text(
                    target.read_text(encoding="utf-8", errors="ignore")
                )
                if section_body not in ptext:
                    out["content_failures"].append("PROTOCOL_FREEZE_SECTION14_MISMATCH")
                if str(pf.get("section14_sha256", "")) != _sha256_text(section_body):
                    out["content_failures"].append("PROTOCOL_FREEZE_SECTION14_HASH")
                if str(pf.get("protocol_sha256", "")) != hashlib.sha256(
                    target.read_bytes()
                ).hexdigest():
                    out["content_failures"].append("PROTOCOL_FREEZE_FILE_HASH")

    # --- panel freeze validator ----------------------------------------
    pn = _any_json(STARTER_PANEL_PREFIX)
    if pn is None:
        if not out["missing_required_artifacts"] and not out["empty_required_artifacts"]:
            out["content_failures"].append("PANEL_FREEZE_JSON_UNREADABLE")
    else:
        if not str(pn.get("experiment_id", "")).startswith("FCLR-STARTER-001"):
            out["content_failures"].append("PANEL_FREEZE_EXPERIMENT_ID")
        sha = str(pn.get("panel_sha256", ""))
        if not re.fullmatch(r"[0-9a-f]{64}", sha):
            out["content_failures"].append("PANEL_FREEZE_SHA256")
        src = pn.get("source_hashes")
        if not isinstance(src, dict) or not src:
            out["content_failures"].append("PANEL_FREEZE_SOURCE_HASHES")
        if pn.get("panel_frozen_before_target_generation") is not True:
            out["content_failures"].append("PANEL_FREEZE_ORDER")
        if not str(pn.get("eligible_definition", "")).strip():
            out["content_failures"].append("PANEL_FREEZE_ELIGIBLE_DEFINITION")
        if not (pn.get("cutoff_utc") or pn.get("split_boundaries")):
            out["content_failures"].append("PANEL_FREEZE_CUTOFF")

    # --- B0/B1 baseline validator --------------------------------------
    bl = _any_json(STARTER_BASELINES_PREFIX)
    if bl is None:
        if not out["missing_required_artifacts"] and not out["empty_required_artifacts"]:
            out["content_failures"].append("BASELINES_JSON_UNREADABLE")
    else:
        if not str(bl.get("experiment_id", "")).startswith("FCLR-STARTER-001"):
            out["content_failures"].append("BASELINES_EXPERIMENT_ID")
        models = bl.get("models")
        if not isinstance(models, dict) or not {"B0", "B1"}.issubset(models):
            out["content_failures"].append("BASELINES_B0_B1_MISSING")
        else:
            for key in ("B0", "B1"):
                entry = models.get(key)
                if not isinstance(entry, dict):
                    out["content_failures"].append(f"BASELINES_{key}_NOT_OBJECT")
                    continue
                q = entry.get("qlike")
                if not isinstance(q, (int, float)) or q < 0:
                    out["content_failures"].append(f"BASELINES_{key}_QLIKE")
        if bl.get("holdout_opened") is not False:
            out["content_failures"].append("BASELINES_HOLDOUT_FLAG")
        split = str(bl.get("split_used", "")).lower()
        if not ("dev" in split or "valid" in split):
            out["content_failures"].append("BASELINES_SPLIT")
        n = bl.get("n_obs", bl.get("n_rows"))
        if not isinstance(n, int) or n <= 0:
            out["content_failures"].append("BASELINES_N_OBS")

    out["pass"] = (
        not out["missing_required_artifacts"]
        and not out["empty_required_artifacts"]
        and not out["content_failures"]
        and out["has_trigger_check"]
    )
    return out


def _session_has_new_heavy(session_dir: Path) -> dict:
    """Return whether a session has the new-style evidence audit + fresh quant."""
    files = [p.name for p in session_dir.glob("*") if p.is_file()]
    audit_files = [f for f in files if f.startswith(AUDIT_PREFIX)]
    quant_files = sorted(
        f for f in files if any(f.startswith(prefix) for prefix in NEW_QUANT_PREFIXES)
    )
    return {
        "files": sorted(files),
        "has_audit": bool(audit_files),
        "audit_files": audit_files,
        "has_new_quant": bool(quant_files),
        "new_quant_files": quant_files,
    }


def check(repo: Path = REPO) -> dict:
    rs = repo / "research_state"
    handoff = repo / "AGENT_HANDOFF.md"
    payload = {
        "script": "check_handoff_heavywork_gate",
        "network": False,
        "writes_real_research_state": False,
        "read_only": True,
        "pass": False,
        "failures": [],
        "handoff_exists": False,
        "handoff_markers_ok": False,
        "handoff_session_ids": [],
        "latest_session_id": None,
        "latest_disk_session_id": None,
        "handoff_stale": False,
        "latest_session_dir": None,
        "latest_session_evidence": None,
        "heavy_session_id": None,
        "heavy_session_dir": None,
        "heavy_session_exists": False,
        "heavy_session_missing": [],
        "heavy_session_mode": None,
        "root_count": 0,
        "root_count_cap": ROOT_COUNT_CAP,
        "frontier_verify": None,
        "trigger_readiness": None,
        "ledger_integrity": None,
        "closure_ledger": None,
        "vol_liq_execution": None,
        "breach_forecast": None,
        "robust_04": None,
        "robust_05": None,
        "risk_06": None,
        "risk_07": None,
        "tracka_confirmatory": None,
        "risk_08": None,
        "starter_001": None,
        "session_synthesis": None,
        "panel_fe": None,
        "contagion": None,
        "contagion_002": None,
        "live_archive": None,
        "next_source_verify": None,
        "pooled": None,
        "pooled_audit": None,
        "pooled_robust_02": None,
        "tracks01": None,
        "liq_xsec_broad": None,
        "broad_ts_01": None,
        "program_closure": None,
        "program_closure_synthesis": None,
        "next_source_discovery_02": None,
        "vol_backfill": None,
        "vol_fwd": None,
        "vol_broad": None,
        "vol_corr": None,
        "vol_stress": None,
        "vol_jump": None,
        "vol_oi": None,
        "joint_stress_regime": None,
        "joint_tail_dep": None,
        "signal_existence": None,
        "signal_existence_02": None,
        "gap_tracka": None,
    }

    # (1) Handoff exists and carries the required markers.
    if not handoff.exists():
        payload["failures"].append("HANDOFF_MISSING")
    else:
        payload["handoff_exists"] = True
        text = handoff.read_text(encoding="utf-8", errors="ignore")
        missing_markers = [m for m in HANDOFF_REQUIRED_MARKERS if m not in text]
        if missing_markers:
            payload["failures"].append(f"HANDOFF_MARKERS_MISSING:{missing_markers}")
        else:
            payload["handoff_markers_ok"] = True

    # (2) The latest session must have done new heavy work.  A complete
    # carried-forward Phase-B/C bundle still satisfies the check; a new-style
    # session may instead carry a complete bundle forward and add an evidence
    # audit plus a fresh quantitative artifact.
    ids = _handoff_session_ids(handoff)
    # Resolve the heavy "latest" to the newest handoff-recorded session that
    # actually exists on disk. A quarantined attempt that was archived out of
    # research_state/ must not masquerade as latest just because a previous
    # handoff still mentions it in prose; otherwise the gate would report
    # HEAVY_SESSION_DIR_MISSING for a documentation artifact instead of the
    # genuine latest. Quarantined ids that DO exist on disk (e.g. a session
    # that failed but remains on disk) remain selectable and are rejected by
    # the PREP_SESSION_QUARANTINED check below.
    existing_ids = [i for i in ids if (rs / i).is_dir()]
    latest_sid = max(existing_ids) if existing_ids else (ids[-1] if ids else None)
    payload["handoff_session_ids"] = ids
    payload["latest_session_id"] = latest_sid
    latest_disk_sid = _latest_disk_session(rs)
    payload["latest_disk_session_id"] = latest_disk_sid
    if latest_sid and latest_disk_sid and latest_disk_sid > latest_sid:
        payload["handoff_stale"] = True
        payload["failures"].append(
            f"HANDOFF_STALE_LATEST_SESSION:{latest_disk_sid}"
        )
    if not latest_sid:
        payload["failures"].append("HEAVY_SESSION_ID_UNRECORDED")
    else:
        latest_sdir = rs / latest_sid
        payload["latest_session_dir"] = (
            str(latest_sdir.relative_to(repo)) if latest_sdir.exists() else None
        )
        latest_info = {"files": [], "missing": []}
        if not latest_sdir.exists():
            payload["failures"].append(f"HEAVY_SESSION_DIR_MISSING:{latest_sid}")
            latest_info["missing"] = [
                prefix + "*" for prefix in PHASE_B_PREFIXES + PHASE_C_PREFIXES
            ]
        else:
            latest_info = _session_has_required(latest_sdir)
            latest_new = _session_has_new_heavy(latest_sdir)
            payload["latest_session_evidence"] = latest_new
            latest_complete = not latest_info["missing"]
            latest_new_ok = latest_new["has_audit"] and latest_new["has_new_quant"]
            if not (latest_complete or latest_new_ok):
                payload["failures"].append(
                    f"HEAVY_SESSION_ARTIFACTS_MISSING:{latest_sid}:{latest_info['missing']}"
                )

            # FCLR-FRONTIER-VERIFY-06: after the campaign starts, require the
            # exact exhaustive-audit triad plus a trigger check, not any quant.
            fv = _frontier_verify_state(text, latest_sid, latest_info["files"])
            payload["frontier_verify"] = fv
            if fv["required"]:
                if fv["missing_required_artifacts"]:
                    payload["failures"].append(
                        "FRONTIER_VERIFY_ARTIFACTS_MISSING:"
                        + ",".join(fv["missing_required_artifacts"])
                    )
                if not fv["has_trigger_check"]:
                    payload["failures"].append(
                        f"FRONTIER_VERIFY_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-TRIGGER-READINESS-01: after the campaign starts, require the
            # outcome-blind trigger-activation package plus a trigger check, not
            # any quant artifact.
            tr = _trigger_readiness_state(text, latest_sid, latest_info["files"])
            payload["trigger_readiness"] = tr
            if tr["required"]:
                if tr["missing_required_artifacts"]:
                    payload["failures"].append(
                        "TRIGGER_READINESS_ARTIFACTS_MISSING:"
                        + ",".join(tr["missing_required_artifacts"])
                    )
                if not tr["has_trigger_check"]:
                    payload["failures"].append(
                        f"TRIGGER_READINESS_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LEDGER-INTEGRITY-02: after the campaign starts, require the
            # outcome-blind ledger audit + frontier recompute + trigger check +
            # refreshed trigger-activation readiness, not any quant artifact.
            li = _ledger_integrity_state(text, latest_sid, latest_info["files"])
            payload["ledger_integrity"] = li
            if li["required"]:
                if li["missing_required_artifacts"]:
                    payload["failures"].append(
                        "LEDGER_INTEGRITY_ARTIFACTS_MISSING:"
                        + ",".join(li["missing_required_artifacts"])
                    )
                if not li["has_trigger_check"]:
                    payload["failures"].append(
                        f"LEDGER_INTEGRITY_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-CLOSURE-LEDGER-COMPLETENESS-01: after the campaign starts,
            # require the closure-ledger sidecar + validator + trigger check.
            cl = _closure_ledger_state(text, latest_sid, latest_info["files"])
            payload["closure_ledger"] = cl
            if cl["required"]:
                if cl["missing_required_artifacts"]:
                    payload["failures"].append(
                        "CLOSURE_LEDGER_ARTIFACTS_MISSING:"
                        + ",".join(cl["missing_required_artifacts"])
                    )
                if not cl["has_trigger_check"]:
                    payload["failures"].append(
                        f"CLOSURE_LEDGER_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-LIQ-EXECUTION-01: after the execution campaign starts,
            # require the exact Track C forecast + Track B breach-label package
            # and a trigger check. Zero-byte placeholders fail closed.
            vl = _vol_liq_execution_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_liq_execution"] = vl
            if vl["required"]:
                if vl["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_LIQ_EXECUTION_ARTIFACTS_MISSING:"
                        + ",".join(vl["missing_required_artifacts"])
                    )
                if vl["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_LIQ_EXECUTION_ARTIFACTS_EMPTY:"
                        + ",".join(vl["empty_required_artifacts"])
                    )
                if not vl["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_LIQ_EXECUTION_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-LIQ-BREACH-FORECAST-03: after the breach-forecast campaign
            # starts, require the outcome-blind prereg + forecast triad + trigger
            # check. Zero-byte placeholders fail closed.
            bf = _breach_forecast_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["breach_forecast"] = bf
            if bf["required"]:
                if bf["missing_required_artifacts"]:
                    payload["failures"].append(
                        "BREACH_FORECAST_ARTIFACTS_MISSING:"
                        + ",".join(bf["missing_required_artifacts"])
                    )
                if bf["empty_required_artifacts"]:
                    payload["failures"].append(
                        "BREACH_FORECAST_ARTIFACTS_EMPTY:"
                        + ",".join(bf["empty_required_artifacts"])
                    )
                if not bf["has_trigger_check"]:
                    payload["failures"].append(
                        f"BREACH_FORECAST_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-LIQ-ROBUST-04: after the robust-04 campaign starts,
            # require the outcome-blind prereg + robustness triad + trigger check.
            # Zero-byte placeholders fail closed.
            r04 = _robust_04_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["robust_04"] = r04
            if r04["required"]:
                if r04["missing_required_artifacts"]:
                    payload["failures"].append(
                        "ROBUST_04_ARTIFACTS_MISSING:"
                        + ",".join(r04["missing_required_artifacts"])
                    )
                if r04["empty_required_artifacts"]:
                    payload["failures"].append(
                        "ROBUST_04_ARTIFACTS_EMPTY:"
                        + ",".join(r04["empty_required_artifacts"])
                    )
                if not r04["has_trigger_check"]:
                    payload["failures"].append(
                        f"ROBUST_04_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-LIQ-ROBUST-05: after the robust-05 campaign starts,
            # require the outcome-blind prereg + robustness triad + trigger check.
            # Zero-byte placeholders fail closed.
            r05 = _robust_05_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["robust_05"] = r05
            if r05["required"]:
                if r05["missing_required_artifacts"]:
                    payload["failures"].append(
                        "ROBUST_05_ARTIFACTS_MISSING:"
                        + ",".join(r05["missing_required_artifacts"])
                    )
                if r05["empty_required_artifacts"]:
                    payload["failures"].append(
                        "ROBUST_05_ARTIFACTS_EMPTY:"
                        + ",".join(r05["empty_required_artifacts"])
                    )
                if not r05["has_trigger_check"]:
                    payload["failures"].append(
                        f"ROBUST_05_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-RISK-CALIBRATION-06: after the risk-06 campaign starts,
            # require the outcome-blind prereg + multi-month labels triad +
            # calibration triad + trigger check. Zero-byte placeholders fail closed.
            r06 = _risk_06_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["risk_06"] = r06
            if r06["required"]:
                if r06["missing_required_artifacts"]:
                    payload["failures"].append(
                        "RISK_06_ARTIFACTS_MISSING:"
                        + ",".join(r06["missing_required_artifacts"])
                    )
                if r06["empty_required_artifacts"]:
                    payload["failures"].append(
                        "RISK_06_ARTIFACTS_EMPTY:"
                        + ",".join(r06["empty_required_artifacts"])
                    )
                if not r06["has_trigger_check"]:
                    payload["failures"].append(
                        f"RISK_06_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-RISK-RECALIBRATION-07: after the risk-07 campaign starts,
            # require the outcome-blind prereg + stdlib calibrator implementation +
            # recalibration evaluation triad + trigger check. Zero-byte placeholders
            # fail closed, so a future session cannot dodge the heavy calibration
            # work with an audit-only or gate-only session.
            r07 = _risk_07_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["risk_07"] = r07
            if r07["required"]:
                if r07["missing_required_artifacts"]:
                    payload["failures"].append(
                        "RISK_07_ARTIFACTS_MISSING:"
                        + ",".join(r07["missing_required_artifacts"])
                    )
                if r07["empty_required_artifacts"]:
                    payload["failures"].append(
                        "RISK_07_ARTIFACTS_EMPTY:"
                        + ",".join(r07["empty_required_artifacts"])
                    )
                if not r07["has_trigger_check"]:
                    payload["failures"].append(
                        f"RISK_07_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-TRACKA-CONFIRMATORY-01: after the confirmatory campaign
            # starts, require the power/MDE audit, independent stdlib recompute,
            # confirmatory evaluation triad, and trigger check. A descriptive-only
            # or trigger-only session fails closed.
            tc = _tracka_confirmatory_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["tracka_confirmatory"] = tc
            if tc["required"]:
                if tc["missing_required_artifacts"]:
                    payload["failures"].append(
                        "TRACKA_CONFIRMATORY_ARTIFACTS_MISSING:"
                        + ",".join(tc["missing_required_artifacts"])
                    )
                if tc["empty_required_artifacts"]:
                    payload["failures"].append(
                        "TRACKA_CONFIRMATORY_ARTIFACTS_EMPTY:"
                        + ",".join(tc["empty_required_artifacts"])
                    )
                if not tc["has_trigger_check"]:
                    payload["failures"].append(
                        f"TRACKA_CONFIRMATORY_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-RISK-ESCALATION-08: after the escalation campaign starts,
            # require the outcome-blind prereg + power/MDE triad + independent
            # recompute + evaluation triad + trigger check. A descriptive-only,
            # trigger-only, or arbitrary recompute_* session fails closed.
            r08 = _risk_08_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["risk_08"] = r08
            if r08["required"]:
                if r08["missing_required_artifacts"]:
                    payload["failures"].append(
                        "RISK_08_ARTIFACTS_MISSING:"
                        + ",".join(r08["missing_required_artifacts"])
                    )
                if r08["empty_required_artifacts"]:
                    payload["failures"].append(
                        "RISK_08_ARTIFACTS_EMPTY:"
                        + ",".join(r08["empty_required_artifacts"])
                    )
                if not r08["has_trigger_check"]:
                    payload["failures"].append(
                        f"RISK_08_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-STARTER-001: after the §14 starter campaign starts, require the
            # hash-bound protocol freeze, panel hash freeze, B0/B1 baseline triad
            # and trigger check. Placeholders and free-text claims fail closed; the
            # sealed legacy research_protocol.md may never be overwritten.
            st = _starter_001_state(
                text, latest_sid, latest_info["files"], latest_sdir, repo
            )
            payload["starter_001"] = st
            if st["required"]:
                if st["missing_required_artifacts"]:
                    payload["failures"].append(
                        "STARTER_001_ARTIFACTS_MISSING:"
                        + ",".join(st["missing_required_artifacts"])
                    )
                if st["empty_required_artifacts"]:
                    payload["failures"].append(
                        "STARTER_001_ARTIFACTS_EMPTY:"
                        + ",".join(st["empty_required_artifacts"])
                    )
                if st["content_failures"]:
                    payload["failures"].append(
                        "STARTER_001_CONTENT_INVALID:"
                        + ",".join(st["content_failures"])
                    )
                if not st["has_trigger_check"]:
                    payload["failures"].append(
                        f"STARTER_001_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-SESSION-SYNTHESIS-01: after the consolidation + quantitative
            # meta-analysis campaign starts, require the outcome-blind protocol
            # freeze + program synthesis report + frontier exhaustion audit +
            # negative-results preservation + meta-analysis triad + independent
            # recompute + trigger check. Zero-byte placeholders fail closed.
            ss = _session_synthesis_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["session_synthesis"] = ss
            if ss["required"]:
                if ss["missing_required_artifacts"]:
                    payload["failures"].append(
                        "SESSION_SYNTHESIS_ARTIFACTS_MISSING:"
                        + ",".join(ss["missing_required_artifacts"])
                    )
                if ss["empty_required_artifacts"]:
                    payload["failures"].append(
                        "SESSION_SYNTHESIS_ARTIFACTS_EMPTY:"
                        + ",".join(ss["empty_required_artifacts"])
                    )
                if not ss["has_trigger_check"]:
                    payload["failures"].append(
                        f"SESSION_SYNTHESIS_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-PANEL-FE-001: after the panel fixed-effects campaign starts,
            # require the outcome-blind prereg freeze + panel-FE evaluation triad +
            # independent stdlib recompute + evidence audit + trigger check.
            # Zero-byte placeholders fail closed, so a future session cannot dodge
            # the heavy panel study with a trigger-only or audit-only session.
            pfe = _panel_fe_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["panel_fe"] = pfe
            if pfe["required"]:
                if pfe["missing_required_artifacts"]:
                    payload["failures"].append(
                        "PANEL_FE_ARTIFACTS_MISSING:"
                        + ",".join(pfe["missing_required_artifacts"])
                    )
                if pfe["empty_required_artifacts"]:
                    payload["failures"].append(
                        "PANEL_FE_ARTIFACTS_EMPTY:"
                        + ",".join(pfe["empty_required_artifacts"])
                    )
                if not pfe["has_trigger_check"]:
                    payload["failures"].append(
                        f"PANEL_FE_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-CONTAGION-001: after the cross-coin liquidation-contagion
            # campaign starts, require the outcome-blind prereg + contagion
            # evaluation triad + independent stdlib recompute + evidence audit +
            # gate-critical evidence_audit_ alias + trigger check. Zero-byte
            # placeholders fail closed, so a future session cannot dodge the heavy
            # contagion/network analysis with a trigger-only or audit-only session.
            ct = _contagion_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["contagion"] = ct
            if ct["required"]:
                if ct["missing_required_artifacts"]:
                    payload["failures"].append(
                        "CONTAGION_ARTIFACTS_MISSING:"
                        + ",".join(ct["missing_required_artifacts"])
                    )
                if ct["empty_required_artifacts"]:
                    payload["failures"].append(
                        "CONTAGION_ARTIFACTS_EMPTY:"
                        + ",".join(ct["empty_required_artifacts"])
                    )
                if not ct["has_trigger_check"]:
                    payload["failures"].append(
                        f"CONTAGION_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-CONTAGION-002: after the robustness-reconciliation
            # campaign starts, require the outcome-blind prereg + reconciliation
            # evaluation triad + independent stdlib recompute + evidence audit +
            # gate-critical evidence_audit_ alias + trigger check. Zero-byte
            # placeholders fail closed, so a future session cannot dodge the heavy
            # edge-set robustness + per-edge materiality reconciliation with a
            # trigger-only, audit-only, or verify-and-stop session.
            ct2 = _contagion_002_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["contagion_002"] = ct2
            if ct2["required"]:
                if ct2["missing_required_artifacts"]:
                    payload["failures"].append(
                        "CONTAGION_002_ARTIFACTS_MISSING:"
                        + ",".join(ct2["missing_required_artifacts"])
                    )
                if ct2["empty_required_artifacts"]:
                    payload["failures"].append(
                        "CONTAGION_002_ARTIFACTS_EMPTY:"
                        + ",".join(ct2["empty_required_artifacts"])
                    )
                if not ct2["has_trigger_check"]:
                    payload["failures"].append(
                        f"CONTAGION_002_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIVE-ARCHIVE: after the reachable free-archive campaign starts,
            # require the source registry + verified-download evidence, the
            # outcome-blind prereg freeze, the heavy 3-block confirmatory
            # evaluation triad (py+json+md) on the newly downloaded archive data,
            # the independent stdlib recompute (py+json), the evidence audit
            # (json+md), the gate-critical evidence_audit_ alias (json), and a
            # trigger check. Zero-byte placeholders fail closed, so a future
            # session cannot dodge the heavy archive research with a trigger-only,
            # prose-only, source-probe-only, audit-only, or verify-and-stop session.
            la = _live_archive_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["live_archive"] = la
            if la["required"]:
                if la["missing_required_artifacts"]:
                    payload["failures"].append(
                        "LIVE_ARCHIVE_ARTIFACTS_MISSING:"
                        + ",".join(la["missing_required_artifacts"])
                    )
                if la["empty_required_artifacts"]:
                    payload["failures"].append(
                        "LIVE_ARCHIVE_ARTIFACTS_EMPTY:"
                        + ",".join(la["empty_required_artifacts"])
                    )
                if not la["has_trigger_check"]:
                    payload["failures"].append(
                        f"LIVE_ARCHIVE_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-NEXT-SOURCE-VERIFY-01: after the materially-different free
            # source campaign starts, require the source registry +
            # verified-download evidence, outcome-blind prereg freeze, heavy
            # 3-block confirmatory evaluation triad, independent stdlib
            # recompute, evidence audit, gate-critical evidence_audit_ alias,
            # and trigger check. Zero-byte placeholders fail closed.
            nsv = _next_source_verify_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["next_source_verify"] = nsv
            if nsv["required"]:
                if nsv["missing_required_artifacts"]:
                    payload["failures"].append(
                        "NEXT_SOURCE_VERIFY_ARTIFACTS_MISSING:"
                        + ",".join(nsv["missing_required_artifacts"])
                    )
                if nsv["empty_required_artifacts"]:
                    payload["failures"].append(
                        "NEXT_SOURCE_VERIFY_ARTIFACTS_EMPTY:"
                        + ",".join(nsv["empty_required_artifacts"])
                    )
                if not nsv["has_trigger_check"]:
                    payload["failures"].append(
                        f"NEXT_SOURCE_VERIFY_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-POOLED-001: after the pooled chronological OOS campaign
            # starts, require the source registry + verified bulk-data evidence,
            # outcome-blind prereg freeze, heavy pooled evaluation triad
            # (py+json+md), independent stdlib recompute (py+json), evidence
            # audit (json+md), gate-critical evidence_audit_ alias (json), and
            # trigger check. Zero-byte placeholders fail closed, so a future
            # session cannot dodge the heavy pooled vol+liq-risk work with a
            # trigger-only, prose-only, source-probe-only, audit-only, or
            # verify-and-stop session.
            pl = _pooled_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["pooled"] = pl
            if pl["required"]:
                if pl["missing_required_artifacts"]:
                    payload["failures"].append(
                        "POOLED_ARTIFACTS_MISSING:"
                        + ",".join(pl["missing_required_artifacts"])
                    )
                if pl["empty_required_artifacts"]:
                    payload["failures"].append(
                        "POOLED_ARTIFACTS_EMPTY:"
                        + ",".join(pl["empty_required_artifacts"])
                    )
                if not pl["has_trigger_check"]:
                    payload["failures"].append(
                        f"POOLED_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-POOLED-AUDIT-001: after the adversarial pooled-panel audit
            # starts, require the outcome-blind audit prereg + heavy audit
            # triad + independent stdlib recompute + evidence package + gate
            # alias + trigger check. Generic recompute/audit/trigger-only
            # sessions and zero-byte placeholders fail closed.
            pa = _pooled_audit_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["pooled_audit"] = pa
            if pa["required"]:
                if pa["missing_required_artifacts"]:
                    payload["failures"].append(
                        "POOLED_AUDIT_ARTIFACTS_MISSING:"
                        + ",".join(pa["missing_required_artifacts"])
                    )
                if pa["empty_required_artifacts"]:
                    payload["failures"].append(
                        "POOLED_AUDIT_ARTIFACTS_EMPTY:"
                        + ",".join(pa["empty_required_artifacts"])
                    )
                if not pa["has_trigger_check"]:
                    payload["failures"].append(
                        f"POOLED_AUDIT_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-POOLED-ROBUST-002: after the leakage-hardened re-confirmation
            # campaign starts, require the outcome-blind robustness prereg + heavy
            # robustness recompute triad + independent stdlib recompute + evidence
            # audit + gate alias + trigger check. Generic recompute/audit/
            # trigger-only/verify-and-stop sessions and zero-byte placeholders
            # fail closed, so a future session cannot dodge the heavy leakage-
            # hardened vol+liq-risk robustness work.
            pr = _pooled_robust_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["pooled_robust_02"] = pr
            if pr["required"]:
                if pr["missing_required_artifacts"]:
                    payload["failures"].append(
                        "POOLED_ROBUST_ARTIFACTS_MISSING:"
                        + ",".join(pr["missing_required_artifacts"])
                    )
                if pr["empty_required_artifacts"]:
                    payload["failures"].append(
                        "POOLED_ROBUST_ARTIFACTS_EMPTY:"
                        + ",".join(pr["empty_required_artifacts"])
                    )
                if not pr["has_trigger_check"]:
                    payload["failures"].append(
                        f"POOLED_ROBUST_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-TRACKA-SOURCE-AUDIT-01: after the Track A source viability
            # audit campaign starts, require the source registry + probe triad,
            # the outcome-blind viability decision, the pivot prereg, the
            # evidence audit + gate alias, and a trigger check. Trigger-only,
            # prose-only, source-probe-only, audit-only, verify-and-stop
            # sessions and zero-byte placeholders fail closed, so a future
            # session cannot dodge the heavy Track A unlock-or-pivot work.
            ta = _tracks01_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["tracks01"] = ta
            if ta["required"]:
                if ta["missing_required_artifacts"]:
                    payload["failures"].append(
                        "TRACKA_SOURCE_AUDIT_ARTIFACTS_MISSING:"
                        + ",".join(ta["missing_required_artifacts"])
                    )
                if ta["empty_required_artifacts"]:
                    payload["failures"].append(
                        "TRACKA_SOURCE_AUDIT_ARTIFACTS_EMPTY:"
                        + ",".join(ta["empty_required_artifacts"])
                    )
                if not ta["has_trigger_check"]:
                    payload["failures"].append(
                        f"TRACKA_SOURCE_AUDIT_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-XSEC-BROAD-01: after the broad-universe (342-coin
            # ironflow_bulk) cross-sectional liquidation-risk generalization
            # campaign starts, require the on-disk source registry + outcome-blind
            # prereg + HEAVY evaluation triad + independent stdlib recompute +
            # evidence audit + gate alias + trigger check. Trigger-only, prose-only,
            # source-probe-only, audit-only, prereg-only, verify-and-stop sessions
            # and zero-byte placeholders fail closed, so a future session cannot
            # dodge the heavy broad-universe generalization test. Sessions predating
            # the campaign start are grandfathered so this refresh stays green.
            lb = _liq_xsec_broad_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["liq_xsec_broad"] = lb
            if lb["required"]:
                if lb["missing_required_artifacts"]:
                    payload["failures"].append(
                        "LIQ_XSEC_BROAD_ARTIFACTS_MISSING:"
                        + ",".join(lb["missing_required_artifacts"])
                    )
                if lb["empty_required_artifacts"]:
                    payload["failures"].append(
                        "LIQ_XSEC_BROAD_ARTIFACTS_EMPTY:"
                        + ",".join(lb["empty_required_artifacts"])
                    )
                if not lb["has_trigger_check"]:
                    payload["failures"].append(
                        f"LIQ_XSEC_BROAD_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-XSEC-BROAD-TS-01: after the temporal-stability campaign
            # starts, a post-start session cannot satisfy the gate with a trigger-
            # only, prose-only, audit-only, prereg-only, verify-and-stop, or
            # arbitrary recompute_* session. It must emit the outcome-blind
            # temporal-stability prereg, the heavy rolling-window evaluation triad,
            # the independent stdlib recompute, the evidence audit, the gate-
            # critical evidence_audit_ alias, and a trigger check, with no zero-
            # byte placeholders. This closes the last escape hatch for the ONLY
            # SUPPORTED liquidation-risk finding (BROAD-01 SUPPORTED_GENERALIZATION),
            # whose prereg never tested whether the per-block rank-IC series is
            # stable across rolling holdouts (RESEARCH_PROMPT.md §17 cond #4).
            bt = _broad_ts_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["broad_ts_01"] = bt
            if bt["required"]:
                if bt["missing_required_artifacts"]:
                    payload["failures"].append(
                        "BROAD_TS_ARTIFACTS_MISSING:"
                        + ",".join(bt["missing_required_artifacts"])
                    )
                if bt["empty_required_artifacts"]:
                    payload["failures"].append(
                        "BROAD_TS_ARTIFACTS_EMPTY:"
                        + ",".join(bt["empty_required_artifacts"])
                    )
                if not bt["has_trigger_check"]:
                    payload["failures"].append(
                        f"BROAD_TS_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-LIQ-RISK-PROGRAM-CLOSURE-01: after the formal program-closure
            # campaign starts, require the complete eight-category closure artifact
            # set under one fresh session_<UTC>/ with no zero-byte placeholders.
            pc = _program_closure_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["program_closure"] = pc
            if pc["required"]:
                if pc["missing_required_artifacts"]:
                    payload["failures"].append(
                        "PROGRAM_CLOSURE_ARTIFACTS_MISSING:"
                        + ",".join(pc["missing_required_artifacts"])
                    )
                if pc["empty_required_artifacts"]:
                    payload["failures"].append(
                        "PROGRAM_CLOSURE_ARTIFACTS_EMPTY:"
                        + ",".join(pc["empty_required_artifacts"])
                    )
                if not pc["has_trigger_check"]:
                    payload["failures"].append(
                        f"PROGRAM_CLOSURE_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )
                if not pc["has_evidence_audit_alias"]:
                    payload["failures"].append(
                        f"PROGRAM_CLOSURE_EVIDENCE_AUDIT_ALIAS_MISSING:{latest_sid}"
                    )

            # FCLR-PROGRAM-CLOSURE-SYNTHESIS: after the comprehensive structural
            # closure campaign starts, require the complete synthesis artifact set
            # under one fresh session_<UTC>/ with no zero-byte placeholders.
            pcs = _program_closure_synthesis_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["program_closure_synthesis"] = pcs
            if pcs["required"]:
                if pcs["missing_required_artifacts"]:
                    payload["failures"].append(
                        "PROGRAM_CLOSURE_SYNTHESIS_ARTIFACTS_MISSING:"
                        + ",".join(pcs["missing_required_artifacts"])
                    )
                if pcs["empty_required_artifacts"]:
                    payload["failures"].append(
                        "PROGRAM_CLOSURE_SYNTHESIS_ARTIFACTS_EMPTY:"
                        + ",".join(pcs["empty_required_artifacts"])
                    )
                if not pcs["has_trigger_check"]:
                    payload["failures"].append(
                        f"PROGRAM_CLOSURE_SYNTHESIS_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )
                if not pcs["has_evidence_audit_alias"]:
                    payload["failures"].append(
                        f"PROGRAM_CLOSURE_SYNTHESIS_EVIDENCE_AUDIT_ALIAS_MISSING:{latest_sid}"
                    )

            # FCLR-NEXT-SOURCE-DISCOVERY-02: after the bound discovery campaign
            # starts, require the full probe/viability/eval/recompute set under
            # one fresh session_<UTC>/ with no zero-byte placeholders.
            nsd2 = _next_source_discovery_02_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["next_source_discovery_02"] = nsd2
            if nsd2["required"]:
                if nsd2["missing_required_artifacts"]:
                    payload["failures"].append(
                        "NEXT_SOURCE_DISCOVERY_02_ARTIFACTS_MISSING:"
                        + ",".join(nsd2["missing_required_artifacts"])
                    )
                if nsd2["empty_required_artifacts"]:
                    payload["failures"].append(
                        "NEXT_SOURCE_DISCOVERY_02_ARTIFACTS_EMPTY:"
                        + ",".join(nsd2["empty_required_artifacts"])
                    )
                if not nsd2["has_trigger_check"]:
                    payload["failures"].append(
                        f"NEXT_SOURCE_DISCOVERY_02_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )
                if not nsd2["has_evidence_audit_alias"]:
                    payload["failures"].append(
                        f"NEXT_SOURCE_DISCOVERY_02_EVIDENCE_AUDIT_ALIAS_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-BACKFILL-01: supersedes DISCOVERY-02 (see its state
            # function). After this campaign starts, require the backfill
            # manifest + frontier recompute + outcome-blind prereg + heavy
            # disjoint-block evaluation + independent recompute + evidence
            # audit + alias + trigger check under one fresh session_<UTC>/
            # with no zero-byte placeholders.
            vbf = _vol_backfill_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_backfill"] = vbf
            if vbf["required"]:
                if vbf["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_BACKFILL_ARTIFACTS_MISSING:"
                        + ",".join(vbf["missing_required_artifacts"])
                    )
                if vbf["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_BACKFILL_ARTIFACTS_EMPTY:"
                        + ",".join(vbf["empty_required_artifacts"])
                    )
                if not vbf["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_BACKFILL_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )
                if not vbf["has_evidence_audit_alias"]:
                    payload["failures"].append(
                        f"VOL_BACKFILL_EVIDENCE_AUDIT_ALIAS_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-FWD-01: sequential forward accrual supersedes the
            # VOL-BACKFILL binder. After a forward look starts, require the
            # backfill manifest + frontier recompute + outcome-blind prereg +
            # heavy forward evaluation + independent recompute + evidence
            # audit + alias + trigger check, content-bound to the latest
            # session/campaign, in ONE fresh session with no zero-byte
            # placeholders. Pre-start grandfather is time-boxed.
            vf = _vol_fwd_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_fwd"] = vf
            if vf["required"]:
                if vf["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_FWD_ARTIFACTS_MISSING:"
                        + ",".join(vf["missing_required_artifacts"])
                    )
                if vf["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_FWD_ARTIFACTS_EMPTY:"
                        + ",".join(vf["empty_required_artifacts"])
                    )
                if vf["content_failures"]:
                    payload["failures"].append(
                        "VOL_FWD_CONTENT_INVALID:"
                        + ",".join(vf["content_failures"])
                    )
                if not vf["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_FWD_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )
                if not vf["has_evidence_audit_alias"]:
                    payload["failures"].append(
                        f"VOL_FWD_EVIDENCE_AUDIT_ALIAS_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-BROAD-01: after the broad-panel funding-conditioned
            # volatility campaign starts, require the on-disk source registry +
            # outcome-blind prereg + HEAVY broad-panel walk-forward evaluation
            # triad + independent stdlib recompute + evidence audit + gate alias
            # + trigger check. Trigger-only, prose-only, source-probe-only,
            # audit-only, prereg-only, verify-and-stop sessions and zero-byte
            # placeholders fail closed, so a future session cannot dodge the
            # heavy broad-universe volatility test.
            vb = _vol_broad_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_broad"] = vb
            if vb["required"]:
                if vb["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_BROAD_ARTIFACTS_MISSING:"
                        + ",".join(vb["missing_required_artifacts"])
                    )
                if vb["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_BROAD_ARTIFACTS_EMPTY:"
                        + ",".join(vb["empty_required_artifacts"])
                    )
                if vb["content_failures"]:
                    payload["failures"].append(
                        "VOL_BROAD_CONTENT_INVALID:"
                        + ",".join(vb["content_failures"])
                    )
                if not vb["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_BROAD_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-CORR-01: after the funding-extreme correction-time /
            # correction-hazard campaign starts, require the on-disk source
            # registry + outcome-blind prereg + HEAVY event-study/survival
            # evaluation triad + independent stdlib recompute + evidence audit +
            # gate alias + trigger check. A future session cannot dodge the
            # broad-panel correction study with a trigger-only, prose-only,
            # audit-only, prereg-only, verify-and-stop, source-probe-only, or
            # arbitrary recompute_* session, nor with zero-byte placeholders.
            vc = _vol_corr_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_corr"] = vc
            if vc["required"]:
                if vc["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_CORR_ARTIFACTS_MISSING:"
                        + ",".join(vc["missing_required_artifacts"])
                    )
                if vc["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_CORR_ARTIFACTS_EMPTY:"
                        + ",".join(vc["empty_required_artifacts"])
                    )
                if vc["content_failures"]:
                    payload["failures"].append(
                        "VOL_CORR_CONTENT_INVALID:"
                        + ",".join(vc["content_failures"])
                    )
                if not vc["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_CORR_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-STRESS-01: after the funding-conditioned volatility-STRESS
            # (tail-exceedance) campaign starts, require the on-disk source
            # registry + outcome-blind prereg + HEAVY broad-panel stress-forecast
            # evaluation triad + independent stdlib recompute + evidence audit +
            # gate alias + trigger check. A future session cannot dodge the
            # broad-panel stress test with a trigger-only, prose-only, audit-only,
            # prereg-only, verify-and-stop, source-probe-only, or arbitrary
            # recompute_* session, nor with zero-byte placeholders.
            vs = _vol_stress_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_stress"] = vs
            if vs["required"]:
                if vs["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_STRESS_ARTIFACTS_MISSING:"
                        + ",".join(vs["missing_required_artifacts"])
                    )
                if vs["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_STRESS_ARTIFACTS_EMPTY:"
                        + ",".join(vs["empty_required_artifacts"])
                    )
                if vs["content_failures"]:
                    payload["failures"].append(
                        "VOL_STRESS_CONTENT_INVALID:"
                        + ",".join(vs["content_failures"])
                    )
                if not vs["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_STRESS_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-JUMP-01: after the funding-conditioned signed-jump /
            # semivariance-asymmetry campaign starts, require the on-disk source
            # registry + outcome-blind prereg + HEAVY broad-panel jump-forecast
            # evaluation triad + independent stdlib recompute + evidence audit +
            # gate alias + trigger check. A future session cannot dodge the
            # broad-panel jump test with a trigger-only, prose-only, audit-only,
            # prereg-only, verify-and-stop, source-probe-only, or arbitrary
            # recompute_* session, nor with zero-byte placeholders.
            vj = _vol_jump_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_jump"] = vj
            if vj["required"]:
                if vj["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_JUMP_ARTIFACTS_MISSING:"
                        + ",".join(vj["missing_required_artifacts"])
                    )
                if vj["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_JUMP_ARTIFACTS_EMPTY:"
                        + ",".join(vj["empty_required_artifacts"])
                    )
                if vj["content_failures"]:
                    payload["failures"].append(
                        "VOL_JUMP_CONTENT_INVALID:"
                        + ",".join(vj["content_failures"])
                    )
                if not vj["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_JUMP_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-VOL-OI-01: after the broad-panel open-interest +
            # observed-liquidation funding-conditioned volatility campaign
            # starts, require the on-disk source registry + outcome-blind prereg
            # freeze + HEAVY broad-panel OI+liq walk-forward evaluation triad +
            # independent stdlib recompute + evidence audit + gate-critical
            # evidence_audit_ alias + trigger check. Trigger-only, prose-only,
            # source-probe-only, audit-only, prereg-only, verify-and-stop, and
            # arbitrary recompute_* sessions and zero-byte placeholders fail
            # closed, so a future session cannot re-run the terminal
            # FCLR-LIVE-ARCHIVE endpoint or dodge the heavy OI+liq work.
            vo = _vol_oi_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["vol_oi"] = vo
            if vo["required"]:
                if vo["missing_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_OI_ARTIFACTS_MISSING:"
                        + ",".join(vo["missing_required_artifacts"])
                    )
                if vo["empty_required_artifacts"]:
                    payload["failures"].append(
                        "VOL_OI_ARTIFACTS_EMPTY:"
                        + ",".join(vo["empty_required_artifacts"])
                    )
                if not vo["has_trigger_check"]:
                    payload["failures"].append(
                        f"VOL_OI_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-SIGNAL-EXISTENCE-01: after the cross-fitted non-parametric
            # signal-existence / oracle-upper-bound campaign starts, require the
            # on-disk source registry + outcome-blind prereg freeze + HEAVY
            # evaluation triad (both volatility and liquidation halves) +
            # independent stdlib recompute + evidence audit + gate-critical
            # evidence_audit_ alias + trigger check. Trigger-only, prose-only,
            # source-probe-only, audit-only, prereg-only, verify-and-stop, and
            # arbitrary recompute_* sessions and zero-byte placeholders fail
            # closed, so a future session cannot dodge the heavy signal-
            # existence work by declaring the program closed.
            se = _signal_existence_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["signal_existence"] = se
            if se["required"]:
                if se["missing_required_artifacts"]:
                    payload["failures"].append(
                        "SIGNAL_EXISTENCE_ARTIFACTS_MISSING:"
                        + ",".join(se["missing_required_artifacts"])
                    )
                if se["empty_required_artifacts"]:
                    payload["failures"].append(
                        "SIGNAL_EXISTENCE_ARTIFACTS_EMPTY:"
                        + ",".join(se["empty_required_artifacts"])
                    )
                if not se["has_trigger_check"]:
                    payload["failures"].append(
                        f"SIGNAL_EXISTENCE_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            se02 = _signal_existence_02_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["signal_existence_02"] = se02
            if se02["required"]:
                if se02["missing_required_artifacts"]:
                    payload["failures"].append(
                        "SIGNAL_EXISTENCE_02_ARTIFACTS_MISSING:"
                        + ",".join(se02["missing_required_artifacts"])
                    )
                if se02["empty_required_artifacts"]:
                    payload["failures"].append(
                        "SIGNAL_EXISTENCE_02_ARTIFACTS_EMPTY:"
                        + ",".join(se02["empty_required_artifacts"])
                    )
                if not se02["has_trigger_check"]:
                    payload["failures"].append(
                        f"SIGNAL_EXISTENCE_02_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-JOINT-STRESS-REGIME-01: after the joint funding-conditioned
            # volatility∧liquidation stress-regime transition campaign starts,
            # require the on-disk source registry + outcome-blind prereg freeze +
            # HEAVY joint stress-regime walk-forward evaluation triad + independent
            # stdlib recompute + evidence audit + gate-critical evidence_audit_
            # alias + trigger check. Trigger-only, prose-only, source-probe-only,
            # audit-only, prereg-only, verify-and-stop, and arbitrary recompute_*
            # sessions and zero-byte placeholders fail closed, so a future session
            # cannot dodge the heavy joint vol∧liq regime-transition work.
            jsr = _joint_stress_regime_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["joint_stress_regime"] = jsr
            if jsr["required"]:
                if jsr["missing_required_artifacts"]:
                    payload["failures"].append(
                        "JOINT_STRESS_REGIME_ARTIFACTS_MISSING:"
                        + ",".join(jsr["missing_required_artifacts"])
                    )
                if jsr["empty_required_artifacts"]:
                    payload["failures"].append(
                        "JOINT_STRESS_REGIME_ARTIFACTS_EMPTY:"
                        + ",".join(jsr["empty_required_artifacts"])
                    )
                if not jsr["has_trigger_check"]:
                    payload["failures"].append(
                        f"JOINT_STRESS_REGIME_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-JOINT-TAIL-DEPENDENCE-01: after the joint upper-tail
            # dependence campaign starts, require the on-disk source registry +
            # outcome-blind prereg freeze + HEAVY tail-dependence walk-forward
            # evaluation triad + independent stdlib recompute + evidence audit +
            # gate-critical evidence_audit_ alias + trigger check. Trigger-only,
            # prose-only, source-probe-only, audit-only, prereg-only,
            # verify-and-stop, and arbitrary recompute_* sessions and zero-byte
            # placeholders fail closed, so a future session cannot dodge the
            # heavy joint tail-dependence work.
            jtd = _joint_tail_dep_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["joint_tail_dep"] = jtd
            if jtd["required"]:
                if jtd["missing_required_artifacts"]:
                    payload["failures"].append(
                        "JOINT_TAIL_DEP_ARTIFACTS_MISSING:"
                        + ",".join(jtd["missing_required_artifacts"])
                    )
                if jtd["empty_required_artifacts"]:
                    payload["failures"].append(
                        "JOINT_TAIL_DEP_ARTIFACTS_EMPTY:"
                        + ",".join(jtd["empty_required_artifacts"])
                    )
                if not jtd["has_trigger_check"]:
                    payload["failures"].append(
                        f"JOINT_TAIL_DEP_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-GAP-TRACKA-01: after the rank-0 observed-liquidation
            # confirmatory campaign starts, require the on-disk outcome-blind
            # prereg + HEAVY 3-block confirmatory evaluation triad + independent
            # stdlib recompute + evidence audit + gate-critical evidence_audit_
            # alias + trigger check. Trigger-only, prose-only, source-probe-only,
            # audit-only, prereg-only, verify-and-stop sessions, arbitrary
            # recompute_* files, zero-byte placeholders, and non-conforming JSON
            # fail closed, so a future session cannot dodge the only unblocked
            # high-priority heavy campaign. Sessions predating the campaign start
            # (incl. session_20261128T152731Z) are grandfathered.
            gt = _gap_tracka_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["gap_tracka"] = gt
            if gt["required"]:
                if gt["missing_required_artifacts"]:
                    payload["failures"].append(
                        "GAP_TRACKA_ARTIFACTS_MISSING:"
                        + ",".join(gt["missing_required_artifacts"])
                    )
                if gt["empty_required_artifacts"]:
                    payload["failures"].append(
                        "GAP_TRACKA_ARTIFACTS_EMPTY:"
                        + ",".join(gt["empty_required_artifacts"])
                    )
                if gt["content_failures"]:
                    payload["failures"].append(
                        "GAP_TRACKA_CONTENT_INVALID:"
                        + ",".join(gt["content_failures"])
                    )
                if not gt["has_trigger_check"]:
                    payload["failures"].append(
                        f"GAP_TRACKA_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-GAP-TRACKA-03: after the discrete-time liquidation hazard
            # confirmatory campaign starts, a post-start session cannot satisfy
            # the gate with a trigger-only, prose-only, source-probe-only,
            # audit-only, prereg-only, verify-and-stop, or arbitrary recompute_*
            # session. It must emit the on-disk source registry (sha256
            # inventory), the outcome-blind prereg freeze (frozen before
            # outcomes), the heavy discrete-time hazard evaluation triad
            # (C-index + hazard log-loss/Brier, walk-forward, block-bootstrap CI,
            # Holm), the independent stdlib recompute, the evidence audit, the
            # gate-critical evidence_audit_ alias, and a non-empty trigger check.
            # Zero-byte placeholders and non-conforming JSON fail closed. Sessions
            # predating the campaign start are grandfathered.
            g03 = _gap_tracka_03_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["gap_tracka_03"] = g03
            if g03["required"]:
                if g03["missing_required_artifacts"]:
                    payload["failures"].append(
                        "GAP_TRACKA_03_ARTIFACTS_MISSING:"
                        + ",".join(g03["missing_required_artifacts"])
                    )
                if g03["empty_required_artifacts"]:
                    payload["failures"].append(
                        "GAP_TRACKA_03_ARTIFACTS_EMPTY:"
                        + ",".join(g03["empty_required_artifacts"])
                    )
                if g03["content_failures"]:
                    payload["failures"].append(
                        "GAP_TRACKA_03_CONTENT_INVALID:"
                        + ",".join(g03["content_failures"])
                    )
                if not g03["has_trigger_check"]:
                    payload["failures"].append(
                        f"GAP_TRACKA_03_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-GAP-TRACKA-03-CALIBRATION-DECISION: FCLR-GAP-TRACKA-03 is
            # TERMINAL PROMOTED on discrimination but C2 calibration degrades vs
            # B1. After the deployment-readiness calibration campaign starts, a
            # post-start session cannot satisfy the gate with a trigger-only,
            # prose-only, source-probe-only, audit-only, prereg-only,
            # verify-and-stop, or arbitrary recompute_* session. It must emit the
            # outcome-blind calibration prereg freeze + heavy calibration /
            # decision-curve evaluation triad + independent stdlib recompute
            # (all_checks_match=true) + calibration evidence audit + gate-critical
            # evidence_audit_ alias + non-empty trigger check. Zero-byte
            # placeholders and non-conforming JSON fail closed. Sessions predating
            # the campaign start are grandfathered.
            g03c = _gap_tracka_03_calib_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["gap_tracka_03_calib"] = g03c
            if g03c["required"]:
                if g03c["missing_required_artifacts"]:
                    payload["failures"].append(
                        "GAP_TRACKA_03_CALIB_ARTIFACTS_MISSING:"
                        + ",".join(g03c["missing_required_artifacts"])
                    )
                if g03c["empty_required_artifacts"]:
                    payload["failures"].append(
                        "GAP_TRACKA_03_CALIB_ARTIFACTS_EMPTY:"
                        + ",".join(g03c["empty_required_artifacts"])
                    )
                if g03c["content_failures"]:
                    payload["failures"].append(
                        "GAP_TRACKA_03_CALIB_CONTENT_INVALID:"
                        + ",".join(g03c["content_failures"])
                    )
                if not g03c["has_trigger_check"]:
                    payload["failures"].append(
                        f"GAP_TRACKA_03_CALIB_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

            # FCLR-FINAL-HOLDOUT-01: after the sealed final-holdout confirmatory
            # campaign starts, a post-start session cannot satisfy the gate with a
            # trigger-only, prose-only, audit-only, prereg-only, verify-and-stop, or
            # arbitrary recompute_* session. It must emit the on-disk source
            # registry + outcome-blind prereg freeze + HEAVY holdout evaluation
            # triad + independent stdlib recompute + evidence audit + gate-critical
            # evidence_audit_ alias + trigger check. Sessions predating the campaign
            # start (incl. the development-panel closure session) are grandfathered.
            fh = _final_holdout_state(
                text, latest_sid, latest_info["files"], latest_sdir
            )
            payload["final_holdout"] = fh
            if fh["required"]:
                if fh["missing_required_artifacts"]:
                    payload["failures"].append(
                        "FINAL_HOLDOUT_ARTIFACTS_MISSING:"
                        + ",".join(fh["missing_required_artifacts"])
                    )
                if fh["empty_required_artifacts"]:
                    payload["failures"].append(
                        "FINAL_HOLDOUT_ARTIFACTS_EMPTY:"
                        + ",".join(fh["empty_required_artifacts"])
                    )
                if fh["content_failures"]:
                    payload["failures"].append(
                        "FINAL_HOLDOUT_CONTENT_INVALID:"
                        + ",".join(fh["content_failures"])
                    )
                if not fh["has_trigger_check"]:
                    payload["failures"].append(
                        f"FINAL_HOLDOUT_TRIGGER_CHECK_MISSING:{latest_sid}"
                    )

        complete_sid = None
        for cand in reversed(ids):
            cdir = rs / cand
            if cdir.exists() and not _session_has_required(cdir)["missing"]:
                complete_sid = cand
                break

        heavy_sid = complete_sid or latest_sid
        payload["heavy_session_id"] = heavy_sid
        heavy_sdir = rs / heavy_sid
        if heavy_sdir.exists():
            payload["heavy_session_exists"] = True
            payload["heavy_session_dir"] = str(heavy_sdir.relative_to(repo))
            heavy_info = _session_has_required(heavy_sdir)
            payload["heavy_session_files"] = heavy_info["files"]
            if complete_sid is None:
                # The latest session is a new-style audit + fresh quantitative
                # session. Phase-B/C is carried forward by an older bundle, not
                # duplicated into this session; do not report it as missing.
                payload["heavy_session_mode"] = "new_style_audit_quant"
                payload["heavy_session_missing"] = []
            else:
                payload["heavy_session_mode"] = "phase_b_c_bundle"
                payload["heavy_session_missing"] = heavy_info["missing"]
                if heavy_info["missing"]:
                    payload["failures"].append(
                        f"HEAVY_SESSION_ARTIFACTS_MISSING:{heavy_sid}:{heavy_info['missing']}"
                    )
        else:
            payload["heavy_session_mode"] = "missing"
            payload["heavy_session_missing"] = []

    # (3) Root churn cap.
    rc = _root_count(rs)
    payload["root_count"] = rc
    if rc > ROOT_COUNT_CAP:
        payload["failures"].append(f"ROOT_COUNT_EXCEEDS_CAP:{rc}>{ROOT_COUNT_CAP}")

    payload["pass"] = not payload["failures"]
    payload["reason_code"] = "OK" if payload["pass"] else "HANDOFF_HEAVYWORK_GATE_FAILED"
    return payload


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    res = check()
    if args.json:
        print(json.dumps(res, indent=2, sort_keys=True))
    else:
        status = "PASS" if res["pass"] else "FAIL"
        print(
            f"[{status}] handoff-heavywork gate: handoff={res['handoff_exists']} "
            f"markers={res['handoff_markers_ok']} "
            f"heavy_session={res['heavy_session_id']} "
            f"session_ok={res['heavy_session_exists'] and not res['heavy_session_missing']} "
            f"root={res['root_count']}/{res['root_count_cap']} "
            f"reason={res['reason_code']}"
        )
        if res["failures"]:
            for f in res["failures"]:
                print("  -", f)
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())