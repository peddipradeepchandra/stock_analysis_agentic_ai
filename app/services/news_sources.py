import feedparser
from datetime import datetime, timedelta
from urllib.parse import quote_plus
from typing import List, Dict


def fetch_google_news(company_name: str, lookback_days: int = 60) -> List[Dict]:
    query = quote_plus(f"{company_name} India stock")

    url = (
        f"https://news.google.com/rss/search?"
        f"q={query}&hl=en-IN&gl=IN&ceid=IN:en"
    )

    feed = feedparser.parse(url)

    cutoff = datetime.now() - timedelta(days=lookback_days)
    articles = []

    for entry in feed.entries:
        if not hasattr(entry, "published_parsed"):
            continue

        published = datetime(*entry.published_parsed[:6])

        if published < cutoff:
            continue

        articles.append({
            "title": entry.title,
            "source": entry.source.title if hasattr(entry, "source") else "Google News",
            "published_at": published.date(),
            "url": entry.link
        })

    return articles