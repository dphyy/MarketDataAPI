from datetime import date

import psycopg
from dotenv import load_dotenv
from psycopg.errors import ForeignKeyViolation, UniqueViolation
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


def _get_exchange_id(cur: psycopg.Cursor[DictRow], exchange: str) -> int:
    exchange = exchange.upper()
    cur.execute(
        """
            SELECT id FROM exchanges WHERE exchange_code = %s
            """,
        (exchange,),
    )
    result = cur.fetchone()
    if result is None:
        raise ValueError(f"Exchange '{exchange}' does not exist")
    exchange_id = result["id"]
    if not isinstance(exchange_id, int):
        raise TypeError("Expected an integer exchange ID")
    return exchange_id


def create_stock(ticker: str, company_name: str, sector: str, exchange: str) -> DictRow:
    ticker = ticker.upper()
    try:
        with get_connection() as conn, conn.cursor() as cur:
            exchange_id = _get_exchange_id(cur, exchange)
            cur.execute(
                """
                    INSERT INTO stocks (ticker, company_name, sector, exchange_id)
                    VALUES (%s, %s, %s, %s)
                    RETURNING ticker, company_name, sector, (SELECT exchange_code FROM exchanges WHERE id = exchange_id) AS exchange
                    """,
                (ticker, company_name, sector, exchange_id),
            )
            result = cur.fetchone()
            if result is None:
                raise RuntimeError("Failed to retrieve inserted stock")
            return result
    except UniqueViolation as exc:
        raise ValueError(f"Stock with ticker '{ticker}' already exists") from exc


def update_stock(
    ticker: str, company_name: str, sector: str, exchange: str
) -> DictRow | None:
    ticker = ticker.upper()
    with get_connection() as conn, conn.cursor() as cur:
        exchange_id = _get_exchange_id(cur, exchange)
        cur.execute(
            """
                UPDATE stocks
                SET company_name = %s, sector = %s, exchange_id = %s
                WHERE ticker = %s
                RETURNING ticker, company_name, sector, (SELECT exchange_code FROM exchanges WHERE id = exchange_id) AS exchange
                """,
            (company_name, sector, exchange_id, ticker),
        )
        return cur.fetchone()


def delete_stock(ticker: str) -> bool:
    ticker = ticker.upper()
    try:
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                    DELETE FROM stocks WHERE ticker = %s
                    """,
                (ticker,),
            )
            return cur.rowcount > 0
    except ForeignKeyViolation as exc:
        # Handle the case where the stock cannot be deleted due to foreign key constraints
        raise ValueError(
            "Cannot delete stock because historical prices exist."
        ) from exc


if __name__ == "__main__":
    pass
