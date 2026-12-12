# Evidence Audit — FCLR-VOL-FWD-01-20261212T082446Z

- Generated: 2026-12-12T09:16:33Z | Session: session_20261212T085247Z
- Prereg sha256: `b6a420bea57ca514a6420a0f45e7a2621a8d693c5689a7dd26fe7c1c2491a0fd` frozen 2026-12-12T09:01:05Z before outcomes
- Eval script sha256: `499289d24b0b433e9ef8157183f4ff4f99b2e725b6ec9760e12522c6c6200307`; eval json sha256: `aedf33defcb6f8ddae8d53ee71cd31c801ac49b2e870149f192db8caecbb1c43`
- Backfill manifest json sha256: `0c3b506c6f735f08f6aef89ebaf95d9ce5585c774e2c9f4bbee90e118bf1004c` (1295/1295 verified, 0 failed)
- Frontier recompute json sha256: `951217e3123247dbaaa045c72ea727b0c3739606c42d915aafc911b8f7cd68e9` (panel+funding complete post-backfill)
- Primary C2 vs B1 @24h: rel=3.344% CI=[-0.0904311,0.043398] p=0.731 (alpha_1=0.025) n=3600
- Verdict: **NOT_SUPPORTED** (status FORWARD_LOOK_1_PILOT_COMPLETE)
- Independent recompute: 149 checks, all_checks_match=True, reproduces_eval=True

## Data-integrity incident (disclosed, quarantined)

- Pre-existing premiumIndexKlines cells 2026-11-01..07 (5 symbols, 35 cells) held price-level values instead of premium rates; the first eval run overflowed (QLIKE ~1e17) and is VOID, quarantined at quarantine_invalid_eval_pre_premium_repair/ (json sha256 b45fd2ce...).
- Corrupt cells quarantined with sha256 provenance and re-downloaded from Binance Vision at identical URLs; all 35 verified (24 rows, median |close| <= 0.05). Mark/index cells sanity-scanned clean (0 non-positive closes in panel).
- Prereg/design/estimator/thresholds unchanged; only corrupted input cells replaced by source truth. See fclr_volfwd_premium_repair_20261212T085247Z.json/.md.

Gate binder: FCLR-VOL-FWD-01 in scripts/check_handoff_heavywork_gate.py (time-boxed grandfather; successor-replaces-predecessor for the retired disjoint-block binder).
