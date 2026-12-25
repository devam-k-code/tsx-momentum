import pandas as pd
import matplotlib.pyplot as plt

def pick(signal, fwd, cols, top=True):
    r = signal[cols].rank(axis=1, pct=True)
    chosen = r >= 0.8 if top else r <= 0.2
    return fwd[cols][chosen].mean(axis=1)


def main():
    prices = pd.read_csv("tsx60_monthly.csv", index_col=0, parse_dates=True)
    cross = set(pd.read_csv("cross_listed.csv")["ticker"])

    rets = prices.pct_change(fill_method=None)
    mom = prices.shift(1) / prices.shift(12) - 1   # 12-1 momentum
    fwd = rets.shift(-1)                           # next month's return

    all_cols = list(prices.columns)
    cross_cols = [t for t in all_cols if t in cross]
    only_cols = [t for t in all_cols if t not in cross]

    res = pd.DataFrame({
        "momentum": pick(mom, fwd, all_cols),
        "reversal": pick(rets, fwd, all_cols, top=False),
        "tsx60_ew": fwd[all_cols].mean(axis=1),
        "mom_cross": pick(mom, fwd, cross_cols),
        "mom_tsx_only": pick(mom, fwd, only_cols),
    }).dropna()

    growth = (1 + res).cumprod()

    print(f"{res.index[0]:%Y-%m} to {res.index[-1]:%Y-%m}, {len(res)} months")
    print(f"cross-listed: {len(cross_cols)} stocks, tsx only: {len(only_cols)} stocks\n")
    print(pd.DataFrame({
        "avg_monthly": res.mean(),
        "vol_annual": res.std() * 12 ** 0.5,
        "max_dd": (growth / growth.cummax() - 1).min(),
        "total": growth.iloc[-1] - 1,
    }).round(4))

    growth.plot(title="growth of $1, TSX 60")
    plt.ylabel("$")
    plt.tight_layout()
    plt.savefig("backtest.png")
    print("\nsaved backtest.png")


if __name__ == "__main__":
    main()
