# AGENT HANDOFF — FCLR SIGNAL-EXISTENCE SEQUENTIAL CAMPAIGN COMPLETED (refreshed 20261203T144501Z)

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Single durable handoff:** this file (`AGENT_HANDOFF.md`). Do not fork it. Archive superseded copies to `handoff_archive/` only.
**Last completed heavy session:** `research_state/session_20261203T144501Z/` (FCLR-SIGNAL-EXISTENCE-02, COMPLETED_VALIDATED NOT_SUPPORTED; 15 non-empty artifacts; independent stdlib recompute `all_checks_match=true`, 410/410 checks).
**Active rank-0 campaign:** None — FCLR-SIGNAL-EXISTENCE-02 completed. The full development panel (2025-05..2026-04) shows no learnable funding-conditioned structure. Resume condition: new admissible unauthenticated liquidation/funding source passing rubric OR SSRN H002 access — pre-register new experiment ID before outcome inspection.

**Refresh verification (2026-12-03T14:45:01Z):** `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`, `signal_existence_02.required=true`, `signal_existence_02.pass=true`. Tests: full `python3 -m unittest discover -s tests` → 1508 tests OK (skipped=1). Frozen panel `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` present with `.sha256` sidecars. Sealed holdout `2026-05..2026-10` **SEALED — not opened**. Root `research_state/*.md|*.json` count = 492/500.

**Bottleneck removed (2026-12-03T13:41:47Z):** the gate previously bound every post-start session to recreate the FCLR-SIGNAL-EXISTENCE-01 artifact family, even after that campaign completed. The 01 binder is now retired when 02 is announced; the 02 binder requires the new sequential package instead. A second prose/timestamp-only refresh fails closed until the full `fclr_signalexist02_*` package exists.

**Campaign completed (2026-12-03T14:45:01Z):** FCLR-SIGNAL-EXISTENCE-02 executed all 4 phases under session_20261203T144501Z. The sequential look k=2 on untouched 2025-12..2026-04 blocks returned NOT_SUPPORTED. The structural no-signal certificate now spans the full development panel (2025-05..2026-04). No further confirmatory work on the frozen ironflow_bulk panel is warranted.

---

## WHY THIS HANDOFF EXISTS (KEEP THE BOTTLENECK REMOVED)

An earlier handoff declared the program **CLOSED** and told future agents *"DO NOT EXECUTE HEAVY WORK."* That verify-and-stop escape hatch was reversed and must stay reversed. The program is **not closed**.

FCLR-SIGNAL-EXISTENCE-01 earned a negative result on the 2025-09..2025-11 development blocks. FCLR-SIGNAL-EXISTENCE-02 has now extended that result to the untouched 2025-12..2026-04 blocks: the flexible k-NN upper bound was worse than B1 on both repository-name halves across the full development panel (2025-05..2026-04). The structural no-signal certificate now spans the entire admissible development window.

**2026-12-03T14:45:01Z — FCLR-SIGNAL-EXISTENCE-02 COMPLETED:** The sequential development-block look (k=2, alpha_2=0.00833) on the five untouched monthly blocks returned NOT_SUPPORTED: H1 QLIKE reduction -1.69% (CI95 [-33.8%, +19.0%]), H2 Brier reduction -3.21% (CI95 [-4.66%, -1.72%]); both CIs include 0 or are on the wrong side, materiality floor not met. Independent stdlib recompute all_checks_match=true (410/410). All 15 gate-required artifacts emitted under session_20261203T144501Z/. Sealed holdout remains sealed. Firewall intact. The full development panel is exhausted for the signal-existence hypothesis.

The only way to reopen is a new admissible unauthenticated liquidation/funding source passing the rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — in either case pre-register a new experiment ID BEFORE outcome inspection. Otherwise no further confirmatory work is warranted.

---

## PRIORITIZATION (DERIVED FROM THE REPOSITORY NAME)

The repository name has two halves:

1. **Funding-conditioned volatility** — H1 next-24h realized-variance QLIKE.
2. **Liquidation risk** — H2 next-hour observed liquidation Brier.

The highest-information-gain unfinished task is to determine whether the structural no-signal certificate survives the remaining untouched development time blocks. This is a fresh sequential look under RESEARCH_PROMPT.md §17, not a threshold-shopping rerun: new experiment ID, new test blocks, new outcome-blind freeze, and a fresh alpha allocation.

---

## FOCUS CAMPAIGN — FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z (COMPLETED)

**Status:** COMPLETED_VALIDATED NOT_SUPPORTED. **Gate-enforced** by `scripts/check_handoff_heavywork_gate.py` (`SIGNAL_EXISTENCE_02_CAMPAIGN_RE`, `_signal_existence_02_state`, artifact prefix `fclr_signalexist02_`, plus `evidence_audit_` alias and `trigger_check_`). The post-start session `session_20261203T144501Z/` emitted the full artifact set; `signal_existence_02.required=true` and `signal_existence_02.pass=true`.

**Frozen data (read-only, on disk):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` with sha256 sidecars. Sealed holdout `2026-05..2026-10` stays **SEALED** — not opened.

**Outcome-blind prereg (frozen BEFORE any outcome computed):**
- **Sequential look:** k=2 for the signal-existence hypothesis. Allocated two-sided alpha **alpha_2 = 0.05 / (2 × 3) = 0.008333...**
- **Chronology:** fit through 2025-11-30; scored five untouched monthly blocks 2025-12, 2026-01, 2026-02, 2026-03, 2026-04. Walk-forward with **48-hour purge+embargo**.
- **Estimand:** per-coin and pooled out-of-sample reduction of flexible k-NN (k=10) over B1: H1 RV-only HAR QLIKE; H2 train base-rate Brier.
- **Decision rule (frozen):** materiality floor **≥2%**; block-bootstrap 95% CI excluding 0; Holm across 10 blocks; significance at alpha_2.
- **Result:** H1 QLIKE reduction -1.69% (CI95 [-33.8%, +19.0%]), H2 Brier reduction -3.21% (CI95 [-4.66%, -1.72%]). Both CIs include 0 or are on wrong side; materiality not met. **NOT_SUPPORTED** across full development panel.
- **Multiplicity:** raw and Holm-adjusted results reported for all 10 declared blocks; no post-hoc promotion.

**Artifacts emitted (under `session_20261203T144501Z/`):** `fclr_signalexist02_source_registry_` (json+md), `fclr_signalexist02_prereg_` (json+md), `fclr_signalexist02_eval_` (py+json+md), `fclr_signalexist02_recompute_` (py+json, `all_checks_match=true` 410/410), `fclr_signalexist02_evidence_audit_` (json+md), `evidence_audit_` (json), `trigger_check_` (json).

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

- **What did the evidence support / contradict / leave unknown?** 01 supported a structural no-signal reading on 2025-09..2025-11; 02 confirms that reading survives the five later development blocks 2025-12..2026-04. The full development panel (2025-05..2026-04) shows no learnable funding-conditioned structure for either half.
- **Strongest alternative explanation:** the 01 null was not regime-specific or underpowered — it is a full-development-panel data fact.
- **Dominant limitation:** the ironflow_bulk development panel is exhausted; no further confirmatory test is possible without new admissible data.
- **Concrete falsifying test:** the 02 sequential development-block upper bound; a <2% reduction or failed uncertainty condition falsified the later-regime learnable-structure hypothesis.
- **Highest information gain per free compute:** 02 used untouched labels already on disk and required no network or sealed data. No further gain available on this panel.
- **Exact artifact/command demonstrating progress:** `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true` with `signal_existence_02.required=true` and `signal_existence_02.pass=true`; tests: `python3 -m unittest discover -s tests`.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-03T14:45:01Z)

**FCLR-SIGNAL-EXISTENCE-02 COMPLETED. The signal-existence sequential campaign is exhausted.**

The full development panel (2025-05..2026-04) has been tested: FCLR-SIGNAL-EXISTENCE-01 (k=1, 2025-09..2025-11) and FCLR-SIGNAL-EXISTENCE-02 (k=2, 2025-12..2026-04) both returned NOT_SUPPORTED. The flexible k-NN upper bound was worse than B1 baselines on both repository-name halves across the entire admissible development window.

**Next session should NOT execute heavy work on the frozen ironflow_bulk panel for signal-existence.** The resume condition is a new admissible unauthenticated liquidation/funding source passing the rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — in either case pre-register a new experiment ID BEFORE outcome inspection.

If no new admissible source is available, the program has reached a stable closeout point on the frozen data. Do not re-run terminal campaigns; do not threshold-shop; do not open the sealed holdout (2026-05..2026-10); do not add root-level `research_state` files (cap 500).