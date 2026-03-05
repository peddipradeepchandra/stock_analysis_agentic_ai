from typing import Dict, List


def run_meta_judge(
    technical: Dict,
    fundamental: Dict,
    forensic: Dict,
    news: Dict
) -> Dict:

    # Extract individual scores (out of 100)
    tech_score = technical.get("technical_score", 50)
    fund_score = fundamental.get("fundamental_score", 50)
    foren_score = forensic.get("forensic_score", 50)
    news_score = news.get("news_score", 0)

    reasons: List[str] = []

    # POINT-BASED SCORING SYSTEM (out of 100 points)
    # 1️⃣ Hard gates - red flags that override positive signals
    gates = []
    
    if foren_score < 25:
        gates.append("❌ Forensic integrity not proven — governance or accounting risk")
    
    if tech_score < 30:
        gates.append("❌ Technical structure severely broken — no entry signal")
    
    if news.get("news_risk_level") == "high":
        gates.append("❌ High news-driven risk — regulatory, macro, or execution risk")
    
    if gates:
        return {
            "final_score": 15,  # Very low score (out of 100)
            "verdict": "Avoid / High Risk",
            "meta_reasons": gates,
            "consistency": {},
            "risk_override": {},
            "confidence_penalty": {},
            "breakdown": {
                "technical_contribution": 0,
                "fundamental_contribution": 0,
                "forensic_contribution": 0,
                "news_contribution": 0,
            }
        }

    # 2️⃣ Point allocation system (100 points max)
    # Each dimension contributes points based on quality
    
    # Technical: 0-25 points (timing & trend)
    if tech_score >= 70:
        tech_points = 25
        reasons.append("✅ Excellent technical structure")
    elif tech_score >= 60:
        tech_points = 20
        reasons.append("📈 Good technical setup")
    elif tech_score >= 50:
        tech_points = 15
        reasons.append("📊 Neutral technical signals")
    elif tech_score >= 40:
        tech_points = 8
        reasons.append("⚠️ Weak technical signals")
    else:
        tech_points = 2
        reasons.append("❌ Poor technical structure")
    
    # Fundamental: 0-35 points (value & growth) - heaviest weight
    if fund_score >= 75:
        fund_points = 35
        reasons.append("✅ Excellent fundamentals")
    elif fund_score >= 65:
        fund_points = 28
        reasons.append("💰 Strong fundamentals")
    elif fund_score >= 55:
        fund_points = 20
        reasons.append("📊 Fair fundamentals")
    elif fund_score >= 45:
        fund_points = 10
        reasons.append("⚠️ Weak fundamentals")
    else:
        fund_points = 3
        reasons.append("❌ Poor fundamentals")
    
    # Forensic: 0-30 points (quality & reliability)
    if foren_score >= 80:
        foren_points = 30
        reasons.append("✅ Excellent forensic integrity")
    elif foren_score >= 65:
        foren_points = 24
        reasons.append("✅ Strong forensic metrics")
    elif foren_score >= 50:
        foren_points = 15
        reasons.append("📊 Acceptable forensic quality")
    elif foren_score >= 35:
        foren_points = 7
        reasons.append("⚠️ Concerning forensic metrics")
    else:
        foren_points = 2
        reasons.append("❌ Poor forensic integrity")
    
    # News: 0-10 points (sentiment boost/headwind)
    if news_score >= 70:
        news_points = 10
        reasons.append("📰 Positive news sentiment")
    elif news_score >= 50:
        news_points = 5
        reasons.append("📰 Neutral news backdrop")
    else:
        news_points = 0
        if news.get("news_risk_level") == "medium":
            reasons.append("⚠️ Monitor news developments")
    
    # Total score (out of 100 points)
    final_score = tech_points + fund_points + foren_points + news_points
    
    # Verdict based on point tiers
    if final_score >= 90:
        verdict = "🟢 Strong Buy / Very High Conviction"
    elif final_score >= 75:
        verdict = "🟢 Buy / High Conviction"
    elif final_score >= 60:
        verdict = "🟡 Hold / Medium Conviction"
    elif final_score >= 45:
        verdict = "🟠 Reduce / Low Conviction"
    else:
        verdict = "🔴 Avoid / Minimal Conviction"

    return {
        "final_score": final_score,
        "verdict": verdict,
        "meta_reasons": reasons,
        "consistency": {},
        "risk_override": {},
        "confidence_penalty": {},
        "breakdown": {
            "technical_contribution": tech_points,
            "fundamental_contribution": fund_points,
            "forensic_contribution": foren_points,
            "news_contribution": news_points,
        }
    }