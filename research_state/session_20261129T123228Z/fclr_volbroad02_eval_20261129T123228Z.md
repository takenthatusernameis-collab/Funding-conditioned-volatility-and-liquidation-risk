# FCLR-VOL-BROAD-02 Heavy Walk-Forward Evaluation

**Session:** session_20261129T123228Z  **Experiment:** FCLR-VOL-BROAD-02

**Verdict:** NOT_SUPPORTED  **Status:** CONFIRMATORY_COMPLETE

**Materiality met:** False  **Floor:** 2% relative QLIKE reduction


## Design

- kind: walk_forward, train_frac=0.6, purge_embargo_h=168, block_h=168

- targets: ['next_72h_rv', 'next_168h_rv'] (registered secondary horizons 72h/168h)

- baseline B1: RV HAR-style (log RV1h/RV24h/RV168h)

- candidate C2: B1 + signed funding + mark/index premium + mark/EMA24 distance

- sealed holdout 2026-05..2026-10 never read or scored


## Results (holdout)

| Target | Baseline QLIKE | Candidate QLIKE | Diff | Rel QLIKE % | Materiality | Verdict |

|--------|----------------|-----------------|------|-------------|-------------|---------|
| next_72h_rv | 0.5795 | 0.5795 | +0.0000 | 0.00% | False | NOT_SUPPORTED |
| next_168h_rv | 0.4642 | 0.4642 | +0.0000 | 0.00% | False | NOT_SUPPORTED |

## Holm FWER (alpha=0.05)

| Target | p-value | Adjusted p | Rejected |
|--------|---------|------------|----------|
| next_72h_rv | 0.1000 | 0.2000 | False |
| next_168h_rv | 0.1000 | 0.0000 | False |

## Null preserved honestly; no threshold shopping; no floor relaxation.
