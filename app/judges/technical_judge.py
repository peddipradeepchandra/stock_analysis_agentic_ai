def judge_technical_signals(indicators: dict) -> dict:
    score = 0
    reasons = []

    # 1️⃣ Trend Alignment (20)
    ema20 = indicators["ema_20"]
    ema50 = indicators["ema_50"]
    ema200 = indicators["ema_200"]

    if ema20 > ema50 > ema200:
        score += 20
        reasons.append("Strong bullish EMA alignment")
    elif ema20 < ema50 < ema200:
        score += 15
        reasons.append("Bearish EMA alignment")
    else:
        score += 5
        reasons.append("Mixed EMA alignment")

    # 2️⃣ Momentum (20)
    rsi = indicators["rsi_14"]
    macd = indicators["macd"]
    macd_hist = indicators["macd_hist"]

    if 40 < rsi < 60 and macd_hist > 0:
        score += 20
        reasons.append("Healthy momentum")
    elif rsi < 35 and macd_hist < 0:
        score += 10
        reasons.append("Weak but stabilizing momentum")
    else:
        score += 5
        reasons.append("Momentum unclear")

    # 3️⃣ Volatility Regime (20)
    vol = indicators["volatility_20"]

    if vol < 0.02:
        score += 20
        reasons.append("Low volatility, stable regime")
    elif vol < 0.04:
        score += 10
        reasons.append("Moderate volatility")
    else:
        score += 5
        reasons.append("High volatility, unstable regime")

    # 4️⃣ Signal Clarity (20)
    conflicts = 0
    if rsi < 40 and ema20 > ema50:
        conflicts += 1
    if macd_hist < 0 and ema20 > ema200:
        conflicts += 1

    clarity_score = max(0, 20 - conflicts * 10)
    score += clarity_score

    if conflicts == 0:
        reasons.append("Signals are well aligned")
    else:
        reasons.append(f"{conflicts} conflicting signals detected")

    # 5️⃣ Market Position (20)
    price_vs_ema200 = indicators["price_vs_ema200"]

    if price_vs_ema200 > 0.05:
        score += 20
        reasons.append("Price strongly above long-term trend")
    elif price_vs_ema200 > -0.05:
        score += 10
        reasons.append("Price near long-term trend")
    else:
        score += 5
        reasons.append("Price below long-term trend")

    return {
        "technical_score": score,
        "technical_reasons": reasons
    }