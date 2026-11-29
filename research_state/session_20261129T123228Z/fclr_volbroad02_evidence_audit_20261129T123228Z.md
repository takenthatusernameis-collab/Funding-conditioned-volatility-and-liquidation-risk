# FCLR-VOL-BROAD-02 Evidence Audit — session_20261129T123228Z

**Experiment:** FCLR-VOL-BROAD-02
**Campaign:** FCLR-VOL-BROAD-02-20261129T122557Z (active, machine-enforced volbroad02 family)
**Session:** session_20261129T123228Z (UTC 20261129T123228Z, post-start)
**Audit phase:** EVIDENCE_AUDIT
**Audit pass:** true
**Unresolved blockers:** none

## Scope (all read-only, frozen ironflow_bulk panel; sealed 2026-05..2026-10 holdout never read)

- Source registry: `fclr_volbroad02_source_registry_20261129T123228Z.{json,md}` — 54/54 sha256 ok, `sha256_all_match:true`, `sha256_verified_bad==0`, 54 files across `candles_1h`, `funding`, `open_interest`.
- Prereg: `fclr_volbroad02_prereg_20261129T123228Z.{json,md}` — outcome-blind, frozen before outcomes (`frozen_before_outcomes:true`, `outcome_data_inspected_before_freeze:false`), `design.kind` = walk_forward, `train_frac`=0.60, `purge_embargo_h`=168, `materiality_floor_rel_qlike`=0.02, `source_registry_sha256` bound to registry.
- Eval: `fclr_volbroad02_eval_20261129T123228Z.{py,json,md}` — walk-forward OOS forecast of next-72h and next-168h realized variance; baseline B1 (RV HAR log RV1h/RV24h/RV168h) vs candidate C2 (+signed funding + mark/index premium + mark/EMA24 distance); 14 test blocks, 416,647 forecasts; QLIKE/MSE with paired block-bootstrap 95% CI and Holm FWER across {next_72h_rv, next_168h_rv}; status CONFIRMATORY_COMPLETE; holdout_opened:true.
- Recompute: `fclr_volbroad02_recompute_20261129T123228Z.{py,json}` — independent stdlib recompute; `all_checks_match:true` (16/16).

## Result

| Horizon | QLIKE baseline | QLIKE candidate | rel QLIKE | Materiality (2% floor) | Verdict |
|---|---|---|---|---|---|
| next_72h_rv | 0.579471771889166 | 0.579471771889166 | 0.0% | NOT MET | NOT_SUPPORTED |
| next_168h_rv | 0.4642033055538399 | 0.4642033055538399 | 0.0% | NOT MET | NOT_SUPPORTED |

Headline verdict: **NOT_SUPPORTED** — the funding-conditioned candidate does not clear the frozen 2% relative QLIKE materiality floor on either registered secondary horizon (0.0% < 2.0%). Null preserved honestly; no threshold shopping; no floor relaxation.

## Agreement

Eval and independent recompute agree: `all_checks_match=true`; identical sign convention (baseline − candidate)/baseline; same verdict (NOT_SUPPORTED) and materiality (not met).

## Gate-critical alias

`evidence_audit_20261129T123228Z.json` — `audit_pass:true`, `verdict: NOT_SUPPORTED`, matches the evidence audit verdict.

## Trigger

`trigger_check_20261129T123228Z.json` — `external_trigger_required:false`, `trigger_source: FROZEN_IRONFLOW_BULK`, `fired:false`. Heavy work required and complete; no external liquidation trigger awaited.

## Integrity

- All required files non-empty; no zero-byte placeholders.
- SHA-256 sidecars asserted: 54/54 ok.
- Root `research_state/` md+json cap (500/500) respected — zero root-level writes; all artifacts under `session_20261129T123228Z/`.
- No network re-probe; no terminal campaign re-run; no risk overlay.

**Generated:** 2026-11-29T12:32:28Z
