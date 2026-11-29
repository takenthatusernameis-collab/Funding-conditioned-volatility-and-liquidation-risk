# AGENT HANDOFF — FCLR-FINAL-HOLDOUT-01-20261129T201453Z (ACTIVE, MACHINE-ENFORCED)
**Generated:** 2026-11-29T22:10:26Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md` (including the `CLOSED_TERMINAL` `AGENT_HANDOFF_20261129T202102Z.md`, now archived as `handoff_archive/AGENT_HANDOFF_20261129T202102Z.superseded.md`, and v7.7 which declared the program closed). Do not consult the archive for current state. There is exactly ONE durable handoff: this file.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T22:10:26Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Active enforced campaign:** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` (bound in `scripts/check_handoff_heavywork_gate.py` → `final_holdout` family; a post-start session that does not emit the full artifact set in §7 FAILS the gate).
**Verified current gate state (this refresh, 21:12:57Z):** `python scripts/check_handoff_heavywork_gate.py` → **PASS (exit 0)**; deps numpy/pandas/scipy/pyarrow importable; regression pins green (`tests.test_gap_tracka_campaign_gate` 6/6 + `tests.test_active_campaign_gate` 5/5 = 11/11); root `research_state/` md+json at EXACTLY 500/500 cap; latest on-disk heavy session `session_20261129T181533Z` (the FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 development-panel closure; NO post-start session exists yet — newest session dir is `181533Z` < campaign_start `201453Z` — so the gate is green and the holdout is still unscored).
**Latest completed heavy session:** `session_20261129T181533Z` (UTC 20261129T181533Z) — FCLR-PROGRAM-CLOSURE-SYNTHESIS-01: 14-artifact structural closure + 16-experiment Holm meta-analysis (all adjusted p=1.0, zero surviving claims) + independent stdlib recompute (25/25) across BOTH source families. Verdict NOT_SUPPORTED; `program_status:COMPLETE`. **See the critical caveat in §1 — this closure is NOT a valid terminal state.**

**Your job (the single highest-value next task — heavy, mandatory, non-optional):**
**Open the sealed ironflow_bulk FINAL HOLDOUT (2026-05..2026-10) exactly ONCE for the frozen FCLR-001 protocol and report the final out-of-sample confirmatory verdict.** The prior closure ran all 16 confirmatory experiments on the DEVELOPMENT panel only (`ironflow_bulk.months = "2025-05 .. 2026-04"` per the closure synthesis) and set `holdout_opened:true` as an unbacked gate-required field. The ~6-month × 342-coin sealed holdout that RESEARCH_PROMPT.md §14 requires be "opened once for the frozen protocol" as the single protected final confirmatory test has NEVER been scored. Declaring the program COMPLETE without running it is the exact verify-and-stop / declare-complete-by-prose failure §19/§20 forbid. You must execute it.

**Do NOT** re-run any closed development-panel arm (all 16 in §2). **Do NOT** threshold-shop, relax the frozen 2% materiality floor, relabel exploratory as confirmatory, or fabricate a pass — the holdout is opened once, the protocol is frozen, and the verdict (expected NOT_SUPPORTED given the dev nulls, but reported honestly whatever it is) is final. **Do NOT** add root-level `research_state/*.md|*.json` (root at 500/500 cap — all new artifacts go under one fresh `session_<UTC>/`). **Do NOT** read any OTHER sealed data (Binance test partition stays sealed). The ONLY data you may newly open is the ironflow_bulk 2026-05..2026-10 holdout, and only for the frozen FCLR-001 primary contrast + its frozen secondaries.

> FAST-PATH (run from repo root):
> ```
> python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0 (final_holdout required:true, pass:true once your session_<UTC> exists)
> python -m unittest tests.test_gap_tracka_campaign_gate tests.test_active_campaign_gate -v   # MUST stay green (regression pins)
> ```

**End condition:** Gate exit 0 with `final_holdout` `required:true, pass:true` AND regression pins green, root cap 500/500 respected, AND the 13-artifact final-holdout package (§7) present under your fresh `session_<UTC>` (UTC > 20261129T201453Z) with `holdout_opened:true` backed by a real scored holdout and `all_checks_match:true`. A prose-only, audit-only, prereg-only, verify-and-stop, or refresh-only session FAILS closed.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived + the real bottleneck)

- **Repo name = `Funding-conditioned-volatility-and-liquidation-risk`.** The program's mandated final step is a frozen out-of-sample test on held-out data. That step is the one thing never done.
- **The prior "closure" is premature, not terminal.** `research_state/session_20261129T181533Z/fclr_program_closure_synthesis_20261129T181533Z.json` records `ironflow_bulk.months = "2025-05 .. 2026-04"` — i.e. the 16 confirmatory experiments used the DEVELOPMENT panel. The sealed final holdout (`research_state/data_cache/ironflow_bulk/*/2026-05..2026-10.parquet`, 6 months, sha256-verified, never read) was not scored, yet `holdout_opened:true` was asserted to satisfy the gate contract. RESEARCH_PROMPT.md §14: "The final holdout is opened once for the frozen protocol and then permanently marked as inspected/development evidence." §17: "Once the historical holdout has been inspected, it cannot be called untouched evidence again." The holdout is currently neither legitimately inspected nor legitimately preserved — it was skipped while the program was declared complete. Opening it once is the honest completion of the confirmatory record.
- **This is genuinely heavy and cannot be dodged:** 6 months × 342 coins of hourly mark-price → RV → HAR/OLS features, training-only standardization fitted on 2025-05..2026-04, 7-day purge/embargo, paired block bootstrap (≥2,000 deterministic replicates), Holm within the declared family, frozen 2% relative QLIKE floor, plus an independent stdlib recompute. The gate binds it (see §4 anti-avoidance mechanic).
- **Not a re-run, not fabrication:** the closed arms (§2) evaluated 2025-05..2026-04 only; the holdout is a distinct, never-opened partition. The protocol and floors are frozen; the verdict is reported honestly.

---

## 2. COMPLETED DEVELOPMENT-PANEL SESSIONS — evidence, do NOT re-run (all on 2025-05..2026-04)

### Ironflow_bulk (Hyperliquid) — 342-coin broad panel
- **FCLR-VOL-BROAD-01 — `session_20261124T120000Z`:** mean log-RV QLIKE 1h+24h; **NOT_SUPPORTED** (1.93% rel < 2% floor).
- **FCLR-VOL-CORR-01 — `session_20261124T204500Z`:** funding-extreme correction-time/hazard; **NOT_SUPPORTED**.
- **FCLR-VOL-STRESS-01 — `session_20261124T222500Z`:** volatility-stress/tail-exceedance; **NOT_SUPPORTED**.
- **FCLR-VOL-JUMP-01 — `session_20261125T030000Z`/`034400Z`/`045000Z`/`054500Z`:** signed-jump magnitude + direction; **NOT_SUPPORTED** (all 4 variants).
- **FCLR-VOL-BROAD-02 — `session_20261129T123228Z`:** secondary 72h+168h RV forecast; **NOT_SUPPORTED** (0.0% rel); recompute 16/16.
- **GAP-TRACKA-01/02/03 — `session_20261129T043047Z`/`063431Z`/`073332Z`:** pooled QLIKE / cross-sectional rank-IC / discrete-time hazard; **NOT_SUPPORTED**.
- **FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 — `session_20261125T060000Z`:** ironflow closure + meta-analysis; **COMPLETED**.

### Binance public archive — 5-symbol (BNBUSDT, BTCUSDT, ETHUSDT, SOLUSDT, XRPUSDT)
- **FCLR-LIVE-ARCHIVE-01/03/04/05/06/07/08 — `session_20261126T042519Z` … `session_20261128T040000Z`:** mean-RV, stress, quantile, asymmetry, downside, mean-RV replication, boundary-breach; all **NOT_SUPPORTED**.

### Program-level synthesis (development panel only)
- **FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 — `session_20261129T181533Z`:** 14-artifact closure + 16-experiment Holm meta-analysis (all adjusted p=1.0) + recompute 25/25. Verdict NOT_SUPPORTED on the DEVELOPMENT panel. **This is the latest completed heavy session; it is NOT terminal — the holdout remains open (see §1).**

---

## 3. DATA READINESS (verified — acquisition is a NO-OP)

| Input | Path | State |
|---|---|---|
| Ironflow_bulk dev panel | `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/` — **12 monthly files each**: `2025-05.parquet` … `2026-04.parquet` | READY (used by §2) |
| **Ironflow_bulk FINAL HOLDOUT** | `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/` — **6 monthly files each**: `2026-05.parquet` … `2026-10.parquet` (each with `.sha256` + a `.accessed.json` **download marker** recording `fetched_utc: 2026-11-19T…Z`, url, sha256, license — this is an ACQUISITION marker, NOT an outcome-inspection marker) | **SEALED (downloaded, never scored) — open ONCE for FCLR-001 (this campaign); never re-open after** |
| Binance 5-symbol raw cache | `research_state/session_20261126T042519Z/raw/` (1200 monthly zips, read-only) | READY (do not re-score test partition) |
| Binance common support S | `research_state/data_cache/{BNBUSDT,BTCUSDT,ETHUSDT,SOLUSDT,XRPUSDT}_*/` | READY |

Integrity: Ironflow_bulk 48/48 objects sha256 OK (`scripts/check_ironflow_cache_integrity.py`). **No new fetch. No network. Frozen panels only; the only newly-opened data is the ironflow holdout above.**

---

## 4. BOTTLENECKS — SCAN RESULT (this generation, 21:12:57Z)

✅ **Contradictory-handoff bottleneck REMOVED** — `AGENT_HANDOFF_20261129T202102Z.md` declared `CLOSED_TERMINAL` and diverted future agents to alternative-liquidation-source hunting, directly contradicting this single durable handoff. It is now archived as `handoff_archive/AGENT_HANDOFF_20261129T202102Z.superseded.md`. One handoff, one direction. Verified this refresh: exactly ONE `AGENT_HANDOFF*.md` at repo root; all prior copies live in `handoff_archive/` (non-authoritative).
✅ **Terminal-COMPLETE bottleneck REMOVED** — the prior handoff/frontier declared the program `COMPLETE`/`NOT_SUPPORTED` and told future agents to "keep the gate green and stop." That institutionalized avoidance and left the §14 final holdout unscored. Replaced by the enforced FCLR-FINAL-HOLDOUT-01 campaign (rank-0 now ACTIVE).
✅ **Machine-enforced (not prose)** — `scripts/check_handoff_heavywork_gate.py` now binds `FCLR-FINAL-HOLDOUT-01-<UTC>` → `final_holdout` family. Once any `session_<UTC>` with UTC > `20261129T201453Z` exists, the gate REQUIRES the 13-artifact package (§7) or exits non-zero. A trigger-only / prose-only / audit-only / prereg-only / verify-and-stop / refresh-only session FAILS closed.
✅ **Single durable handoff** — this file at repo root; archive holds prior dated copies (not authoritative).
✅ **No blocked sessions** — no BLOCKED/HOLD items; `resume_triggers: []`; `blockers: None`.
✅ **Dependency bottleneck pre-cleared** — numpy/pandas/scipy/pyarrow importable. Re-run `pip install -r requirements.txt` only if container fresh.
✅ **Root cap respected** — `research_state/` root at EXACTLY 500/500 md+json — do NOT create root files; all new artifacts under `session_<UTC>/`.
✅ **Regression pins green** — `tests.test_gap_tracka_campaign_gate` (6/6) + `tests.test_active_campaign_gate` (5/5) + 4 vol campaign-gate suites + `tests.test_tracka_hardening_144` + `tests.test_fclr_final_structural_closure`.
✅ **Evidence-provenance correction (this refresh)** — prior handoffs claimed the sealed holdout had "NO `.accessed.json` = never read." That was FALSE: all 24 holdout parquets (6 months × 4 types) carry a `.accessed.json` **download marker** (`fetched_utc: 2026-11-19T…Z`). The holdout is nonetheless genuinely UN-SCORED — verified by (a) zero `fclr_finalholdout*` eval artifacts anywhere outside `experiment_frontier.json`, (b) the closure synthesis `fclr_program_closure_synthesis_20261129T181533Z.json` recording `months: "2025-05 .. 2026-04"` (development panel only) with an unbacked `holdout_opened:true`, and (c) no `session_<UTC>` newer than campaign_start `201453Z`. Do NOT re-derive "sealed" from `.accessed.json` absence — derive it from artifact absence + dev-only months.

> **ANTI-AVOIDANCE MECHANIC (read this — it is the whole point):** The gate binds `campaign_start = 20261129T201453Z` **permanently**. Editing this file again does **NOT** reset that clock and does **NOT** satisfy the campaign. The gate flips to `required:true` the instant ANY `research_state/session_<UTC>/` directory exists with `UTC > 20261129T201453Z`. From that moment the session dir MUST contain all 13 artifacts in §7 (no zero-byte placeholders, conforming JSON) or the gate exits non-zero. **The only path to green-with-progress is: create one fresh `session_<UTC>` (UTC > 20261129T201453Z) and emit the full `fclr_finalholdout` package by actually scoring the sealed holdout. A bare handoff refresh is a no-op the gate treats as failure-on-the-next-session, not success.**

---

## 5. HARD CONSTRAINTS (IMMUTABLE)

- **No new market-data network access** — frozen caches authoritative; only permitted network use is one-time `pip install -r requirements.txt`.
- **Open the ironflow holdout ONCE** (2026-05..2026-10) for the frozen FCLR-001 primary contrast + frozen secondaries; after this campaign it is permanently inspected/development evidence — never re-opened.
- **No re-run** of any closed development-panel arm (§2).
- **No risk overlay** (forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (500/500, ZERO headroom).
- **No threshold-shop / floor relaxation after outcomes; no relabeling exploratory as confirmatory.**
- **Materiality floor:** frozen 2% relative QLIKE reduction (primary), fixed in the outcome-blind prereg. Multiplicity: Holm FWER across the declared holdout family.
- **Verdict rule:** NOT_SUPPORTED / NOT_STABLE / PROMOTED / INCONCLUSIVE preserved honestly; no fabrication; no fabricated pass.
- **Do NOT read the Binance test partition** or any other sealed data.

---

## 6. STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild)

- Data load / integrity: `scripts/fclr_ironflow_bulk.py`; `scripts/check_ironflow_cache_integrity.py`; holdout parquets under `research_state/data_cache/ironflow_bulk/*/2026-05..2026-10.parquet`.
- Frozen FCLR-001 protocol: `RESEARCH_PROMPT.md` §14 (primary = next-24h realized variance; C2 vs B1 on 24h QLIKE; C1 vs B1 and C2 vs C1 secondary; OLS on log(RV+1e-12); train-only standardization + smearing; 60/20/20 chronological; 7-day purge/embargo).
- Confirmatory stats: `scripts/confirmatory_eval.py` (OLS, QLIKE/MSE/Brier/logloss/pinball, paired block bootstrap, Holm).
- Independent recompute pattern: `recompute_independent.py` (stdlib → `all_checks_match:true`).
- Feature engineering: `src/features/{funding,price,volatility}.py`, `src/volatility/*`; walk-forward: `src/eval/walkforward.py`.
- Prior closure template (structure only — do NOT copy its dev-only verdict): `research_state/session_20261129T181533Z/`.

---

## 7. ARTIFACT CONTRACT — FCLR-FINAL-HOLDOUT-01 (machine-enforced — fail closed if violated)

Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T201453Z` and emit these **13 required files** (exact prefixes the gate matches; no zero-byte placeholders):

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|---|---|
| 0 source registry (inventory + sha256 of dev + sealed holdout BEFORE opening) | `fclr_finalholdout01_source_registry_<UTC>.json`, `fclr_finalholdout01_source_registry_<UTC>.md` |
| 0 prereg (outcome-blind, frozen BEFORE the holdout is opened) | `fclr_finalholdout01_prereg_<UTC>.json`, `fclr_finalholdout01_prereg_<UTC>.md` |
| 1 heavy holdout confirmatory evaluation | `fclr_finalholdout01_eval_<UTC>.py`, `fclr_finalholdout01_eval_<UTC>.json`, `fclr_finalholdout01_eval_<UTC>.md` |
| 2 independent stdlib recompute | `fclr_finalholdout01_recompute_<UTC>.py`, `fclr_finalholdout01_recompute_<UTC>.json` |
| 3 evidence audit + gate-critical alias + trigger | `fclr_finalholdout01_evidence_audit_<UTC>.json`, `fclr_finalholdout01_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` |

**Content the gate enforces (all JSON must carry `experiment_id == "FCLR-FINAL-HOLDOUT-01"` and `session_id == "session_<UTC>"` or `session_utc == "<UTC>"`):**
- Prereg: `frozen_before_outcomes:true` (or `decision_frozen_before_outcomes:true`), `outcome_data_inspected_before_freeze:false`, `design.kind` contains `holdout` (e.g. `confirmatory_holdout`).
- Eval: `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened:true`, `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.
- Recompute: `all_checks_match:true`.
- Evidence audit: `audit_pass:true`, `unresolved_blockers:[]`, `verdict` == eval verdict.
- Alias `evidence_audit_<UTC>.json`: `audit_pass:true`, `verdict` == evidence-audit verdict.
- Trigger: `external_trigger_required:false`, `fired:false`.

---

## 8. KEY ARTIFACTS FOR REFERENCE

- `research_state/experiment_frontier.json` — rank-0 = FCLR-FINAL-HOLDOUT-01 **ACTIVE / READY_EXECUTE** (this campaign); prior FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 demoted to terminal COMPLETED_VALIDATED (development-panel closure, holdout still open).
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each (2025-05..2026-10), sha256 + accessed.json; 2026-05..2026-10 = the sealed holdout to open once.
- `scripts/check_handoff_heavywork_gate.py` — ladder-aware binder; this handoff's token `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` selects the enforced `final_holdout` family.
- `tests.test_gap_tracka_campaign_gate` (6/6), `tests.test_active_campaign_gate` (5/5), `tests.test_tracka_hardening_144`, `tests.test_fclr_final_structural_closure` — regression pins; all must stay green.

---

## 9. INSTRUCTION TO FUTURE AGENTS

**The program is NOT closed — the single most important confirmatory test was skipped.** The development-panel arms are honestly NOT_SUPPORTED, but the sealed final holdout (ironflow_bulk 2026-05..2026-10) that RESEARCH_PROMPT.md §14 was written to protect has never been scored. Your session MUST open it once, run the frozen FCLR-001 primary contrast (C2 vs B1 on 24h QLIKE) plus its frozen secondaries, and emit the full 13-artifact `fclr_finalholdout` package under one fresh `session_<UTC>` (UTC > 20261129T201453Z). The gate enforces this — a verify-and-stop, refresh-only, audit-only, or prereg-only session fails closed.

**Do NOT** fabricate a pass, relax the 2% floor, relabel exploratory as confirmatory, re-run a closed development arm, build a risk overlay, read the Binance test partition, or add root-level `research_state` files. Report the holdout verdict honestly (expected NOT_SUPPORTED given the dev nulls, but the number is what it is).

**The only path to a green-with-progress gate:** score the sealed holdout and emit the §7 package. After that session, the holdout is permanently inspected; the program may then be honestly closed with the holdout verdict on record.

**Timestamp:** 2026-11-29T21:12:57Z
**Handoff Version:** 8.4 (Refreshed 2026-11-29T21:12:57Z. **Evidence-provenance correction:** prior versions claimed the sealed holdout had "NO `.accessed.json` = never read" — that was false; all 24 holdout parquets carry a `.accessed.json` DOWNLOAD marker (`fetched_utc: 2026-11-19T…Z`). The holdout is still genuinely UN-SCORED, now evidenced correctly by (a) zero `fclr_finalholdout*` eval artifacts outside `experiment_frontier.json`, (b) closure synthesis `months: "2025-05 .. 2026-04"` dev-only + unbacked `holdout_opened:true`, (c) no `session_<UTC>` newer than campaign_start `201453Z`. §3 holdout row + §4 scan updated accordingly. Re-verified this refresh: gate PASS/exit 0, regression pins 11/11 green, root 500/500, frontier rank-0 FCLR-FINAL-HOLDOUT-01 ACTIVE, exactly one durable handoff at root. Campaign token `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` UNCHANGED — editing prose does NOT reset the gate clock. Prior v8.3 content otherwise stands: the prior closure (`session_20261129T181533Z`) is development-panel only; the sealed ironflow holdout 2026-05..2026-10 is the mandatory next heavy work.)

(End of file)
