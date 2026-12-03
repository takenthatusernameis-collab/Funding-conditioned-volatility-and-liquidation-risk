# AGENT HANDOFF — FCLR SIGNAL-EXISTENCE SEQUENTIAL CAMPAIGN ACTIVE (refreshed 20261203T134147Z)

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Single durable handoff:** this file (`AGENT_HANDOFF.md`). Do not fork it. Archive superseded copies to `handoff_archive/` only.
**Last completed heavy session:** `research_state/session_20261203T124928Z/` (FCLR-SIGNAL-EXISTENCE-01, COMPLETED_VALIDATED NOT_SUPPORTED; 15 non-empty artifacts; independent stdlib recompute `all_checks_match=true`, 234/234 checks).
**Active rank-0 campaign:** `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z` (see `research_state/experiment_frontier.json` rank 0). Status READY_EXECUTE / NOT_STARTED — no post-start session exists yet.

**Refresh verification (2026-12-03T13:41:47Z):** `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`, `signal_existence_02.required=false` before the campaign start. `python3 scripts/next_campaign_status.py --json` → `signal_existence_campaign_status.active_heavy_work=true`, `executed=false`. Tests: 205 focused handoff/status/monitor tests OK; full `python3 -m unittest discover -s tests` → 1508 tests OK (skipped=1). Frozen panel `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` is present with `.sha256` sidecars. Sealed holdout `2026-05..2026-10` is present on disk but **SEALED — do not read/score**. Root `research_state/*.md|*.json` count = 492/500. No session is blocked or inefficient: the rank-0 task is feasible today with no new source, no network, and no sealed-holdout access.

**Bottleneck removed (2026-12-03T13:41:47Z):** the gate previously bound every post-start session to recreate the FCLR-SIGNAL-EXISTENCE-01 artifact family, even after that campaign completed. The 01 binder is now retired when 02 is announced; the 02 binder requires the new sequential package instead. A second prose/timestamp-only refresh fails closed until the full `fclr_signalexist02_*` package exists.

---

## WHY THIS HANDOFF EXISTS (KEEP THE BOTTLENECK REMOVED)

An earlier handoff declared the program **CLOSED** and told future agents *"DO NOT EXECUTE HEAVY WORK."* That verify-and-stop escape hatch was reversed and must stay reversed. The program is **not closed**.

FCLR-SIGNAL-EXISTENCE-01 has now earned a negative result on the 2025-09..2025-11 development blocks: the flexible non-parametric upper bound was worse than B1 on both repository-name halves. Its conclusion that the earlier linear nulls are a **data fact rather than a model-specification fact** is nevertheless overbroad: only three test months and 174 complete-case coins were scored. The untouched 2025-12..2026-04 development blocks can test that conclusion sequentially without reusing the sealed holdout.

The only way to complete the next session is to emit the gate-required `fclr_signalexist02_*` artifact set (or a materially different, evidence-backed free route). Prose, trigger-only, audit-only, prereg-only, and arbitrary `recompute_*` sessions fail the gate closed once a post-start session exists.

---

## PRIORITIZATION (DERIVED FROM THE REPOSITORY NAME)

The repository name has two halves:

1. **Funding-conditioned volatility** — H1 next-24h realized-variance QLIKE.
2. **Liquidation risk** — H2 next-hour observed liquidation Brier.

The highest-information-gain unfinished task is to determine whether the structural no-signal certificate survives the remaining untouched development time blocks. This is a fresh sequential look under RESEARCH_PROMPT.md §17, not a threshold-shopping rerun: new experiment ID, new test blocks, new outcome-blind freeze, and a fresh alpha allocation.

---

## FOCUS CAMPAIGN — FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z

**Status:** READY_EXECUTE / ACTIVE. **Gate-enforced** by `scripts/check_handoff_heavywork_gate.py` (`SIGNAL_EXISTENCE_02_CAMPAIGN_RE`, `_signal_existence_02_state`, artifact prefix `fclr_signalexist02_`, plus `evidence_audit_` alias and `trigger_check_`). A post-start session that does not emit the full artifact set **fails the gate closed**.

**Frozen data (read-only, on disk):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` with sha256 sidecars. Sealed holdout `2026-05..2026-10` stays **SEALED** — do not read/score it.

**Outcome-blind prereg (freeze BEFORE any outcome is computed):**
- **Sequential look:** this is look `k=2` for the signal-existence hypothesis. The allocated two-sided alpha is **alpha_2 = 0.05 / (2 × 3) = 0.008333333333333333**. Record `k=2` and alpha_2 in the prereg and result ledger.
- **Chronology:** fit using information available through 2025-11-30; score the five untouched monthly blocks 2025-12, 2026-01, 2026-02, 2026-03, and 2026-04. Use walk-forward origins with a **48-hour purge+embargo** and no target overlap across folds.
- **Estimand:** per-coin and pooled out-of-sample reduction of the flexible k-NN learner (`k=10`, no tuning) over B1: H1 RV-only HAR QLIKE; H2 train base-rate Brier. Preserve the 01 feature definitions, eligibility rules, missing-data handling, and common paired sample. Do not zero-fill missing values.
- **Decision rule (frozen):** materiality floor **≥2% relative** reduction; block-bootstrap **95% CI excluding 0**; **Holm** across the declared 02 block family; significance must also satisfy alpha_2. If the upper bound is **<2%**, or the CI includes 0, or Holm/alpha_2 fails → **NOT_SUPPORTED** across the full development panel (structural no-signal certificate). If **≥2%** and all uncertainty conditions pass → **SUPPORTED** learnable structure in the later regime; register a follow-on confirmatory ID and do **NOT** open the sealed holdout.
- **Multiplicity:** report raw and Holm-adjusted results for every declared block and disclose every tested cell. Do not promote a secondary horizon or a better-looking block after inspection.

**Required artifacts (one fresh `research_state/session_<UTC>/`, no zero-byte placeholders):**
`fclr_signalexist02_source_registry_` (json+md), `fclr_signalexist02_prereg_` (json+md), `fclr_signalexist02_eval_` (py+json+md), `fclr_signalexist02_recompute_` (py+json, `all_checks_match=true`), `fclr_signalexist02_evidence_audit_` (json+md), `evidence_audit_` (json), `trigger_check_` (json).

**Phases:** 0 source registry + outcome-blind prereg → 1 heavy sequential development-block evaluation (both halves) → 2 independent stdlib recompute → 3 evidence audit + alias + trigger check.

---

## HARD CONSTRAINTS (ENFORCED)

- **DO NOT** re-run FCLR-SIGNAL-EXISTENCE-01 on its consumed 2025-09..2025-11 test blocks.
- **DO NOT** re-run any terminal campaign family (`FCLR-VOL-*`, `FCLR-LIVE-ARCHIVE-*`, `FCLR-LIQ-CONTAGION-*`, `FCLR-JOINT-*`, `FCLR-POOLED-*`, `FCLR-FINAL-HOLDOUT-*`, `FCLR-TRACKA-*`, `FCLR-LIQ-XSEC-*`).
- **DO NOT** open the sealed holdout (`2026-05..2026-10`).
- **DO NOT** build a risk overlay (forecast gate has not passed).
- **DO NOT** add root-level `research_state/*.md|*.json` (cap 500; currently 492 — all new artifacts go under the fresh `session_<UTC>/`).
- **DO NOT** threshold-shop after outcomes; **DO NOT** relabel exploratory as confirmatory.
- **Firewall:** Hyperliquid `ironflow` (Track A / observed) ONLY — no Binance merge; modeled ≠ observed.
- **Do not** modify `.github/workflows/*` (protected control plane).

---

## REFLECTION (RESEARCH_PROMPT.md §19)

- **What did the evidence support / contradict / leave unknown?** 01 supports a structural no-signal reading on 2025-09..2025-11; it leaves unknown whether that reading survives the five later development blocks.
- **Strongest alternative explanation:** the 01 null is regime-specific or underpowered rather than a full-development-panel data fact.
- **Dominant limitation:** only three test months and 174 complete-case coins were scored in 01.
- **Concrete falsifying test:** the 02 sequential development-block upper bound; a <2% reduction or failed uncertainty condition falsifies the later-regime learnable-structure hypothesis.
- **Highest information gain per free compute:** 02 uses untouched labels already on disk and requires no network or sealed data.
- **Exact artifact/command demonstrating progress:** `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true` with `signal_existence_02.pass=true` after the session emits the `fclr_signalexist02_*` set; tests: `python3 -m unittest discover -s tests`.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-03T13:41:47Z)

**EXECUTE HEAVY WORK. The program is NOT closed. Do not declare closure; do not verify-and-stop; do not emit a prose/trigger-only/audit-only/prereg-only session.**

Run the gate-enforced campaign **FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z** on the frozen `ironflow_bulk` development panel (2025-05..2026-04; sha256 sidecars present). Do not re-open the sealed holdout (2026-05..2026-10), do not re-run terminal campaigns, do not threshold-shop, and do not add root-level `research_state` files (root at 492/500 — all new artifacts go under one fresh `session_<UTC>/`).

1. **Phase 0 —** create ONE fresh `research_state/session_<UTC>/` (UTC strictly greater than `20261203T134147Z`); emit `fclr_signalexist02_source_registry_` (json+md) inventorying the on-disk panel + sha256, and freeze `fclr_signalexist02_prereg_` (json+md) with the sequential `k=2`, alpha_2, five untouched test blocks, 48-hour embargo, 2% floor, block bootstrap, Holm family, and the unchanged k=10 learner — **before computing any outcome**.
2. **Phase 1 —** emit the HEAVY `fclr_signalexist02_eval_` triad (py+json+md): sequential walk-forward upper bound vs B1 for **both** H1 next-24h QLIKE and H2 next-hour observed Brier, per-coin and pooled, with the frozen decision rule.
3. **Phase 2 —** emit `fclr_signalexist02_recompute_` (py+json) via an independent stdlib code path; require `all_checks_match=true`.
4. **Phase 3 —** emit `fclr_signalexist02_evidence_audit_` (json+md), the gate-critical `evidence_audit_` alias (json), and a non-empty `trigger_check_` (json). Update `experiment_frontier.json` (rank 0 → COMPLETED_VALIDATED with the honest verdict) and `research_state/cross_track_decision_log.md`.

**Definition of done:** `python3 scripts/check_handoff_heavywork_gate.py --json` returns `pass=true`; after the post-start session, `signal_existence_02.required=true` and `signal_existence_02.pass=true`. The verdict (SUPPORTED later-regime structure → register follow-on; or NOT_SUPPORTED full-development-panel no-signal) must be recorded honestly. A null is valid and publishable, but it must be **earned** by running the heavy sequential evaluation. Do not re-announce this campaign under a new ID or timestamp to reset the gate; material protocol changes require a new ID and outcome-blind freeze.