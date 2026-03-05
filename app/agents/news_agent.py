from datetime import datetime
from typing import List
from app.models.news import (
    RawHeadline, NewsEvent, NewsAgentOutput,
    NewsMetrics, NewsSummary
)
from app.services.news_sources import fetch_google_news


KEYWORD_MAP = {
    "earnings": ["earnings", "profit", "loss", "margin"],
    "operations": ["supply", "inventory", "hiring", "layoffs", "capacity"],
    "governance": ["auditor", "probe", "investigation", "fraud", "cyber"],
    "ownership": ["insider", "promoter", "stake", "activist"],
    "policy": ["government", "policy", "tax", "subsidy"],
    "macro": ["inflation", "rates", "fed", "oil"],
    "sentiment": ["upgrade", "downgrade", "price target"]
}


def classify_event(title: str) -> NewsEvent:
    lowered = title.lower()

    for event_type, keywords in KEYWORD_MAP.items():
        if any(k in lowered for k in keywords):
            direction = "negative" if any(x in lowered for x in ["miss", "fall", "cut", "probe"]) else "positive"
            severity = "high" if event_type == "governance" else "medium"

            return NewsEvent(
                event_type=event_type,
                direction=direction,
                severity=severity,
                confidence=0.75,
                date=datetime.now().date()
            )

    return NewsEvent(
        event_type="sentiment",
        direction="neutral",
        severity="low",
        confidence=0.4,
        date=datetime.now().date()
    )


def run_news_agent(
    ticker: str,
    company_name: str,
    lookback_days: int = 60
) -> NewsAgentOutput:

    raw = fetch_google_news(company_name, lookback_days)

    raw_headlines = [RawHeadline(**h) for h in raw]
    events: List[NewsEvent] = [classify_event(h["title"]) for h in raw]

    negative_events = [e for e in events if e.direction == "negative"]

    metrics = NewsMetrics(
        headline_count=len(events),
        negative_ratio=len(negative_events) / len(events) if events else 0,
        high_severity_events=len([e for e in events if e.severity == "high"]),
        days_since_last_negative=None
    )

    risk_flags = {
        "regulatory_risk": any(e.event_type == "governance" for e in events),
        "earnings_risk": any(e.event_type == "earnings" and e.direction == "negative" for e in events),
        "macro_risk": any(e.event_type == "macro" for e in events),
        "execution_risk": any(e.event_type == "operations" for e in events),
        "governance_risk": any(e.event_type == "governance" for e in events)
    }

    summary = NewsSummary(
        positive_themes=list({e.event_type for e in events if e.direction == "positive"}),
        negative_themes=list({e.event_type for e in events if e.direction == "negative"}),
        neutral_themes=list({e.event_type for e in events if e.direction == "neutral"})
    )

    return NewsAgentOutput(
        ticker=ticker,
        lookback_days=lookback_days,
        raw_headlines=raw_headlines,
        events=events,
        risk_flags=risk_flags,
        news_metrics=metrics,
        news_summary=summary
    )