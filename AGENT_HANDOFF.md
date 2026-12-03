# AGENT HANDOFF — FCLR SIGNAL-EXISTENCE CAMPAIGN ACTIVE (refreshed 2026-12-03T12:40:01Z)

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Single durable handoff:** this file (`AGENT_HANDOFF.md`). Do not fork it. Archive superseded copies to `handoff_archive/` only.
**Last completed heavy session:** `research_state/session_20261202T105249Z/` (FCLR-JOINT-TAIL-DEPENDENCE-01, COMPLETED_VALIDATED NOT_SUPPORTED, independent stdlib recompute `all_checks_match=true`, 13 gate artifacts + `evidence_audit_` + `trigger_check_`).
**Active rank-0 campaign:** `FCLR-SIGNAL-EXISTENCE-01-20261203T093835Z` (see `research_state/experiment_frontier.json` rank 0). Status READY_EXECUTE / NOT_STARTED — no `session_20261203*` exists yet.

**Refresh verification (this session 2026-12-03T12:40:01Z, read-only):** `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_markers_ok=true`, `handoff_stale=false` (latest disk session `session_20261202T105249Z` == handoff-recorded latest), `signal_existence.pass=true`, `signal_existence.campaign_id=FCLR-SIGNAL-EXISTENCE-01-20261203T093835Z`, `signal_existence.required=false` (grandfathered: no post-start session yet). Root `research_state/*.md|*.json` count = 492/500. Frozen panel `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` present with `.sha256` sidecars; sealed holdout `2026-05..2026-10` present on disk but **SEALED — do not read/score**. No session is blocked or inefficient: the frontier has exactly one open rank-0 task, feasible today with no new source, no network, and no re-opening of the sealed holdout.

**Refresh-only bottleneck removed (2026-12-03T10:55:09Z):** the gate now treats a handoff refresh later than the campaign start as a post-start session for `FCLR-SIGNAL-EXISTENCE-01`; a second prose/timestamp-only refresh fails closed until the full `fclr_signalexist01_*` package exists. The campaign ID and frozen estimand are unchanged; only the durable handoff timestamp was refreshed.

---

## WHY THIS HANDOFF EXISTS (BOTTLENECK REMOVED — KEEP IT REMOVED)

An earlier handoff declared the program **CLOSED** and told the next agent *"DO NOT EXECUTE HEAVY WORK."* That verify-and-stop / idle escape hatch was the terminal bottleneck: it let every future session dodge the heavy work forever while the repo name ("**Funding-conditioned-volatility-and-liquidation-risk**") still had an untested, feasible frontier on data already on disk. **That closure is reversed and must stay reversed.** The program is **not** closed. The rank-0 `FCLR-POOLED-ROBUST-003` re-test of the exhausted frozen panel is **SUPERSEDED_TERMINAL** and must not be run.

No session is currently blocked or inefficient: the frontier has exactly one open rank-0 task and it is feasible today with no new source, no network, and no re-opening of the sealed holdout. The only way to "complete" a session is to emit the gate-required `fclr_signalexist01_*` artifact set (or a materially different, evidence-backed free route) — prose, trigger-only, audit-only, prereg-only, and arbitrary `recompute_*` sessions **fail the gate closed** once a post-start session exists.

---

## PRIORITIZATION (DERIVED FROM THE REPOSITORY NAME)

The name has two halves, and every prior confirmatory campaign tested **one pre-specified estimator family at a time** (linear HAR / logistic / gated models). What has **never** been done is to bound the **maximum achievable out-of-sample skill of ANY funding-conditioned model** — i.e. to ask whether the repeated `NOT_SUPPORTED` nulls are a *data* fact or a *model-specification* fact. That is the highest-information-gain next step and it is feasible today on the frozen panel:

1. **Half 1 — Funding-conditioned volatility** (repo name leads with this): next-24h realized-variance QLIKE.
2. **Half 2 — Liquidation risk** (repo name ends with this): next-hour observed liquidation Brier.

A cross-fitted non-parametric learner used as a **registered diagnostic upper bound** answers both halves in one heavy campaign and tells the program whether to stop (structural no-signal) or open a new confirmatory direction (learnable structure the linear models missed).

---

## FOCUS CAMPAIGN — FCLR-SIGNAL-EXISTENCE-01-20261203T093835Z

**Status:** READY_EXECUTE / ACTIVE. **Gate-enforced** by `scripts/check_handoff_heavywork_gate.py` (`SIGNAL_EXISTENCE_CAMPAIGN_RE` = `FCLR-SIGNAL-EXISTENCE-(\d+)-(\d{8}T\d{6}Z)`, `_signal_existence_state`, artifact prefix `fclr_signalexist01_`, plus `evidence_audit_` alias and `trigger_check_`). A post-start session that does not emit the full artifact set **fails the gate closed**.

**Frozen data (read-only, on disk):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (~342 coins; sha256 sidecars present). Sealed holdout `2026-05..2026-10` stays **SEALED** — do not read/score it.

**Outcome-blind prereg (freeze BEFORE any outcome is computed):**
- **Primary estimand (signal-existence upper bound):** per-coin and pooled, cross-fitted (walk-forward, 48h purge+embargo) QLIKE reduction (H1) and Brier reduction (H2) of a flexible non-parametric learner (k-NN / kernel ridge, stdlib) over the baseline **B1** (RV-only HAR for H1; persistence/base-rate for H2).
- **Decision rule (frozen):** materiality floor **≥2% relative** reduction; block-bootstrap **95% CI excluding 0**; **Holm** across declared blocks. If the upper bound is **< 2%** → structural no-signal certificate (NOT_SUPPORTED, publishable). If **≥2%** → learnable structure exists → the linear null is a model-specification failure → register a follow-on confirmatory ID (do NOT re-open the sealed holdout).
- **Multiplicity:** Holm over the declared block family; report raw and adjusted; disclose every tested cell.

**Required artifacts (one fresh `research_state/session_<UTC>/`, no zero-byte placeholders):**
`fclr_signalexist01_source_registry_` (json+md), `fclr_signalexist01_prereg_` (json+md), `fclr_signalexist01_eval_` (py+json+md), `fclr_signalexist01_recompute_` (py+json, `all_checks_match=true`), `fclr_signalexist01_evidence_audit_` (json+md), `evidence_audit_` (json), `trigger_check_` (json).

**Phases:** 0 source registry + outcome-blind prereg → 1 heavy cross-fitted signal-existence evaluation (both halves) → 2 independent stdlib recompute → 3 evidence audit + alias + trigger check.

---

## HARD CONSTRAINTS (ENFORCED)

- **DO NOT** re-run any terminal campaign (all `FCLR-VOL-*`, `FCLR-LIVE-ARCHIVE-*`, `FCLR-LIQ-CONTAGION-*`, `FCLR-JOINT-*`, `FCLR-POOLED-*`, `FCLR-FINAL-HOLDOUT-*`, `FCLR-TRACKA-*`, `FCLR-LIQ-XSEC-*`).
- **DO NOT** open the sealed holdout (`2026-05..2026-10`).
- **DO NOT** build a risk overlay (forecast gate not passed on any panel).
- **DO NOT** add root-level `research_state/*.md|*.json` (cap 500; currently 492 — all new artifacts go under `session_<UTC>/`).
- **DO NOT** threshold-shop after outcomes; **DO NOT** relabel exploratory as confirmatory.
- **Firewall:** Hyperliquid `ironflow` (Track A / observed) ONLY — no Binance merge; modeled ≠ observed.
- **Do not** modify `.github/workflows/*` (protected control plane).

---

## REFLECTION (RESEARCH_PROMPT.md §19)

- **What did the evidence support / contradict / leave unknown?** 16+ confirmatory routes across two source families returned NOT_SUPPORTED for the *linear* funding-conditioned estimators; the unknown is whether *any* learnable signal exists (never bounded).
- **Strongest alternative explanation:** the nulls are a model-specification artifact (linear HAR/logistic cannot capture the true funding→vol/liq mapping), not a data fact.
- **Dominant limitation:** estimator class, not data access — the 342-coin panel is complete and on disk.
- **Concrete falsifying test:** the FCLR-SIGNAL-EXISTENCE-01 upper bound; a <2% cross-fitted oracle reduction falsifies the "learnable structure" hypothesis and confirms structural no-signal.
- **Highest information gain per free compute:** this campaign (one panel, both halves, no new data).
- **Exact artifact/command demonstrating progress:** `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true` with `signal_existence.pass=true` after the session emits the `fclr_signalexist01_*` set; tests: `python3 -m unittest discover -s tests`.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-03T12:40:01Z)

**EXECUTE HEAVY WORK. The program is NOT closed. Do not declare closure; do not verify-and-stop; do not emit a prose/trigger-only/audit-only/prereg-only session.**

Run the gate-enforced campaign **FCLR-SIGNAL-EXISTENCE-01-20261203T093835Z** on the frozen `ironflow_bulk` development panel (2025-05..2026-04, ~342 coins; sha256 sidecars present). Do not re-open the sealed holdout (2026-05..2026-10), do not re-run any terminal campaign, do not threshold-shop, do not add root-level `research_state` files (root at 492/500 — all new artifacts go under one fresh `session_<UTC>/`).

**Why this is the top priority (derived from the repo name):** the name has two halves — *funding-conditioned volatility* and *liquidation risk* — and 16+ prior confirmatory campaigns each tested ONE linear estimator family at a time and returned NOT_SUPPORTED. The never-answered question is whether those nulls are a *data* fact or a *model-specification* fact. This campaign bounds the MAXIMUM achievable out-of-sample skill of ANY funding-conditioned model across BOTH halves in one heavy pass.

1. **Phase 0 —** create ONE fresh `research_state/session_<UTC>/` (UTC strictly greater than `20261203T093835Z`); emit `fclr_signalexist01_source_registry_` (json+md) inventorying the on-disk panel + sha256, and freeze `fclr_signalexist01_prereg_` (json+md) with the outcome-blind estimand, 2% materiality floor, block-bootstrap 95% CI, Holm family, and walk-forward splits — **before computing any outcome**.
2. **Phase 1 —** emit the HEAVY `fclr_signalexist01_eval_` triad (py+json+md): cross-fitted non-parametric upper bound vs B1 for **both** the volatility half (next-24h QLIKE) and the liquidation half (next-hour observed Brier), per-coin and pooled, with the frozen decision rule.
3. **Phase 2 —** emit `fclr_signalexist01_recompute_` (py+json) via an independent stdlib code path; require `all_checks_match=true`.
4. **Phase 3 —** emit `fclr_signalexist01_evidence_audit_` (json+md), the gate-critical `evidence_audit_` alias (json), and a non-empty `trigger_check_` (json). Update `experiment_frontier.json` (rank 0 → COMPLETED_VALIDATED with the honest verdict) and `research_state/cross_track_decision_log.md`.

**Definition of done:** `python3 scripts/check_handoff_heavywork_gate.py --json` returns top-level `pass=true` with `signal_existence.pass=true` and `signal_existence.required=true` satisfied; the verdict (SUPPORTED learnable structure → register follow-on; or NOT_SUPPORTED structural no-signal) is recorded honestly. A null is a valid, publishable result — but it must be *earned* by running the heavy evaluation, not asserted by declaring closure. Do not re-announce this campaign under a new ID or timestamp to reset the gate; material protocol changes require a new ID and outcome-blind freeze.