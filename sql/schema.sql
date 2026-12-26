CREATE TABLE exchanges(
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    exchange_code VARCHAR(10) NOT NULL UNIQUE,
    exchange_name VARCHAR(100) NOT NULL UNIQUE,
    country VARCHAR(5) NOT NULL
);

CREATE TABLE stocks (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL UNIQUE CHECK (ticker ~ '^[A-Z]+$'),
    company_name VARCHAR(100) NOT NULL CHECK (TRIM(company_name) <> ''),
    sector VARCHAR(50) NOT NULL CHECK (TRIM(sector) <> ''),
    exchange_id INTEGER NOT NULL REFERENCES exchanges(id) ON DELETE RESTRICT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE stock_prices (
    stock_id INTEGER NOT NULL,
    trading_date DATE NOT NULL,
    open_price NUMERIC(18, 6) NOT NULL CHECK (open_price > 0),
    high_price NUMERIC(18, 6) NOT NULL CHECK (high_price > 0),
    low_price NUMERIC(18, 6) NOT NULL CHECK (low_price > 0),
    close_price NUMERIC(18, 6) NOT NULL CHECK (close_price > 0),
    adjusted_close NUMERIC(18, 6) NOT NULL CHECK (adjusted_close > 0),
    volume BIGINT NOT NULL CHECK (volume >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (stock_id, trading_date),
    FOREIGN KEY (stock_id) REFERENCES stocks(id) ON DELETE RESTRICT,
    CONSTRAINT chk_high_price_range CHECK (high_price >= GREATEST(open_price, close_price)),
    CONSTRAINT chk_low_price_range CHECK (low_price <= LEAST(open_price, close_price))
);