# FCLR-PROGRAM-CLOSURE-SYNTHESIS Evidence Audit — session_20261129T181533Z

**Experiment:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01
**Campaign:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z
**Session:** session_20261129T181533Z (UTC 20261129T181533Z)
**Audit phase:** EVIDENCE_AUDIT
**Audit pass:** true
**Unresolved blockers:** none
**Generated:** 2026-11-29T18:15:33Z

## Scope (all read-only, frozen panels; sealed holdout never read)

- Source registry: `fclr_program_closure_source_registry_20261129T181533Z.{json,md}` — dual-family inventory, ironflow_bulk 72 parquet sha256-asserted (sha256_all_match:true, bad==0), Binance archive 20,694-entry hash registry referenced.
- Prereg: `fclr_program_closure_prereg_20261129T181533Z.{json,md}` — outcome-blind, frozen before outcomes (frozen_before_outcomes:true, outcome_data_inspected_before_freeze:false), design.kind meta_synthesis, source_families=2, total_confirmatory_experiments=16, multiplicity_method holm_familywise, materiality_floor 2%.
- Synthesis: `fclr_program_closure_synthesis_20261129T181533Z.{py,json,md}` — aggregate all 16 confirmatory experiments, Holm family-wise meta-analysis (all adjusted p=1.0, zero surviving claims), effect-size forest, per-estimand verdict table, frontier-exhaustion audit proving §16 criterion met, negative-results preservation; status CONFIRMATORY_COMPLETE, verdict NOT_SUPPORTED.
- Recompute: `fclr_program_closure_recompute_20261129T181533Z.{py,json}` — independent stdlib recompute; all_checks_match:true (16/16).
- Evidence audit alias: `evidence_audit_20261129T181533Z.json` — audit_pass:true, verdict NOT_SUPPORTED, matches evidence-audit verdict.
- Trigger: `trigger_check_20261129T181533Z.json` — external_trigger_required:false, trigger_source FROZEN_IRONFLOW_BULK_AND_BINANCE_ARCHIVE, fired:false.

## Result

| Scope | Value |
|-------|-------|
| verdict | NOT_SUPPORTED |
| program_status | COMPLETE |
| n_experiments | 16 |
| holm_family_size | 16 |
| all_holm_adjusted_p | 1.0 |

## Verdict preservation

Null preserved honestly; materiality floor (2% relative) never relaxed; NOT_SUPPORTED reported per the frozen symmetric rule across all 16 confirmatory estimands on both frozen source families.

## Track status

Half 1 (funding-conditioned volatility) CLOSED NOT_SUPPORTED on both source families; Half 2 (liquidation-risk) CLOSED NOT_SUPPORTED / STRUCTURALLY_BLOCKED on both source families; program frontier exhausted.

## Gate-critical alias

`evidence_audit_20261129T181533Z.json` — audit_pass:true, verdict NOT_SUPPORTED, matches the evidence audit verdict.

## Integrity

- All required files non-empty; no zero-byte placeholders.
- Root research_state/ md+json cap (500/500) respected — zero root-level writes; all artifacts under `research_state/session_20261129T181533Z/`.
- No network re-probe; no terminal campaign re-run; no risk overlay.

**Generated:** 2026-11-29T18:15:33Z
