from datetime import date

import psycopg
from dotenv import load_dotenv
from psycopg.rows import DictRow, dict_row

load_dotenv()  # Load environment variables from .env file


def get_connection() -> psycopg.Connection[DictRow]:
    return psycopg.connect(row_factory=dict_row)


def get_all_stocks() -> list[DictRow]:
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
                SELECT
                    s.ticker,
                    s.company_name,
                    s.sector,
                    e.exchange_code AS exchange
                FROM stocks s
                JOIN exchanges e ON s.exchange_id = e.id
                ORDER BY s.ticker
                """
        )
        return cur.fetchall()


def get_stock_by_ticker(ticker: str) -> DictRow | None:
    ticker = ticker.upper()
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
                SELECT
                    s.ticker,
                    s.company_name,
                    s.sector,
                    e.exchange_code AS exchange
                FROM stocks s
                JOIN exchanges e ON s.exchange_id = e.id
                WHERE s.ticker = %s
                """,
            (ticker,),
        )
        return cur.fetchone()


def get_stock_prices(ticker: str, start_date: date, end_date: date) -> list[DictRow]:
    if start_date > end_date:
        raise ValueError("Start date cannot be after end date")
    ticker = ticker.upper()
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
                SELECT 
                    sp.trading_date, 
                    sp.open_price, 
                    sp.high_price, 
                    sp.low_price,
                    sp.close_price, 
                    sp.adjusted_close, 
                    sp.volume 
                FROM stock_prices sp 
                JOIN stocks s ON sp.stock_id = s.id 
                WHERE s.ticker = %s AND sp.trading_date BETWEEN %s AND %s 
                ORDER BY sp.trading_date
                """,
            (ticker, start_date, end_date),
        )
        return cur.fetchall()


if __name__ == "__main__":
    # print(get_all_stocks())
    # print(get_stock_by_ticker("AAPL"))
    # print(get_stock_prices("AAPL", date(2025, 1, 2), date(2025, 1, 7)))
    pass
