# Viability decision — FCLR-NEXT-SOURCE-DISCOVERY-02 (2026-12-10T13:01:46Z)

Branch: **NO_SOURCE_PASSES_STRUCTURAL_BLOCKER** (0/8 pass rubric)

- **binance_vision_funding_listing_btcusdt** → NO-GO_FOR_LIQUIDATION_LABELS (`funding_only_archive`): fundingRate archive exists upstream (sampled months incl. ['2020-01']); funding history is a predictor input, not an observed-liquidation label source; does not satisfy NEW_OBSERVED_LIQUIDATION_SOURCE
- **binance_vision_funding_202401_sample** → NO-GO_FOR_LIQUIDATION_LABELS (`funding_zip_exists_upstream`): BTCUSDT-fundingRate-2024-01.zip HEAD 200 upstream: the local cache NO-FUNDING gap for 2024-01..03 is a local backfill gap, not source absence. Backfill alone does not create observed-liquidation labels and does not by itself create a >=3-block design; any use requires a new prereg + frontier recompute, never a silent reopen
- **binance_vision_liquidation_snapshot_listing** → NO-GO (`snapshot_listing_empty`): S3 listing returns zero Contents keys for liquidationSnapshot/BTCUSDT: no historical observed-liquidation dataset at this prefix
- **bybit_v5_funding_history_public** → NO-GO (`geo_blocked_403`): CloudFront 403 country block from this egress; also recent-window funding only, no historical liquidation census
- **okx_public_funding_rate** → NO-GO (`current_value_only`): Unauthenticated OKX returns current funding only; no historical liquidation depth, no completeness documentation
- **hyperliquid_info_meta_post** → NO-GO (`probe_content_type_415_and_live_only`): POST without JSON content-type returned 415 (probe artifact, recorded honestly); HL info endpoints are live-state queries, not a historical liquidation census beyond the already-exhausted ironflow_bulk panel
- **huggingface_datasets_search_liquidation** → NO-GO (`no_matching_dataset`): HF search surfaces text/paper datasets (e.g. Gopher-Lab DeFi-liquidations paper corpus), no >=5-symbol >=3-block observed perp liquidation panel with documented completeness
- **zenodo_records_search_liquidation** → NO-GO (`irrelevant_hits`): Zenodo hits are legal/commercial-liquidation records, not crypto perpetual liquidation panels

no confirmatory eval triggered (no admissible source); program remains closed on frozen data; reopen strictly requires a future NEW_OBSERVED_LIQUIDATION_SOURCE passing this rubric, re-probed with dated evidence