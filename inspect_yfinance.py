import yfinance as yf

ticker = "RELIANCE.NS"

df = yf.download(ticker, period="1y", interval="1d", progress=False)

print("\n===== RAW DF HEAD =====")
print(df.head())

print("\n===== DF COLUMNS =====")
print(df.columns)

print("\n===== DF INDEX =====")
print(type(df.index))
print(df.index.name)

print("\n===== RESET INDEX =====")
df2 = df.reset_index()
print(df2.head())
print(df2.columns)