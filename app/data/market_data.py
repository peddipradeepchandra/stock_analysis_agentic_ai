import yfinance as yf
from typing import Dict
from app.state import PriceData, OHLCV, FinancialStatements

def fetch_price_data(ticker: str, period="1y", interval="1d") -> PriceData:
    df = yf.download(ticker, period=period, interval=interval, progress=False)

    if df.empty:
        raise ValueError(f"No price data for {ticker}")

    # 🔥 CRITICAL: Flatten MultiIndex columns
    if isinstance(df.columns, type(df.columns)) and hasattr(df.columns, "levels"):
        df.columns = [col[0] for col in df.columns]

    # Index is DatetimeIndex named "Date"
    df = df.reset_index()

    ohlcv = [
        OHLCV(
            date=row["Date"],
            open=float(row["Open"]),
            high=float(row["High"]),
            low=float(row["Low"]),
            close=float(row["Close"]),
            volume=float(row["Volume"]),
        )
        for _, row in df.iterrows()
    ]

    return PriceData(ohlcv=ohlcv)


def fetch_financials(ticker: str) -> FinancialStatements:
    t = yf.Ticker(ticker)

    return FinancialStatements(
        income_statement=t.financials.to_dict(),
        balance_sheet=t.balance_sheet.to_dict(),
        cash_flow=t.cashflow.to_dict()
    )