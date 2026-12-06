# FCLR-GAP-TRACKA-03 Evidence Audit — fclr_gapt03_evidence_audit_20261205T094534Z

Campaign: **FCLR-GAP-TRACKA-03-20261203T150907Z** (rank-0, liquidation-risk half of repo name)
Session: `research_state/session_20261205T094534Z/`
Audit ID: `fclr_gapt03_evidence_audit_20261205T094534Z` (alias: `evidence_audit_20261205T094534Z`)
Generated: 2026-12-05T09:45:34Z

## Scope

Audit of the complete `fclr_gapt03_*` artifact set under `research_state/session_20261205T094534Z/`:
- source registry (json+md, per-month sha256 sidecars)
- pre-registration (json+md, outcome-blind, frozen before outcomes)
- evaluation (py+json+md, discrete-time hazard C2 vs B1)
- recompute (py+json, independent stdlib/numpy path)
- evidence audit (json+md, this document + alias)
- trigger check (json+py, non-empty)

## Sealed holdout

The sealed holdout **2026-05..2026-10** parquet files are physically present in
`research_state/data_cache/ironflow_bulk/*/` but were **never loaded, filtered,
or summarized** for any outcome. Only sha256 values appear in the source registry
inventory. Loading any 2026-05+ row is a sealed-holdout breach and would fail this
audit.

## Hard guards verified

- `max_loaded_month <= "2026-04"` asserted in both eval and recompute scripts
  before any target computation.
- All artifacts live under `research_state/session_20261205T094534Z/`; zero
  root-level `research_state/*.md|*.json` files added.
- Preregistration frozen before outcomes computed; no threshold-shopping.
- No network used; data frozen on disk.
- All artifacts verified non-empty (no zero-byte placeholders).

## Status

**PASS** — artifact set complete, heavy work executed, gate artifacts present.
