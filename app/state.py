from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime

class RunConfig(BaseModel):
    as_of_date: datetime
    lookback_years: int = 5
    technical_timeframe: str = "daily"
    enable_news: bool = True
    confidence_threshold: float = 0.6

class UniverseInput(BaseModel):
    tickers: List[str]
    benchmark: str = "NIFTY50"

class OHLCV(BaseModel):
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

class PriceData(BaseModel):
    ohlcv: list[OHLCV]

class FinancialStatements(BaseModel):
    income_statement: Dict
    balance_sheet: Dict
    cash_flow: Dict

class DataSnapshot(BaseModel):
    prices: Dict[str, PriceData]
    financials: Dict[str, FinancialStatements]

class DerivedMetrics(BaseModel):
    fundamentals: Dict[str, Dict]
    technicals: Dict[str, Dict]
    forensic: Dict[str, Dict]
    risk: Dict[str, Dict]

class FundamentalOutput(BaseModel):
    profitability_score: float
    growth_score: float
    valuation_score: float
    financial_strength_score: float
    overall_score: float
    strengths: List[str]
    weaknesses: List[str]

class TechnicalOutput(BaseModel):
    trend_score: float
    momentum_score: float
    volume_score: float
    volatility_score: float
    overall_score: float
    trend_label: str

class ForensicOutput(BaseModel):
    cash_quality_score: float
    balance_sheet_score: float
    leverage_score: float
    dilution_score: float
    overall_score: float
    red_flags: List[str]

class CapitalAllocationOutput(BaseModel):
    roic_score: float
    reinvestment_score: float
    shareholder_return_score: float
    overall_score: float

class GrowthOutput(BaseModel):
    historical_growth_score: float
    expansion_score: float
    positioning_score: float
    overall_score: float

class RiskOutput(BaseModel):
    downside_risk_score: float
    volatility_risk_score: float
    drawdown_risk_score: float
    overall_risk_score: float
    risk_label: str

class NewsOutput(BaseModel):
    sentiment_score: float
    sentiment_trend: str
    event_impact_score: float
    confidence: float

class AgentResults(BaseModel):
    fundamentals: Dict[str, FundamentalOutput]
    technicals: Dict[str, TechnicalOutput]
    forensic: Dict[str, ForensicOutput]
    capital_allocation: Dict[str, CapitalAllocationOutput]
    growth: Dict[str, GrowthOutput]
    risk: Dict[str, RiskOutput]
    news: Optional[Dict[str, NewsOutput]]

class JudgeAdjustment(BaseModel):
    score_delta: float
    reason: str

class JudgeResults(BaseModel):
    consistency: Dict[str, JudgeAdjustment]
    risk_override: Dict[str, JudgeAdjustment]
    confidence_penalty: Dict[str, JudgeAdjustment]

class FinalScore(BaseModel):
    raw_score: float
    adjusted_score: float
    confidence: float
    verdict: str
    technical_score: float = 50
    fundamental_score: float = 50
    forensic_score: float = 50
    news_score: float = 50
    
    # Detailed technical metrics
    technical_details: Optional[Dict] = None
    # Detailed fundamental metrics
    fundamental_details: Optional[Dict] = None
    # Point breakdown from scoring system
    breakdown: Optional[Dict] = None


class ConvictionOutput(BaseModel):
    conviction: str              # VERY_HIGH / HIGH / MEDIUM / LOW / NONE
    confidence: float             # 0–1
    reasons: List[str]


class PositionSizingOutput(BaseModel):
    target_allocation_pct: float
    max_allocation_pct: float
    capital_to_deploy: float
    risk_note: str

class FinalResults(BaseModel):
    scores: Dict[str, FinalScore]                 # ticker -> score
    convictions: Dict[str, ConvictionOutput]      # ticker -> conviction
    positions: Dict[str, PositionSizingOutput]    # ticker -> sizing
    rankings: List[str]
    generated_at: datetime

class StockResearchState(BaseModel):
    config: RunConfig
    universe: UniverseInput

    data_snapshot: Optional[DataSnapshot] = None
    derived_metrics: Optional[DerivedMetrics] = None

    agent_results: Optional[AgentResults] = None
    judge_results: Optional[JudgeResults] = None

    final_results: Optional[FinalResults] = None