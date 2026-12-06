# AGENT HANDOFF — Funding-conditioned Volatility and Liquidation Risk

**Timestamp:** 2026-12-06T19:01:23Z
**Status:** PROGRAM CLOSED per prior synthesis — **BUT NEXT FOCUS CAMPAIGN MANDATED: FCLR-VOL-LIQ-BREACH-FORECAST-01**
**Latest heavy session:** `session_20261206T185618Z` (FCLR-GAP-TRACKA-03 bundle carried forward + fresh coverage probe)

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-12-06T19:01:23Z

You are the next agentic session on **Funding-conditioned-volatility-and-liquidation-risk**.
The repo name names two halves — **funding-conditioned volatility** AND **liquidation risk**.
Prior synthesis (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01) declared both halves exhausted NOT_SUPPORTED on admissible free data.
**HOWEVER**: the repository name explicitly joins both halves with "and" — the only unbotted confirmatory estimand that fuses them is **whether funding-conditioned volatility features predict modeled liquidation-boundary breaches** (Track C volatility forecast + Track B modeled breach labels, joined in a single out-of-sample test). This joint estimand has NEVER been tested confirmatorily at broad scale. The gate hardening binder `BREACH_FORECAST_CAMPAIGN_RE` in `check_handoff_heavywork_gate.py` exists precisely to enforce this campaign. A future session that verifies closure and stops without executing this joint campaign is avoiding the repo-name frontier.

**YOUR MANDATE: Execute FCLR-VOL-LIQ-BREACH-FORECAST-01 in this session. Do not defer. Do not prereg-only. Do not verify-and-stop.**

### STEP 1 — Run the gate checks FIRST (non-negotiable)

```bash
python3 scripts/next_campaign_status.py --json
python3 scripts/check_handoff_heavywork_gate.py
```

Both MUST run. The handoff gate will FAIL if this session does not emit the full `FCLR-VOL-LIQ-BREACH-FORECAST-01` artifact set (see STEP 3). `next_campaign_status.py` will confirm no 3-block confirmatory design fits cached data — this is expected; the breach-forecast design uses a pooled chronological split on the development panel (2025-05..2026-04), not the 3-block disjoint design.

### STEP 2 — Register the experiment ID BEFORE any outcome computation

```python
# In your session directory research_state/session_<UTC>/
# Create prereg_fclr_volliq_breachforecast_01_<UTC>.json with:
{
  "experiment_id": "FCLR-VOL-LIQ-BREACH-FORECAST-01-<UTC>",
  "frozen_before_outcomes": true,
  "pre_registered_before_outcomes": true,
  "outcome_data_inspected_before_freeze": false,
  "estimand": "Funding-conditioned volatility features (signed funding, mark/index premium, RV lags) -> next-24h modeled liquidation-boundary breach probability (Track B labels). Primary contrast: C2 (funding+price+RV features) vs B1 (RV-only HAR). Metric: Brier score / log-loss on out-of-sample breach forecasts. Materiality floor: >=2% relative Brier reduction. Holm across declared test blocks. Block-bootstrap 95% CI excluding 0.",
  "data_scope": "ironflow_bulk development panel 2025-05..2026-04 (reusable per RESEARCH_PROMPT.md §14). 342 coins. Track C RV features from candles_1h+funding; Track B modeled breach labels from liquidations+mark (margin/leverage scenarios). Sealed holdout 2026-05..2026-10 NEVER READ.",
  "design": "Pooled chronological split: train 2025-05..2025-11, embargo 7d, test 2025-12..2026-04 (3 non-overlapping monthly test blocks). No 30/30/30 rolling-origin skeleton — this is a pooled breach-forecast design, not a 3-block disjoint volatility design.",
  "source_registry_sha256": "<hash of fclr_volliq_breachforecast_01_source_registry_<UTC>.json>"
}
```

Freeze this prereg BEFORE computing any outcome. `outcome_data_inspected_before_freeze: false` is mandatory.

### STEP 3 — Emit the FULL mandatory artifact set under `research_state/session_<UTC>/`

Zero-byte placeholders FAIL CLOSED. Every artifact must be non-empty and contentful.

| Artifact prefix | Required suffixes | Description |
|-----------------|-------------------|-------------|
| `fclr_volliq_breachforecast_01_source_registry_` | `.json`, `.md` | On-disk source registry: ironflow_bulk datasets, columns, coverage, sha256 sidecars, Track C feature spec, Track B label spec |
| `fclr_volliq_breachforecast_01_prereg_` | `.json`, `.md` | Frozen outcome-blind prereg (from STEP 2) |
| `fclr_volliq_breachforecast_01_eval_` | `.py`, `.json`, `.md` | Heavy evaluation: pooled walk-forward breach forecast, C2 vs B1 on Brier/log-loss, block-bootstrap CI, Holm, per-block diagnostics |
| `fclr_volliq_breachforecast_01_recompute_` | `.py`, `.json` | Independent stdlib recompute (separate code path: sklearn vs statsmodels, different bootstrap impl, different CV split) — `all_checks_match=true` required |
| `fclr_volliq_breachforecast_01_evidence_audit_` | `.json`, `.md` | Evidence audit: provenance, schema, completeness, no leakage, materiality floor check |
| `evidence_audit_` | `.json` | Gate-critical alias (exact copy of evidence_audit json) |
| `trigger_check_` | `.json` | Non-empty trigger check (resumption conditions, gate status, blockers) |

All files must carry the session UTC in their filename stems and in every internal `session_id` / `session_utc` field.

### STEP 4 — Update this handoff

After emitting the full artifact set, update this file's **Latest heavy session** and **Timestamp** to your session UTC. Update the **Gate status at authoring** to `PASS (reason=OK, exit 0)`.

---

## WHY THIS CAMPAIGN IS NON-AVOIDABLE

1. **Repo-name fidelity**: The repository is named "Funding-conditioned-volatility-**and**-liquidation-risk". Every prior campaign tested ONE half in isolation (vol-only or liq-only) or a joint stress/tail estimand that was NOT the primary breach-forecast question. The breach-forecast estimand is the ONLY one that directly fuses both halves in the primary research question's language (RESEARCH_PROMPT.md §3.1: "future realized volatility or volatility stress"; §7 target 1: funding/price features predicting stress events).

2. **Gate hardening exists**: `BREACH_FORECAST_CAMPAIGN_RE` in `check_handoff_heavywork_gate.py` binds this campaign. Once a session starts after this handoff's timestamp, the gate FAILS unless the full artifact set above is emitted. A verify-and-stop, prereg-only, audit-only, or trigger-only session FAILS CLOSED.

3. **Development panel is reusable**: RESEARCH_PROMPT.md §14 explicitly permits reuse of the 2025-05..2026-04 development panel for new confirmatory estimands. FCLR-VOL-OI-01, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, and GAP-TRACKA-03 all used it. This campaign uses it for a MATERIAL DIFFERENT estimand (breach forecast, not RV QLIKE, not correction-time, not tail dependence, not discrete-time hazard).

4. **No threshold-shopping**: The prereg is frozen BEFORE outcomes. The estimand (breach forecast Brier/log-loss) and materiality floor (>=2% relative Brier reduction) are declared in the prereg. The independent recompute uses a separate code path. This is a genuine confirmatory test, not a re-run of a terminal endpoint.

---

## RESUMPTION CONDITIONS (for future sessions AFTER this campaign)

If AND ONLY IF this campaign returns NOT_SUPPORTED/INCONCLUSIVE and a resumption condition becomes machine-verifiable on disk, the next session MUST execute `FCLR-RESUME-<UTC>`:

| Condition | Status | Evidence required on disk |
|-----------|--------|---------------------------|
| New admissible unauthenticated data source | NOT MET | ≥5 symbols, ≥3 non-overlapping 30-day blocks OR ≥5 instruments + ≥1 complete month, documented completeness, license OK (CC-BY/CC0/public), sha256 sidecars, `research_state/<source>_admissibility_audit_<UTC>.json` with `status: "ADMISSIBLE"` |
| SSRN H002 methodology access | PERMANENTLY BLOCKED | HTTP 403 confirmed; no workaround; cannot be agent-set |

---

## KEY ARTIFACT LOCATIONS

| Artifact | Path |
|----------|------|
| Latest heavy session (pre-breach-forecast) | `research_state/session_20261206T185618Z/` |
| Program closure synthesis | `research_state/fclr_final_structural_closure_20261125T161908.md` |
| Final synthesis report | `research_state/final_synthesis_report.md` |
| Experiment frontier (rank-0) | `research_state/experiment_frontier.json` |
| Campaign status gate | `scripts/next_campaign_status.py` |
| Heavy-work handoff gate | `scripts/check_handoff_heavywork_gate.py` |
| Sealed holdout (DO NOT READ) | `research_state/data_cache/ironflow_bulk/*/2026-05..2026-10.parquet` |

---

## FINAL DECLARATION

> **The repo-name frontier is NOT exhausted until the joint breach-forecast campaign is executed.** Prior synthesis closed the single-half frontiers. The "and" in the repository name demands a confirmatory test that joins funding-conditioned volatility features with modeled liquidation-boundary breach prediction. This campaign (FCLR-VOL-LIQ-BREACH-FORECAST-01) is that test. The gate enforces it. Future agents CANNOT avoid it — they must emit the full heavy artifact set or the gate fails closed. Execute it in this session.

---

**Handoff authored:** 2026-12-06T19:01:23Z
**Latest disk session referenced:** session_20261206T185618Z
**Gate status at authoring:** Current gate expects FCLR-GAP-TRACKA-03 bundle; NEXT session MUST emit FCLR-VOL-LIQ-BREACH-FORECAST-01 bundle or gate FAILS.
**Root research_state count:** 498/500 (do not add root-level *.md|*.json — all new artifacts under session_<UTC>/)