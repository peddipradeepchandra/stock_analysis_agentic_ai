import streamlit as st
from datetime import datetime

# Import your graph and state
from app.graph import build_graph
from app.state import StockResearchState, RunConfig, UniverseInput

st.set_page_config(page_title="Stock Analysis Agent", layout="wide")

st.title("📊 Stock Analysis Agent")

# --- Main UI ---
with st.sidebar:
    st.header("⚙️ Analysis Controls")
    
    # Input ticker directly
    ticker = st.text_input("Enter Ticker Symbol (e.g., RELIANCE.NS)", value="RELIANCE.NS")
    enable_news = st.checkbox("Deep News Analysis", value=False)
    run_btn = st.button("🚀 Analyze Stock", type="primary")

if run_btn and ticker:
    st.write(f"### 🔍 Analyzing: {ticker}")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # 1. Setup Graph
        graph = build_graph()
        state = StockResearchState(
            config=RunConfig(as_of_date=datetime.now(), enable_news=enable_news),
            universe=UniverseInput(tickers=[ticker]),
        )
        
        # 2. Run Analysis
        status_text.text("Agent is analyzing... please wait.")
        output = graph.invoke(state)
        res = output["final_results"]
        
        # 3. Display Results
        score_obj = res.scores.get(ticker)
        conv_obj = res.convictions.get(ticker)
        pos_obj = res.positions.get(ticker)
        
        if score_obj and conv_obj:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Verdict", score_obj.verdict)
            
            with col2:
                st.metric("Points Score", f"{min(100, max(0, int(score_obj.adjusted_score)))}/100")
            
            with col3:
                st.metric("Confidence", f"{int(conv_obj.confidence * 100)}%")
            
            # Display Point Breakdown
            if score_obj.breakdown:
                st.subheader("Score Breakdown (Points)")
                breakdown = score_obj.breakdown
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    tech_pts = breakdown.get("technical_contribution", 0)
                    st.write(f"📈 **Technical**\n{tech_pts}/25 pts")
                
                with col2:
                    fund_pts = breakdown.get("fundamental_contribution", 0)
                    st.write(f"💰 **Fundamental**\n{fund_pts}/35 pts")
                
                with col3:
                    foren_pts = breakdown.get("forensic_contribution", 0)
                    st.write(f"✅ **Forensic**\n{foren_pts}/30 pts")
                
                with col4:
                    news_pts = breakdown.get("news_contribution", 0)
                    st.write(f"📰 **News**\n{news_pts}/10 pts")
            
            st.subheader("Metric Scores Breakdown")
            metric_cols = st.columns(4)
            
            with metric_cols[0]:
                st.metric("Technical", f"{int(score_obj.technical_score)}/100")
            
            with metric_cols[1]:
                st.metric("Fundamental", f"{int(score_obj.fundamental_score)}/100")
            
            with metric_cols[2]:
                st.metric("Forensic", f"{int(score_obj.forensic_score)}/100")
            
            with metric_cols[3]:
                st.metric("News Sentiment", f"{int(score_obj.news_score)}/100")
            
            # Display Fundamental Details
            if score_obj.fundamental_details:
                st.subheader("Fundamental Metrics")
                fund_cols = st.columns(3)
                fund_details = score_obj.fundamental_details
                
                with fund_cols[0]:
                    st.write("**Valuation**")
                    st.write(f"PE (TTM): {fund_details.get('pe_ttm', 'N/A')}")
                    st.write(f"PE (Forward): {fund_details.get('pe_forward', 'N/A')}")
                    st.write(f"P/B: {fund_details.get('pb', 'N/A')}")
                    st.write(f"EV/EBITDA: {fund_details.get('ev_ebitda', 'N/A')}")
                
                with fund_cols[1]:
                    st.write("**Growth & Profitability**")
                    rev_growth = fund_details.get('revenue_growth_yoy')
                    st.write(f"Revenue Growth: {rev_growth*100:.1f}%" if isinstance(rev_growth, (int, float)) else f"Revenue Growth: {rev_growth}")
                    earn_growth = fund_details.get('earnings_growth_yoy')
                    st.write(f"Earnings Growth: {earn_growth*100:.1f}%" if isinstance(earn_growth, (int, float)) else f"Earnings Growth: {earn_growth}")
                    roe = fund_details.get('roe')
                    st.write(f"ROE: {roe*100:.1f}%" if isinstance(roe, (int, float)) else f"ROE: {roe}")
                    op_margin = fund_details.get('operating_margin')
                    st.write(f"Op Margin: {op_margin*100:.1f}%" if isinstance(op_margin, (int, float)) else f"Op Margin: {op_margin}")
                
                with fund_cols[2]:
                    st.write("**Financial Health**")
                    st.write(f"Debt/Equity: {fund_details.get('debt_to_equity', 'N/A')}")
                    st.write(f"Current Ratio: {fund_details.get('current_ratio', 'N/A')}")
                    mcap = fund_details.get('market_cap')
                    if isinstance(mcap, (int, float)) and mcap > 0:
                        st.write(f"Market Cap: ${mcap/1e9:.2f}B")
                    else:
                        st.write(f"Market Cap: {mcap}")
            
            # Display Technical Details
            if score_obj.technical_details:
                st.subheader("Technical Indicators")
                tech_cols = st.columns(2)
                tech_details = score_obj.technical_details
                
                with tech_cols[0]:
                    st.write("**Moving Averages**")
                    st.write(f"EMA 20: {tech_details.get('ema_20', 'N/A'):.2f}" if isinstance(tech_details.get('ema_20'), (int, float)) else f"EMA 20: {tech_details.get('ema_20')}")
                    st.write(f"EMA 50: {tech_details.get('ema_50', 'N/A'):.2f}" if isinstance(tech_details.get('ema_50'), (int, float)) else f"EMA 50: {tech_details.get('ema_50')}")
                    st.write(f"EMA 200: {tech_details.get('ema_200', 'N/A'):.2f}" if isinstance(tech_details.get('ema_200'), (int, float)) else f"EMA 200: {tech_details.get('ema_200')}")
                
                with tech_cols[1]:
                    st.write("**Momentum Indicators**")
                    st.write(f"RSI 14: {tech_details.get('rsi_14', 'N/A'):.2f}" if isinstance(tech_details.get('rsi_14'), (int, float)) else f"RSI 14: {tech_details.get('rsi_14')}")
                    st.write(f"MACD: {tech_details.get('macd', 'N/A'):.4f}" if isinstance(tech_details.get('macd'), (int, float)) else f"MACD: {tech_details.get('macd')}")
                    st.write(f"MACD Histogram: {tech_details.get('macd_hist', 'N/A'):.4f}" if isinstance(tech_details.get('macd_hist'), (int, float)) else f"MACD Hist: {tech_details.get('macd_hist')}")
            
            st.subheader("Agent Analysis")
            st.write("**Key Reasoning:**")
            for reason in conv_obj.reasons:
                st.write(f"• {reason}")
            
            if pos_obj:
                st.subheader("Position Sizing")
                st.write(f"**Target Allocation:** {pos_obj.target_allocation_pct:.1f}%")
                st.write(f"**Max Allocation:** {pos_obj.max_allocation_pct:.1f}%")
                st.write(f"**Capital to Deploy:** ${pos_obj.capital_to_deploy:,.2f}")
                st.write(f"**Note:** {pos_obj.risk_note}")
        
        status_text.text("✅ Analysis Complete!")

    except Exception as e:
        st.error(f"Analysis interrupted: {e}")
        import traceback
        st.error(traceback.format_exc())
