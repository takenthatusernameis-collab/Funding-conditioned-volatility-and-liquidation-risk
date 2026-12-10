# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-10T13:08:42Z
**Session State:** HANDOFF REFRESH + REAL SOURCE-DISCOVERY SWEEP COMPLETE. Prior closure session session_20261210T110507Z remains the last completed heavy session for the program-closure binder; this refresh executed a fresh bounded discovery sweep in session_20261210T125815Z (8 candidates probed unauthenticated, 0 pass rubric, recompute `all_checks_match: true`) and added the missing machine binder for the discovery campaign. Superseded handoff archived at `handoff_archive/AGENT_HANDOFF_20261210T123811Z_superseded.md`.
**Last completed heavy sessions:** program closure `FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z` COMPLETE (incl. RISK-07 fast recalibration, campaign `FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z`); discovery sweep-02 COMPLETE (see §4). Full-suite result: gate PASS (re-run in §1).

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-10T13:08:42Z**
**Status: program CLOSED on frozen data; the ONLY live work is the gate-bound discovery campaign below. Verify-and-stop will FAIL the gate.**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 scripts/check_handoff_heavywork_gate.py   # must PASS; payload must show next_source_discovery_02 present
python3 scripts/next_campaign_status.py           # must end: "no feasible 3-block design in ANY domain"
ls -la research_state/session_20261210T125815Z/   # discovery-02 artifacts + carried-forward closure bundle, all non-empty
```

If both gates are green, do **not** initiate any new confirmatory campaign on frozen data, and do **not** stop there either: execute §3 in this same session. The gate now fails closed on trigger-only / audit-only / verify-and-stop sessions (binder `next_source_discovery_02` in `scripts/check_handoff_heavywork_gate.py`).

## 2. Repository-name priority (why this is the only live work)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. Both halves are exhausted on frozen data:

- **Funding/volatility half:** all broad-panel and archive confirmatory arms closed NOT_SUPPORTED, except the discrete-time liquidation-hazard arm (GAP-TRACKA-03) TERMINAL PROMOTED on discrimination (C-index CI excludes zero; independent recompute matches), with calibration handled by the recalibration campaign (PAVA-calibrated model retains discrimination gain but remains marginally worse on Brier/log-loss/ECE — preserved caveat, verdict DEPLOY_WITH_RECALIBRATION_PAVA).
- **Liquidation-risk half:** confirmatory program closed; the sealed final holdout was scored once under its own frozen campaign; `next_campaign_status.py` returns "no feasible 3-block design in ANY domain" (Binance 5-symbol contiguous + disjoint frontiers infeasible; Hyperliquid bulk/extended frontiers exhausted).

Correction of a stale prior claim: `research_state/hypothesis_registry.json` holds 35 entries with mixed statuses (not "28 all-terminal"); do not quote the old count. The binding fact is unchanged: every reopen path that matters requires `NEW_OBSERVED_LIQUIDATION_SOURCE`.

## 3. YOUR TASK — execute FCLR-NEXT-SOURCE-DISCOVERY-02 in ONE fresh session (gate-bound, cannot be deferred)

**Campaign ID:** `FCLR-NEXT-SOURCE-DISCOVERY-02-20261210T125815Z`
**Bottleneck removed by the prior session:** the predecessor discovery campaign existed as prose only — no gate binder — so a session could pass by verifying and stopping. It is now machine-bound: any session after the campaign start whose latest session lacks the artifacts below FAILS `check_handoff_heavywork_gate.py` (`NEXT_SOURCE_DISCOVERY_02_ARTIFACTS_MISSING`).

In a single fresh `research_state/session_<your-UTC>/`, produce (all non-empty, no placeholders):

1. `fclr_nextsrcdisc02_source_registry_<UTC>.json` + `.md` — every candidate checked this session: exact URL/endpoint, method, access date, HTTP status, ETag/Last-Modified, sampled-body sha256.
2. `fclr_nextsrcdisc02_probe_<UTC>.py` + `.json` + `.md` — bounded unauthenticated probe script + dated results (≤1 retry, ≤15s timeouts, no credentials/keys/signup/requester-pays, ever).
3. `fclr_nextsrcdisc02_viability_decision_<UTC>.json` + `.md` — per-candidate verdict against the rubric: **≥5 symbols, ≥3 non-overlapping 30-day blocks, documented completeness, license OK, unauthenticated**. Re-probing the identical endpoint with no new evidence is not progress; a re-probe is only admissible with a dated change (new listing path, new dataset, endpoint change) recorded in the registry.
4. `fclr_nextsrcdisc02_discovery_eval_<UTC>.py` + `.json` + `.md` — quantitative rubric scoring computed from the probe JSON (symbol/block coverage counts, gap analysis). **If any candidate passes the rubric, this file must be the outcome-blind prereg (frozen before any outcome inspection) + confirmatory evaluation on that source, in this same session.** If none passes, it must record the `NO_SOURCE_PASSES_STRUCTURAL_BLOCKER` branch with the byte-level evidence — never a fabricated evaluation.
5. `fclr_nextsrcdisc02_recompute_<UTC>.py` + `.json` — independent stdlib recompute of counts/statuses from the probe JSON (`all_checks_match: true`).
6. `evidence_audit_<UTC>.json` + `.md`, the gate alias `evidence_audit_<UTC>.json`, and a non-empty `trigger_check_<UTC>.json`.
7. Carry forward the complete program-closure bundle (copy the `fclr_liq_risk_program_closure_*` + `fclr_risk07_*` artifacts from the prior closure session) so the closure binder stays green, and record your session as the latest in this handoff.

**Done means:** `python3 scripts/check_handoff_heavywork_gate.py` exits 0 with `next_source_discovery_02.required=true` and `pass=true` for YOUR session. Anything less is an incomplete session — do not hand off a trigger-only or audit-only session.

## 4. What the just-completed sweep established (do not redo blindly)

Executed 2026-12-10 in session_20261210T125815Z (8 unauthenticated probes, recompute matches):

- **Binance Vision `liquidationSnapshot`**: S3 listing HTTP 200 but **zero keys** — no historical observed-liquidation dataset at that prefix (byte-level NO-GO, supersedes older docs-only checks).
- **Binance Vision fundingRate archive**: exists upstream from 2020-01; `BTCUSDT-fundingRate-2024-01.zip` HEAD 200. The local cache's 2024-01..03 NO-FUNDING gap (which blocks two disjoint test blocks in `next_campaign_status.py`) is a *local backfill gap*, not source absence. Funding is a predictor input, **not** an observed-liquidation label: backfilling it does not reopen any liquidation gate, and any volatility-design use requires a new prereg + frontier recompute first — never a silent reopen.
- **Bybit** public API: HTTP 403 geo-block from this egress. **OKX**: current funding value only. **Hyperliquid info**: live-state queries only (the historical panel already on disk is exhausted). **Hugging Face / Zenodo searches**: no admissible ≥5-symbol ≥3-block liquidation panel.
- Consistent with the 2026-11-04 alt-hunt registry (44 NO-GO / 1 GO = the already-exhausted ironflow panel). SSRN secondary-replication source remains HTTP 403.

## 5. DO NOT

- Create new confirmatory campaigns on frozen data (frontier exhausted; see §2).
- Re-run terminal hazard bootstrap or the frozen slow recalibration script (structurally incapable of finishing; superseded by the fast implementation).
- Reopen any sealed holdout outside its own frozen one-time protocol.
- Revert the `fit_logistic` sign fix (all_checks_match: true).
- Emit zero-byte/fabricated placeholders, or submit trigger-only/audit-only/verify-and-stop sessions — the gate fails closed.
- Write root-level `research_state/*.md|*.json` files: root count is 498/500. **All** new artifacts go under `research_state/session_<UTC>/` only.
- Add redundant controllers/schedulers/polling loops or modify `.github/workflows` (protected; see RESEARCH_PROMPT.md §1).

## 6. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py   # PASS, next_source_discovery_02 binder present and grandfathered for the announcing session
grep -n "next_source_discovery_02" scripts/check_handoff_heavywork_gate.py
ls research_state/session_20261210T125815Z/       # registry/probe/viability/eval/recompute/audits present, non-empty
```

**Next session's single highest-value task:** execute §3 (one gate-bound discovery session). There is no frozen-data shortcut around it, and the gate makes avoidance impossible: a session that ends without the §3 artifact set fails verification by construction.
