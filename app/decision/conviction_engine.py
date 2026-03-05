# app/decision/conviction_engine.py

def conviction_gates(forensic_score, news_risk_level, technical_score):
    gates = []

    if forensic_score < 25:
        gates.append("Forensic integrity not proven")

    if news_risk_level == "high":
        gates.append("High external or governance risk")

    if technical_score < 35:
        gates.append("Technical structure broken")

    return gates


CONVICTION_BANDS = {
    "VERY_HIGH": {"min": 75},
    "HIGH": {"min": 60},
    "MEDIUM": {"min": 45},
    "LOW": {"min": 30},
    "NONE": {"min": 0},
}


def resolve_conviction(
    meta_score: float,
    technical_score: float,
    forensic_score: float,
    news_score: float,
    news_risk_level: str,
):
    reasons = []

    # 1️⃣ Hard gates
    gates = conviction_gates(forensic_score, news_risk_level, technical_score)
    if gates:
        return {
            "conviction": "LOW",
            "confidence": 0.3,
            "reasons": gates,
        }

    # 2️⃣ Base conviction
    for band, cfg in CONVICTION_BANDS.items():
        if meta_score >= cfg["min"]:
            conviction = band
            break

    # 3️⃣ Soft context
    if news_score < 40:
        reasons.append("Macro or sentiment uncertainty")

    if technical_score > 60:
        reasons.append("Technical structure supportive")

    confidence_map = {
        "VERY_HIGH": 0.9,
        "HIGH": 0.75,
        "MEDIUM": 0.55,
        "LOW": 0.35,
        "NONE": 0.1,
    }

    return {
        "conviction": conviction,
        "confidence": confidence_map[conviction],
        "reasons": reasons or ["All core dimensions aligned"],
    }