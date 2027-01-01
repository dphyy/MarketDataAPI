from datetime import date

import psycopg
import pytest
from psycopg.rows import DictRow

from database import _get_exchange_id, get_stock_by_ticker, get_stock_prices


def test_invalid_date_range() -> None:
    ticker = "AAPL"
    start_date = date(2025, 1, 7)
    end_date = date(2025, 1, 2)  # End date is before start date

    with pytest.raises(ValueError, match="Start date cannot be after end date"):
        get_stock_prices(ticker, start_date, end_date)


@pytest.mark.parametrize(
    "ticker, expected_company_name, expected_exchange",
    [
        ("AAPL", "Apple Inc.", "NASDAQ"),
        ("MSFT", "Microsoft Corporation", "NASDAQ"),
        ("NVDA", "NVIDIA Corporation", "NASDAQ"),
        ("JPM", "JPMorgan Chase & Co.", "NYSE"),
        ("KO", "The Coca-Cola Company", "NYSE"),
    ],
)
def test_get_existing_stock(
    ticker: str, expected_company_name: str, expected_exchange: str
) -> None:
    stock = get_stock_by_ticker(ticker)
    assert stock is not None
    assert isinstance(stock, dict)
    assert stock["ticker"] == ticker
    assert stock["company_name"] == expected_company_name
    assert stock["exchange"] == expected_exchange


def test_get_nonexistent_stock() -> None:
    ticker = "FAKE"

    stock = get_stock_by_ticker(ticker)
    assert stock is None


@pytest.mark.parametrize("ticker", ["aapl", "msft", "nvda", "jpm", "ko"])
def test_lowercase_ticker(ticker: str) -> None:
    lowercase_ticker, uppercase_ticker = ticker, ticker.upper()
    lowercase_result, uppercase_result = (
        get_stock_by_ticker(lowercase_ticker),
        get_stock_by_ticker(uppercase_ticker),
    )
    assert lowercase_result is not None
    assert lowercase_result == uppercase_result


@pytest.mark.parametrize(
    "ticker, start_date, end_date, expected_dates",
    [
        (
            "AAPL",
            date(2025, 1, 2),
            date(2025, 1, 6),
            [date(2025, 1, 2), date(2025, 1, 3), date(2025, 1, 6)],
        ),
        ("AAPL", date(2025, 1, 2), date(2025, 1, 2), [date(2025, 1, 2)]),
        (
            "AAPL",
            date(2025, 1, 3),
            date(2025, 1, 6),
            [date(2025, 1, 3), date(2025, 1, 6)],
        ),
        (
            "MSFT",
            date(2025, 1, 2),
            date(2025, 1, 6),
            [date(2025, 1, 2), date(2025, 1, 3), date(2025, 1, 6)],
        ),
        ("AAPL", date(2025, 1, 4), date(2025, 1, 5), []),
    ],
)
def test_stock_price_date_range(
    ticker: str, start_date: date, end_date: date, expected_dates: list[date]
) -> None:

    prices = get_stock_prices(ticker, start_date, end_date)
    trading_dates = [price["trading_date"] for price in prices]
    assert trading_dates == expected_dates


@pytest.mark.parametrize(
    "ticker, date, closing_price",
    [
        ("AAPL", date(2025, 1, 3), 112),
        ("AAPL", date(2025, 1, 6), 116),
        ("MSFT", date(2025, 1, 3), 215),
        ("MSFT", date(2025, 1, 6), 218),
    ],
)
def test_stock_price_values(ticker: str, date: date, closing_price: float) -> None:
    prices = get_stock_prices(ticker, date, date)
    assert len(prices) == 1
    assert prices[0]["close_price"] == closing_price


@pytest.mark.parametrize("exchange", ["nasdaq", "nyse"])
def test_get_exchange_id(db_cursor: psycopg.Cursor[DictRow], exchange: str) -> None:
    exchange_id = _get_exchange_id(db_cursor, exchange)
    exchange_id_upper = _get_exchange_id(db_cursor, exchange.upper())
    db_cursor.execute(
        """
        SELECT id FROM exchanges WHERE exchange_code = %s
        """,
        (exchange.upper(),),
    )
    db_result = db_cursor.fetchone()
    assert db_result is not None
    assert exchange_id_upper == db_result["id"]
    assert isinstance(exchange_id_upper, int)
    assert exchange_id == exchange_id_upper


@pytest.mark.parametrize("exchange", ["INVALID", "FAKE", "UNKNOWN"])
def test_get_exchange_id_invalid(
    db_cursor: psycopg.Cursor[DictRow], exchange: str
) -> None:
    with pytest.raises(
        ValueError, match=f"Exchange '{exchange.upper()}' does not exist"
    ):
        _get_exchange_id(db_cursor, exchange)
