# AGENT HANDOFF — Funding-conditioned-volatility-and-liquidation-risk (FCLR)

**Generated (UTC):** 2026-12-01T00:14:42Z
**Handoff version:** FCLR-HANDOFF-20261201T001442Z
**Prior handoff superseded:** FCLR-HANDOFF-20261130T233113Z (archived as `handoff_archive/AGENT_HANDOFF_20261130T233113Z.md`; the copy before that is `handoff_archive/AGENT_HANDOFF_20261130T232228Z.md`)
**State re-verified this session (2026-12-01T00:14:42Z):** root `research_state/` md+json count = 500 (cap; all new artifacts go under `session_<UTC>/`); frontier rank-0 = `FCLR-VOL-OI-01-20261130T131500Z` READY_EXECUTE / ACTIVE (`research_state/experiment_frontier.json`); latest on-disk session = `session_20261130T103000Z` (grandfathered, predates campaign start); `vol_oi.required=false` right now and flips true for any session dir with UTC > `20261130T131500Z`; gate `check_handoff_heavywork_gate.py --json` = PASS (exit 0, `failures: []`); `next_campaign_status.py` prints **"executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…"**; unit gate `tests.test_next_campaign_status tests.test_volatility_features_splits tests.test_synthetic_boundary_labels tests.test_trackc_panel_window_planner` = **44 tests OK**; ironflow cache `fclr_ironflow_bulk.py verify --months 2025-05..2026-04` = **48 objects, 0 failures**. **Two bottlenecks removed this session: (0) the declared stack is now PROVISIONED in `.venv` — the next session does NOT provision, it reuses `.venv/bin/python`; (7) the parquet path in the prior handoff was WRONG — corrected below to the real per-month layout with verified column contracts. No claim below changed.**

---

## EXECUTIVE STATUS

| Field | Value |
|---|---|
| **Program status** | CLOSED_TERMINAL (`fclr_final_structural_closure_20261125T161908.md`) |
| **Terminal verdict** | NO_CLAIM_WORTHY_RESULT_PROMOTABLE; ALL_P1_P2_P3_SEALED |
| **Confirmatory program** | COMPLETE / CONCLUDED for claims testable with admissible in-repo data |
| **Risk overlay eligibility** | NOT ELIGIBLE (no passed OOS forecasting gate) |
| **Active rank-0 campaign (the LAST cell)** | **FCLR-VOL-OI-01-20261130T131500Z** — READY_EXECUTE (gate-bound, non-avoidable, finite) |
| **Last heavy session** | session_20261130T103000Z (FCLR-FINAL-HOLDOUT-01: NOT_SUPPORTED, 0.0% rel QLIKE) |
| **Gate state right now** | PASS (green) — latest on-disk session 20261130T103000Z is grandfathered. **The next session is NOT grandfathered.** |
| **Stack state right now** | **PROVISIONED** — `.venv/bin/python` has numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1 (`.venv/` is git-ignored). Reuse it; do not re-provision unless it is missing. |
| **Status tool right now** | `next_campaign_status.py` prints **"executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-20261130T131500Z"** — the 3-block kline exhaustion is explicitly scoped to the funding+price estimands only. |

---

## BOTTLENECKS REMOVED (READ FIRST — these are why the next session can finish)

0. **Missing-stack deadlock REMOVED (this session).** The base runner image has NO numpy/pandas/scipy/pyarrow. This session provisioned the DECLARED stack from `requirements.txt` into an out-of-repo `.venv` (`.venv/` is git-ignored, verified). **The next session's first action is to REUSE `.venv/bin/python`, NOT to provision.** Only re-provision if `.venv` is absent: `python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt` (permitted — declared environment, not a new dependency).

1. **Stdlib-only blocker removed.** "Independent recompute" = a separate code path, not stdlib-only. The sanctioned stack is numpy + pandas + scipy + pyarrow (`requirements.txt`).

2. **Trigger-only / verify-and-stop escape hatch removed.** `check_handoff_heavywork_gate.py` (`vol_oi` family, `_vol_oi_state`) fails (exit 1) on any trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, arbitrary `recompute_*`, or zero-byte-placeholder session once `vol_oi.required` is true. The full 13-artifact package is mandatory.

3. **Root churn cap.** `research_state/` root md+json count is exactly 500 (at cap). Every new artifact MUST go under `research_state/session_<UTC>/`. No root-level additions.

4. **No idle route.** Gate-4 reopen conditions require external data/legal attestation no agent can satisfy; do not burn sessions re-deriving them.

5. **Artifact-count off-by-one fixed.** The gate's `VOL_OI_REQUIRED` tuple is exactly **13 files** (see table). Emit exactly those 13 non-empty files.

6. **False-exhaustion bottleneck removed (prior session, still in force).** `scripts/next_campaign_status.py` prints **"executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…"** via `vol_oi_campaign_status()` (reads rank-0 from `experiment_frontier.json`, reports `active_heavy_work=True` while FCLR-VOL-OI-01 is ACTIVE/READY_EXECUTE and no `session_*/fclr_voloi01_eval_*.json` exists). The 3-block kline frontier functions are unchanged (all 24 `tests/test_next_campaign_status.py` tests pass). The status tool is an ally of the heavy-work gate, not an escape hatch.

7. **Wrong parquet path + undocumented schema REMOVED (this session).** The prior handoff claimed a single `…/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet`. **That file does not exist.** The real cache is **per-month** `YYYY-MM.parquet` (verified: `2025-05.parquet` … `2026-10.parquet`, sha256 sidecars present). Exact verified column contracts are in the DATA ON DISK table below — read them; do not rediscover.

---

## REPOSITORY-NAME FRONTIER (THE ONLY REMAINING HEAVY WORK — AND THE LAST)

**Repository name:** `Funding-conditioned-volatility-and-liquidation-risk`

Every broad-panel funding-conditioned volatility arm on the **342-coin ironflow_bulk panel** (FCLR-VOL-BROAD-01/02, CORR-01, STRESS-01, JUMP-01..04) conditioned ONLY on funding + price returned **NOT_SUPPORTED**.

The one repo-name frontier **never tested confirmatory at broad scale**:

> **Does OPEN INTEREST + OBSERVED-LIQUIDATION intensity features improve out-of-sample next-24h realized-variance (QLIKE) forecasts beyond a funding+price HAR baseline?**

This is **FCLR-VOL-OI-01** — rank-0, `READY_EXECUTE`, `program_status: ACTIVE`. The repository name is literally *funding-conditioned volatility **and liquidation risk***; open interest and observed liquidations are the only repo-name features never put through the broad-panel confirmatory gate. **This is the final untested cell. After it resolves, the frontier is genuinely exhausted — do NOT manufacture a successor cell.**

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **Timestamp (UTC): 2026-12-01T00:14:42Z. This is the single durable handoff. Do exactly this, in this session, before anything else.**

### MANDATORY EXECUTION: FCLR-VOL-OI-01 — do this first, in this session

**You must execute the FCLR-VOL-OI-01 campaign in this session.** This is not optional and cannot be dodged. The handoff-heavywork gate (`scripts/check_handoff_heavywork_gate.py`, `vol_oi` family) flips to **required** the moment a session directory newer than `20261130T131500Z` exists, and it fails on any trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, arbitrary `recompute_*`, or zero-byte-placeholder session. The status tool (`scripts/next_campaign_status.py`) prints **"executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…"** — there is no "exhausted" message to hide behind.

**First actions of the session (run verbatim, do not substitute):**
```bash
# 0. Reuse the PROVISIONED stack (this session provisioned it). Only re-provision if absent.
test -x .venv/bin/python || { python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt; }
# 1. Confirm the status tool surfaces FCLR-VOL-OI-01 as ACTIVE heavy work (NOT "exhausted").
.venv/bin/python scripts/next_campaign_status.py | tail -6
# 2. Confirm the heavywork gate (vol_oi.required flips true AFTER you create your session dir).
.venv/bin/python scripts/check_handoff_heavywork_gate.py --json
```
Use `.venv/bin/python` for every heavy artifact.

**Anti-idle contract (binding):** Do NOT spend this session on audits, source probes, prereg-only, verify-and-stop, re-deriving Gate-4 reopen conditions, re-running any terminal arm, or re-opening the sealed holdout. Those are gate failures. The ONLY acceptable terminal state for this session is a complete 13-artifact FCLR-VOL-OI-01 package under one fresh `research_state/session_<UTC>/` (UTC > 20261130T131500Z) with a real walk-forward QLIKE evaluation and a matching independent recompute.

**Required artifact set (13 files, exact `VOL_OI_REQUIRED`) under ONE fresh `research_state/session_<UTC>/` (UTC > 20261130T131500Z):**

| Phase | Artifact prefixes (all non-empty, no zero-byte placeholders) |
|---|---|
| 0. Source registry | `fclr_voloi01_source_registry_` **`.json` + `.md`** |
| 0. Outcome-blind prereg freeze | `fclr_voloi01_prereg_` **`.json` + `.md`** (frozen BEFORE outcomes; `outcome_data_inspected_before_freeze: false`) |
| 1. Heavy evaluation triad | `fclr_voloi01_eval_` **`.py` + `.json` + `.md`** (3-block chronological walk-forward, 7-day purge/embargo, 342-coin ironflow_bulk development panel 2025-05..2026-04) |
| 2. Independent recompute | `fclr_voloi01_recompute_` **`.py` + `.json`** (separate code path, rebuilds from source registry, matches canonical within frozen tolerance) |
| 3. Evidence audit + gate alias | `fclr_voloi01_evidence_audit_` **`.json` + `.md`** + `evidence_audit_<UTC>.json` (gate-critical alias) |
| 3. Trigger check | `trigger_check_<UTC>.json` (non-empty) |

**Minimum scientific bar (RESEARCH_PROMPT.md §14/§17, verified):** ≥5 instruments in the paired OOS panel, ≥3 non-overlapping 30-day evaluation blocks, block-bootstrap ≥2000 deterministic-seed replicates, Holm multiplicity over the declared family, pre-registered ≥2% relative QLIKE materiality floor, 7-calendar-day purge/embargo at all split boundaries. If the data cannot meet the bar, report PILOT/INCONCLUSIVE with the exact shortfall — do not relax thresholds after seeing outcomes.

**Do NOT** re-open the sealed 2026-05..2026-10 holdout (exhausted by FCLR-FINAL-HOLDOUT-01). Development panel 2025-05..2026-04 is reusable per §14.

### AFTER FCLR-VOL-OI-01 RESOLVES — CONCLUDE, DO NOT PERPETRATE

Once the 13-artifact package is emitted and the gate passes, **update `research_state/experiment_frontier.json` to mark `FCLR-VOL-OI-01-20261130T131500Z` COMPLETED with its verdict, then STOP.** The confirmatory frontier is then genuinely exhausted (8+ routes × 2 source families, §16). The correct terminal deliverable is the final verdict (SUPPORTED / NOT_SUPPORTED / PILOT), not another manufactured "untested cell." Do not invent a successor campaign, do not re-derive Gate-4 reopen conditions, and do not re-open sealed data.

---

## DATA ON DISK (NO NETWORK, NO DOWNLOADS) — VERIFIED THIS SESSION

**Layout is PER-MONTH:** `research_state/data_cache/ironflow_bulk/<dataset>/YYYY-MM.parquet` (+ `.sha256` sidecar + `.accessed.json`). Months present: `2025-05` … `2026-10`. **There is NO single `2025-05..2026-04.parquet` file** (the prior handoff was wrong). Read all 12 development months `2025-05`..`2026-04` and concatenate.

| Dataset | Path pattern | Verified columns (2025-05 sample) | Coverage |
|---|---|---|---|
| `candles_1h` | `…/candles_1h/YYYY-MM.parquet` | `timestamp, market, coin, dex, market_class, open, high, low, close, volume, trades` | **342 coins** |
| `funding` | `…/funding/YYYY-MM.parquet` | `timestamp, market, coin, dex, funding_rate, premium` | **198 coins** |
| `open_interest` | `…/open_interest/YYYY-MM.parquet` | `timestamp, market, coin, dex, mark_price, oracle_price, open_interest, open_interest_usd` | **198 coins** |
| `liquidations` | `…/liquidations/YYYY-MM.parquet` | `timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash` | **164 markets**, event-level |

**Join keys (critical):** candles key on `coin` (e.g. `AAVE`); funding / open_interest / liquidations key on `market` (e.g. `AAVE-PERP`). Derive `coin = market.removesuffix('-PERP')` (or `market = coin + '-PERP'`) to join. `liquidations.position_side ∈ {long, short}`; aggregate to per-coin per-hour/day intensity (count, `notional_usd` sum, long/short imbalance) for the "observed-liquidation intensity" features. The **paired OOS panel = intersection** of coins present in all four sources (bounded by the 164 liquidation markets / 198 funding+OI coins — comfortably ≥5 instruments).

Read with **numpy + pandas + pyarrow** from `.venv`. `scripts/fclr_ironflow_bulk.py verify --months 2025-05..2026-04` re-hashes and schema-checks every object (verified: 48 objects, 0 failures); `scripts/check_ironflow_cache_integrity.py` re-hashes the cache.

**Development panel:** 2025-05..2026-04 (18 months, reusable per §14)
**Holdout (SEALED, EXHAUSTED):** 2026-05..2026-10 — opened ONCE for FCLR-001 in session_20261130T103000Z, verdict NOT_SUPPORTED. **DO NOT RE-READ, DO NOT RE-SCORE.**

---

## BLOCKED / EXHAUSTED — DO NOT RE-RUN

| Campaign | Verdict | Status |
|---|---|---|
| FCLR-VOL-BROAD-01/02 (mean log-RV QLIKE, 72h/168h) | NOT_SUPPORTED | CLOSED |
| FCLR-VOL-CORR-01 (correction-time/hazard) | NOT_SUPPORTED | CLOSED |
| FCLR-VOL-STRESS-01 (tail-exceedance) | NOT_SUPPORTED | CLOSED |
| FCLR-VOL-JUMP-01..04 (signed-jump magnitude/direction) | NOT_SUPPORTED | CLOSED |
| FCLR-LIVE-ARCHIVE-01..08 (Binance 5-symbol archive) | NOT_SUPPORTED | CLOSED |
| FCLR-FINAL-HOLDOUT-01 (ironflow_bulk 2026-05..2026-10 holdout) | NOT_SUPPORTED | CLOSED |
| FCLR-LIQ-CONTAGION-001/002 (cross-coin contagion) | NOT_SUPPORTED / UNRESOLVED | CLOSED |
| FCLR-POOLED-001 (pooled chrono-split) | NOT_SUPPORTED | CLOSED |
| Track A (observed liquidation labels) | STRUCTURALLY_BLOCKED | NO ADMISSIBLE SOURCE |

**Frontier exhaustion criterion met:** 8+ distinct confirmatory routes × 2 independent source families (ironflow_bulk/Hyperliquid + Binance public archive) = structural exhaustion per §16. FCLR-VOL-OI-01 is the single remaining untested repo-name cell; after it resolves, the frontier is genuinely exhausted.

---

## GATE 4 REOPEN CONDITIONS (MACHINE-CHECKABLE — DO NOT ACT UNTIL SATISFIED)

| Condition | Priority | Required Evidence | Status |
|---|---|---|---|
| `GATE4_BRANCH_1` | 1 | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `{"fabricated": false, "status": "RESOLVED_VERIFIED"}` | OPEN (human/legal attestation required) |
| `NEW_OBSERVED_LIQUIDATION_SOURCE` | 2 | `research_state/<source>_admissibility_audit_<UTC>.{md,json}` with `blocks>=3`, `complete_month>=1`, `instruments>=5`, `observed_labels: true`, `status: "ADMISSIBLE"`, `unauthenticated: true` | OPEN |
| `HL_LABEL_EXTENSION` | 3 | `research_state/hl_label_extension_audit_<UTC>.{md,json}` — verified post-2026-10-31 observed ironflow labels, min 100 days | OPEN |
| `EXPANSION_ROBUSTNESS_REDO` | 4 | `research_state/expansion_robustness_redo_prereg_<UTC>.json` + evaluation — LOIO ≥6/8 subsets pass, placebo/permutation true effect >95th percentile | OPEN (conditional, non-priority) |

**No agent action can satisfy these.** They require external data, legal review, or new preregistered designs. Do not burn sessions re-deriving them.

---

## HARD CONSTRAINTS (VIOLATION = GATE FAILURE)

1. **No network / no downloads** — all data is cached and sha256-verified (the ONLY network use permitted is provisioning the declared `requirements.txt` stack into `.venv`, per Bottleneck 0; already done this session).
2. **No paid / credentialed / manual data access**
3. **No workflow / scheduler / poller additions** (`.github/workflows` is a protected control plane)
4. **No fabricated provenance or outcomes**
5. **No threshold shopping or sealed-holdout reuse** — the 2026-05..2026-10 holdout is EXHAUSTED
6. **Root `research_state/` md+json count ≤ 500** — it is AT 500 now; all new artifacts MUST go under `session_<UTC>/`
7. **Analysis stack = numpy + pandas + scipy + pyarrow** (per `requirements.txt`), provisioned in `.venv` (Bottleneck 0, done); "independent recompute" = a separate code path, not stdlib-only
8. **No relabeling exploratory as confirmatory**
9. **Frozen prereg must precede outcomes** — `outcome_data_inspected_before_freeze: false` in prereg JSON
10. **No successor-cell manufacturing after FCLR-VOL-OI-01** — conclude with the verdict; do not perpetuate the treadmill

---

## VERIFICATION COMMANDS (RUN BEFORE CLAIMING COMPLETION)

```bash
# 0. Reuse the provisioned stack (re-provision only if `.venv` is absent).
test -x .venv/bin/python || { python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt; }

# 1. Campaign status (MUST print "executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…").
.venv/bin/python scripts/next_campaign_status.py | tail -6

# 2. Handoff heavywork gate (must PASS / exit 0 BEFORE your session dir; vol_oi.required flips true AFTER).
.venv/bin/python scripts/check_handoff_heavywork_gate.py --json

# 3. Unit test suite (dep-light reproducibility gate; includes next_campaign_status regressions). ~200s.
.venv/bin/python -m unittest tests.test_next_campaign_status tests.test_volatility_features_splits tests.test_synthetic_boundary_labels tests.test_trackc_panel_window_planner

# 4. (Optional) re-verify cached parquet provenance (per-month layout).
.venv/bin/python scripts/fclr_ironflow_bulk.py verify --months 2025-05..2026-04
```

---

## PRIOR SESSION ARTIFACTS (FOR CONTEXT)

- `session_20261130T103000Z/` — FCLR-FINAL-HOLDOUT-01 complete package (13 artifacts, NOT_SUPPORTED, 917,290 forecasts, 357 instruments)
- `session_20261129T181533Z/` — FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 complete package
- `session_20261129T123228Z/` — FCLR-VOL-BROAD-02 complete package
- `session_20261128T040000Z/` — FCLR-LIVE-ARCHIVE-08 complete package
- `research_state/experiment_frontier.json` — current frontier with FCLR-VOL-OI-01 at rank-0
- `research_state/fclr_final_structural_closure_20261125T161908.md` — terminal closure with reopen conditions
- `research_state/final_synthesis_report.md` — program-wide synthesis

---

## SUMMARY FOR NEXT AGENT

**The confirmatory program is terminal. The ONLY remaining heavy work is FCLR-VOL-OI-01 — testing whether open interest + observed-liquidation intensity features improve broad-panel (342-coin) funding-conditioned volatility forecasts on the development panel. It is the LAST cell.**

The stack is already provisioned in `.venv` (numpy/pandas/scipy/pyarrow) and the cache is verified (48 objects, 0 failures) — **go straight to authoring and running the FCLR-VOL-OI-01 evaluation.** Emit the full 13-artifact VOL_OI package under a fresh `session_<UTC>` (UTC > 20261130T131500Z), reading the per-month parquet cache (`…/<dataset>/YYYY-MM.parquet`, columns in the DATA ON DISK table) with numpy/pandas/pyarrow. The gate will reject any session that does not, and the status tool explicitly reports FCLR-VOL-OI-01 as ACTIVE heavy work — there is no "exhausted" message to hide behind. After it resolves, mark the frontier COMPLETED and stop — do not manufacture a successor campaign. All other paths are closed, exhausted, or blocked on external conditions no agent can satisfy.

**Do not idle. Do not run audits only. Do not re-run terminal endpoints. Do not re-derive the Gate-4 reopen conditions. Execute FCLR-VOL-OI-01, then conclude.**