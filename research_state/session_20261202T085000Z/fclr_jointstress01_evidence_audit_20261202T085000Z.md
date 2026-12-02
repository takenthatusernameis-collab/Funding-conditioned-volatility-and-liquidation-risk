# Evidence Audit — FCLR-JOINT-STRESS-REGIME-01 joint vol∧liq stress-regime transition

**Campaign:** FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z
**Session UTC:** 20261202T085000Z
**Session ID:** session_20261202T085000Z
**Audit pass:** true
**Generated UTC:** 2026-12-02T09:02:01Z

## Audit scope

panel hash -> joint stress-regime target construction -> train-only tercile thresholds -> 3-block walk-forward splits -> logistic regression B1/C2 -> Brier/log-loss metrics -> block-bootstrap CI -> Holm correction -> verdict.

## Lineage (8 steps, all PASS)

**Step 0 — source registry freeze.**
Artifact: fclr_jointstress01_source_registry_20261202T085000Z.json
Asserted: panel sha256 == d1f948e7f30d833e0ca84b095fda7adf5b88cf92f7f68af23a4c033724200580 (matches source registry). Status: PASS.

**Step 1 — outcome-blind prereg freeze.**
Artifact: fclr_jointstress01_prereg_20261202T085000Z.{json,md}
Asserted: outcome_data_inspected_before_freeze == false; frozen_before_outcomes == true. Status: PASS.

**Step 2 — joint target construction.**
Target: S_t = 1 iff RV_{t+24} > train_70th AND LIQ_{t+1} > train_70th (binary, 24h vol horizon ∧ 1h liq horizon).
Asserted: causal — targets use hours t+1..t+24 and t+1 only; thresholds computed from train panel only. Status: PASS.

**Step 3 — walk-forward splits.**
Design: 3 non-overlapping 30-day chronological test blocks, 48h purge/embargo, fixed train (2025-05 .. 2025-08).
- Block 1: train_cut 2025-08-31T23:00:00Z, test 2025-09-01 .. 2025-09-30, n=125,461
- Block 2: train_cut 2025-08-31T23:00:00Z, test 2025-10-01 .. 2025-10-31, n=134,650
- Block 3: train_cut 2025-08-31T23:00:00Z, test 2025-11-01 .. 2025-11-30, n=131,975
Asserted: no overlapping forward targets across purge; train-only standardization per block. Status: PASS.

**Step 4 — heavy evaluation.**
Artifact: fclr_jointstress01_eval_20261202T085000Z.{py,json,md}
Models: B1 (lagged RV only: rv_lag1, rv_lag24) vs C2 (lagged RV + signed funding + |funding| + premium + EMA dist + OI change + lagged liq), logistic regression via numpy IRLS.
Primary metric: out-of-sample Brier score on S_t.
Aggregate: Brier B1=0.0121317, C2=0.0123685, diff=+0.0002368, relative Brier reduction=-1.95%.
Verdict: NOT_SUPPORTED (materiality floor 2% not met; CI excludes 0 but floor not met). Status: PASS.

**Step 5 — independent recompute.**
Artifact: fclr_jointstress01_recompute_20261202T085000Z.{py,json}
Method: distinct code path (scipy.optimize L-BFGS-B logistic vs IRLS; named-agg groupby features vs merge_asof; numpy percentile thresholds vs pandas quantile).
all_checks_match=true.
Reproduced: Brier diff=0.0002368, rel=-1.95%, verdict=NOT_SUPPORTED, n=392,086 — within tolerance of eval headline. Status: PASS.

**Step 6 — multiplicity and materiality.**
Correction: Holm FWER over 3 blocks (adjusted p per block).
Floor: relative Brier reduction >= 2% (frozen before outcomes, never relaxed).
Result: floor not met (-1.95%); verdict NOT_SUPPORTED. Status: PASS.

**Step 7 — evidence audit alias and trigger check.**
Artifact: evidence_audit_20261202T085000Z.json (gate-critical alias) + trigger_check_20261202T085000Z.json (non-empty).
Asserted: non-empty trigger check; alias matches audit content. Status: PASS.

## Artifacts emitted (13, all non-empty, no zero-byte placeholders)

fclr_jointstress01_source_registry_20261202T085000Z.json
fclr_jointstress01_source_registry_20261202T085000Z.md
fclr_jointstress01_prereg_20261202T085000Z.json
fclr_jointstress01_prereg_20261202T085000Z.md
fclr_jointstress01_eval_20261202T085000Z.py
fclr_jointstress01_eval_20261202T085000Z.json
fclr_jointstress01_eval_20261202T085000Z.md
fclr_jointstress01_recompute_20261202T085000Z.py
fclr_jointstress01_recompute_20261202T085000Z.json
fclr_jointstress01_evidence_audit_20261202T085000Z.json
fclr_jointstress01_evidence_audit_20261202T085000Z.md
evidence_audit_20261202T085000Z.json
trigger_check_20261202T085000Z.json

## Governance

- Gate-required prefix: fclr_jointstress01_.
- Root file cap: no new root research_state/*.md|*.json files added (all artifacts under session_20261202T085000Z/).
- No network, no downloads. Sealed holdout 2026-05..2026-10 not opened.
- This is the first joint vol∧liq stress-regime estimand tested confirmatory at broad scale (342 coins, 12 months).

## Verdict summary

NOT_SUPPORTED — the joint funding-conditioned volatility∧liquidation stress-regime transition is NOT forecastable beyond an RV-only baseline at the 2% relative Brier floor (relative reduction -1.95%; materiality floor not met). A null is a valid, publishable negative result.
