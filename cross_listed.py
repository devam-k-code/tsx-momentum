import io

import pandas as pd
import requests

URL = "https://www.tsx.com/files/trading/interlisted-companies.txt"
US_MARKETS = {"NYSE", "NYSE Mkt", "NASDAQ", "NasdaqGS", "NasdaqGM", "NasdaqCM"}

text = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}).text
print(text.splitlines()[0])  # "As of ..." date of the list

listed = pd.read_csv(io.StringIO(text), sep="\t", skiprows=2)
listed = listed[listed["Symbol"].str.endswith(":TSX")
                & listed["International Market"].isin(US_MARKETS)]

# ABX:TSX -> ABX.TO, BIP.UN:TSX -> BIP-UN.TO
us = set(listed["Symbol"].str.replace(":TSX", "").str.replace(".", "-") + ".TO")

tsx60 = pd.read_csv("tsx60_monthly.csv", index_col=0, nrows=0).columns
cross = [t for t in tsx60 if t in us]

pd.Series(cross, name="ticker").to_csv("cross_listed.csv", index=False)
print(f"{len(cross)} of {len(tsx60)} TSX 60 stocks are also listed in the US")
