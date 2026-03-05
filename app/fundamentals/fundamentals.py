import yfinance as yf

def fetch_fundamentals(ticker: str) -> dict:
    stock = yf.Ticker(ticker)
    info = stock.info

    fundamentals = {
        # Valuation
        "pe_ttm": info.get("trailingPE"),
        "pe_forward": info.get("forwardPE"),
        "pb": info.get("priceToBook"),
        "ev_ebitda": info.get("enterpriseToEbitda"),
        "market_cap": info.get("marketCap"),

        # Growth
        "revenue_growth_yoy": info.get("revenueGrowth"),
        "earnings_growth_yoy": info.get("earningsGrowth"),

        # Profitability
        "roe": info.get("returnOnEquity"),
        "roa": info.get("returnOnAssets"),
        "operating_margin": info.get("operatingMargins"),
        "net_margin": info.get("profitMargins"),

        # Balance Sheet
        "debt_to_equity": info.get("debtToEquity"),
        "current_ratio": info.get("currentRatio"),
        "interest_coverage": info.get("interestCoverage"),
    }

    return fundamentals