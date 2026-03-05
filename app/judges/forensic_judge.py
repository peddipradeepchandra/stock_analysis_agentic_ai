def judge_forensic(metrics: dict) -> dict:
    score = 0
    reasons = []

    # 1️⃣ Cash Conversion (40)
    cc = metrics.get("cash_conversion")
    if cc and cc > 1:
        score += 40
        reasons.append("Strong cash-backed earnings")
    elif cc and cc > 0.7:
        score += 20
        reasons.append("Moderate cash conversion")
    else:
        score += 5
        reasons.append("Weak or unclear cash conversion")

    # 2️⃣ Accrual Risk (30)
    accrual = metrics.get("accrual_ratio")
    if accrual is not None and accrual < 0.05:
        score += 30
        reasons.append("Low accrual risk")
    elif accrual is not None:
        score += 15
        reasons.append("Moderate accrual risk")
    else:
        score += 5
        reasons.append("Accrual risk unclear")

    # 3️⃣ Transparency (30)
    if cc is not None and accrual is not None:
        score += 30
        reasons.append("Sufficient forensic transparency")
    else:
        score += 10
        reasons.append("Limited forensic data")

    return {
        "forensic_score": score,
        "forensic_reasons": reasons
    }