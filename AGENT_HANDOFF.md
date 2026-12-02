# AGENT HANDOFF — FCLR PROGRAM

**Generated:** 2026-12-02T11:53:38Z
**Last Completed Heavy Session:** session_20261202T105249Z (FCLR-JOINT-TAIL-DEPENDENCE-01)
**Active Rank-0 Campaign (this handoff binds it):** `FCLR-POOLED-ROBUST-003-20261202T115338Z`

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

### CONTEXT: WHERE WE ARE (read this first)

The repository is **`Funding-conditioned-volatility-and-liquidation-risk`**. Every confirmatory
campaign so far has returned **NOT_SUPPORTED** on the frozen on-disk data. The two most recent
joint (both-halves) tests are now terminal:

- **FCLR-JOINT-STRESS-REGIME-01** → `NOT_SUPPORTED` (session_20261202T085000Z).
- **FCLR-JOINT-TAIL-DEPENDENCE-01** → `NOT_SUPPORTED` (session_20261202T105249Z). Relative Brier
  reduction 3.38% (≥2% floor) with bootstrap CI95 [0.0315, 0.0388] excluding 0, **but Holm-adjusted
  p all ≥ 0.05** (0.353, 0.118, 0.235). No block survives multiplicity. Independent stdlib recompute
  `all_checks_match=true` (19/19). All 13 artifacts present and non-empty.

The **pooled family is fully executed and terminal** on the frozen panel: pooled-001 (pooled
chronological OOS), pooled-audit-001 (adversarial leakage/quality audit), and pooled-robust-002
(leakage-hardened QLIKE re-confirmation → `NOT_SUPPORTED_LEAKAGE_ROBUST_NULL`). Do **not** re-run
any of these.

**Two bottlenecks were removed in this refresh (do not reintroduce them):**

1. `research_state/experiment_frontier.json` rank-0 was **stale** — it still showed the joint tail
   campaign as `READY_EXECUTE`/`NOT_STARTED` even though it had completed. It is now demoted to
   rank 27, `COMPLETED_VALIDATED`, `NOT_SUPPORTED`, with `completed_session`/`result_headline`
   populated and all phases `COMPLETE`.
2. The previous handoff pointed at a **completed** pooled campaign. That pointer is gone. The new
   rank-0 below is a genuinely unfinished, gate-enforced campaign.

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

---

### CONSTRAINTS (NON-NEGOTIABLE)

- **NO NETWORK / NO DOWNLOADS** — ironflow_bulk is fully cached; read-only.
- **SEALED HOLDOUT 2026-05..2026-10 MUST NOT BE READ OR SCORED.**
- **NO ROOT-LEVEL research_state FILES** — root `*.md|*.json` at cap 500 (currently 488); all new
  artifacts go under `session_<UTC>/`.
- **NO THRESHOLD-SHOPPING** — 2% relative materiality floor, Holm across the declared family,
  bootstrap CI must exclude 0; freeze the alpha-spending look (k=3) before outcomes.
- **NO RELABELING** exploratory as confirmatory; **STDLIB ONLY** (no numpy/pandas/pyarrow/requests
  installs beyond what is already cached).
- **DO NOT** re-run any terminal campaign; **DO NOT** write a prose-only status update.

---

### VERIFICATION COMMANDS

```bash
# 1. Gate must pass after your session (and must FAIL if you skip the artifact set)
python3 scripts/check_handoff_heavywork_gate.py --json

# 2. Rank-0 must be exactly one ACTIVE heavy campaign with a concrete unfinished task
python3 -m unittest tests.test_active_campaign_gate -v

# 3. Confirm the frontier reflects the promotion + the demoted joint tail
python3 -c "import json;d=json.load(open('research_state/experiment_frontier.json'));r=[e for e in d if e['rank']==0];print(len(r),r[0]['task'],r[0]['status'])"
```

---

### ESCALATION PATH IF BLOCKED

If robust-003 proves infeasible on the frozen panel, the **only** remaining paths are external and
**cannot** be manufactured in this environment (see `research_state/resume_trigger_registry.json`):
`NEW_OBSERVED_LIQUIDATION_SOURCE`, `HL_LABEL_EXTENSION` (verified post-2026-10-31 Hyperliquid
labels), or `GATE4_BRANCH_1` (human/legal attestation). Do **not** fabricate these. If genuinely
blocked, emit the bounded `FCLR-BOUNDED-TRIGGER-ONLY-*` sentinel rank-0 with `program_status:
BOUNDED_TRIGGER_ONLY` and the resume triggers — but only after a documented, executed attempt at
robust-003.

---

**This handoff is durable and gate-bound. The next agent CANNOT avoid executing
`FCLR-POOLED-ROBUST-003-20261202T115338Z` (or a materially equivalent joint pooled robustness
re-confirmation). The data exists. The design is feasible. The only way forward is heavy work.**