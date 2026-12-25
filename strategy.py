# the rules. backtest.py and final_test.py both use these, so they can't drift apart
import pandas as pd
import statsmodels.api as sm

COST = 0.0010   # 10 bps every time a dollar is bought or sold


def signals(prices):
    # each row is the end of a month, so shift(1) is one month ago
    return {
        "mom_12_2": prices.shift(1) / prices.shift(12) - 1,   # past year, skipping the latest month
        "mom_no_skip": prices / prices.shift(12) - 1,         # past year, latest month included
        "last_month": prices.pct_change(fill_method=None),
    }


def pick(signal, allowed, top):
    # equal weight the top (or bottom) 20% of the stocks allowed that month
    r = signal.where(allowed).rank(axis=1, pct=True)
    if top:
        return r > 0.8
    return r <= 0.2


def month_cost(chosen):
    # total buying and selling needed to get from last month's portfolio to this one
    weights = chosen.div(chosen.sum(axis=1), axis=0).fillna(0)
    traded = (weights - weights.shift(1).fillna(0)).abs().sum(axis=1)
    return traded * COST


def newey_west(x):
    # t-stat of the average return, allowing for months that are related to each other
    x = x.dropna()
    lags = int(4 * (len(x) / 100) ** (2 / 9))
    fit = sm.OLS(x.values, [1] * len(x)).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return fit.tvalues[0]


def summary(table):
    growth = (1 + table).cumprod()
    return pd.DataFrame({
        "avg_monthly": table.mean() * 100,
        "t": table.mean() / (table.std() / len(table) ** 0.5),
        "t_newey_west": table.apply(newey_west),
        "vol_annual": table.std() * 12 ** 0.5 * 100,
        "sharpe": table.mean() / table.std() * 12 ** 0.5,
        "max_dd": (growth / growth.cummax() - 1).min() * 100,
    }).round(2)


# name: (signal, group, top 20% or bottom 20%)
PORTFOLIOS = {
    "winners": ("mom_12_2", "all", True),
    "losers": ("mom_12_2", "all", False),
    "winners_no_skip": ("mom_no_skip", "all", True),
    "losers_no_skip": ("mom_no_skip", "all", False),
    "last_month_losers": ("last_month", "all", False),
    "last_month_winners": ("last_month", "all", True),
    "cross_winners": ("mom_12_2", "cross", True),
    "cross_losers": ("mom_12_2", "cross", False),
    "tsx_only_winners": ("mom_12_2", "tsx_only", True),
    "tsx_only_losers": ("mom_12_2", "tsx_only", False),
}

# name: (buy this, short this)
SPREADS = {
    "momentum": ("winners", "losers"),
    "momentum_no_skip": ("winners_no_skip", "losers_no_skip"),
    "reversal": ("last_month_losers", "last_month_winners"),
    "momentum_cross": ("cross_winners", "cross_losers"),
    "momentum_tsx_only": ("tsx_only_winners", "tsx_only_losers"),
    "cross_minus_tsx": ("momentum_cross", "momentum_tsx_only"),
}


def run(prices, members, us_since, start, end):
    # members: True where a stock was in the index at that month end
    # us_since: first month each stock was listed in the US, missing if never
    in_us = members.copy()
    for t in members:
        in_us[t] = members.index >= us_since[t] if t in us_since else False
    groups = {"all": members, "cross": members & in_us, "tsx_only": members & ~in_us}

    sig = signals(prices)
    next_month = prices.pct_change(fill_method=None).shift(-1)

    gross = pd.DataFrame({"index_ew": next_month.where(members).mean(axis=1)})
    cost = pd.DataFrame({"index_ew": 0.0}, index=gross.index)

    for name, (signal, group, top) in PORTFOLIOS.items():
        chosen = pick(sig[signal], groups[group], top)
        gross[name] = next_month.where(chosen).mean(axis=1)
        cost[name] = month_cost(chosen)

    for name, (buy, short) in SPREADS.items():
        gross[name] = gross[buy] - gross[short]
        cost[name] = cost[buy] + cost[short]   # both sides have to trade

    # a portfolio formed at the end of month t earns month t+1
    gross = gross.loc[start:end].dropna()
    return gross, gross - cost.loc[gross.index]
