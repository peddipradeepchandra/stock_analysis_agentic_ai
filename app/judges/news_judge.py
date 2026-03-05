from typing import Dict, List
from app.models.news import NewsAgentOutput


def run_news_judge(news: NewsAgentOutput) -> Dict:
    score = 50
    reasons: List[str] = []

    if news.risk_flags.get("governance_risk"):
        score -= 20
        reasons.append("Governance or trust-related risks detected")

    if news.risk_flags.get("regulatory_risk"):
        score -= 15
        reasons.append("Regulatory uncertainty present")

    if news.risk_flags.get("earnings_risk"):
        score -= 10
        reasons.append("Recent earnings-related negative news")

    if news.risk_flags.get("macro_risk"):
        score -= 10
        reasons.append("Macro-economic headwinds affecting sector")

    # Positive events
    for event in news.events:
        if event.event_type == "ownership" and event.sub_type == "insider_buy":
            score += 15
            reasons.append("Insider buying indicates confidence")

        if event.event_type == "operations" and event.direction == "positive":
            score += 5
            reasons.append("Positive operational developments")

        if event.event_type == "policy" and event.direction == "positive":
            score += 10
            reasons.append("Policy tailwinds support growth")

    score = max(0, min(100, score))

    if score >= 65:
        risk_level = "low"
    elif score >= 40:
        risk_level = "medium"
    else:
        risk_level = "high"

    return {
        "news_score": score,
        "news_risk_level": risk_level,
        "news_reasons": list(set(reasons))
    }