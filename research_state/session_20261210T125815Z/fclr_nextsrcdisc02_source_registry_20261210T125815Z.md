# Source registry — FCLR-NEXT-SOURCE-DISCOVERY-02 (2026-12-10T12:59:58Z)

- **binance_vision_funding_listing_btcusdt** — GET https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/fundingRate/BTCUSDT/ → HTTP 200 (ok)
- **binance_vision_funding_202401_sample** — HEAD https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-2024-01.zip → HTTP 200 (ok)
- **binance_vision_liquidation_snapshot_listing** — GET https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/liquidationSnapshot/BTCUSDT/ → HTTP 200 (ok)
- **bybit_v5_funding_history_public** — GET https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=5 → HTTP 403 (HTTPError 403 Forbidden)
- **okx_public_funding_rate** — GET https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP → HTTP 200 (ok)
- **hyperliquid_info_meta_post** — POST https://api.hyperliquid.xyz/info → HTTP 415 (HTTPError 415 Unsupported Media Type)
- **huggingface_datasets_search_liquidation** — GET https://huggingface.co/api/datasets?search=liquidation&limit=20 → HTTP 200 (ok)
- **zenodo_records_search_liquidation** — GET https://zenodo.org/api/records?q=liquidation%20perpetual%20futures&size=5 → HTTP 200 (ok)

Rubric: >=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK, unauthenticated, no requester-pays.