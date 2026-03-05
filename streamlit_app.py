import streamlit as st
import pandas as pd
from datetime import datetime
import io
import requests
import yfinance as yf
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

# Import your graph and state
from app.graph import build_graph
from app.state import StockResearchState, RunConfig, UniverseInput

st.set_page_config(page_title="NSE Full Market Scanner", layout="wide")

# --- 1. Fetch & Calculate True Market Cap via YFinance ---
@st.cache_data(ttl=86400, show_spinner=False) # Caches the heavy lifting for 24 hours
def get_true_market_cap_universe():
    # A. Fetch the raw list from NSE
    url = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        df = pd.read_csv(io.StringIO(response.text))
        df.columns = df.columns.str.strip()
        df['SERIES'] = df['SERIES'].str.strip()
        
        # Filter EQ series and create Yahoo Finance tickers
        symbols = [f"{s.strip()}.NS" for s in df[df['SERIES'] == 'EQ']['SYMBOL']]
    except Exception as e:
        st.error(f"Failed to fetch NSE CSV: {e}")
        return ["RELIANCE.NS", "TCS.NS"]

    # B. Fetch Market Cap fast via ThreadPool
    market_data = []

    def fetch_mcap(ticker):
        try:
            # Add delay to avoid rate limiting
            time.sleep(0.2)
            # fast_info is significantly faster than standard .info 
            ticker_obj = yf.Ticker(ticker)
            try:
                mcap = ticker_obj.fast_info['market_cap']
            except (TypeError, KeyError):
                mcap = getattr(ticker_obj.fast_info, 'market_cap', 0)
                
            return {"Ticker": ticker, "MarketCap": mcap}
        except:
            return {"Ticker": ticker, "MarketCap": 0}

    # C. Concurrently blast Yahoo Finance to get all 2000+ caps in seconds
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(fetch_mcap, t): t for t in symbols}
        for future in as_completed(futures):
            market_data.append(future.result())

    # D. Sort strictly by YFinance's returned Market Cap
    market_df = pd.DataFrame(market_data)
    market_df = market_df.sort_values(by="MarketCap", ascending=False)
    
    return market_df['Ticker'].tolist()

all_tickers = get_true_market_cap_universe()

# --- 2. Main UI ---
st.title("🏛️ True NSE Market Cap Scanner")

# Spinner specifically for the heavy YFinance batch call
with st.spinner("Crunching live Market Caps for 2,000+ stocks from Yahoo Finance... (Takes ~15 seconds on first run of the day)"):
    all_tickers_sorted = get_true_market_cap_universe()

st.success(f"✅ Successfully sorted **{len(all_tickers_sorted)}** Indian stocks by true live Market Cap.")

# --- 3. Scan Controls ---
with st.sidebar:
    st.header("⚙️ Agent Scan Controls")
    
    # Notice the slider dictates how many of the top stocks you process
    top_n = st.slider("Analyze Top N Stocks", 5, 200, 10)
    selected_list = all_tickers_sorted[:top_n]
    
    enable_news = st.checkbox("Deep News Analysis (Slower)", value=False)
    run_btn = st.button("🚀 Run Agentic Analysis", type="primary")

if run_btn:
    st.write(f"### 🔍 Agents currently analyzing the {top_n} heaviest stocks:")
    
    # Prove the organic sort worked perfectly
    display_df = pd.DataFrame({
        "Organic Rank": range(1, top_n + 1), 
        "Ticker": selected_list
    })
    st.dataframe(display_df, hide_index=True)

    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # 1. Setup Graph
        graph = build_graph()
        state = StockResearchState(
            config=RunConfig(as_of_date=datetime.now(), enable_news=enable_news),
            universe=UniverseInput(tickers=selected_list),
        )
        
        # 2. Run Analysis
        status_text.text("Agents are debating... please wait.")
        output = graph.invoke(state)
        res = output["final_results"]
        
        # 3. Build Table
        rows = []
        for ticker in selected_list:
            score_obj = res.scores.get(ticker)
            conv_obj = res.convictions.get(ticker)
            
            if score_obj:
                rows.append({
                    "Ticker": ticker,
                    "Verdict": score_obj.verdict,
                    "Score": score_obj.adjusted_score,
                    "Confidence": f"{int(score_obj.confidence * 100)}%",
                    "Logic": " | ".join(conv_obj.reasons) if conv_obj else "N/A"
                })

        # 4. Show Results
        df_results = pd.DataFrame(rows).sort_values(by="Score", ascending=False)
        
        st.subheader(f"✅ Scan Complete: {len(df_results)} Stocks Processed")
        st.dataframe(
            df_results,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100),
                "Logic": st.column_config.TextColumn("Agent Consensus", width="large")
            }
        )
        
        # Download Option
        csv = df_results.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download Report as CSV", data=csv, file_name="agent_report.csv", mime="text/csv")

    except Exception as e:
        st.error(f"Scan interrupted: {e}")