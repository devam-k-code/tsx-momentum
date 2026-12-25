import io
import os
from datetime import date

import pandas as pd
import requests
import yfinance as yf

SEAL = "2021-01-01"   # everything from here on is the final test

# get the current TSX 60 list from wikipedia
html = requests.get(
    "https://en.wikipedia.org/wiki/S%26P/TSX_60",
    headers={"User-Agent": "Mozilla/5.0"},
).text
companies = pd.read_html(io.StringIO(html), keep_default_na=False)[1]
companies = companies[companies["Symbol"] != ""]
companies.to_csv(f"tsx60_tickers_{date.today()}.csv", index=False)

# add every stock that was ever in the index, under the name it uses today
changes = pd.read_csv("index_changes.csv", keep_default_na=False)
renames = pd.read_csv("ticker_renames.csv", keep_default_na=False).set_index("old")["new"].to_dict()
ever = set(companies["Symbol"]) | set(changes["ticker"])
ever = sorted({renames.get(t, t) for t in ever})

# yahoo wants BBD.B as BBD-B.TO
tickers = [t.replace(".", "-") + ".TO" for t in ever]

# monthly closes from 2008 up to last full month
end = date.today().replace(day=1)
prices = yf.download(tickers, start="2008-01-01", end=end,
                     interval="1mo", auto_adjust=True)["Close"]
prices = prices.reindex(columns=tickers)

# stocks yahoo doesn't have any more: use the archive file if they are in it.
# the archive may have them under today's name or the old one
archive = pd.read_csv("archive_prices.csv", index_col=0, parse_dates=True)
old_names = {new: old for old, new in renames.items()}
for t in ever:
    col = t.replace(".", "-") + ".TO"
    if prices[col].notna().any():
        continue
    for name in [t, old_names.get(t, t)]:
        name = name.replace(".", "-") + ".TO"
        if name in archive:
            prices[col] = archive[name].reindex(prices.index)
            print(f"{col}: from archive")
            break
    else:
        print(f"{col}: NO PRICES")

# backtest.py only ever sees the first file
prices[prices.index < SEAL].to_csv("tsx60_monthly.csv")
os.makedirs("sealed", exist_ok=True)
prices[prices.index >= SEAL].to_csv("sealed/do_not_open.csv")
