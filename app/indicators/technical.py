import pandas as pd
from app.state import PriceData

def compute_technical_indicators(price_data: PriceData) -> dict:
    df = pd.DataFrame([{
        "date": bar.date,
        "open": bar.open,
        "high": bar.high,
        "low": bar.low,
        "close": bar.close,
        "volume": bar.volume
    } for bar in price_data.ohlcv])

    df.set_index("date", inplace=True)

    indicators = {}

    # EMA
    indicators["ema_20"] = df["close"].ewm(span=20).mean().iloc[-1]
    indicators["ema_50"] = df["close"].ewm(span=50).mean().iloc[-1]
    indicators["ema_200"] = df["close"].ewm(span=200).mean().iloc[-1]

    indicators["price_vs_ema200"] = (
        df["close"].iloc[-1] / indicators["ema_200"] - 1
    )

    # RSI
    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    rs = gain.rolling(14).mean() / loss.rolling(14).mean()
    indicators["rsi_14"] = 100 - (100 / (1 + rs.iloc[-1]))

    # MACD
    ema12 = df["close"].ewm(span=12).mean()
    ema26 = df["close"].ewm(span=26).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9).mean()

    indicators["macd"] = macd.iloc[-1]
    indicators["macd_signal"] = signal.iloc[-1]
    indicators["macd_hist"] = (macd - signal).iloc[-1]

    # Volatility
    tr = pd.concat([
        df["high"] - df["low"],
        (df["high"] - df["close"].shift()).abs(),
        (df["low"] - df["close"].shift()).abs()
    ], axis=1).max(axis=1)

    indicators["atr_14"] = tr.rolling(14).mean().iloc[-1]
    indicators["volatility_20"] = df["close"].pct_change().rolling(20).std().iloc[-1]

    return indicators