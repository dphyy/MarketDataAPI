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