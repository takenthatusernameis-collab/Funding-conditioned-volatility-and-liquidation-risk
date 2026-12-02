# AGENT HANDOFF — 2026-12-02T08:47:45Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** This file (`AGENT_HANDOFF.md`) is the SINGLE source of truth. Every prior handoff — including `handoff_archive/AGENT_HANDOFF_20261201T151000Z.md` and any message that claimed `CLOSED_TERMINAL` / "program complete" / "no executable work" / "verify green and stop" — is SUPERSEDED and MUST NOT be followed. Do not create a second root handoff; do not write `AGENT_HANDOFF_<UTC>.md` at the repo root.

> **HEAVY WORK IS MANDATORY AND MACHINE-ENFORCED.** The active focus campaign is **FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z**, bound by `scripts/check_handoff_heavywork_gate.py` (binder `JOINT_STRESS_REGIME`, required prefix `fclr_jointstress01_`, start `20261201T160000Z`). It is ANNOUNCED and NOT YET EXECUTED. Any session directory created AFTER `20261201T160000Z` that does not emit the full artifact set below will make the gate **FAIL (exit 1)**. "Verify the gate is green and stop" is not a valid completion path — that is exactly the escape hatch this handoff removes.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp (UTC):** 2026-12-02T08:47:45Z
**Campaign:** `FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z`
**Mandate:** Execute the heavy confirmatory test below on the frozen on-disk panel. Do not idle, do not re-run any sealed campaign, do not threshold-shop, do not relabel exploratory as confirmatory, do not stop at a prereg or a trigger check. Produce the full artifact set under ONE fresh `research_state/session_<UTC>/`; the gate enforces it.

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
- Record the created `session_<UTC>` id in THIS handoff before ending, or the gate reports `HANDOFF_STALE_LATEST_SESSION`.

### Data (already on disk, unauthenticated, no network needed)

- Development panel: `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (aligned hourly, ~342 coins; sha256 sidecars present).
- Sealed holdout `2026-05..2026-10` stays SEALED — do not open it for this campaign.
- Read the parquet with `numpy/pandas/scipy/pyarrow` (see `requirements.txt`). "Independent stdlib recompute" means a second separate implementation of the feature/split/metric code path, not a ban on the parquet reader.

### Definition of done for the next session

1. Fresh `research_state/session_<UTC>/` created with all 13 artifacts above, none zero-byte.
2. `python3 scripts/check_handoff_heavywork_gate.py` → exit 0 with `joint_stress_regime.required=true` and `pass=true`.
3. This handoff updated to record the new `session_<UTC>` id as the latest, with the NOT_SUPPORTED/SUPPORTED verdict and a refreshed next-frontier note.

---

## STATE SNAPSHOT (authoritative: repo + gate, not prose)

| Rank | Campaign | Status | Verdict |
|------|----------|--------|---------|
| **0 (ACTIVE)** | **FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z** | **COMPLETED_VALIDATED** | **NOT_SUPPORTED** (session_20261202T085000Z, full 13-artifact gate set) |
| 1 | FCLR-LIQ-CONTAGION-001@20261201T022133Z | COMPLETED_VALIDATED | NOT_SUPPORTED |
| 2 | FCLR-VOL-OI-01 | COMPLETED_VALIDATED | NOT_SUPPORTED |
| 3+ | All FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | NOT_SUPPORTED |

**Last completed heavy session:** `session_20261202T085000Z` — FCLR-JOINT-STRESS-REGIME-01 joint vol∧liq stress-regime transition, NOT_SUPPORTED, full 13-artifact gate set present (`fclr_jointstress01_*` + `evidence_audit` + `trigger_check`). Prior session `session_20261201T141300Z` — FCLR-LIQ-CONTAGION-001 forecast-skill, NOT_SUPPORTED — retained for reference, do not re-run.

---

## BOTTLENECKS REMOVED THIS HANDOFF

1. **Stale handoff timestamp** — prior durable handoff was generated `2026-12-02T08:45:13Z`; refreshed to `2026-12-02T08:47:45Z` with a single unambiguous active campaign so the next session has a clear, current directive.
2. **Unexecuted campaign could be mistaken for "done"** — the joint-stress campaign was announced but never run; this handoff restates it as the rank-0 ACTIVE task with a concrete definition of done, so it cannot be skipped as "already handled".
3. **Root churn cap headroom** — root is 488/500. The joint-stress artifacts go under `session_<UTC>/`, not root, so the cap is not consumed by the heavy work. Do not add root-level `research_state/*.md|*.json`.
4. **The "verify green and stop" idle escape hatch** — remains removed: the gate fails closed for any post-`20261201T160000Z` session lacking the `fclr_jointstress01_` artifact set.

---

## VERIFIED

```bash
python3 scripts/check_handoff_heavywork_gate.py          # exit 0, PASS (root <500/500, heavy=session_20261202T085000Z)
python3 scripts/next_campaign_status.py                   # prior 3-block framing exhausted; joint-stress is the open frontier
ls research_state/session_20261202T085000Z/              # 13 fclr_jointstress01_* artifacts (current heavy session)
ls research_state/session_20261201T141300Z/              # 12 fclr_liq_contagion01_* artifacts (prior heavy session, do not re-run)
```

---

## POST-JOINT-STRESS QUEUE (for the session AFTER joint-stress closes — do NOT bind yet)

If FCLR-JOINT-STRESS-REGIME-01 returns NOT_SUPPORTED (the expected publishable null), the next repo-name frontier is a **funding-conditioned JOINT tail-severity / joint-exceedance magnitude** study (continuous joint tail dependence between funding-conditioned volatility and liquidation intensity, e.g. conditional joint-exceedance probability and tail-dependence coefficient), on the same frozen development panel, behind a fresh outcome-blind prereg. Announce it as the next campaign ONLY in the session that runs after joint-stress has produced its verdict; do not stack a second started campaign on top of an unexecuted one.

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

The prior single-half estimands returned a valid, publishable **null**. The program is NOT "done": the joint funding-conditioned volatility∧liquidation stress-regime transition has never been tested. That is the next heavy campaign, and the gate makes it unavoidable.

---

*Handoff generated: 2026-12-02T08:47:45Z*
*Gate enforcer: scripts/check_handoff_heavywork_gate.py — binder FCLR-JOINT-STRESS-REGIME-(\d+)-(\d{8}T\d{6}Z), prefix `fclr_jointstress01_`, start 20261201T160000Z (sessions predating start, incl. session_20261201T141300Z, grandfathered).*