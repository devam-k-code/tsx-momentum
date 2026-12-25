# works out which 60 stocks were in the index at the end of each month.
# starts from today's list and undoes the changes one at a time.
from glob import glob

import pandas as pd

START = "2011-04-01"   # oldest full list I have, from a TSX notice

renames = pd.read_csv("ticker_renames.csv", keep_default_na=False).set_index("old")["new"].to_dict()


def yahoo(t):
    t = renames.get(t, t)
    return t.replace(".", "-") + ".TO"


newest = sorted(glob("tsx60_tickers_*.csv"))[-1]
members = {yahoo(t) for t in pd.read_csv(newest, keep_default_na=False)["Symbol"]}

changes = pd.read_csv("index_changes.csv", keep_default_na=False, parse_dates=["date"])
changes = changes.sort_values("date", ascending=False)

months = pd.date_range(START, newest[-14:-4], freq="MS")
rows = {}
for month in reversed(months):
    month_end = month + pd.offsets.MonthEnd(1)
    # undo everything that happened after this month ended
    for _, c in changes[changes["date"] > month_end].iterrows():
        if c["action"] == "add":
            members.discard(yahoo(c["ticker"]))
        else:
            members.add(yahoo(c["ticker"]))
    changes = changes[changes["date"] <= month_end]
    rows[month] = set(members)

names = sorted(set().union(*rows.values()))
table = pd.DataFrame(False, index=months, columns=names)
for month in months:
    table.loc[month, list(rows[month])] = True
table.to_csv("membership.csv")

# checks: always 60 stocks, and the same as the two old lists I found
sizes = table.sum(axis=1)
print(f"{table.index[0]:%Y-%m} to {table.index[-1]:%Y-%m}, {table.shape[1]} stocks ever in the index")
print("months without exactly 60:", list(sizes[sizes != 60].index.strftime("%Y-%m")))
for day in ["2011-04-01", "2013-07-01"]:
    real = {yahoo(t) for t in pd.read_csv(f"tsx60_{day}.csv", keep_default_na=False)["ticker"]}
    mine = {t for t in table if table.loc[day, t]}
    print(f"{day}: missing {real - mine or 'none'}, extra {mine - real or 'none'}")
