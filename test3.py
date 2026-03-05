from app.graph import build_graph
from app.state import StockResearchState, RunConfig, UniverseInput
from datetime import datetime

graph = build_graph()

state = StockResearchState(
    config=RunConfig(as_of_date=datetime.now()),
    universe=UniverseInput(tickers=["RELIANCE.NS", "TCS.NS"]),
)

out = graph.invoke(state)

print(out["final_results"])