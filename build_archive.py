# prices for stocks that left the index and are hard to get from yahoo now
# two people uploaded old yahoo downloads to github, this turns them into
# one monthly file. only used for stocks yahoo returns nothing for.
import pandas as pd

ADJ = "https://raw.githubusercontent.com/antoinecarme/TimeSeriesData/master/YahooFinance/tsx/yahoo_{}.TO.csv"
RAW = "https://raw.githubusercontent.com/hodacnghia/Graduation-thesis/master/dulieuTSX/{}.TO.csv"

# ADJ has dividends in it but only covers aug 2011 to june 2016
adj_tickers = ["AGU", "BBD-B", "CAR-UN", "ECA", "ELD", "G", "HSE", "IMG", "IMN",
               "NXY", "POT", "SC", "SJR-B", "SNC", "TA", "YRI"]
# RAW covers 2008 to april 2018 but leaves dividends out
raw_tickers = ["AQN", "ARX", "BB", "CPG", "ECA", "ERF", "G", "HSE", "IMG",
               "IPL", "SNC", "TA"]

returns = {}
for t in adj_tickers:
    d = pd.read_csv(ADJ.format(t), parse_dates=["Date"]).set_index("Date")["Adj_Close"]
    monthly = d.sort_index().resample("MS").last()
    returns[t] = monthly[:"2016-06"].pct_change(fill_method=None)   # july 2016 is only half a month

for t in raw_tickers:
    d = pd.read_csv(RAW.format(t))
    d.index = pd.to_datetime(d["<DTYYYYMMDD>"].astype(str))
    monthly = d["<Close>"].sort_index().resample("MS").last()
    r = monthly[:"2018-04"].pct_change(fill_method=None)
    # use the return with dividends when there is one, the raw one when there isn't
    returns[t] = returns[t].combine_first(r) if t in returns else r

returns = pd.DataFrame(returns).sort_index()
returns.loc["2009-12-01", "ECA"] = 0   # cenovus was split off that month, not a real 40% loss

# turn returns back into a price level starting at 100
prices = 100 * (1 + returns.fillna(0)).cumprod()
for t in prices:
    first = returns[t].first_valid_index()
    last = returns[t].last_valid_index()
    month_before = first - pd.DateOffset(months=1)
    prices.loc[prices.index < month_before, t] = None
    prices.loc[prices.index > last, t] = None

prices.columns = [t + ".TO" for t in prices]
prices.to_csv("archive_prices.csv")
print(prices.notna().sum())
