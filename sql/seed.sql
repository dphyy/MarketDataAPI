BEGIN;

INSERT INTO exchanges (exchange_code, exchange_name, country)
VALUES
    ('NASDAQ', 'Nasdaq Stock Market', 'US'),
    ('NYSE', 'New York Stock Exchange', 'US')
ON CONFLICT (exchange_code) DO NOTHING;

WITH stock_data (ticker, company_name, sector, exchange_code) AS (
VALUES
    ('AAPL', 'Apple Inc.', 'Technology', 'NASDAQ'),
    ('MSFT', 'Microsoft Corporation', 'Technology', 'NASDAQ'),
    ('NVDA', 'NVIDIA Corporation', 'Technology', 'NASDAQ'),
    ('JPM', 'JPMorgan Chase & Co.', 'Financial Services', 'NYSE'),
    ('KO', 'The Coca-Cola Company', 'Consumer Defensive', 'NYSE')
)
INSERT INTO stocks (ticker, company_name, sector, exchange_id)
SELECT sd.ticker, sd.company_name, sd.sector, e.id
FROM stock_data sd
LEFT JOIN exchanges e ON sd.exchange_code = e.exchange_code
ON CONFLICT (ticker) DO NOTHING;

WITH price_data (ticker, trading_date, open_price, high_price, low_price, close_price, adjusted_close, volume) AS (
VALUES
    ('AAPL', DATE '2025-01-02', 100, 110, 95, 107, 105, 1000000),
    ('AAPL', DATE '2025-01-03', 107, 115, 103, 112, 110, 1200000),
    ('AAPL', DATE '2025-01-06', 112, 118, 108, 116, 114, 900000),
    ('MSFT', DATE '2025-01-02', 200, 210, 195, 205, 203, 800000),
    ('MSFT', DATE '2025-01-03', 205, 220, 201, 215, 213, 950000),
    ('MSFT', DATE '2025-01-06', 215, 225, 210, 218, 216, 750000)
)
INSERT INTO stock_prices (stock_id, trading_date, open_price, high_price, low_price, close_price, adjusted_close, volume)
SELECT s.id, pd.trading_date, pd.open_price, pd.high_price, pd.low_price, pd.close_price, pd.adjusted_close, pd.volume
FROM price_data pd
LEFT JOIN stocks s ON pd.ticker = s.ticker
ON CONFLICT (stock_id, trading_date) DO NOTHING;

COMMIT;