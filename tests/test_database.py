from datetime import date

import pytest

from database import get_stock_by_ticker, get_stock_prices


def test_invalid_date_range() -> None:
    ticker = "AAPL"
    start_date = date(2025, 1, 7)
    end_date = date(2025, 1, 2)  # End date is before start date

    with pytest.raises(ValueError, match="Start date cannot be after end date"):
        get_stock_prices(ticker, start_date, end_date)


def test_get_existing_stock() -> None:
    ticker = "AAPL"

    stock = get_stock_by_ticker(ticker)
    assert stock is not None
    assert isinstance(stock, dict)
    assert stock["ticker"] == ticker
    assert stock["company_name"] == "Apple Inc."
    assert stock["exchange"] == "NASDAQ"


def test_get_nonexistent_stock() -> None:
    ticker = "FAKE"

    stock = get_stock_by_ticker(ticker)
    assert stock is None


def test_lowercase_ticker() -> None:
    ticker1, ticker2 = "aapl", "AAPL"
    ticker1_stock, ticker2_stock = (
        get_stock_by_ticker(ticker1),
        get_stock_by_ticker(ticker2),
    )
    assert ticker1_stock is not None
    assert ticker1_stock == ticker2_stock


def test_stock_price_date_range() -> None:
    ticker = "AAPL"
    start_date = date(2025, 1, 2)
    end_date = date(2025, 1, 6)
    expected_dates = [
        date(2025, 1, 2),
        date(2025, 1, 3),
        date(2025, 1, 6),
    ]

    prices = get_stock_prices(ticker, start_date, end_date)
    trading_dates = [price["trading_date"] for price in prices]
    assert trading_dates == expected_dates


def test_empty_price_range() -> None:
    ticker = "AAPL"
    start_date = date(2025, 1, 4)
    end_date = date(2025, 1, 5)

    prices = get_stock_prices(ticker, start_date, end_date)
    assert prices == []  # No trading days in this range
