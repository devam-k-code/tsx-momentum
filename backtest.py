import matplotlib.pyplot as plt
import pandas as pd

from strategy import run, summary

SEAL = "2021-01-01"

prices = pd.read_csv("tsx60_monthly.csv", index_col=0, parse_dates=True)
members = pd.read_csv("membership.csv", index_col=0, parse_dates=True)
us_since = pd.read_csv("cross_listed.csv", parse_dates=["us_since"]).set_index("ticker")["us_since"]

# stop if the final test months ever end up in the normal price file
if prices.index[-1] >= pd.Timestamp(SEAL):
    raise SystemExit("tsx60_monthly.csv has sealed months in it, run main.py again")

# today's 60, only used at the bottom to show what the old way got wrong
now = members.columns[members.iloc[-1]]

members = members.reindex(prices.index, fill_value=False)
prices = prices.reindex(columns=members.columns)

# how many of the 60 members have a usable price each month
have = (members & prices.notna())["2011-04":].sum(axis=1)
print("members with prices:", have.groupby(have.index.year).mean().round(1).to_dict(), "\n")

# formation months. the last one is a month early because it earns the month after
PERIODS = {
    "development": ("2011-04-01", "2016-11-01"),
    "validation": ("2016-12-01", "2020-11-01"),
}
SHOW = ["winners", "losers", "index_ew", "momentum", "momentum_no_skip", "reversal",
        "momentum_cross", "momentum_tsx_only", "cross_minus_tsx"]

for name, (start, end) in PERIODS.items():
    gross, net = run(prices, members, us_since, start, end)
    print(f"=== {name}: {len(gross)} months formed {gross.index[0]:%Y-%m} to {gross.index[-1]:%Y-%m}")
    print("before costs")
    print(summary(gross[SHOW]))
    print("after costs")
    print(summary(net[SHOW]), "\n")

    # the old way: pretend today's index existed all along
    today = members.copy()
    today[:] = False
    today[now] = True
    old, _ = run(prices, today, us_since, start, end)
    print("same momentum rule on today's 60 stocks (survivors only)")
    print(summary(old[["winners", "losers", "index_ew", "momentum"]]), "\n")

    if name == "development":
        (1 + gross[["winners", "losers", "index_ew"]]).cumprod().plot(title="growth of $1, TSX 60, development period")
        plt.ylabel("$")
        plt.tight_layout()
        plt.savefig("backtest.png")
