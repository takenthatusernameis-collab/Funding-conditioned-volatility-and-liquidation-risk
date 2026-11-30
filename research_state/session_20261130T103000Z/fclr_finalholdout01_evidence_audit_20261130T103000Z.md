# FCLR-FINAL-HOLDOUT-01 Evidence Audit

**Experiment:** FCLR-FINAL-HOLDOUT-01
**Campaign:** FCLR-FINAL-HOLDOUT-01-20261130T103000Z
**Session:** session_20261130T103000Z (UTC 20261130T103000Z)
**Phase:** EVIDENCE_AUDIT

## Audit result

**audit_pass: true**  **verdict: NOT_SUPPORTED**  **unresolved_blockers: []**

eval and independent recompute agree: all_checks_match=true. Final-holdout funding-conditioned RV forecast at next-24h returns NOT_SUPPORTED: the funding-conditioned candidate does not clear the frozen 2% relative QLIKE materiality floor (0.0% < 2.0%). Null preserved honestly.

## Data integrity

- sha256 sidecars asserted: 18/18 ok, 0 bad (3 datasets x 6 sealed-holdout months)
- Panel sha256: `1ddac7063598e3791179f787b70bf73db466a49a656b1ad2149677bd5d0de4b8`
- Caches read-only, not mutated; no network access; sealed holdout opened exactly once

## Results

| Target | Baseline QLIKE | Candidate QLIKE | Rel QLIKE % | Materiality | Verdict |
|--------|----------------|-----------------|-------------|-------------|---------|
| next_24h_rv | -5.00166 | -5.00524 | 0.00% | False | NOT_SUPPORTED |

- n_forecasts: 917290
- n_instruments: 357
- n_test_blocks: 6
- materiality floor: 2% relative QLIKE reduction (frozen, never relaxed)

## Recompute agreement

Independent stdlib recompute (pandas groupby rolling + pure-numpy OLS with coin FE, different code path): all_checks_match=true, verdict_recompute=NOT_SUPPORTED, materiality_met_recompute=false. Conclusion agrees with canonical eval.

## Honest caveats

- The 2% relative QLIKE materiality floor was NOT met (0.0% relative improvement). NOT_SUPPORTED is a valid, publishable negative result.
- No risk overlay is built or implied.
- No threshold shopping; no floor relaxation after outcomes; symmetric verdict rule.
- Sealed 2026-05..2026-10 holdout opened exactly once; dev panel used for coefficient fitting only.

## Artifact hashes

Recorded in `fclr_finalholdout01_evidence_audit_20261130T103000Z.json`.

**No outcome summaries inspected before freeze.** No fabrication; no zero-fill.
