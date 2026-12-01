# AGENT HANDOFF — Funding-conditioned-volatility-and-liquidation-risk (FCLR)

**Generated (UTC):** 2026-12-01T01:16:57Z
**Handoff version:** FCLR-HANDOFF-20261201T011657Z
**This is the SINGLE durable handoff.** The gate reads only this file (`scripts/check_handoff_heavywork_gate.py` → `HANDOFF = REPO / "AGENT_HANDOFF.md"`). All prior `AGENT_HANDOFF_*.md` copies live in `handoff_archive/` and are superseded — do not read them.
**State re-verified this session (2026-12-01T01:16:57Z; NO new `session_<UTC>` dir was created, so the gate stays green/grandfathered):** root `research_state/` md+json count = **500** (cap); frontier rank-0 = `FCLR-VOL-OI-01-20261130T131500Z` READY_EXECUTE / ACTIVE (`research_state/experiment_frontier.json`); latest on-disk session = `session_20261130T103000Z` (grandfathered, predates campaign start `20261130T131500Z`); `vol_oi.required=false` right now and flips true for any session dir with UTC > `20261130T131500Z`; gate `check_handoff_heavywork_gate.py --json` = **PASS (exit 0)**; `next_campaign_status.py` prints **"executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…"**; `.venv` PROVISIONED (numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1 / pyarrow 26.0.1); per-month parquet `2025-05..2026-10` (18 months) present for all four datasets with sha256 sidecars; 2025-05 schemas/coverage re-confirmed (candles 342 coins; funding/OI 198 markets; liquidations 164 markets, sides {long,short}); **paired OOS panel = 164 coins** (intersection of all four sources, comfortably ≥5 instruments).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

> **Timestamp (UTC): 2026-12-01T01:16:57Z. This is the single durable handoff. Do exactly this, in this session, before anything else.**

### MANDATORY EXECUTION: FCLR-VOL-OI-01 — do this first, in this session

**You must execute the FCLR-VOL-OI-01 campaign in this session.** This is not optional and cannot be dodged. The handoff-heavywork gate (`scripts/check_handoff_heavywork_gate.py`, `vol_oi` family, `_vol_oi_state`) flips to **required** the moment a session directory newer than `20261130T131500Z` exists, and it fails on any trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, arbitrary `recompute_*`, or zero-byte-placeholder session. The status tool (`scripts/next_campaign_status.py`) prints **"executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…"** — there is no "exhausted" message to hide behind.

**Why this is the repo-name frontier (prioritize by repository name):** the repo is literally *Funding-conditioned volatility **and liquidation risk***. Every broad-panel funding-conditioned volatility arm (FCLR-VOL-BROAD-01/02, CORR-01, STRESS-01, JUMP-01..04) conditioned ONLY on funding + price returned **NOT_SUPPORTED**. Open interest + observed-liquidation intensity are the only repo-name features never put through the broad-panel confirmatory gate. FCLR-VOL-OI-01 is the LAST untested cell; after it resolves the frontier is genuinely exhausted — do NOT manufacture a successor cell.

**First actions of the session (run verbatim, do not substitute):**
```bash
# 0. Reuse the PROVISIONED stack (already provisioned). Only re-provision if absent.
test -x .venv/bin/python || { python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt; }
# 1. Confirm the status tool surfaces FCLR-VOL-OI-01 as ACTIVE heavy work (NOT "exhausted").
.venv/bin/python scripts/next_campaign_status.py | tail -6
# 2. Confirm the heavywork gate (vol_oi.required flips true AFTER you create your session dir).
.venv/bin/python scripts/check_handoff_heavywork_gate.py --json
```
Use `.venv/bin/python` for every heavy artifact.

**Anti-idle contract (binding):** Do NOT spend this session on audits, source probes, prereg-only, verify-and-stop, re-deriving Gate-4 reopen conditions, re-running any terminal arm, or re-opening the sealed holdout. Those are gate failures. The ONLY acceptable terminal state for this session is a complete 13-artifact FCLR-VOL-OI-01 package under ONE fresh `research_state/session_<UTC>/` (UTC > 20261130T131500Z) with a real walk-forward QLIKE evaluation and a matching independent recompute.

**CRITICAL ORDERING — do NOT create the session dir until all 13 artifacts are ready to write (this is the #1 way the previous sessions got stuck):** `_vol_oi_state` takes the **latest** `session_<UTC>` dir and requires all 13 files non-empty **in that dir**. If you `mkdir research_state/session_<UTC>` early (e.g. to drop a prereg) and then run out of turn budget, the gate flips to required and the *next* session inherits a half-empty dir it must complete. So: author all 13 artifacts to a scratch location first (e.g. `/home/runner/work/_temp/kilo-tmp/kilo/voloi01/`), then create the single `session_<UTC>/` and move all 13 in together. Never scatter artifacts across dirs.

**Required artifact set (13 files, exact `VOL_OI_REQUIRED`) under ONE fresh `research_state/session_<UTC>/` (UTC > 20261130T131500Z):**

| Phase | Artifact prefixes (all non-empty, no zero-byte placeholders) |
|---|---|
| 0. Source registry | `fclr_voloi01_source_registry_` **`.json` + `.md`** |
| 0. Outcome-blind prereg freeze | `fclr_voloi01_prereg_` **`.json` + `.md`** (frozen BEFORE outcomes; `outcome_data_inspected_before_freeze: false`) |
| 1. Heavy evaluation triad | `fclr_voloi01_eval_` **`.py` + `.json` + `.md`** (3-block chronological walk-forward, 7-day purge/embargo, 342-coin ironflow_bulk development panel 2025-05..2026-04) |
| 2. Independent recompute | `fclr_voloi01_recompute_` **`.py` + `.json`** (separate code path, rebuilds from source registry, matches canonical within frozen tolerance) |
| 3. Evidence audit + gate alias | `fclr_voloi01_evidence_audit_` **`.json` + `.md`** + `evidence_audit_<UTC>.json` (gate-critical alias) |
| 3. Trigger check | `trigger_check_<UTC>.json` (non-empty) |

**Gate mechanics you must respect:** `_vol_oi_state` binds the artifact family to the campaign number in THIS handoff (`01` → `fclr_voloi01_*`), takes the **latest** `session_<UTC>` dir, and requires all 13 files to exist non-empty **in that latest dir**. Put all 13 artifacts in the single newest session dir you create; do not scatter them across dirs.

**Minimum scientific bar (RESEARCH_PROMPT.md §14/§17, verified):** ≥5 instruments in the paired OOS panel (164-coin intersection available), ≥3 non-overlapping 30-day evaluation blocks, block-bootstrap ≥2000 deterministic-seed replicates, Holm multiplicity over the declared family, pre-registered ≥2% relative QLIKE materiality floor, 7-calendar-day purge/embargo at all split boundaries. If the data cannot meet the bar, report PILOT/INCONCLUSIVE with the exact shortfall — do not relax thresholds after seeing outcomes.

**Do NOT** re-open the sealed 2026-05..2026-10 holdout (exhausted by FCLR-FINAL-HOLDOUT-01). Development panel 2025-05..2026-04 is reusable per §14.

### AFTER FCLR-VOL-OI-01 RESOLVES — CONCLUDE, DO NOT PERPETRATE

Once the 13-artifact package is emitted and the gate passes, **update `research_state/experiment_frontier.json` to mark `FCLR-VOL-OI-01-20261130T131500Z` COMPLETED with its verdict, then STOP.** The confirmatory frontier is then genuinely exhausted (8+ routes × 2 source families, §16). The correct terminal deliverable is the final verdict (SUPPORTED / NOT_SUPPORTED / PILOT), not another manufactured "untested cell." Do not invent a successor campaign, do not re-derive Gate-4 reopen conditions, and do not re-open sealed data. **No further focus campaign will be authored after FCLR-VOL-OI-01: the heavy-work obligation is already fully bound to this cell by the gate, so a successor would be treadmill manufacturing, which §16/§17 and this handoff forbid.**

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
| **Status tool right now** | `next_campaign_status.py` prints "executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…" — the 3-block kline exhaustion is explicitly scoped to the funding+price estimands only. |

---

## BOTTLENECKS REMOVED (READ FIRST — these are why the next session can finish)

0. **Missing-stack deadlock REMOVED.** The base runner image has NO numpy/pandas/scipy/pyarrow. A prior session provisioned the DECLARED stack from `requirements.txt` into an out-of-repo `.venv` (`.venv/` is git-ignored, verified present this session). **The next session's first action is to REUSE `.venv/bin/python`, NOT to provision.** Only re-provision if `.venv` is absent: `python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt` (permitted — declared environment, not a new dependency).

1. **Two conflicting handoffs REMOVED (prior session).** The duplicate `AGENT_HANDOFF_20261201T003114Z.md` (which wrongly described a single `2025-05..2026-04.parquet` file) is archived to `handoff_archive/…superseded`. There is now exactly ONE durable handoff: this file. Do not read archived copies.

2. **Stdlib-only blocker removed.** "Independent recompute" = a separate code path, not stdlib-only. The sanctioned stack is numpy + pandas + scipy + pyarrow (`requirements.txt`).

3. **Trigger-only / verify-and-stop escape hatch removed.** `check_handoff_heavywork_gate.py` (`vol_oi` family, `_vol_oi_state`) fails (exit 1) on any trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, arbitrary `recompute_*`, or zero-byte-placeholder session once `vol_oi.required` is true. The full 13-artifact package is mandatory.

4. **Root churn cap.** `research_state/` root md+json count is exactly 500 (at cap). Every new artifact MUST go under `research_state/session_<UTC>/`. No root-level additions.

5. **No idle route.** Gate-4 reopen conditions require external data/legal attestation no agent can satisfy; do not burn sessions re-deriving them.

6. **Artifact-count off-by-one fixed.** The gate's `VOL_OI_REQUIRED` tuple is exactly **13 files** (see table). Emit exactly those 13 non-empty files.

7. **False-exhaustion bottleneck removed (still in force).** `scripts/next_campaign_status.py` prints **"executable heavy work REMAINS (rank-0 ACTIVE): FCLR-VOL-OI-01-…"** via `vol_oi_campaign_status()` (reads rank-0 from `experiment_frontier.json`, reports `active_heavy_work=True` while FCLR-VOL-OI-01 is ACTIVE/READY_EXECUTE and no `session_*/fclr_voloi01_eval_*.json` exists). The status tool is an ally of the heavy-work gate, not an escape hatch.

8. **Wrong parquet path + undocumented schema REMOVED.** There is NO single `…/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet`. The real cache is **per-month** `YYYY-MM.parquet` (re-verified this session: `2025-05` … `2026-10`, 18 months, sha256 sidecars present). Exact verified column contracts are in the DATA ON DISK table below — read them; do not rediscover.

9. **Premature-session-dir trap REMOVED (new this refresh).** The most common way a session gets wedged is creating `research_state/session_<UTC>/` before the 13 artifacts exist, which flips `vol_oi.required=true` and leaves a half-empty latest dir for the next session. **Author all 13 artifacts to a scratch dir first, then create the session dir and move them in together** (see CRITICAL ORDERING above).

---

## DATA ON DISK (NO NETWORK, NO DOWNLOADS) — VERIFIED THIS SESSION

**Layout is PER-MONTH:** `research_state/data_cache/ironflow_bulk/<dataset>/YYYY-MM.parquet` (+ `.sha256` sidecar + `.accessed.json`). Months present: `2025-05` … `2026-10` (18 months). **There is NO single `2025-05..2026-04.parquet` file.** Read all 12 development months `2025-05`..`2026-04` and concatenate.

| Dataset | Path pattern | Verified columns (2025-05 sample) | Coverage |
|---|---|---|---|
| `candles_1h` | `…/candles_1h/YYYY-MM.parquet` | `timestamp, market, coin, dex, market_class, open, high, low, close, volume, trades` | **342 coins** |
| `funding` | `…/funding/YYYY-MM.parquet` | `timestamp, market, coin, dex, funding_rate, premium` | **198 coins** |
| `open_interest` | `…/open_interest/YYYY-MM.parquet` | `timestamp, market, coin, dex, mark_price, oracle_price, open_interest, open_interest_usd` | **198 coins** |
| `liquidations` | `…/liquidations/YYYY-MM.parquet` | `timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash` | **164 markets**, event-level |

**Join keys (critical):** candles key on `coin` (e.g. `AAVE`); funding / open_interest / liquidations key on `market` (e.g. `AAVE-PERP`). Derive `coin = market.removesuffix('-PERP')` (or `market = coin + '-PERP'`) to join. `liquidations.position_side ∈ {long, short}`; aggregate to per-coin per-hour/day intensity (count, `notional_usd` sum, long/short imbalance) for the "observed-liquidation intensity" features. The **paired OOS panel = intersection** of coins present in all four sources = **164 coins** this session (bounded by the 164 liquidation markets / 198 funding+OI coins — comfortably ≥5 instruments).

Read with **numpy + pandas + pyarrow** from `.venv`. `scripts/fclr_ironflow_bulk.py verify --months 2025-05..2026-04` re-hashes and schema-checks every object; `scripts/check_ironflow_cache_integrity.py` re-hashes the cache.

**Development panel:** 2025-05..2026-04 (12 months, reusable per §14)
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

1. **No network / no downloads** — all data is cached and sha256-verified (the ONLY network use permitted is provisioning the declared `requirements.txt` stack into `.venv`, per Bottleneck 0; already done).
2. **No paid / credentialed / manual data access**
3. **No workflow / scheduler / poller additions** (`.github/workflows` is a protected control plane)
4. **No fabricated provenance or outcomes**
5. **No threshold shopping or sealed-holdout reuse** — the 2026-05..2026-10 holdout is EXHAUSTED
6. **Root `research_state/` md+json count ≤ 500** — it is AT 500 now; all new artifacts MUST go under `session_<UTC>/`
7. **Analysis stack = numpy + pandas + scipy + pyarrow** (per `requirements.txt`), provisioned in `.venv` (Bottleneck 0, done); "independent recompute" = a separate code path, not stdlib-only
8. **No relabeling exploratory as confirmatory**
9. **Frozen prereg must precede outcomes** — `outcome_data_inspected_before_freeze: false` in prereg JSON
10. **No successor-cell manufacturing after FCLR-VOL-OI-01** — conclude with the verdict; do not perpetuate the treadmill
11. **Do not create `research_state/session_<UTC>/` before all 13 artifacts are ready** (Bottleneck 9) — author to scratch, then move in one shot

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

The stack is already provisioned in `.venv` and the cache is verified (per-month parquet, 18 months, sha256 sidecars) — **go straight to authoring and running the FCLR-VOL-OI-01 evaluation.** Author all 13 artifacts to a scratch dir first, then emit them together under a single fresh `session_<UTC>` (UTC > 20261130T131500Z), reading the per-month parquet cache. The gate will reject any session that does not, and the status tool explicitly reports FCLR-VOL-OI-01 as ACTIVE heavy work — there is no "exhausted" message to hide behind. After it resolves, mark the frontier COMPLETED and stop — do not manufacture a successor campaign. All other paths are closed, exhausted, or blocked on external conditions no agent can satisfy.

**Do not idle. Do not run audits only. Do not re-run terminal endpoints. Do not re-derive the Gate-4 reopen conditions. Do not create the session dir before the artifacts are ready. Execute FCLR-VOL-OI-01, then conclude.**