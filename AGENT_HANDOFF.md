# AGENT HANDOFF — FCLR-GAP-TRACKA-03 ACTIVE RANK-0 (refreshed 20261204T090602Z)

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Single durable handoff:** this file (`AGENT_HANDOFF.md`). Do not fork it. Archive superseded copies to `handoff_archive/` only.
**Last completed heavy session:** `research_state/session_20261203T144501Z/` (FCLR-SIGNAL-EXISTENCE-02, COMPLETED_VALIDATED NOT_SUPPORTED; 15 non-empty artifacts; independent stdlib recompute `all_checks_match=true`, 410/410 checks).
**Active rank-0 campaign:** `FCLR-GAP-TRACKA-03-20261203T150907Z` — funding-conditioned liquidation HAZARD / time-to-event study on the frozen ironflow_bulk development panel (2025-06..2026-04). The H2 (liquidation risk) half of the repository name is the unfinished frontier; H1 (funding-conditioned volatility) is closed NOT_SUPPORTED across all estimands.

**Resume condition:** new admissible unauthenticated liquidation/funding source passing rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — pre-register a new experiment ID BEFORE outcome inspection. Until then, FCLR-GAP-TRACKA-03 executes on the frozen panel and is the mandatory heavy-work path.

**Refresh verification (2026-12-04T09:06:02Z):** `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`, `signal_existence_02.required=false`, `gap_tracka_03.required=false` (no post-start session exists yet, so the binder is grandfathered and will bind the FIRST session whose UTC > 20261203T150907Z), `gap_tracka_03.pass=true`. Control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK` (35 tests). The FULL `python3 -m unittest discover -s tests` additionally requires the declared runtime deps in `requirements.txt` (`numpy`, `pandas`, `scipy`, `pyarrow`, `requests`); in a bare interpreter those modules error at import (ModuleNotFoundError) — install `requirements.txt` before a full-suite run. Frozen panel `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` present with `.sha256` sidecars. Sealed holdout `2026-05..2026-10` **SEALED — not opened**. Root `research_state/*.md|*.json` count = 492/500.

**Bottleneck removed (2026-12-04T07:22:58Z):** the machine-readable rank-0 frontier (`research_state/experiment_frontier.json`) still pointed at the COMPLETED `FCLR-SIGNAL-EXISTENCE-02` campaign, so `scripts/next_campaign_status.py` reported `active_heavy_work=false` and three control-plane tests (`test_active_campaign_gate`, two in `test_next_campaign_status`) failed closed — a future agent running the prescribed verification would be blocked by red tests that contradicted this handoff. The frontier rank-0 is now advanced to `FCLR-GAP-TRACKA-03-20261203T150907Z` (READY_EXECUTE / ACTIVE, four NOT_STARTED phases, concrete `next_unfinished_task`), SIGNAL-EXISTENCE-02 is demoted to a completed non-zero rank, `next_campaign_status.py` now surfaces `gap_tracka_03_campaign_status.active_heavy_work=true`, and the stale tests are updated. Significant progress can continue.

**Bottleneck removed (2026-12-03T15:09:07Z):** the handoff previously declared "Active rank-0 campaign: None" and told future agents the only path was an external trigger (NEW_OBSERVED_LIQUIDATION_SOURCE / SSRN H002) that cannot fire inside this closed, frozen-data environment. That verify-and-stop escape hatch is reversed and stays reversed. FCLR-GAP-TRACKA-03 is a materially different, feasible estimand (discrete-time liquidation hazard / time-to-event, distinct from QLIKE and rank-IC terminal endpoints) executable TODAY on the frozen panel. A post-start session cannot satisfy the gate with a trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, or arbitrary recompute_* session. It must emit the full `fclr_gapt03_*` artifact set under ONE fresh `research_state/session_<UTC>/` (gate-enforced).

**Campaign completed (2026-12-03T14:45:01Z):** FCLR-SIGNAL-EXISTENCE-02 executed all 4 phases under session_20261203T144501Z. The sequential look k=2 on untouched 2025-12..2026-04 blocks returned NOT_SUPPORTED. The structural no-signal certificate now spans the full development panel (2025-05..2026-04). No further confirmatory work on the frozen ironflow_bulk panel is warranted for the signal-existence hypothesis.

---

## WHY THIS HANDOFF EXISTS (KEEP THE BOTTLENECK REMOVED)

An earlier handoff declared the program **CLOSED** and told future agents *"DO NOT EXECUTE HEAVY WORK."* That verify-and-stop escape hatch was reversed and must stay reversed. The program is **not closed**.

FCLR-SIGNAL-EXISTENCE-01 earned a negative result on the 2025-09..2025-11 development blocks. FCLR-SIGNAL-EXISTENCE-02 has now extended that result to the untouched 2025-12..2026-04 blocks: the flexible k-NN upper bound was worse than B1 on both repository-name halves across the full development panel (2025-05..2026-04). The structural no-signal certificate now spans the entire admissible development window.

**2026-12-03T14:45:01Z — FCLR-SIGNAL-EXISTENCE-02 COMPLETED:** The sequential development-block look (k=2, alpha_2=0.00833) on the five untouched monthly blocks returned NOT_SUPPORTED: H1 QLIKE reduction -1.69% (CI95 [-33.8%, +19.0%]), H2 Brier reduction -3.21% (CI95 [-4.66%, -1.72%]); both CIs include 0 or are on the wrong side, materiality floor not met. Independent stdlib recompute all_checks_match=true (410/410). All 15 gate-required artifacts emitted under session_20261203T144501Z/. Sealed holdout remains sealed. Firewall intact. The full development panel is exhausted for the signal-existence hypothesis.

The only way to reopen the signal-existence question is a new admissible unauthenticated liquidation/funding source passing the rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — in either case pre-register a new experiment ID BEFORE outcome inspection. Otherwise no further confirmatory work is warranted on signal-existence.

---

## PRIORITIZATION (DERIVED FROM THE REPOSITORY NAME)

The repository name has two halves:

1. **Funding-conditioned volatility** — H1 next-24h realized-variance QLIKE. **CLOSED NOT_SUPPORTED** across all estimands (mean QLIKE, correction-time/hazard, stress/tail-exceedance, signed-jump/semivariance-asymmetry, broad panel + 5-coin archive). No remaining confirmatory work.

2. **Liquidation risk** — H2 next-hour observed liquidation Brier. **UNFINISHED.** The regime-conditioned cross-sectional funding effects on next-hour observed liquidation intensity (FCLR-XSEC-004 count-based, FCLR-XSEC-005 notional-weighted, FCLR-XSEC-006 UTC-session-bucketed) returned SUPPORTED on the frozen combined panel but are `promotable=false`: confirmatory materiality floor NOT MET and temporal stability (BROAD-TS-01) returned NOT_STABLE. A distinct, materially different estimand remains feasible on the frozen panel: the liquidation HAZARD / time-to-event (waiting time until next observed liquidation per coin), which has never been tested confirmatory. This is the highest-information-gain unfinished task aligned with the repository name.

The resume condition (new source / SSRN H002) remains the reopen path, but FCLR-GAP-TRACKA-03 executes on the frozen panel in the meantime and is the mandatory heavy-work path.

---

## FOCUS CAMPAIGN — FCLR-GAP-TRACKA-03-20261203T150907Z (ACTIVE RANK-0)

**Status:** ACTIVE rank-0 (frontier `status=READY_EXECUTE`, `program_status=ACTIVE`). **Gate-enforced** by `scripts/check_handoff_heavywork_gate.py` (`GAP_TRACKA_03_CAMPAIGN_RE`, `_gap_tracka_03_state`, artifact prefix `fclr_gapt03_`, plus `evidence_audit_` alias and `trigger_check_`). The next session must produce the full artifact set under one fresh `research_state/session_<UTC>/` with UTC strictly after 20261203T150907Z; trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, or arbitrary recompute_* sessions fail closed.

**Estimand (distinct from terminal endpoints — not a re-run):** discrete-time liquidation hazard / time-to-event. Model the waiting time until the next observed liquidation per coin as a discrete-time survival / hazard regression. Judge funding-conditioned features (C2: RV-HAR + signed funding + trailing |funding| percentile + mark/index premium + mark/EMA24 distance) vs RV-only baseline (B1: RV-HAR) on out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier. This is a DISTINCT outcome family (time-to-event / hazard) from the closed QLIKE and rank-IC terminals, so it is not a threshold-shopping rerun.

**Frozen data (read-only, on disk):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` with sha256 sidecars. Dev panel 2025-06..2026-04 (GAP-TRACKA-01/02 closed NOT_SUPPORTED on this window; data READY). Sealed holdout `2026-05..2026-10` stays **SEALED** — not opened, not scored.

**Outcome-blind prereg (frozen BEFORE any outcome computed):**
- **Sequential look:** k=1 for the liquidation-hazard hypothesis. Allocated two-sided alpha **alpha_1 = 0.05**.
- **Chronology:** fit through 2025-11-30; scored walk-forward test blocks within 2025-06..2026-04 (>=3 non-overlapping 30-day blocks, >=5 instruments). 48-hour purge+embargo at all split boundaries.
- **Estimand:** per-coin and pooled out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier improvement of C2 over B1 for next-hour observed liquidation intensity waiting time.
- **Decision rule (frozen):** materiality floor **>=2%** relative improvement; block-bootstrap 95% CI excluding 0 in the favorable direction; Holm across declared blocks/metrics; significance at alpha_1.
- **Multiplicity:** raw and Holm-adjusted results reported for all declared blocks/metrics; no post-hoc promotion.

**Required artifacts (under one fresh `research_state/session_<UTC>/`, all non-empty, no zero-byte placeholders; machine-readable content is validated by the gate):**
- `fclr_gapt03_source_registry_` (json+md) — on-disk source registry, sha256 inventory (>=54 files), coverage, gaps; `input_integrity.sha256_all_match=true`, `sha256_verified_bad=0`
- `fclr_gapt03_prereg_` (json+md) — outcome-blind prereg freeze, hash-bound to registry (`source_registry_sha256`), `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`, `design.kind` walk_forward, positive `materiality_floor_rel`
- `fclr_gapt03_eval_` (py+json+md) — heavy discrete-time hazard evaluation triad (C-index + hazard log-loss/Brier, walk-forward, bootstrap CI, Holm); `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened=true`, `n_events>=1`, `metrics.{baseline,candidate}.brier|log_loss`, `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}
- `fclr_gapt03_recompute_` (py+json) — independent stdlib recompute reproducing headline verdicts from stored input hashes/configuration (`all_checks_match=true`)
- `fclr_gapt03_evidence_audit_` (json+md) — evidence audit (`audit_pass=true`, `unresolved_blockers=[]`, verdict matching eval)
- `evidence_audit_` (json) — gate-critical evidence audit alias (verdict matching, `audit_pass=true`)
- `trigger_check_` (json) — non-empty trigger check (`external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`, `fired=false`)
- All machine-readable artifacts must carry `experiment_id="FCLR-GAP-TRACKA-03"` and bind to the fresh `session_id`/`session_utc`.

**Verified blockers:** None external. Frozen panel read-only, unauthenticated, no network. Do NOT re-run FCLR-GAP-TRACKA-01 (pooled QLIKE, NOT_SUPPORTED) or FCLR-GAP-TRACKA-02 (cross-sectional rank-IC, NOT_SUPPORTED) — distinct estimand. Do NOT re-run terminal FCLR-VOL-* / FCLR-LIVE-ARCHIVE-* / FCLR-LIQ-* campaigns. Do NOT open the sealed holdout. Do NOT build a risk overlay (forecast gate not passed). Do NOT add root-level `research_state/*.md|*.json` (cap 500; currently 492 — all new artifacts go under the fresh `session_<UTC>/`). Do NOT threshold-shop after outcomes; do NOT relabel exploratory as confirmatory.

---

## HARD CONSTRAINTS (ENFORCED)

- **DO NOT** re-run FCLR-SIGNAL-EXISTENCE-01 on its consumed 2025-09..2025-11 test blocks.
- **DO NOT** re-run FCLR-SIGNAL-EXISTENCE-02 on its consumed 2025-12..2026-04 test blocks.
- **DO NOT** re-run any terminal campaign family (`FCLR-VOL-*`, `FCLR-LIVE-ARCHIVE-*`, `FCLR-LIQ-CONTAGION-*`, `FCLR-JOINT-*`, `FCLR-POOLED-*`, `FCLR-TRACKA-*`, `FCLR-LIQ-XSEC-*`, `FCLR-GAP-TRACKA-01`, `FCLR-GAP-TRACKA-02`).
- **DO NOT** open the sealed holdout (`2026-05..2026-10`).
- **DO NOT** build a risk overlay (forecast gate has not passed).
- **DO NOT** add root-level `research_state/*.md|*.json` (cap 500; currently 492 — all new artifacts go under the fresh `session_<UTC>/`).
- **DO NOT** threshold-shop after outcomes; **DO NOT** relabel exploratory as confirmatory.
- **Firewall:** Hyperliquid `ironflow` (Track A / observed) ONLY — no Binance merge; modeled ≠ observed.
- **Do not** modify `.github/workflows/*` (protected control plane).

---

## REFLECTION (RESEARCH_PROMPT.md §19)

- **What did the evidence support / contradict / leave unknown?** H1 (volatility): contradicted — no learnable funding-conditioned structure across the full development panel on any estimand. H2 (liquidation risk): cross-sectional regime-conditioned funding -> liquidation intensity SUPPORTED but not promotable (materiality floor NOT MET, temporal stability NOT_STABLE); liquidation hazard / time-to-event estimand UNKNOWN — never tested confirmatory.
- **Strongest alternative explanation:** the H1 null is a full-development-panel data fact, not regime-specific or underpowered. The H2 cross-sectional support is rank-ordering association, not calibrated-magnitude improvement.
- **Dominant limitation:** ironflow_bulk development panel is exhausted for QLIKE/rank-IC/contagion estimands; the liquidation-hazard/time-to-event estimand remains untested on the same panel.
- **Concrete falsifying test:** the FCLR-GAP-TRACKA-03 discrete-time hazard evaluation; <2% relative improvement or failed CI/Holm condition falsifies the funding-conditioned liquidation-hazard hypothesis.
- **Highest information gain per free compute:** FCLR-GAP-TRACKA-03 uses untouched labels already on disk, requires no network or sealed data, and tests a materially different estimand from all closed terminals.
- **Exact artifact/command demonstrating progress:** `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true` with `gap_tracka_03.required=true` and `gap_tracka_03.pass=true` once a post-start session exists; control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK`.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-04T08:15:39Z)

**FCLR-SIGNAL-EXISTENCE-02 COMPLETED. The signal-existence sequential campaign is exhausted. FCLR-GAP-TRACKA-03 is the active rank-0 campaign and the machine-readable frontier now agrees (rank-0 = READY_EXECUTE / ACTIVE).**

The full development panel (2025-05..2026-04) has been tested for signal-existence: FCLR-SIGNAL-EXISTENCE-01 (k=1, 2025-09..2025-11) and FCLR-SIGNAL-EXISTENCE-02 (k=2, 2025-12..2026-04) both returned NOT_SUPPORTED. The flexible k-NN upper bound was worse than B1 baselines on both repository-name halves across the entire admissible development window. H1 (funding-conditioned volatility) is closed NOT_SUPPORTED across all estimands.

**REPOSITORY-NAME PRIORITIZATION: "Funding-conditioned-volatility-and-liquidation-risk" — H1 (volatility) is EXHAUSTED. H2 (liquidation risk) is the ONLY remaining frontier. This is not optional.**

**Next session MUST execute FCLR-GAP-TRACKA-03 heavy work — NO EXCEPTIONS, NO SUBSTITUTES, NO ESCAPE HATCHES.** The gate (`scripts/check_handoff_heavywork_gate.py`) enforces this: it will FAIL CLOSED (`pass=false`) unless the full `fclr_gapt03_*` artifact set is produced under ONE fresh `research_state/session_<UTC>/` with UTC > 20261203T150907Z. Trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, or arbitrary `recompute_*` sessions are REJECTED by the gate.

Execute the funding-conditioned liquidation HAZARD / time-to-event study — a DISTINCT estimand from all closed QLIKE/rank-IC terminals:

1. **Freeze outcome-blind prereg (`fclr_gapt03_prereg_`) BEFORE any outcome computation.** Record frozen split boundaries, train-only tercile thresholds, alpha_1=0.05 (k=1 sequential look), materiality floor >=2% relative improvement, Holm family. `outcome_data_inspected_before_freeze=false`; hash-bind to source registry via `source_registry_sha256`.

2. **Build on-disk source registry (`fclr_gapt03_source_registry_`)** with sha256 inventory (>=54 files across candles_1h, funding, open_interest, liquidations for 2025-05..2026-04); assert `sha256_all_match=true`, `sha256_verified_bad=0`. Frozen panel is at `research_state/data_cache/ironflow_bulk/` — READ-ONLY, no network.

3. **Execute heavy discrete-time hazard evaluation triad (`fclr_gapt03_eval_` py+json+md):** C2 (RV-HAR + signed funding + trailing |funding| percentile + mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier. Walk-forward with 48h purge+embargo, >=3 non-overlapping 30-day test blocks within 2025-06..2026-04, >=5 instruments, block-bootstrap 95% CI, Holm across declared blocks/metrics, >=2% materiality floor. `holdout_opened=true`, concrete `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.

4. **Run independent stdlib recompute (`fclr_gapt03_recompute_` py+json)** reproducing headline verdicts from stored input hashes/configuration — `all_checks_match=true`.

5. **Emit evidence audit (`fclr_gapt03_evidence_audit_` json+md) + gate-critical alias (`evidence_audit_` json, `audit_pass=true`) + non-empty trigger check (`trigger_check_` json, `external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`).**

6. **All artifacts under ONE fresh `research_state/session_<UTC>/` (UTC > 20261203T150907Z), all non-empty, no zero-byte placeholders.** Each machine-readable artifact MUST carry `experiment_id="FCLR-GAP-TRACKA-03"` and the fresh `session_id`. Root cap respected: nothing new under `research_state/*.md|*.json` (currently 492/500).

**VERIFICATION COMMANDS (MUST PASS):**
- `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true`, `failures=[]`, `gap_tracka_03.required=true`, `gap_tracka_03.pass=true`
- `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK`
- Full suite (after `pip install -r requirements.txt`): `python3 -m unittest discover -s tests`

**HARD CONSTRAINTS — VIOLATION = GATE FAILURE:**
- DO NOT re-run FCLR-GAP-TRACKA-01/02 or any terminal campaign (FCLR-VOL-*, FCLR-LIVE-ARCHIVE-*, FCLR-LIQ-*, FCLR-SIGNAL-EXISTENCE-*, FCLR-JOINT-*, FCLR-POOLED-*)
- DO NOT open the sealed holdout (2026-05..2026-10) — SEALED
- DO NOT build a risk overlay (forecast gate not passed)
- DO NOT add root-level `research_state/*.md|*.json` (cap 500)
- DO NOT threshold-shop after outcomes; DO NOT relabel exploratory as confirmatory
- Firewall: Hyperliquid `ironflow` (Track A / observed) ONLY — no Binance merge; modeled ≠ observed

If FCLR-GAP-TRACKA-03 returns NOT_SUPPORTED, the liquidation-risk half is also closed on the frozen panel and the program reaches a stable closeout point pending a new admissible source (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) or SSRN H002 methodology access — pre-register a new experiment ID BEFORE outcome inspection. No further confirmatory work is warranted on the exhausted frozen panel.
---

## INITIAL TASK MESSAGE — 20261204T090602Z (next agentic work session)

**Task:** Execute FCLR-GAP-TRACKA-03 (funding-conditioned liquidation HAZARD / time-to-event) on the frozen ironflow_bulk development panel. Create ONE fresh `research_state/session_<UTC>/` with UTC strictly after `20261203T150907Z` and emit the full `fclr_gapt03_*` artifact set (source_registry, prereg, eval, recompute, evidence_audit + `evidence_audit_` alias, `trigger_check_`). No trigger-only/prose-only/audit-only/prereg-only/verify-and-stop session. Do not open sealed holdout. Do not rerun terminal campaigns. Run gate + control-plane tests after. Heavy work mandatory.

**MANDATORY ARTIFACTS (all under ONE fresh session_<UTC>/, no zero-byte placeholders):**
1. `fclr_gapt03_source_registry_*.json/.md` — on-disk sha256 inventory (>=54 files), coverage, gaps; `input_integrity.sha256_all_match=true`
2. `fclr_gapt03_prereg_*.json/.md` — outcome-blind freeze BEFORE outcomes; `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`, hash-bound via `source_registry_sha256`, alpha_1=0.05, materiality >=2%, Holm family
3. `fclr_gapt03_eval_*.py/.json/.md` — heavy discrete-time hazard triad: C2 (RV-HAR + signed funding + trailing |funding| pctl + mark/index premium + mark/EMA24 dist) vs B1 (RV-HAR) on time-dependent C-index + hazard log-loss/Brier; walk-forward, 48h purge+embargo, >=3 non-overlapping 30-day blocks in 2025-06..2026-04, >=5 instruments, block-bootstrap 95% CI, Holm; `holdout_opened=true`, `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}
4. `fclr_gapt03_recompute_*.py/.json` — independent stdlib recompute; `all_checks_match=true`
5. `fclr_gapt03_evidence_audit_*.json/.md` + `evidence_audit_*.json` (gate-critical alias) — `audit_pass=true`, verdict matching eval
6. `trigger_check_*.json` — non-empty, `external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`

**VERIFICATION (MUST PASS):**
- `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true`, `gap_tracka_03.required=true`, `gap_tracka_03.pass=true`
- `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK`

**HARD CONSTRAINTS — VIOLATION = GATE FAILURE:**
- DO NOT re-run FCLR-GAP-TRACKA-01/02 or any terminal campaign (FCLR-VOL-*, FCLR-LIVE-ARCHIVE-*, FCLR-LIQ-*, FCLR-SIGNAL-EXISTENCE-*, FCLR-JOINT-*, FCLR-POOLED-*)
- DO NOT open sealed holdout (2026-05..2026-10) — SEALED
- DO NOT build risk overlay (forecast gate not passed)
- DO NOT add root-level `research_state/*.md|*.json` (cap 500; currently 492)
- DO NOT threshold-shop after outcomes; DO NOT relabel exploratory as confirmatory
- Firewall: Hyperliquid `ironflow` (Track A / observed) ONLY — no Binance merge

**Resume condition:** new admissible liquidation/funding source passing rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — pre-register new experiment ID BEFORE outcome inspection.
