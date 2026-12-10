# FCLR-NEXT-SOURCE-DISCOVERY-02 probe (2026-12-10T12:59:58Z)

Bounded unauthenticated probes; no credentials; no outcome data read.

## binance_vision_funding_listing_btcusdt
- GET https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/fundingRate/BTCUSDT/
- status: 200  error: None
- content-type: application/xml  length: None  etag: None
- sampled bytes: 49671  sha256: 5695f5e3cbebec54d90670daf44ebee32efd70dd56c4b4fab33d13d9385e9be9
- preview: `<?xml version="1.0" encoding="UTF-8"?>
<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/"><Name>data.binance.vision</Name><Prefix>data/futures/um/monthly/fundingRate/BTCUSDT/</Prefix><Marker></Marker><MaxKeys>1000</MaxKeys><Delimiter>/</Delimiter><IsTruncated>false</IsTruncated><Conte`

## binance_vision_funding_202401_sample
- HEAD https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-2024-01.zip
- status: 200  error: None
- content-type: binary/octet-stream  length: 696  etag: "282e0cccda862a3465a629f6b2c0b40b"
- sampled bytes: 0  sha256: None
- preview: ``

## binance_vision_liquidation_snapshot_listing
- GET https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/liquidationSnapshot/BTCUSDT/
- status: 200  error: None
- content-type: application/xml  length: None  etag: None
- sampled bytes: 321  sha256: baa4cfb5943750b2176537b481b010a6162c7e340d76b9b79103559f63a88811
- preview: `<?xml version="1.0" encoding="UTF-8"?>
<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/"><Name>data.binance.vision</Name><Prefix>data/futures/um/monthly/liquidationSnapshot/BTCUSDT/</Prefix><Marker></Marker><MaxKeys>1000</MaxKeys><Delimiter>/</Delimiter><IsTruncated>false</IsTruncate`

## bybit_v5_funding_history_public
- GET https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=5
- status: 403  error: HTTPError 403 Forbidden
- content-type: None  length: None  etag: None
- sampled bytes: 96  sha256: None
- preview: `{
    error:The Amazon CloudFront distribution is configured to block access from your country
}`

## okx_public_funding_rate
- GET https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP
- status: 200  error: None
- content-type: application/json;charset=UTF-8  length: 524  etag: None
- sampled bytes: 524  sha256: 349f81553fbfa916cef448317b040c2fc0236132b1aaa681fe7a79d54c0b4fbc
- preview: `{"code":"0","data":[{"formulaType":"withRate","fundingRate":"0.0000190136136947","fundingTime":"1796918400000","impactValue":"20000.0000000000000000","instId":"BTC-USDT-SWAP","instType":"SWAP","interestRate":"0.0001000000000000","maxFundingRate":"0.00375","method":"current_period","minFundingRate":"`

## hyperliquid_info_meta_post
- POST https://api.hyperliquid.xyz/info
- status: 415  error: HTTPError 415 Unsupported Media Type
- content-type: None  length: None  etag: None
- sampled bytes: 54  sha256: None
- preview: `Expected request with `Content-Type: application/json``

## huggingface_datasets_search_liquidation
- GET https://huggingface.co/api/datasets?search=liquidation&limit=20
- status: 200  error: None
- content-type: application/json; charset=utf-8  length: 20139  etag: W/"4eab-CFF1jPqgfBNZu+rKgaCNbhBp2AE"
- sampled bytes: 20139  sha256: dc932b67273f7fe8f62ab584918b8524e7f0707a70d61dd8ad492a43605ec889
- preview: `[{"_id":"66b7b89ccd315359c8dbc8ab","id":"Gopher-Lab/bankless_Hasu__Hart_on_Oval__The_Recapturing_of_Billions_in_DeFi_Liquidations","author":"Gopher-Lab","disabled":false,"gated":false,"lastModified":"2024-08-12T15:58:53.000Z","likes":0,"trendingScore":0,"private":false,"sha":"2656f5375b5e59bca580c77`

## zenodo_records_search_liquidation
- GET https://zenodo.org/api/records?q=liquidation%20perpetual%20futures&size=5
- status: 200  error: None
- content-type: application/json  length: 41603  etag: None
- sampled bytes: 41603  sha256: f349202e50bb9d87b23ce5b76d2a4326fcfcb81c54a02f7bf685c59516237e94
- preview: `{"hits": {"hits": [{"created": "2025-11-13T10:16:48.468363+00:00", "modified": "2025-11-13T10:16:49.077815+00:00", "id": 17598841, "conceptrecid": "17598840", "doi": "10.5281/zenodo.17598841", "conceptdoi": "10.5281/zenodo.17598840", "doi_url": "https://doi.org/10.5281/zenodo.17598841", "metadata": `
