# FCLR-VOL-OI-01 Evidence Audit — session_20261201T020000Z

**Experiment:** FCLR-VOL-OI-01
**Campaign:** FCLR-VOL-OI-01-20261130T131500Z (active, machine-enforced voloi01 family)
**Session:** session_20261201T020000Z (UTC 20261201T020000Z, post-start)
**Audit phase:** EVIDENCE_AUDIT
**Audit pass:** true
**Unresolved blockers:** none

## Scope (all read-only, frozen ironflow_bulk panel; sealed 2026-05..2026-10 holdout never read)

- Source registry: `fclr_voloi01_source_registry_20261201T020000Z.{json,md}` — 48/48 sha256 ok, `sha256_all_match:true`, `sha256_verified_bad==0`, 48 files across `candles_1h`, `funding`, `open_interest`, `liquidations`.
- Prereg: `fclr_voloi01_prereg_20261201T020000Z.{json,md}` — outcome-blind, frozen before outcomes (`frozen_before_outcomes:true`, `outcome_data_inspected_before_freeze:false`), `design.kind` = walk_forward, `train_frac`=0.60, `purge_embargo_h`=168, `materiality_floor_rel_qlike`=0.02, `source_registry_sha256` bound to registry.
- Eval: `fclr_voloi01_eval_20261201T020000Z.{py,json,md}` — walk-forward OOS forecast of next-24h realized variance; baseline B1 (RV HAR log RV1h/RV24h/RV168h) vs candidate C2 (+signed funding + open_interest_usd + liquidation count/notional/imbalance per coin-hour); 3 test blocks, 396,808 forecasts; QLIKE with paired block-bootstrap 95% CI and Holm FWER; status CONFIRMATORY_COMPLETE; holdout never opened.
- Recompute: `fclr_voloi01_recompute_20261201T020000Z.{py,json}` — independent recompute; `all_checks_match:true` (8/8).

## Result

| Block | QLIKE baseline | QLIKE candidate | rel QLIKE | Materiality (2% floor) | Verdict |
|-------|----------------|-----------------|-----------|------------------------|---------|
| block_1 | -4.9397096849 | -4.9431939631 | 0.0% | NOT MET | NOT_SUPPORTED |
| block_2 | -4.6708529925 | -4.6711999899 | 0.0% | NOT MET | NOT_SUPPORTED |
| block_3 | -5.0708439473 | -5.0707819625 | 0.0% | NOT MET | NOT_SUPPORTED |
| aggregate | -4.8962415697 | -4.8974952535 | 0.0% | NOT MET | NOT_SUPPORTED |

Headline verdict: **NOT_SUPPORTED** — the funding/OI/liq candidate does not clear the frozen 2% relative QLIKE materiality floor on any block or the aggregate (0.0% < 2.0%). Null preserved honestly; no threshold shopping; no floor relaxation.

## Agreement

Eval and independent recompute agree: `all_checks_match=true` (8/8); identical null verdict (NOT_SUPPORTED) and materiality (not met).

## Gate-critical alias

`evidence_audit_20261201T020000Z.json` — `audit_pass:true`, `verdict: NOT_SUPPORTED`, matches the evidence audit verdict.

## Trigger

`trigger_check_20261201T020000Z.json` — `external_trigger_required:false`, `trigger_source: FROZEN_IRONFLOW_BULK`, `fired:false`. Heavy work required and complete; no external liquidation trigger awaited.

## Integrity

- All required files non-empty; no zero-byte placeholders.
- SHA-256 sidecars asserted: 48/48 ok.
- Root `research_state/` md+json cap (500/500) respected — zero root-level writes; all artifacts under `session_20261201T020000Z/`.
- No network re-probe; no terminal campaign re-run; no risk overlay.

**Generated:** 2026-12-01T02:00:00Z
