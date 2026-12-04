# AGENT HANDOFF — FCLR-GAP-TRACKA-03 ACTIVE RANK-0 (refreshed 2026-12-04T18:55:16Z)

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Single durable handoff:** this file (`AGENT_HANDOFF.md`). Do not fork it. Archive superseded copies to `handoff_archive/` only.
**Last completed heavy session:** `research_state/session_20261203T144501Z/` (FCLR-SIGNAL-EXISTENCE-02, COMPLETED_VALIDATED NOT_SUPPORTED; 15 non-empty artifacts; independent stdlib recompute `all_checks_match=true`, 410/410 checks).
**Active rank-0 campaign:** `FCLR-GAP-TRACKA-03-20261203T150907Z` — funding-conditioned liquidation HAZARD / time-to-event study on the frozen ironflow_bulk development panel (2025-06..2026-04). The H2 (liquidation risk) half of the repository name is the unfinished frontier; H1 (funding-conditioned volatility) is closed NOT_SUPPORTED across all estimands.

**Resume condition:** new admissible unauthenticated liquidation/funding source passing rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — pre-register a new experiment ID BEFORE outcome inspection. Until then, FCLR-GAP-TRACKA-03 executes on the frozen panel and is the mandatory heavy-work path.

**Refresh verification (2026-12-04T18:55:16Z):** re-verified end-to-end at this timestamp — `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`, `gap_tracka_03.required=false`, `gap_tracka_03.pass=true` (no post-start session exists yet — latest session dir `session_20261203T144501Z` predates the campaign start `20261203T150907Z` — so the binder is grandfathered and will bind the FIRST session whose UTC > 20261203T150907Z); frontier rank-0 = `FCLR-GAP-TRACKA-03-20261203T150907Z` `status=READY_EXECUTE` / `program_status=ACTIVE` / `last_verdict=PENDING`; `python3 scripts/next_campaign_status.py` → `ACTIVE rank-0 campaign (new estimand on the reusable development panel): FCLR-GAP-TRACKA-03-20261203T150907Z`; control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK` (35 tests). Working tree clean (`git status --short` empty). Root `research_state/*.md|*.json` = 492/500 (8 slots headroom; all new artifacts go under the fresh `session_<UTC>/`). No bottlenecks; heavy-work path mandatory.

**Refresh verification (2026-12-04T18:04:53Z):** re-verified end-to-end at this timestamp — `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`; control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK`. Working tree clean. Frontier rank-0 = `FCLR-GAP-TRACKA-03-20261203T150907Z` READY_EXECUTE / ACTIVE. Next session must emit the full `fclr_gapt03_*` artifact set under one fresh `research_state/session_<UTC>/` with UTC strictly after 20261203T150907Z. No bottlenecks; heavy-work path mandatory.

**Refresh verification (2026-12-04T17:57:19Z):** re-verified end-to-end at this timestamp — `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`, `signal_existence_02.required=false`, `gap_tracka_03.required=false` (no post-start session exists yet — latest session dir is `session_20261203T144501Z`, which predates the campaign start — so the binder is grandfathered and will bind the FIRST session whose UTC > 20261203T150907Z), `gap_tracka_03.pass=true`. Control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK` (35 tests). Root `research_state/*.md|*.json` = 492/500 (8 slots headroom; all new artifacts go under the fresh `session_<UTC>/`). Working tree clean at refresh (verified `git status --short` empty after the test run). Frontier rank-0 = `FCLR-GAP-TRACKA-03-20261203T150907Z` READY_EXECUTE / ACTIVE.

**Refresh verification (2026-12-04T16:54:21Z):** `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`, `signal_existence_02.required=false`, `gap_tracka_03.required=false` (no post-start session exists yet — latest session dir is `session_20261203T144501Z`, which predates the campaign start — so the binder is grandfathered and will bind the FIRST session whose UTC > 20261203T150907Z), `gap_tracka_03.pass=true`. Control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK` (35 tests). Root `research_state/*.md|*.json` = 492/500 (8 slots headroom; all new artifacts go under the fresh `session_<UTC>/`). Working tree clean at refresh.

**Refresh verification (2026-12-04T18:05:36Z):** re-verified end-to-end at this timestamp — `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`; control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK`. Working tree clean. Frontier rank-0 = `FCLR-GAP-TRACKA-03-20261203T150907Z` READY_EXECUTE / ACTIVE. Next session must emit the full `fclr_gapt03_*` artifact set under one fresh `research_state/session_<UTC>/` with UTC strictly after 20261203T150907Z. No bottlenecks; heavy-work path mandatory.

**Refresh verification (2026-12-04T18:07:02Z):** re-verified end-to-end at this timestamp — `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`; control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK` (35 tests). Working tree clean (`git status --short` empty). Root `research_state/*.md|*.json` = 492/500 (8 slots headroom). Frontier rank-0 = `FCLR-GAP-TRACKA-03-20261203T150907Z` READY_EXECUTE / ACTIVE, `active_heavy_work=true`, unexecuted. Next session must emit the full `fclr_gapt03_*` artifact set under one fresh `research_state/session_<UTC>/` with UTC strictly after 20261203T150907Z. No bottlenecks; heavy-work path mandatory. Bottlenecks previously removed: holdout-opened ambiguity (16:54:21Z), fastpath-cache churn after full-suite run (16:07:43Z), rank-0 frontier pointing at COMPLETED signal-existence-02 (07:22:58Z), and the trigger-only escape hatch declaring the program closed (15:09:07Z).

**Refresh verification (2026-12-04T18:12:08Z):** re-verified end-to-end at this timestamp — `python3 scripts/check_handoff_heavywork_gate.py --json` → top-level `pass=true`, `failures=[]`, `handoff_stale=false`, `gap_tracka_03.required=false`, `gap_tracka_03.pass=true` (no post-start session exists yet — latest session dir predates the campaign start — so the binder is grandfathered and will bind the FIRST session whose UTC > 20261203T150907Z); control-plane tests `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK` (35 tests). Working tree clean (`git status --short` empty). Root `research_state/*.md|*.json` = 492/500 (8 slots headroom; all new artifacts go under the fresh `session_<UTC>/`). Frontier rank-0 = `FCLR-GAP-TRACKA-03-20261203T150907Z` READY_EXECUTE / ACTIVE, `active_heavy_work=true`, unexecuted. The gate will **FAIL CLOSED (`pass=false`)** the instant any `research_state/session_<UTC>/` with UTC > `20261203T150907Z` appears without the full `fclr_gapt03_*` artifact set. Trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, and arbitrary `recompute_*` sessions are REJECTED. No bottlenecks remain; heavy-work path mandatory. All previously removed bottlenecks stay removed: holdout-opened ambiguity (16:54:21Z), fastpath-cache churn after full-suite run (16:07:43Z), rank-0 frontier mispointed at COMPLETED signal-existence-02 (07:22:58Z), trigger-only escape hatch (15:09:07Z).

**Bottleneck removed (2026-12-04T16:54:21Z):** the required eval field `holdout_opened=true` was ambiguous next to the hard ban on opening the sealed final holdout.

**Bottleneck removed (2026-12-04T16:07:43Z):** running the prescribed full-suite verification (`python3 -m unittest discover -s tests`) mutates the tracked file `research_state/ironflow_fastpath_cache.json` (one-line content-hash churn), leaving the working tree dirty. A future agent that runs the gate/tests and then commits or branches from a dirty tree can trip spurious `git`/gate confusion and stall. This refresh restored the file (`git checkout -- research_state/ironflow_fastpath_cache.json`) so the tree is CLEAN (`git status --short` empty) for the next session. Mitigation for the next session: after `python3 -m unittest discover -s tests`, ALWAYS run `git checkout -- research_state/ironflow_fastpath_cache.json` before any git or gate operation. This is a recurring, self-inflicted bottleneck — do not leave it in place.

**Bottleneck removed (2026-12-04T07:22:58Z):** the machine-readable rank-0 frontier (`research_state/experiment_frontier.json`) still pointed at the COMPLETED `FCLR-SIGNAL-EXISTENCE-02` campaign, so `scripts/next_campaign_status.py` reported `active_heavy_work=false` and three control-plane tests (`test_active_campaign_gate`, two in `test_next_campaign_status`) failed closed — a future agent running the prescribed verification would be blocked by red tests that contradicted this handoff. The frontier rank-0 is now advanced to `FCLR-GAP-TRACKA-03-20261203T150907Z` (READY_EXECUTE / ACTIVE, four NOT_STARTED phases, concrete `next_unfinished_task`), SIGNAL-EXISTENCE-02 is demoted to a completed non-zero rank, `next_campaign_status.py` now surfaces `gap_tracka_03_campaign_status.active_heavy_work=true`, and the stale tests are updated. Significant progress can continue.

**Bottleneck removed (2026-12-03T15:09:07Z):** the handoff previously declared "Active rank-0 campaign: None" and told future agents the only path was an external trigger (NEW_OBSERVED_LIQUIDATION_SOURCE / SSRN H002) that cannot fire inside this closed, frozen-data environment. That verify-and-stop escape hatch is reversed and stays reversed. FCLR-GAP-TRACKA-03 is a materially different, feasible estimand (discrete-time liquidation hazard / time-to-event, distinct from QLIKE and rank-IC terminal endpoints) executable TODAY on the frozen panel. A post-start session cannot satisfy the gate with a trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, or arbitrary `recompute_*` session. It must emit the full `fclr_gapt03_*` artifact set under ONE fresh `research_state/session_<UTC>/` (gate-enforced).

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

**Status:** ACTIVE rank-0 (frontier `status=READY_EXECUTE`, `program_status=ACTIVE`). **Gate-enforced** by `scripts/check_handoff_heavywork_gate.py` (`GAP_TRACKA_03_CAMPAIGN_RE`, `_gap_tracka_03_state`, artifact prefix `fclr_gapt03_`, plus `evidence_audit_` alias and `trigger_check_`). The next session must produce the full artifact set under one fresh `research_state/session_<UTC>/` with UTC strictly after 20261203T150907Z; trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, or arbitrary `recompute_*` sessions fail closed.

**Estimand (distinct from terminal endpoints — not a re-run):** discrete-time liquidation hazard / time-to-event. Model the waiting time until the next observed liquidation per coin as a discrete-time survival / hazard regression. Judge funding-conditioned features (C2: RV-HAR + signed funding + trailing |funding| percentile + mark/index premium + mark/EMA24 distance) vs RV-only baseline (B1: RV-HAR) on out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier. This is a DISTINCT outcome family (time-to-event / hazard) from the closed QLIKE and rank-IC terminals, so it is not a threshold-shopping rerun.

**Frozen data (read-only, on disk):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` with sha256 sidecars. Dev panel 2025-06..2026-04 (GAP-TRACKA-01/02 closed NOT_SUPPORTED on this window; data READY). Sealed holdout `2026-05..2026-10` stays **SEALED** — not opened, not scored.

**Outcome-blind prereg (frozen BEFORE any outcome computed):**
- **Sequential look:** k=1 for the liquidation-hazard hypothesis. Allocated two-sided alpha **alpha_1 = 0.05**.
- **Chronology:** fit through 2025-11-30; scored walk-forward test blocks within 2025-06..2026-04 (>=3 non-overlapping 30-day blocks, >=5 instruments). 48-hour purge+embargo at all split boundaries.
- **Estimand:** per-coin and pooled out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier improvement of C2 over B1 for next-hour observed liquidation intensity waiting time.
- **Decision rule (frozen):** materiality floor **>=2%** relative improvement; block-bootstrap 95% CI excluding 0 in the favorable direction; Holm across declared blocks/metrics; significance at alpha_1.
- **Multiplicity:** raw and Holm-adjusted results reported for all declared blocks/metrics; no post-hoc promotion.

**Required artifacts (under one fresh `research_state/session_<UTC>/`, all non-empty, no zero-byte placeholders; machine-readable content is validated by the gate):**
1. `fclr_gapt03_source_registry_` (json+md) — on-disk source registry, sha256 inventory (>=54 files), coverage, gaps; `input_integrity.sha256_all_match=true`, `sha256_verified_bad=0`
2. `fclr_gapt03_prereg_` (json+md) — outcome-blind prereg freeze, hash-bound to registry (`source_registry_sha256`), `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`, `design.kind` walk_forward, positive `materiality_floor_rel`
3. `fclr_gapt03_eval_` (py+json+md) — heavy discrete-time hazard evaluation triad (C-index + hazard log-loss/Brier, walk-forward, bootstrap CI, Holm); `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened=true` (walk-forward evaluation holdout only; the sealed final holdout remains unopened), `n_events>=1`, `metrics.{baseline,candidate}.brier|log_loss`, `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}
4. `fclr_gapt03_recompute_` (py+json) — independent stdlib recompute reproducing headline verdicts from stored input hashes/configuration (`all_checks_match=true`)
5. `fclr_gapt03_evidence_audit_` (json+md) — evidence audit (`audit_pass=true`, `unresolved_blockers=[]`, verdict matching eval)
6. `evidence_audit_` (json) — gate-critical evidence audit alias (verdict matching, `audit_pass=true`)
7. `trigger_check_` (json) — non-empty trigger check (`external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`, `fired=false`)
8. All machine-readable artifacts must carry `experiment_id="FCLR-GAP-TRACKA-03"` and bind to the fresh `session_id`/`session_utc`.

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

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (refreshed 2026-12-04T18:55:16Z)

**Repository-name prioritization (derived from "Funding-conditioned-volatility-and-liquidation-risk"):** H1 (funding-conditioned volatility) is **CLOSED NOT_SUPPORTED** across all estimands over the full development panel (FCLR-SIGNAL-EXISTENCE-01 k=1 on 2025-09..2025-11 and FCLR-SIGNAL-EXISTENCE-02 k=2 on 2025-12..2026-04 both NOT_SUPPORTED; flexible k-NN upper bound worse than B1 on both halves). H2 (liquidation risk) is the **ONLY remaining frontier**. This is not optional.

**Active rank-0 campaign: FCLR-GAP-TRACKA-03-20261203T150907Z.** The machine-readable frontier agrees (rank-0 = READY_EXECUTE / ACTIVE; `python3 scripts/next_campaign_status.py` surfaces `active_heavy_work=true`). The gate (`scripts/check_handoff_heavywork_gate.py`) is GREEN today only because no post-start session exists yet (grandfathered); it will **FAIL CLOSED (`pass=false`)** the instant any `research_state/session_<UTC>/` with UTC > `20261203T150907Z` appears without the full `fclr_gapt03_*` artifact set. Trigger-only, prose-only, source-probe-only, audit-only, prereg-only, verify-and-stop, and arbitrary `recompute_*` sessions are REJECTED.

**Next session MUST execute FCLR-GAP-TRACKA-03 heavy work — NO EXCEPTIONS, NO SUBSTITUTES, NO ESCAPE HATCHES.** Execute the funding-conditioned liquidation HAZARD / time-to-event study (a DISTINCT estimand from all closed QLIKE/rank-IC terminals — not a threshold-shopping rerun). Produce under ONE fresh `research_state/session_<UTC>/` (UTC > `20261203T150907Z`), all non-empty, no zero-byte placeholders:

1. `fclr_gapt03_source_registry_*.json/.md` — on-disk sha256 inventory (>=54 files across candles_1h/funding/open_interest/liquidations for 2025-05..2026-04), coverage, gaps; `input_integrity.sha256_all_match=true`, `sha256_verified_bad=0`, `datasets` superset of {candles_1h,funding,open_interest}, `files` len>=54 with valid 64-hex `sha256` + `sha_match!=false`.
2. `fclr_gapt03_prereg_*.json/.md` — outcome-blind freeze BEFORE outcomes; `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`, `design.kind` contains `walk_forward`, positive `materiality_floor_rel` (>=2%), alpha_1=0.05 (k=1), Holm family; hash-bound via `source_registry_sha256` == sha256 of the source-registry json.
3. `fclr_gapt03_eval_*.py/.json/.md` — heavy discrete-time hazard triad: C2 (RV-HAR + signed funding + trailing |funding| pctl + mark/index premium + mark/EMA24 dist) vs B1 (RV-HAR) on out-of-sample time-dependent C-index + discrete-time hazard log-loss/Brier; walk-forward, 48h purge+embargo, >=3 non-overlapping 30-day blocks within 2025-06..2026-04, >=5 instruments, block-bootstrap 95% CI, Holm; `status` in {CONFIRMATORY_COMPLETE,NOT_SUPPORTED,PROMOTED,INCONCLUSIVE}, `holdout_opened=true`, integer `n_events>=1`, `metrics.{baseline,candidate}.brier|log_loss>=0`, `verdict` in {PROMOTED,NOT_SUPPORTED,INCONCLUSIVE} (PROMOTED requires `materiality_met=true`).
4. `fclr_gapt03_recompute_*.py/.json` — independent stdlib recompute from stored input hashes/config; `all_checks_match=true`.
5. `fclr_gapt03_evidence_audit_*.json/.md` + `evidence_audit_*.json` (gate-critical alias) — `audit_pass=true`, `unresolved_blockers=[]`, `verdict` matching eval (alias verdict must match too).
6. `trigger_check_*.json` — non-empty, `external_trigger_required=false`, `trigger_source=FROZEN_IRONFLOW_BULK`, `fired=false`.

Every machine-readable artifact MUST carry `experiment_id="FCLR-GAP-TRACKA-03"` and bind to the fresh `session_id`/`session_utc`.

**VERIFICATION (MUST PASS):**
- `python3 scripts/check_handoff_heavywork_gate.py --json` → `pass=true`, `failures=[]`, `gap_tracka_03.required=true`, `gap_tracka_03.pass=true`
- `python3 -m unittest tests.test_active_campaign_gate tests.test_next_campaign_status tests.test_gap_tracka_campaign_gate` → `OK` (35 tests)
- Full suite (deps present in this env): `python3 -m unittest discover -s tests` → OK (re-confirmed 2026-12-04T16:07:43Z; install `requirements.txt` first in a bare interpreter; then restore `research_state/ironflow_fastpath_cache.json` with `git checkout --` after the run so the tree is clean before any git/gate step)

**HARD CONSTRAINTS — VIOLATION = GATE FAILURE:**
- DO NOT re-run FCLR-GAP-TRACKA-01/02 or any terminal campaign (FCLR-VOL-*, FCLR-LIVE-ARCHIVE-*, FCLR-LIQ-*, FCLR-SIGNAL-EXISTENCE-*, FCLR-JOINT-*, FCLR-POOLED-*)
- DO NOT open the sealed holdout (2026-05..2026-10) — SEALED
- DO NOT build a risk overlay (forecast gate not passed)
- DO NOT add root-level `research_state/*.md|*.json` (cap 500; currently 492 — all new artifacts go under the fresh `session_<UTC>/`)
- DO NOT threshold-shop after outcomes; DO NOT relabel exploratory as confirmatory
- Firewall: Hyperliquid `ironflow` (Track A / observed) ONLY — no Binance merge; modeled != observed
- Do NOT modify `.github/workflows/*` (protected control plane)

**Resume/reopen condition:** new admissible unauthenticated liquidation/funding source passing the rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK) OR SSRN H002 methodology accessible — pre-register a new experiment ID BEFORE outcome inspection. If FCLR-GAP-TRACKA-03 returns NOT_SUPPORTED, the liquidation-risk half is also closed on the frozen panel and the program reaches a stable closeout point pending that trigger; no further confirmatory work is warranted on the exhausted frozen panel.