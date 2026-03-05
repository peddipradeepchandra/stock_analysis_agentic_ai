from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import date


class RawHeadline(BaseModel):
    title: str
    source: str
    published_at: date
    url: str


class NewsEvent(BaseModel):
    event_type: str               # earnings, governance, operations, etc
    sub_type: Optional[str] = None
    direction: str                # positive | negative | neutral
    severity: str                 # low | medium | high
    confidence: float             # 0–1
    date: date


class NewsMetrics(BaseModel):
    headline_count: int
    negative_ratio: float
    high_severity_events: int
    days_since_last_negative: Optional[int]


class NewsSummary(BaseModel):
    positive_themes: List[str]
    negative_themes: List[str]
    neutral_themes: List[str]


class NewsAgentOutput(BaseModel):
    ticker: str
    lookback_days: int
    raw_headlines: List[RawHeadline]
    events: List[NewsEvent]
    risk_flags: Dict[str, bool]
    news_metrics: NewsMetrics
    news_summary: NewsSummary