# Evidence Audit — FCLR-LIQ-CONTAGION-001 forecast-skill (cross-coin liquidation contagion)

**Campaign:** FCLR-LIQ-CONTAGION-001-20261201T022133Z
**Session UTC:** 20261201T141300Z
**Session ID:** session_20261201T141300Z
**Audit pass:** true
**Generated UTC:** 2026-12-01T14:19:32Z

## Audit scope

panel hash -> coin-hour features -> cross-coin network features -> 3-block walk-forward splits -> logistic regression -> Brier/log-loss/AUC metrics -> block-bootstrap CI -> Holm correction -> verdict.

## Lineage (8 steps, all PASS)

**Step 0 — source registry freeze.**
Artifact: fclr_liq_contagion01_source_registry_20261201T141300Z.json
Asserted: panel sha256 == 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14 (matches build report fclr_liq_combined_panel_build_report_20261115T181405Z.json). Status: PASS.

**Step 1 — outcome-blind prereg freeze.**
Artifact: fclr_liq_contagion01_prereg_20261201T141300Z.{json,md}
Asserted: outcome_data_inspected_before_freeze == false; frozen_before_outcomes == true. Status: PASS.

**Step 2 — coin-hour feature build.**
Input: research_state/fclr_liq_combined_panel_20261115T181405Z.parquet (1,740,415 events, 15 coins, 210 ordered coin pairs).
Transform: side normalization A->long/B->short (185,273 legacy rows retained, never dropped); hourly aggregation; 0-fill observed-zero liquidation intensity; snapshot features last-value per coin-hour; cross-coin network features exclude target coin.
Output rows: 211,740 coin-hour rows. Status: PASS.

**Step 3 — target construction.**
Target: next_hour_has_liq (binary, horizon 1h, prevalence ~19.7%).
Asserted: causal — target uses hour t+1 only; no same-bar or future leakage. Status: PASS.

**Step 4 — walk-forward splits.**
Design: 3 non-overlapping 30-day chronological test blocks, 168h purge/embargo, expanding train.
- Block 1: train_cut 2026-01-10T21:00Z, test 2026-01-17T21:00Z .. 2026-02-16T21:00Z, n=2,439
- Block 2: train_cut 2026-02-16T21:00Z, test 2026-02-23T21:00Z .. 2026-03-25T21:00Z, n=2,029
- Block 3: train_cut 2026-03-25T21:00Z, test 2026-04-01T21:00Z .. 2026-05-01T21:00Z, n=1,324
Asserted: no overlapping forward targets across purge; train-only standardization per block. Status: PASS.

**Step 5 — heavy evaluation.**
Artifact: fclr_liq_contagion01_eval_20261201T141300Z.{py,json,md}
Models: B1 (own history: rv24h/rv168h/fundingRate/ema_dist) vs C2 (+ cross-coin network features), logistic regression via numpy IRLS.
Primary metric: Brier score.
Aggregate: Brier B1=0.249195, C2=0.249973, diff=+0.000779, relative Brier reduction=-0.31%.
Verdict: NOT_SUPPORTED (materiality floor 2% not met; bootstrap CI includes 0; Holm not significant). Status: PASS.

**Step 6 — independent recompute.**
Artifact: fclr_liq_contagion01_recompute_20261201T141300Z.{py,json}
Method: distinct code path (named-agg features vs eval groupby; SGD logistic vs IRLS; circular block bootstrap vs day-block searchsorted).
all_checks_match=true.
Reproduced: Brier diff=0.000781, rel=-0.313%, verdict=NOT_SUPPORTED, n_forecasts=5,792 — within tolerance of eval headline. Status: PASS.

**Step 7 — multiplicity and materiality.**
Correction: Holm FWER over 3 blocks (adjusted p: [0.15, 0.50, 0.15]).
Floor: relative Brier reduction >= 2% (frozen before outcomes, never relaxed).
Result: floor not met (-0.31%); no block significant. Status: PASS.

**Step 8 — evidence audit alias and trigger check.**
Artifact: evidence_audit_20261201T141300Z.json (gate-critical alias) + trigger_check_20261201T141300Z.json (non-empty).
Asserted: non-empty trigger check; alias matches audit content. Status: PASS.

## Artifacts emitted (12, all non-empty, no zero-byte placeholders)

fclr_liq_contagion01_source_registry_20261201T141300Z.json
fclr_liq_contagion01_prereg_20261201T141300Z.json
fclr_liq_contagion01_prereg_20261201T141300Z.md
fclr_liq_contagion01_eval_20261201T141300Z.py
fclr_liq_contagion01_eval_20261201T141300Z.json
fclr_liq_contagion01_eval_20261201T141300Z.md
fclr_liq_contagion01_recompute_20261201T141300Z.py
fclr_liq_contagion01_recompute_20261201T141300Z.json
fclr_liq_contagion01_evidence_audit_20261201T141300Z.json
fclr_liq_contagion01_evidence_audit_20261201T141300Z.md
evidence_audit_20261201T141300Z.json
trigger_check_20261201T141300Z.json

## Governance

- Gate-required prefix: fclr_liq_contagion01_ (underscore between liq and contagion).
- Root file cap: no new root research_state/*.md|*.json files added (all artifacts under session_20261201T141300Z/).
- No network, no downloads. Sealed holdout not read.
- Network-STRUCTURE studies (FCLR-LIQ-CONTAGION-001/002 @ 20261121) are DONE and NOT re-run; this is the distinct forecast-SKILL estimand.

## Verdict summary

NOT_SUPPORTED — cross-coin liquidation network features do NOT forecast next-hour liquidation occurrence beyond a target coin's own history (relative Brier reduction -0.31% < 2% floor; bootstrap CI includes 0; Holm not significant). A null is a valid, publishable negative result.
