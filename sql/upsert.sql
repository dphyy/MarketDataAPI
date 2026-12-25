BEGIN;

WITH price_data (ticker, trading_date, open_price, high_price, low_price, close_price, adjusted_close, volume) AS (
VALUES
    ('AAPL', DATE '2025-01-02', 100, 110, 95, 107.50, 105, 1000000),
    ('AAPL', DATE '2025-01-03', 107, 115, 103, 112, 110, 1200000),
    ('AAPL', DATE '2025-01-07', 116, 121, 114, 119, 117, 980000)
)
INSERT INTO stock_prices (stock_id, trading_date, open_price, high_price, low_price, close_price, adjusted_close, volume)
SELECT s.id, pd.trading_date, pd.open_price, pd.high_price, pd.low_price, pd.close_price, pd.adjusted_close, pd.volume
FROM price_data pd
LEFT JOIN stocks s ON pd.ticker = s.ticker
ON CONFLICT (stock_id, trading_date) 
DO UPDATE SET
    open_price = EXCLUDED.open_price,
    high_price = EXCLUDED.high_price,
    low_price = EXCLUDED.low_price,
    close_price = EXCLUDED.close_price,
    adjusted_close = EXCLUDED.adjusted_close,
    volume = EXCLUDED.volume,
    updated_at = CURRENT_TIMESTAMP
WHERE 
    (stock_prices.open_price, stock_prices.high_price, stock_prices.low_price, stock_prices.close_price, stock_prices.adjusted_close, stock_prices.volume) 
IS DISTINCT FROM
    (EXCLUDED.open_price, EXCLUDED.high_price, EXCLUDED.low_price, EXCLUDED.close_price, EXCLUDED.adjusted_close, EXCLUDED.volume)
RETURNING *;

SELECT * FROM stock_prices;

COMMIT;