from app.agents.news_agent import run_news_agent

out = run_news_agent(
    ticker="RELIANCE.NS",
    company_name="Reliance Industries",
    lookback_days=60
)

print(out.model_dump_json(indent=2))