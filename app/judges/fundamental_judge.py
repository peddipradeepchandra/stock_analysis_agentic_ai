def judge_fundamentals(f: dict) -> dict:
    score = 0
    reasons = []

    # 1️⃣ Valuation (20)
    pe = f.get("pe_ttm")
    if pe and pe < 20:
        score += 20
        reasons.append("Attractive valuation")
    elif pe and pe < 35:
        score += 10
        reasons.append("Reasonable valuation")
    else:
        score += 5
        reasons.append("Expensive or missing PE")

    # 2️⃣ Growth (20)
    rev_g = f.get("revenue_growth_yoy")
    eps_g = f.get("earnings_growth_yoy")
    if rev_g and eps_g and rev_g > 0.1 and eps_g > 0.1:
        score += 20
        reasons.append("Strong earnings and revenue growth")
    elif rev_g and eps_g:
        score += 10
        reasons.append("Moderate growth")
    else:
        score += 5
        reasons.append("Weak or missing growth data")

    # 3️⃣ Profitability (20)
    roe = f.get("roe")
    if roe and roe > 0.15:
        score += 20
        reasons.append("High capital efficiency")
    elif roe:
        score += 10
        reasons.append("Average profitability")
    else:
        score += 5
        reasons.append("Low or missing ROE")

    # 4️⃣ Balance Sheet (20)
    debt = f.get("debt_to_equity")
    if debt is not None and debt < 0.5:
        score += 20
        reasons.append("Strong balance sheet")
    elif debt is not None:
        score += 10
        reasons.append("Moderate leverage")
    else:
        score += 5
        reasons.append("Debt data missing")

    # 5️⃣ Stability (20)
    if roe and rev_g:
        score += 15
        reasons.append("Reasonably stable business")
    else:
        score += 5
        reasons.append("Stability unclear")

    return {
        "fundamental_score": score,
        "fundamental_reasons": reasons
    }