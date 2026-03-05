# app/decision/position_sizer.py

from typing import Dict

# Capital allocation bands (can be config-driven later)
POSITION_BANDS = {
    "VERY_HIGH": {
        "target_pct": 0.15,
        "max_pct": 0.20,
        "risk_note": "Core conviction position",
    },
    "HIGH": {
        "target_pct": 0.08,
        "max_pct": 0.12,
        "risk_note": "Strong conviction, active risk",
    },
    "MEDIUM": {
        "target_pct": 0.03,
        "max_pct": 0.05,
        "risk_note": "Starter position / probe",
    },
    "LOW": {
        "target_pct": 0.00,
        "max_pct": 0.01,
        "risk_note": "Tracking only — no fresh capital",
    },
    "NONE": {
        "target_pct": 0.00,
        "max_pct": 0.00,
        "risk_note": "Do not allocate capital",
    },
}


def size_position(
    conviction: str,
    confidence: float,
    portfolio_value: float,
    volatility: float | None = None,
) -> Dict:
    """
    Returns capital allocation decision.
    """

    band = POSITION_BANDS.get(conviction, POSITION_BANDS["NONE"])

    # Confidence-adjusted sizing
    target_pct = band["target_pct"] * confidence
    max_pct = band["max_pct"]

    # Optional volatility dampener (future-proof)
    if volatility and volatility > 0.03:
        target_pct *= 0.7  # reduce exposure in high volatility regimes

    allocation_value = portfolio_value * target_pct

    return {
        "conviction": conviction,
        "confidence": round(confidence, 2),
        "target_allocation_pct": round(target_pct * 100, 2),
        "max_allocation_pct": round(max_pct * 100, 2),
        "capital_to_deploy": round(allocation_value, 2),
        "risk_note": band["risk_note"],
    }