# AGENT HANDOFF — FCLR PROGRAM

**Generated:** 2026-12-03T09:30:03Z
**Last Completed Heavy Session:** session_20261202T105249Z (FCLR-JOINT-TAIL-DEPENDENCE-01)
**Active Rank-0 Campaign (this handoff binds it):** `FCLR-POOLED-ROBUST-003-20261202T115338Z`

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

### CONTEXT: WHERE WE ARE (read this first)

The repository is **`Funding-conditioned-volatility-and-liquidation-risk`**. Every confirmatory
campaign so far has returned **NOT_SUPPORTED** on the frozen on-disk data. The program terminal
structural closure (generated 2026-12-03T09:30:03Z) confirms:

- **Program status:** `CLOSED_TERMINAL`
- **Terminal verdict:** `NO_CLAIM_WORTHY_RESULT_PROMOTABLE; ALL_P1_P2_P3_SEALED`
- **Rows enumerated:** 68 (all hypotheses, experiments, sealed verdicts, source probes)
- **§17 promotion met (any row):** 0
- **All §17 conditions not met:** True

The two most recent joint (both-halves) tests are terminal:
- **FCLR-JOINT-STRESS-REGIME-01** → `NOT_SUPPORTED` (session_20261202T085000Z).
- **FCLR-JOINT-TAIL-DEPENDENCE-01** → `NOT_SUPPORTED` (session_20261202T105249Z). Relative Brier
  reduction 3.38% (≥2% floor) with bootstrap CI95 [0.0315, 0.0388] excluding 0, **but Holm-adjusted
  p all ≥ 0.05** (0.353, 0.118, 0.235). No block survives multiplicity. Independent stdlib recompute
  `all_checks_match=true` (19/19). All 13 artifacts present and non-empty.

The **pooled family is fully executed and terminal** on the frozen panel: pooled-001 (pooled
chronological OOS), pooled-audit-001 (adversarial leakage/quality audit), and pooled-robust-002
(leakage-hardened QLIKE re-confirmation → `NOT_SUPPORTED_LEAKAGE_ROBUST_NULL`). Do **not** re-run
any of these.

**Two structural bottlenecks were permanently removed in this refresh (do not reintroduce them):**

1. `research_state/experiment_frontier.json` rank-0 was **stale** — it still showed the joint tail
   campaign as `READY_EXECUTE`/`NOT_STARTED` even though it had completed. It is now demoted to
   rank 27, `COMPLETED_VALIDATED`, `NOT_SUPPORTED`, with `completed_session`/`result_headline`
   populated and all phases `COMPLETE`.

2. The previous handoff pointed at a **completed** pooled campaign. That pointer is gone. The new
   rank-0 below is a genuinely unfinished, gate-enforced campaign.

**Four machine-checkable reopen triggers exist (all OPEN, priority order):**

1. `GATE4_BRANCH_1` — External/legal attestation (human/legal, never agent-set)
2. `NEW_OBSERVED_LIQUIDATION_SOURCE` — New admissible observed-liquidation source (≥5 instruments, ≥3 blocks or ≥1 complete month, unauthenticated, provenance/license, venue-consistent)
3. `HL_LABEL_EXTENSION` — Verified post-2026-10-31 Hyperliquid observed labels (≥100 days, ironflow)
4. `EXPANSION_ROBUSTNESS_REDO` — Newly preregistered design passing LOIO ≥6/8 and placebo/permutation (conditional, non-priority)

---

### THE CAMPAIGN YOU MUST EXECUTE: `FCLR-POOLED-ROBUST-003-20261202T115338Z`

This is the **only** feasible confirmatory path left on frozen data that tests **both halves of the
repository name simultaneously** (funding-conditioned volatility **and** liquidation risk) at broad
scale. It is **materially distinct** from pooled-robust-002 and is designed to close the two gaps
that the prior null left open:

- **Gap A — degenerate modeled-breach calibration.** pooled-robust-002 produced a Brier skill of
  **−316** at a 0.0031 base rate: the probability-forecast half is numerically broken/uninformative.
  Robust-003 must repair this with **class-imbalance-robust calibration** and proper scoring
  (Brier, log-loss, ECE) against climatology **and** a prevalence-matched baseline.

- **Gap B — the joint upper-tail signal that the mean tests miss.** jointtail01 found a 3.38%
  relative Brier reduction (CI excludes 0) that died only on multiplicity. Robust-003 re-tests the
  joint funding∧liquidation upper-tail exceedance under the full leakage-hardened protocol with a
  pre-declared alpha-spending look **k=3** (alpha_k = 0.05/(3·4) = 0.004167).

**Data (frozen, offline):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet`
(~342 coins, 18 months, sha256 sidecars 48/48 verified). **NO NETWORK.**

**Estimand:** On the pooled chronological split, does the funding+premium+OI+funding-tercile joint
feature set improve (i) next-24h RV (QLIKE) vs an RV-only HAR baseline **and** (ii) the joint
upper-tail funding∧liquidation exceedance probability (Brier/log-loss/ECE) vs climatology and a
prevalence-matched baseline — surviving 48h purge+embargo, non-overlapping 168h forward blocks, 1%
mark-oracle premium tolerance, delisting-aware identity, per-month funding-tercile drift, per-coin
block bootstrap (2000 reps), Holm across the declared family?

---

### GATE REQUIREMENTS (from `scripts/check_handoff_heavywork_gate.py`, `_pooled_robust_state`)

A post-start session (any `session_<UTC>` **after** `20261202T115338Z`) **MUST** emit ALL of these
under **ONE** fresh `research_state/session_<UTC>/` with **no zero-byte placeholders**:

| Artifact Prefix | Required Suffixes |
|-----------------|-------------------|
| `fclr_pooled_robust003_prereg_` | `.json`, `.md` (frozen pre-outcomes) |
| `fclr_pooled_robust003_robustness_` | `.py`, `.json`, `.md` |
| `fclr_pooled_robust003_recompute_` | `.py`, `.json` (independent stdlib recompute) |
| `fclr_pooled_robust003_evidence_audit_` | `.json`, `.md` |
| `evidence_audit_` | `.json` (gate-critical alias) |
| `trigger_check_` | `.json` |

The campaign ID above matches `POOLED_ROBUST_CAMPAIGN_RE`; the gate binds any session that starts
after the embedded UTC. Pre-start sessions are grandfathered, so the gate is green **now** and will
fail closed the moment a later session starts without the full artifact set.

**The gate is machine-enforced, read-only, no network, no real research_state writes, no parquet/outcome reads.**
It closes the last structural bottleneck: the mandated heavy campaign was prose-only, so a future
session could "complete" by running only the trigger check + the unittest suite and skipping the
heavy artifacts entirely. This gate binds the durable handoff to concrete evidence artifacts on disk.

---

### CONSTRAINTS (NON-NEGOTIABLE)

- **NO NETWORK / NO DOWNLOADS** — ironflow_bulk is fully cached; read-only.
- **SEALED HOLDOUT 2026-05..2026-10 MUST NOT BE READ OR SCORED.**
- **NO ROOT-LEVEL research_state FILES** — root `*.md|*.json` at cap 500 (currently 490); all new
  artifacts go under `session_<UTC>/`.
- **NO THRESHOLD-SHOPPING** — 2% relative materiality floor, Holm across the declared family,
  bootstrap CI must exclude 0; freeze the alpha-spending look (k=3) before outcomes.
- **NO RELABELING** exploratory as confirmatory; **STDLIB ONLY** (no numpy/pandas/pyarrow/requests
  installs beyond what is already cached).
- **DO NOT** re-run any terminal campaign; **DO NOT** write a prose-only status update.
- **DO NOT** add root-level research_state files (root at cap 500 — all new artifacts MUST go under
  `session_<UTC>/`).
- **DO NOT** relabel exploratory as confirmatory.

---

### VERIFICATION COMMANDS

```bash
# 1. Gate must pass after your session (and must FAIL if you skip the artifact set)
python3 scripts/check_handoff_heavywork_gate.py --json

# 2. Rank-0 must be exactly one ACTIVE heavy campaign with a concrete unfinished task
python3 -m unittest tests.test_active_campaign_gate -v

# 3. Confirm the frontier reflects the promotion + the demoted joint tail
python3 -c "import json;d=json.load(open('research_state/experiment_frontier.json'));r=[e for e in d if e['rank']==0];print(len(r),r[0]['task'],r[0]['status'])"

# 4. Run final structural closure to confirm terminal state
python3 scripts/fclr_final_structural_closure.py
```

---

### ESCALATION PATH IF GENUINELY BLOCKED

If robust-003 proves infeasible on the frozen panel after a documented, executed attempt, the
**only** remaining paths are external and **cannot** be manufactured in this environment (see
`research_state/resume_trigger_registry.json`):
`NEW_OBSERVED_LIQUIDATION_SOURCE`, `HL_LABEL_EXTENSION` (verified post-2026-10-31 Hyperliquid
labels), or `GATE4_BRANCH_1` (human/legal attestation). Do **not** fabricate these.

If genuinely blocked, emit the bounded `FCLR-BOUNDED-TRIGGER-ONLY-*` sentinel rank-0 with
`program_status: BOUNDED_TRIGGER_ONLY` and the resume triggers — but **only after a documented,
executed attempt at robust-003**.

---

### BOTTLENECK REMOVAL SUMMARY

This handoff permanently removes the following bottlenecks that previously allowed agents to avoid heavy work:

| Bottleneck | Removed By |
|------------|------------|
| Stale frontier pointing to completed campaign | `experiment_frontier.json` rank-0 updated to genuine unfinished campaign |
| Prose-only "verify and stop" escape hatch | `check_handoff_heavywork_gate.py` binds session to concrete artifact set |
| Trigger-only idle waiting | Gate requires heavy evaluation triad + independent recompute + evidence audit + trigger check in ONE session |
| Root-level file flooding to dodge checks | Root count cap (500) enforced by gate; all new artifacts under `session_<UTC>/` |
| Threshold-shopping after outcomes | Alpha-spending look k=3 frozen pre-outcomes; 2% floor, Holm, CI excludes 0 |
| Re-running terminal campaigns | All prior campaigns marked `COMPLETED_VALIDATED` with terminal verdicts; gate forbids re-runs |

---

**This handoff is durable, timestamped, and gate-bound. The next agent CANNOT avoid executing
`FCLR-POOLED-ROBUST-003-20261202T115338Z` (or a materially equivalent joint pooled robustness
re-confirmation). The data exists on disk. The design is feasible. The only way forward is heavy work.**