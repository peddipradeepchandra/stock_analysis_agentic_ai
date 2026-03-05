from app.state import StockResearchState, DataSnapshot
from app.data.market_data import fetch_price_data, fetch_financials

from langgraph.graph import StateGraph, END
from datetime import datetime

from app.indicators.technical import compute_technical_indicators
from app.fundamentals.fundamentals import fetch_fundamentals
from app.forensic.forensic import fetch_forensic_metrics
from app.agents.news_agent import run_news_agent
from app.judges.meta_judge import run_meta_judge

from app.decision.conviction_engine import resolve_conviction
from app.decision.position_sizer import size_position

from app.state import FinalResults, ConvictionOutput, PositionSizingOutput

from app.judges.technical_judge import judge_technical_signals
from app.judges.fundamental_judge import judge_fundamentals
from app.judges.forensic_judge import judge_forensic


def build_data_snapshot(state: StockResearchState) -> dict:
    prices = {}
    financials = {}

    for ticker in state.universe.tickers:
        try:
            prices[ticker] = fetch_price_data(ticker)
            financials[ticker] = fetch_financials(ticker)
        except Exception as e:
            # Fail gracefully — missing data penalized later
            print(f"[WARN] Data fetch failed for {ticker}: {e}")

    snapshot = DataSnapshot(
        prices=prices,
        financials=financials
    )

    return {
        "data_snapshot": snapshot
    }

def compute_metrics_node(state: StockResearchState):
    technicals = {}
    fundamentals = {}
    forensic = {}

    for ticker in state.universe.tickers:
        prices = state.data_snapshot.prices.get(ticker)
        financials = state.data_snapshot.financials.get(ticker)

        if prices:
            technicals[ticker] = compute_technical_indicators(prices)

        if financials:
            fundamentals[ticker] = fetch_fundamentals(ticker)
            forensic[ticker] = fetch_forensic_metrics(ticker)

    return {
        "derived_metrics": {
            "technicals": technicals,
            "fundamentals": fundamentals,
            "forensic": forensic,
            "risk": {}
        }
    }

def judges_node(state: StockResearchState):
    judge_results_per_ticker = {}

    for ticker in state.universe.tickers:
        tech_score_dict = {}
        fund_score_dict = {}
        foren_score_dict = {}
        
        try:
            tech_indicators = state.derived_metrics.technicals.get(ticker) or {}
            if tech_indicators:
                tech_score_dict = judge_technical_signals(tech_indicators)
            else:
                tech_score_dict = {"technical_score": 50, "technical_reasons": ["No data"]}
        except Exception as e:
            tech_score_dict = {"technical_score": 50, "technical_reasons": ["Judge failed"]}
        
        try:
            fund_data = state.derived_metrics.fundamentals.get(ticker) or {}
            if fund_data:
                fund_score_dict = judge_fundamentals(fund_data)
            else:
                fund_score_dict = {"fundamental_score": 50, "fundamental_reasons": ["No data"]}
        except Exception as e:
            fund_score_dict = {"fundamental_score": 50, "fundamental_reasons": ["Judge failed"]}
        
        try:
            foren_data = state.derived_metrics.forensic.get(ticker) or {}
            if foren_data:
                foren_score_dict = judge_forensic(foren_data)
            else:
                foren_score_dict = {"forensic_score": 50, "red_flags": ["No data"]}
        except Exception as e:
            foren_score_dict = {"forensic_score": 50, "red_flags": ["Judge failed"]}
        
        # Run meta judge PER TICKER with its individual scores
        news_data = {
            "news_score": 0,
            "news_risk_level": "low"
        }
        
        meta_result = run_meta_judge(
            tech_score_dict,
            fund_score_dict,
            foren_score_dict,
            news_data,
        )
        
        judge_results_per_ticker[ticker] = {
            "technical": tech_score_dict,
            "fundamental": fund_score_dict,
            "forensic": foren_score_dict,
            "meta": meta_result
        }

    return {
        "judge_results_per_ticker": judge_results_per_ticker
    }


def news_node(state: StockResearchState):
    if not state.config.enable_news:
        return {}

    news_results = {}
    for ticker in state.universe.tickers:
        # Use ticker as company name (simplified, could map to full names)
        news_results[ticker] = run_news_agent(ticker, ticker)

    return {
        "news_results": news_results
    }


def final_decision_node(state: StockResearchState):
    convictions = {}
    positions = {}
    scores = {}

    # Get per-ticker judge results
    judge_results_per_ticker = getattr(state, 'judge_results_per_ticker', {})

    for ticker in state.universe.tickers:
        # Get judge results for this specific ticker
        ticker_judges = judge_results_per_ticker.get(ticker, {})
        meta_judge_result = ticker_judges.get("meta", {})
        tech_judge_result = ticker_judges.get("technical", {})
        fund_judge_result = ticker_judges.get("fundamental", {})
        foren_judge_result = ticker_judges.get("forensic", {})
        
        # Extract final score from meta judge (now out of 100 points)
        meta_score = meta_judge_result.get("final_score", 50)
        
        # Extract individual judge scores
        technical_score = tech_judge_result.get("technical_score", 50)
        fundamental_score = fund_judge_result.get("fundamental_score", 50)
        forensic_score = foren_judge_result.get("forensic_score", 50)
        news = state.news_results.get(ticker) if hasattr(state, "news_results") and state.news_results else None
        news_score = 50

        # Extract metric scores - these come from the indicator/judge computations
        # Technical metrics
        tech_data = state.derived_metrics.technicals.get(ticker) or {}
        technical_details = {}
        if tech_data and isinstance(tech_data, dict):
            # Extract key technical metrics
            technical_details = {
                "ema_20": tech_data.get("ema_20"),
                "ema_50": tech_data.get("ema_50"),
                "ema_200": tech_data.get("ema_200"),
                "rsi_14": tech_data.get("rsi_14"),
                "macd": tech_data.get("macd"),
                "macd_hist": tech_data.get("macd_hist"),
                "atr": tech_data.get("atr"),
                "bollinger_mid": tech_data.get("bollinger_mid"),
            }
        
        # Fundamental metrics
        fund_data = state.derived_metrics.fundamentals.get(ticker) or {}
        fundamental_details = {}
        if fund_data and isinstance(fund_data, dict):
            # Extract key fundamental metrics
            fundamental_details = {
                "pe_ttm": fund_data.get("pe_ttm"),
                "pe_forward": fund_data.get("pe_forward"),
                "pb": fund_data.get("pb"),
                "ev_ebitda": fund_data.get("ev_ebitda"),
                "market_cap": fund_data.get("market_cap"),
                "revenue_growth_yoy": fund_data.get("revenue_growth_yoy"),
                "earnings_growth_yoy": fund_data.get("earnings_growth_yoy"),
                "roe": fund_data.get("roe"),
                "roa": fund_data.get("roa"),
                "operating_margin": fund_data.get("operating_margin"),
                "net_margin": fund_data.get("net_margin"),
                "debt_to_equity": fund_data.get("debt_to_equity"),
                "current_ratio": fund_data.get("current_ratio"),
            }
        
        # Forensic metrics
        foren_data = state.derived_metrics.forensic.get(ticker) or {}
        if foren_data and isinstance(foren_data, dict):
            pass
        
        if news and isinstance(news, dict):
            news_score = news.get("sentiment_score", 50)

        conviction = resolve_conviction(
            meta_score=meta_score,
            technical_score=technical_score,
            forensic_score=forensic_score,
            news_score=news_score,
            news_risk_level="medium",
        )

        position = size_position(
            conviction=conviction["conviction"],
            confidence=conviction["confidence"],
            portfolio_value=1_000_000,
            volatility=technical_score,
        )

        conviction_obj = ConvictionOutput(**conviction)
        convictions[ticker] = conviction_obj
        positions[ticker] = PositionSizingOutput(**position)
        
        # Create FinalScore object with point-based scoring (0-100 points)
        # meta_score is already out of 100 points from the new meta_judge
        adjusted_score = min(100, max(0, meta_score))
        breakdown = meta_judge_result.get("breakdown", {})
        
        scores[ticker] = {
            "raw_score": adjusted_score,
            "adjusted_score": adjusted_score,
            "confidence": conviction_obj.confidence,
            "verdict": meta_judge_result.get("verdict", conviction_obj.conviction),
            "technical_score": technical_score,
            "fundamental_score": fundamental_score,
            "forensic_score": forensic_score,
            "news_score": news_score,
            "technical_details": technical_details,
            "fundamental_details": fundamental_details,
            "breakdown": breakdown  # Point breakdown from meta judge
        }

    return {
        "final_results": FinalResults(
            scores=scores,
            convictions=convictions,
            positions=positions,
            rankings=sorted(
                scores.keys(),
                key=lambda t: scores[t].get("adjusted_score", 0),
                reverse=True,
            ),
            generated_at=datetime.now(),
        )
    }


def build_graph():
    graph = StateGraph(StockResearchState)

    graph.add_node("snapshot", build_data_snapshot)
    graph.add_node("compute_metrics", compute_metrics_node)
    graph.add_node("judges", judges_node)
    graph.add_node("news", news_node)
    graph.add_node("final", final_decision_node)

    graph.set_entry_point("snapshot")

    graph.add_edge("snapshot", "compute_metrics")
    graph.add_edge("compute_metrics", "judges")
    graph.add_edge("judges", "news")
    graph.add_edge("news", "final")
    graph.add_edge("final", END)

    return graph.compile()