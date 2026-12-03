# FCLR-SIGNAL-EXISTENCE-02 — Source Registry

- Campaign: `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z`
- Session: `session_20261203T144501Z`
- Panel hash: `3bb778226c3d294cf39b8e94b9e93082559ee2fadd380cfd0e220b1470281cd9` (48 sha256 objects, all sidecars verified)
- Coverage: 2025-05-01 .. 2026-04-30 (development panel, read-only)
- Sealed holdout 2026-05..2026-10: **NOT OPENED**

| dataset | rows | key columns |
|---|---|---|
| candles_1h | 2,114,749 | market, coin, timestamp, close, market_class |
| funding | 2,206,029 | coin, timestamp, funding_rate, premium |
| open_interest | 1,886,331 | coin, timestamp, mark_price, oracle_price, open_interest_usd |
| liquidations | 1,584,308 | market, timestamp, notional_usd |
