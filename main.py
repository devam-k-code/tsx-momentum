import io
from datetime import date

import pandas as pd
import requests
import yfinance as yf


def main():
    # get the current TSX 60 list from wikipedia
    html = requests.get(
        "https://en.wikipedia.org/wiki/S%26P/TSX_60",
        headers={"User-Agent": "Mozilla/5.0"},
    ).text
    companies = pd.read_html(io.StringIO(html), keep_default_na=False)[1]
    companies = companies[companies["Symbol"] != ""]
    companies.to_csv(f"tsx60_tickers_{date.today()}.csv", index=False)

    # yahoo wants BBD.B as BBD-B.TO
    tickers = [t.replace(".", "-") + ".TO" for t in companies["Symbol"]]

    # monthly closes from 2008 up to last full month
    end = date.today().replace(day=1)
    prices = yf.download(tickers, start="2008-01-01", end=end,
                         interval="1mo", auto_adjust=True)["Close"]
    prices.to_csv("tsx60_monthly.csv")

    # quick checks
    print("Failed:", [t for t in prices if prices[t].isna().all()])

    print("Gaps after first price:")
    for t in prices:
        start = prices[t].first_valid_index()
        if start is None:
            continue
        missing = prices.loc[start:, t].isna().sum()
        if missing:
            print(f"  {t}: {missing} missing since {start:%Y-%m}")

    late = [t for t in prices if prices.loc["2008", t].isna().all()]
    print("Not in 2008:", late)


if __name__ == "__main__":
    main()
