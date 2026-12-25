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

# ABX:TSX -> ABX, BIP.UN:TSX -> BIP.UN
today = set(listed["Symbol"].str.replace(":TSX", ""))

# the TSX file only covers today. us_listings.csv is my own list of stocks that
# got their US listing after 2008 (with the month) or that left the index
mine = pd.read_csv("us_listings.csv", keep_default_na=False).set_index("ticker")["us_since"]
renames = pd.read_csv("ticker_renames.csv", keep_default_na=False).set_index("old")["new"].to_dict()

rows = []
for col in pd.read_csv("membership.csv", index_col=0, nrows=0).columns:
    t = col[:-3].replace("-", ".")
    old = [o for o, new in renames.items() if new == t]
    names = [t] + old
    known = [n for n in names if n in mine]
    if known:
        since = mine[known[0]] or "2008-01"
    elif any(n in today for n in names):
        since = "2008-01"          # listed in the US the whole time
    else:
        continue                   # TSX only
    rows.append((col, since))

cross = pd.DataFrame(rows, columns=["ticker", "us_since"])
cross.to_csv("cross_listed.csv", index=False)
print(f"{len(cross)} stocks were in the index and listed in the US at some point")
