# FCLR-FINAL-HOLDOUT-01 Confirmatory Evaluation

**Session:** session_20261129T212404Z (20261129T212404Z)
**Campaign:** FCLR-FINAL-HOLDOUT-01-20261129T201453Z
**Holdout opened:** true (ironflow_bulk 2026-05 .. 2026-10, opened exactly once)
**Verdict:** NOT_SUPPORTED

## Data

- Dev/train panel: 2025-05 .. 2026-04 (1608623 rows, train-only standardization + Duan smearing)
- Holdout test: 2026-05 .. 2026-10 (1017143 rows, 7-day purge/embargo at boundary)
- Common coins: 319

## Model Performance (Holdout)

| Model | QLIKE | MAE | RMSE | N |
|-------|-------|-----|------|---|
| B1 | 4.218107 | 0.462495 | 1.318829 | 1017137 |
| C1 | 4.214233 | 0.460693 | 1.313652 | 1017137 |
| C2 | 4.212158 | 0.459970 | 1.309716 | 1017137 |

## Paired Comparisons (QLIKE)

| Contrast | Role | Base QLIKE | Alt QLIKE | Diff | 95% CI | Rel Imp | p-value | Holm Rej |
|----------|------|------------|-----------|------|--------|---------|---------|----------|
| C2 vs B1 | primary | 4.218107 | 4.212158 | -0.005967 | [-0.006002,-0.005931] | 0.14% | 0.025 | False |
| C1 vs B1 | secondary | 4.218107 | 4.214233 | -0.003898 | [-0.003912,-0.003883] | 0.09% | 0.025 | False |
| C2 vs C1 | secondary | 4.214233 | 4.212158 | -0.002070 | [-0.002103,-0.002037] | 0.05% | 0.025 | False |

## Gate Criteria

- materiality_floor_rel: 0.02
- materiality_floor_pct: 2.0
- primary_rel_improvement_pct: 0.1414703329016337
- ci_supports_improvement: True
- holm_passes: False
- min_instruments: True
- verdict: NOT_SUPPORTED

**Final Verdict:** NOT_SUPPORTED
