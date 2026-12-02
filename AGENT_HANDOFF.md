# AGENT HANDOFF — 2026-12-02T10:11:03Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** This file is the SINGLE source of truth. Every prior handoff—including `handoff_archive/AGENT_HANDOFF_20261201T151000Z.md` and any message claiming `CLOSED_TERMINAL`, “program complete,” “no executable work,” or “verify green and stop”—is SUPERSEDED and MUST NOT be followed. Do not create a second root handoff or any root-level `AGENT_HANDOFF_<UTC>.md`.

> **HEAVY WORK IS MANDATORY AND MACHINE-ENFORCED.** The active focus campaign is **FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z**, bound by `scripts/check_handoff_heavywork_gate.py` (binder `JOINT_TAIL_DEP`, required prefix `fclr_jointtail01_`, start `20261202T101103Z`). It is ANNOUNCED and NOT YET EXECUTED. Any session directory created AFTER `20261202T101103Z` that does not emit the full artifact set below will make the gate **FAIL (exit 1)**. “Verify the gate is green and stop” is not a valid completion path.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp (UTC):** 2026-12-02T10:11:03Z
**Campaign:** `FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z`
**Mandate:** Execute the heavy confirmatory tail-dependence study below on the frozen on-disk development panel. Do not idle, do not re-run any sealed campaign, do not threshold-shop, do not relabel exploratory as confirmatory, and do not stop at a prereg or trigger check. Produce the full artifact set under ONE fresh `research_state/session_<UTC>/`; the gate enforces it.

### The one repo-name frontier never tested: JOINT TAIL DEPENDENCE (volatility ∧ liquidation)

The repository name has two halves—**funding-conditioned volatility** and **liquidation risk**. Prior confirmatory campaigns tested each half separately and then tested only the *occurrence* of their joint top-tercile stress regime. The remaining distinct estimand is the **strength and funding-conditioning of dependence in the joint upper tail**, not another occurrence classifier.

### Estimand (frozen before outcomes)

For each coin-hour on the frozen `ironflow_bulk` development panel, define:
1. `RV_{t+24}`: next-24h realized variance.
2. `LIQ_{t+1}`: next-1h observed liquidation notional intensity.
3. Train-only 70th-percentile thresholds `q_RV` and `q_LIQ`.
4. Joint exceedance `E_t = 1{RV_{t+24} > q_RV AND LIQ_{t+1} > q_LIQ}`.
5. Conditional joint-exceedance probability `P(E_t=1 | funding/price/OI state)` and upper-tail dependence coefficient estimated from the joint exceedance table.

**Candidate (C2):** funding-conditioned logistic/GLM using signed funding, |funding|, mark/index premium, mark/EMA distance, OI change, and lagged RV/liq terms.
**Baseline (B1):** realized-volatility-only logistic using the same lagged RV terms WITHOUT funding/OI/liq features.
**Metric:** out-of-sample Brier score and log-loss on `E_t`, plus the funding-tercile contrast in conditional joint-exceedance probability and the empirical upper-tail dependence coefficient, under a **walk-forward chronological split** (train on early months, test on later months; purge+embargo ≥ 48h; non-overlapping test blocks).
**Materiality floor:** ≥ 2% relative Brier reduction of C2 vs B1, with block-bootstrap 95% CI excluding 0 and Holm-adjusted significance across declared test blocks.
**Verdict:** SUPPORTED only if floor + CI + Holm all pass; otherwise NOT_SUPPORTED (a valid, publishable null).

### Required artifacts (all under one fresh `research_state/session_<UTC>/`, no zero-byte placeholders)

```
fclr_jointtail01_source_registry_<UTC>.json
fclr_jointtail01_source_registry_<UTC>.md
fclr_jointtail01_prereg_<UTC>.json
fclr_jointtail01_prereg_<UTC>.md
fclr_jointtail01_eval_<UTC>.py
fclr_jointtail01_eval_<UTC>.json
fclr_jointtail01_eval_<UTC>.md
fclr_jointtail01_recompute_<UTC>.py
fclr_jointtail01_recompute_<UTC>.json
fclr_jointtail01_evidence_audit_<UTC>.json
fclr_jointtail01_evidence_audit_<UTC>.md
evidence_audit_<UTC>.json
trigger_check_<UTC>.json
```

- `prereg` MUST be frozen (written) BEFORE any outcome is computed and must hash-bind the panel + the 70th-percentile thresholds + split boundaries.
- `recompute` MUST be an INDEPENDENT stdlib re-implementation (different code path) that reproduces `all_checks_match=true`.
- `trigger_check` MUST be non-empty JSON (inert is fine; it records that no external reopen trigger fired).
- Record the created `session_<UTC>` id in THIS handoff before ending, or the gate reports `HANDOFF_STALE_LATEST_SESSION`.

### Data (already on disk, unauthenticated, no network needed)

- Development panel: `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (aligned hourly, ~342 coins; sha256 sidecars present).
- Sealed holdout `2026-05..2026-10` stays SEALED — do not open it for this campaign.
- Read the parquet with `numpy/pandas/scipy/pyarrow` (see `requirements.txt`). “Independent stdlib recompute” means a second separate implementation of the feature/split/metric code path, not a ban on the parquet reader.

### Definition of done for the next session

1. Fresh `research_state/session_<UTC>/` created with all 13 artifacts above, none zero-byte.
2. `python3 scripts/check_handoff_heavywork_gate.py` exits 0 with `joint_tail_dep.required=true` and `pass=true`.
3. This handoff updated to record the new `session_<UTC>` as latest, with the NOT_SUPPORTED/SUPPORTED verdict and a refreshed next-frontier note.

---

## STATE SNAPSHOT (authoritative: repo + gate, not prose)

| Rank | Campaign | Status | Verdict |
|------|----------|--------|---------|
| **0 (COMPLETED)** | **FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z** | **COMPLETED_VALIDATED** | **NOT_SUPPORTED (session_20261202T105249Z)** |
| 1 | FCLR-JOINT-STRESS-REGIME-01@20261201T160000Z | COMPLETED_VALIDATED | NOT_SUPPORTED (session_20261202T085000Z) |
| 2 | FCLR-LIQ-CONTAGION-001@20261201T022133Z | COMPLETED_VALIDATED | NOT_SUPPORTED |
| 3 | FCLR-VOL-OI-01 | COMPLETED_VALIDATED | NOT_SUPPORTED |
| 4+ | All FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | NOT_SUPPORTED |

**Last completed heavy session:** `session_20261202T105249Z` — joint upper-tail dependence / conditional joint-exceedance, NOT_SUPPORTED (materiality floor met, CI excludes zero, Holm not significant), full 13-artifact set present, gate pass=true.

---

## BOTTLENECKS REMOVED THIS HANDOFF

1. **Stale “ACTIVE” pointer** — the prior handoff contradicted itself by naming the completed joint-stress occurrence campaign as active. This refresh demotes it and names the unexecuted tail-dependence campaign as rank 0.
2. **Idle escape hatch** — the gate fails closed for any post-`20261202T101103Z` session lacking the `fclr_jointtail01_` artifact set.
3. **Root churn** — all new artifacts go under `session_<UTC>/`, not the `research_state/` root (cap 500; currently 488/500).
4. **Single handoff invariant** — no second root handoff is created or authorized.

---

## VERIFIED

```bash
python3 scripts/check_handoff_heavywork_gate.py
python3 scripts/next_campaign_status.py
ls research_state/session_20261202T085000Z/
ls research_state/session_20261202T105249Z/
```

---

## POST-TAIL-DEPENDENCE QUEUE (do NOT bind yet)

If FCLR-JOINT-TAIL-DEPENDENCE-01 returns NOT_SUPPORTED, the next candidate is a **funding-conditioned joint tail-severity regression** (continuous joint exceedance magnitude, not occurrence), behind a fresh outcome-blind prereg. Announce it only in the session after tail-dependence produces its verdict.

---

## ABSOLUTE PROHIBITIONS FOR FUTURE SESSIONS

1. Do NOT re-run any sealed/terminal campaign.
2. Do NOT re-open the sealed 2026-05..2026-10 holdout.
3. Do NOT build a risk overlay.
4. Do NOT add root-level `research_state/*.md|*.json`.
5. Do NOT threshold-shop after outcomes; do NOT relabel exploratory as confirmatory.
6. Do NOT “verify green and stop.”
7. Do NOT create a second root handoff file.

---

## VERDICT

The occurrence-level joint stress test returned a valid publishable null. The program is NOT done: the **joint upper-tail dependence / conditional joint-exceedance** estimand has never been tested. That is the next heavy campaign, and the gate makes it unavoidable.

---

*Handoff generated: 2026-12-02T10:11:03Z*
*Gate enforcer: scripts/check_handoff_heavywork_gate.py — binder FCLR-JOINT-TAIL-DEPENDENCE-(\d+)-(\d{8}T\d{6}Z), prefix `fclr_jointtail01_`, start 20261202T101103Z.*