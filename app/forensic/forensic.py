import yfinance as yf

def fetch_forensic_metrics(ticker: str) -> dict:
    stock = yf.Ticker(ticker)

    cashflow = stock.cashflow
    financials = stock.financials
    balance = stock.balance_sheet

    metrics = {}

    try:
        net_profit = financials.loc["Net Income"].iloc[0]
        operating_cf = cashflow.loc["Total Cash From Operating Activities"].iloc[0]

        metrics["cash_conversion"] = operating_cf / net_profit if net_profit else None
        metrics["profit_vs_cash_gap"] = net_profit - operating_cf
    except Exception:
        metrics["cash_conversion"] = None
        metrics["profit_vs_cash_gap"] = None

    try:
        total_assets = balance.loc["Total Assets"].iloc[0]
        metrics["accrual_ratio"] = (
            (net_profit - operating_cf) / total_assets
            if total_assets else None
        )
    except Exception:
        metrics["accrual_ratio"] = None

    return metrics