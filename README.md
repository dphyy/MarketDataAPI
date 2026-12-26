# Market Data API

A financial market data API for managing equity information,
ingesting historical stock prices and performing quantitative
financial analysis.

**Status:** In Progress

## Tech Stack

- **Backend:** Python, FastAPI, Pydantic
- **Database:** PostgreSQL, Psycopg 3
- **Development:** uv, Ruff, MyPy, Git

## Features

### REST API
- [x] Stock CRUD operations
- [x] Filtering by sector and exchange
- [x] Request validation and error handling
- [x] Interactive API documentation with Swagger UI
- [ ] PostgreSQL-backed API endpoints
- [ ] Historical price retrieval with date range filtering

### Database & Data Engineering
- [x] Relational database design with referential integrity
- [x] Composite primary keys for time-series observations
- [x] OHLC price validation and data integrity constraints
- [x] Transactional data ingestion and duplicate prevention
- [x] Conditional UPSERTs with change detection and timestamp tracking
- [x] Parameterised SQL queries using Psycopg
- [x] Historical price retrieval through Python
- [ ] Automated market data ingestion
- [ ] Missing data handling and quality checks
- [ ] Database connection pooling
- [ ] Query optimisation and performance benchmarking

### Financial Analytics
- [ ] Daily and logarithmic returns
- [ ] Cumulative returns
- [ ] Rolling and annualised volatility
- [ ] Maximum drawdown
- [ ] Cross-asset correlation analysis
- [ ] Stock performance comparison

### Testing & Deployment
- [ ] Automated testing with pytest
- [ ] Docker containerisation
- [ ] CI/CD with GitHub Actions
- [ ] Cloud deployment

## Database Design

```mermaid
erDiagram
    direction LR
    exchanges ||--o{ stocks : lists
    stocks ||--o{ stock_prices : has

    exchanges {
        INTEGER id PK
        VARCHAR exchange_code UK
        VARCHAR exchange_name UK
        VARCHAR country
    }

    stocks {
        INTEGER id PK
        VARCHAR ticker UK
        VARCHAR company_name
        VARCHAR sector
        INTEGER exchange_id FK
        TIMESTAMPTZ created_at
    }

    stock_prices {
        INTEGER stock_id PK, FK
        DATE trading_date PK
        NUMERIC open_price
        NUMERIC high_price
        NUMERIC low_price
        NUMERIC close_price
        NUMERIC adjusted_close
        BIGINT volume
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
```

- **exchanges** — Exchange identifiers and market information.
- **stocks** — Equity identifiers, company details and sectors.
- **stock_prices** — Daily OHLCV data and adjusted closing prices.

A composite primary key on `(stock_id, trading_date)` ensures
unique daily observations and supports efficient time-series queries.

## Getting Started

```bash
uv sync
uv run fastapi dev
```

Interactive API documentation is available at
[localhost:8000/docs](http://127.0.0.1:8000/docs).

The API currently uses in-memory storage. PostgreSQL integration
is in progress. The repository includes illustrative market data
for development and testing.
