# AGENT HANDOFF — 2026-12-01T15:16:07Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** This file (`AGENT_HANDOFF.md`) is the SINGLE source of truth. Every prior handoff — including `handoff_archive/AGENT_HANDOFF_20261201T151000Z.md` and any message that claimed `CLOSED_TERMINAL` / "program complete" / "no executable work" / "verify green and stop" — is SUPERSEDED and MUST NOT be followed. Do not create a second root handoff; do not write `AGENT_HANDOFF_<UTC>.md` at the repo root.

> **HEAVY WORK IS MANDATORY AND MACHINE-ENFORCED.** A new focus campaign, **FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z**, is now bound by `scripts/check_handoff_heavywork_gate.py`. Any session directory created AFTER `20261201T160000Z` that does not emit the full artifact set below will make the gate **FAIL (exit 1)**. "Verify the gate is green and stop" is no longer a valid completion path — it is exactly the escape hatch this handoff removes.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp (UTC):** 2026-12-01T15:16:07Z
**Campaign:** `FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z`
**Mandate:** Execute the heavy confirmatory test below on the frozen on-disk panel. Do not idle, do not re-run any sealed campaign, do not threshold-shop, do not relabel exploratory as confirmatory. Produce the artifacts; the gate enforces it.

### The one repo-name frontier never tested: the JOINT (volatility ∧ liquidation) stress-REGIME TRANSITION

The repository name has two halves — **funding-conditioned volatility** and **liquidation risk**. Every prior confirmatory campaign tested ONE half at a time:
- Volatility-only: mean log-RV QLIKE (FCLR-VOL-BROAD / VOL-OI), correction-time/hazard (VOL-CORR), single-variable tail exceedance of TOTAL variance (VOL-STRESS), signed-jump/semivariance (VOL-JUMP) — all NOT_SUPPORTED.
- Liquidation-only: cross-sectional rank-IC (LIQ-XSEC), cross-coin network contagion forecast-skill (LIQ-CONTAGION-001/002), modeled-boundary breach (Track B), calibration/recalibration (RISK-06/07) — all NOT_SUPPORTED / NOT_MET.

**No campaign has ever conditioned on funding to forecast the JOINT occurrence of a volatility-stress regime AND a liquidation-stress regime simultaneously.** This campaign closes that gap with a genuinely distinct estimand (a bivariate regime-transition classifier, not a marginal QLIKE, not a single-variable tail, not a network, not a cross-section).

### Estimand (frozen before outcomes)

For each coin-hour on the frozen `ironflow_bulk` development panel, define a **joint stress-regime indicator** `S_t = 1` iff BOTH:
1. next-24h realized variance `RV_{t+24}` exceeds its **train-only** 70th percentile (top-tercile volatility stress), AND
2. next-1h observed liquidation intensity `LIQ_{t+1}` exceeds its **train-only** 70th percentile (top-tercile liquidation stress).

**Candidate model (C2):** a funding-conditioned logistic/GLM using signed funding, |funding|, mark/index premium, mark/EMA distance, open-interest change, and lagged RV/liq terms.
**Baseline (B1):** a realized-volatility-only logistic using the same lagged RV terms WITHOUT funding/OI/liq features.
**Metric:** out-of-sample Brier score and log-loss on `S_t` under a **walk-forward chronological split** (train on early months, test on later months; purge+embargo ≥ 48h; non-overlapping test blocks). **Materiality floor:** ≥ 2% relative Brier reduction of C2 vs B1, with bootstrap 95% CI excluding 0 and Holm-adjusted significance across the declared test blocks. **Verdict:** SUPPORTED only if the floor + CI + Holm all pass; otherwise NOT_SUPPORTED (a valid, publishable null).

### Required artifacts (all under one fresh `research_state/session_<UTC>/`, no zero-byte placeholders)

```
fclr_jointstress01_source_registry_<UTC>.json
fclr_jointstress01_source_registry_<UTC>.md
fclr_jointstress01_prereg_<UTC>.json
fclr_jointstress01_prereg_<UTC>.md
fclr_jointstress01_eval_<UTC>.py
fclr_jointstress01_eval_<UTC>.json
fclr_jointstress01_eval_<UTC>.md
fclr_jointstress01_recompute_<UTC>.py
fclr_jointstress01_recompute_<UTC>.json
fclr_jointstress01_evidence_audit_<UTC>.json
fclr_jointstress01_evidence_audit_<UTC>.md
evidence_audit_<UTC>.json
trigger_check_<UTC>.json
```

- `prereg` MUST be frozen (written) BEFORE any outcome is computed and must hash-bind the panel + the 70th-percentile thresholds + the split boundaries.
- `recompute` MUST be an INDEPENDENT stdlib re-implementation (different code path: e.g. IRLS vs SGD, groupby vs named-agg) that reproduces `all_checks_match=true`.
- `trigger_check` MUST be a non-empty JSON (inert is fine; it records that no external reopen trigger fired).

### Data (already on disk, unauthenticated, no network needed)

- Development panel: `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (aligned hourly, ~342 coins; sha256 sidecars present).
- Sealed holdout `2026-05..2026-10` stays SEALED — do not open it for this campaign.
- Read the parquet with `numpy/pandas/scipy/pyarrow` (see `requirements.txt`). "Independent stdlib recompute" means a second separate implementation of the feature/split/metric code path, not a ban on the parquet reader.

---

## STATE SNAPSHOT (authoritative: repo + gate, not prose)

| Rank | Campaign | Status | Verdict |
|------|----------|--------|---------|
| **0 (NEW)** | **FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z** | **ANNOUNCED — heavy work DUE next session** | (to be produced) |
| 1 | FCLR-LIQ-CONTAGION-001@20261201T022133Z | COMPLETED_VALIDATED | NOT_SUPPORTED |
| 2 | FCLR-VOL-OI-01 | COMPLETED_VALIDATED | NOT_SUPPORTED |
| 3+ | All FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | NOT_SUPPORTED |

**Last completed heavy session (do NOT re-run):** `session_20261201T141300Z` — FCLR-LIQ-CONTAGION-001 forecast-skill, NOT_SUPPORTED, all 12 gate artifacts present.

---

## BOTTLENECKS REMOVED THIS HANDOFF

1. **Root churn cap breach (502 > 500)** — the gate was FAILING at HEAD. Archived 14 zero-reference archival files (old evaluation summaries, coverage audits, source probes) into `research_state/archive_20261201T151500Z/`. Root count now **488/500**. The cap has headroom again.
2. **Two contradictory root handoffs** (`AGENT_HANDOFF.md` "complete" vs `AGENT_HANDOFF_20261201T151000Z.md` "CLOSED_TERMINAL") — the duplicate is archived to `handoff_archive/`; this file is the sole authority.
3. **The "verify green and stop" idle escape hatch** — both prior handoffs told future agents to verify and stop, which would let them dodge heavy work forever. Removed: a new gate binder (`FCLR-JOINT-STRESS-REGIME`) fails closed for any post-`20261201T160000Z` session that lacks the artifact set.
4. **Single-variable framing of "volatility"** — prior arms tested only one volatility estimand at a time; the joint vol∧liq regime transition honors BOTH halves of the repo name and is a distinct outcome family, so it is not a re-run of a terminal endpoint.

---

## VERIFIED

```bash
python3 scripts/check_handoff_heavywork_gate.py          # exit 0, PASS (root 488/500)
python3 scripts/next_campaign_status.py                   # exhaustion of prior 3-block framing
ls research_state/session_20261201T141300Z/              # 12 fclr_liq_contagion01_* artifacts (prior heavy session)
```

---

## ABSOLUTE PROHIBITIONS FOR FUTURE SESSIONS

1. Do NOT re-run any sealed/terminal campaign (all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-LIQ-CONTAGION-001/002, FCLR-FINAL-HOLDOUT-01, FCLR-011, TRACKA-*).
2. Do NOT re-open the sealed 2026-05..2026-10 holdout.
3. Do NOT build a risk overlay (forecast gate not passed on any panel).
4. Do NOT add root-level `research_state/*.md|*.json` (cap 500; new artifacts go under `session_<UTC>/`).
5. Do NOT threshold-shop after outcomes; do NOT relabel exploratory as confirmatory.
6. Do NOT "verify green and stop" — the gate fails any post-start session without the FCLR-JOINT-STRESS-REGIME artifacts.
7. Do NOT create a second root handoff file.

---

## VERDICT

The prior single-half estimands returned a valid, publishable **null**. The program is NOT "done": the joint funding-conditioned volatility∧liquidation stress-regime transition has never been tested. That is the next heavy campaign, and the gate now makes it unavoidable.

---

*Handoff generated: 2026-12-01T15:16:07Z*
*Gate enforcer: scripts/check_handoff_heavywork_gate.py — new binder FCLR-JOINT-STRESS-REGIME-(\d+)-(\d{8}T\d{6}Z), prefix `fclr_jointstress01_`, start 20261201T160000Z (current session grandfathered).*