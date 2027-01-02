from collections.abc import Iterator

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import DictRow

import main
from database import get_connection


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(main, "stocks", {})

    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def stock_data() -> dict[str, str]:
    return {
        "ticker": "AAPL",
        "company_name": "Apple Inc.",
        "sector": "Technology",
        "exchange": "NASDAQ",
    }


@pytest.fixture
def existing_stock(
    client: TestClient,
    stock_data: dict[str, str],
) -> dict[str, str]:
    response = client.post("/stocks", json=stock_data)
    assert response.status_code == 201
    return stock_data


@pytest.fixture
def db_cursor() -> Iterator[psycopg.Cursor[DictRow]]:
    with get_connection() as conn, conn.cursor() as cur:
        yield cur
