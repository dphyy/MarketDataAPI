from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict, AfterValidator, StringConstraints
from enum import StrEnum
from typing import Annotated


app = FastAPI()

stocks = {
    "AAPL": {
        "company_name": "Apple Inc.",
        "sector": "Technology",
        "exchange": "NASDAQ",
    },
    "MSFT": {
        "company_name": "Microsoft Corporation",
        "sector": "Technology",
        "exchange": "NASDAQ",
    },
    "NVDA": {
        "company_name": "NVIDIA Corporation",
        "sector": "Technology",
        "exchange": "NASDAQ",
    },
    "JPM": {
        "company_name": "JPMorgan Chase & Co.",
        "sector": "Financial Services",
        "exchange": "NYSE",
    },
    "KO": {
        "company_name": "The Coca-Cola Company",
        "sector": "Consumer Defensive",
        "exchange": "NYSE",
    },
}


def validate_ticker(value: str) -> str:
    if not value.isalpha():
        raise ValueError("Ticker symbol must be alphabetic")
    return value.upper()


Ticker = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=10),
    AfterValidator(validate_ticker),
]


def normalise_sector(value: str) -> str:
    return value.title()


Sector = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=50),
    AfterValidator(normalise_sector),
]


class Exchange(StrEnum):
    NASDAQ = "NASDAQ"
    NYSE = "NYSE"


class StockInfo(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )  # validate and strip whitespace from string fields
    company_name: str = Field(
        min_length=1, max_length=100, description="The name of the company"
    )
    sector: Sector
    exchange: Exchange


class Stock(StockInfo):
    ticker: Ticker


@app.get("/")
async def read_root():
    return {"message": "Welcome to the Market Data API", "version": "1.0.0"}


@app.get("/stocks")
async def get_stocks(sector: Sector | None = None, exchange: Exchange | None = None):
    if sector is None and exchange is None:
        return stocks
    filtered_stocks = {}
    for ticker, data in stocks.items():
        if sector is not None and data["sector"] != sector:
            continue
        if exchange is not None and data["exchange"] != exchange:
            continue
        filtered_stocks[ticker] = data
    return filtered_stocks


@app.get("/stocks/{ticker}")
async def get_stock(ticker: Ticker, include_ticker: bool = False):
    stock = stocks.get(ticker)
    if stock:
        if include_ticker:
            stock_with_ticker = {"ticker": ticker, **stock}
            return stock_with_ticker
        return stock
    raise HTTPException(status_code=404, detail="Stock symbol not found")


@app.post("/stocks", status_code=201)
async def add_stock(stock: Stock):
    ticker = stock.ticker
    if ticker in stocks:
        raise HTTPException(status_code=409, detail="Stock symbol already exists")
    stocks[ticker] = stock.model_dump(exclude={"ticker"})
    return {"message": "Stock added successfully", "stock": stocks[ticker]}


@app.put("/stocks/{ticker}")
async def update_stock(ticker: Ticker, stock: StockInfo):
    if ticker not in stocks:
        raise HTTPException(status_code=404, detail="Stock symbol not found")
    stocks[ticker] = stock.model_dump()
    return {"message": "Stock updated successfully", "stock": stocks[ticker]}


@app.delete("/stocks/{ticker}")
async def delete_stock(ticker: Ticker):
    if ticker not in stocks:
        raise HTTPException(status_code=404, detail="Stock symbol not found")
    del stocks[ticker]
    return {"message": "Stock deleted successfully"}
