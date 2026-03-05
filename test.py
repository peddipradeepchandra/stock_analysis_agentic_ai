from datetime import datetime

from app.state import StockResearchState, RunConfig, UniverseInput
from app.graph import build_data_snapshot
from app.indicators.technical import compute_technical_indicators
from app.judges.technical_judge import judge_technical_signals
from app.fundamentals.fundamentals import fetch_fundamentals
from app.judges.fundamental_judge import judge_fundamentals
from app.forensic.forensic import fetch_forensic_metrics
from app.judges.forensic_judge import judge_forensic
from app.judges.meta_judge import meta_judge
from app.agents.news_agent import run_news_agent
from app.judges.news_judge import run_news_judge

# 1️⃣ Create initial state
state = StockResearchState(
    config=RunConfig(as_of_date=datetime.now()),
    universe=UniverseInput(tickers=["RELIANCE.NS", "TCS.NS"])
)

# 2️⃣ Build data snapshot
new_state = state.model_copy(update=build_data_snapshot(state))

print("Tickers loaded:", new_state.data_snapshot.prices.keys())

# 3️⃣ Run technical indicators
price_data = new_state.data_snapshot.prices["RELIANCE.NS"]

tech = compute_technical_indicators(price_data)

print("\nTechnical Indicators (RELIANCE.NS):")
for k, v in tech.items():
    print(f"{k}: {v}")

technical_judge = judge_technical_signals(tech)

print("\nTechnical Judge Output:")
print(technical_judge)

f = fetch_fundamentals("RELIANCE.NS")
fundamental_judge = judge_fundamentals(f)

print("\nFundamental Judge Output:")
print(fundamental_judge)

fm = fetch_forensic_metrics("RELIANCE.NS")
forensic_judge = judge_forensic(fm)

print("\nForensic Judge Output:")
print(forensic_judge)

meta = meta_judge(technical_judge, fundamental_judge, forensic_judge)  # careful: use correct variables
print("\nMeta Judge Output:")
print(meta)

news = run_news_agent(
    ticker="RELIANCE.NS",
    company_name="Reliance Industries",
    lookback_days=60
)

judgement = run_news_judge(news)
print(judgement)