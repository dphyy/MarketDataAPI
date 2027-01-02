import pytest
from fastapi.testclient import TestClient


def test_root(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to the Market Data API",
        "version": "1.0.0",
    }


def test_empty_stocks(client: TestClient) -> None:
    response = client.get("/stocks")

    assert response.status_code == 200
    assert response.json() == {}


def test_create_stock(client: TestClient, stock_data: dict[str, str]) -> None:
    response = client.post("/stocks", json=stock_data)

    assert response.status_code == 201
    assert response.json() == {
        "message": "Stock added successfully",
        "stock": stock_data,
    }

    # Verify that the stock is now in the stocks dictionary
    response = client.get(f"/stocks/{stock_data['ticker']}")
    assert response.status_code == 200
    assert response.json() == {
        "company_name": stock_data["company_name"],
        "sector": stock_data["sector"],
        "exchange": stock_data["exchange"],
    }


def test_duplicate_stock(client: TestClient, existing_stock: dict[str, str]) -> None:
    # Attempt to create the same stock again
    response = client.post("/stocks", json=existing_stock)

    assert response.status_code == 409
    assert response.json() == {"detail": "Stock symbol already exists"}


def test_get_existing_stock(client: TestClient, existing_stock: dict[str, str]) -> None:
    ticker = existing_stock["ticker"]

    response = client.get(f"/stocks/{ticker}")

    assert response.status_code == 200
    assert response.json() == {
        "company_name": existing_stock["company_name"],
        "sector": existing_stock["sector"],
        "exchange": existing_stock["exchange"],
    }


def test_get_missing_stock(client: TestClient) -> None:
    response = client.get("/stocks/FAKE")

    assert response.status_code == 404
    assert response.json() == {"detail": "Stock symbol not found"}


def test_update_stock(client: TestClient, existing_stock: dict[str, str]) -> None:

    updated_stock_data = {
        "company_name": "Apple Incorporated",
        "sector": "Consumer Electronics",
        "exchange": "NASDAQ",
    }
    response = client.put(
        f"/stocks/{existing_stock['ticker']}", json=updated_stock_data
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Stock updated successfully",
        "stock": {
            "ticker": f"{existing_stock['ticker']}",
            **updated_stock_data,
        },
    }

    # Verify that the stock has been updated
    response = client.get(f"/stocks/{existing_stock['ticker']}")
    assert response.status_code == 200
    assert response.json() == updated_stock_data


def test_delete_stock(client: TestClient, existing_stock: dict[str, str]) -> None:

    response = client.delete(f"/stocks/{existing_stock['ticker']}")

    assert response.status_code == 200
    assert response.json() == {"message": "Stock deleted successfully"}

    # Verify that the stock has been deleted
    response = client.get(f"/stocks/{existing_stock['ticker']}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Stock symbol not found"}


@pytest.mark.parametrize(
    "invalid_ticker, expected_error",
    [
        ("AAPL1", "string_pattern_mismatch"),
        ("A-B", "string_pattern_mismatch"),
        ("ABCDEFGHIJK", "string_too_long"),
        ("é", "string_pattern_mismatch"),
    ],
)
def test_invalid_ticker(
    client: TestClient, invalid_ticker: str, expected_error: str
) -> None:
    response = client.get(f"/stocks/{invalid_ticker}")

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == expected_error
    assert response.json()["detail"][0]["loc"] == ["path", "ticker"]


def test_invalid_exchange(client: TestClient, stock_data: dict[str, str]) -> None:
    stock_data["exchange"] = "INVALID_EXCHANGE"
    response = client.post("/stocks", json=stock_data)

    assert response.status_code == 422  # Unprocessable Entity
    assert response.json()["detail"][0]["loc"] == ["body", "exchange"]
