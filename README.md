# TSX 60 momentum vs. reversal

Do past winners on the TSX 60 keep winning, and is it different for stocks that are also listed in the US?

Run in this order:

1. `python main.py` downloads prices for every stock that was in the index since 2011. Months from 2021 on go into `sealed/`.
2. `python membership.py` rebuilds the index month by month from `index_changes.csv`.
3. `python cross_listed.py` marks which stocks were listed in the US, and since when.
4. `python backtest.py` runs the development (to 2016) and validation (2017 to 2020) periods.
5. `python final_test.py` opens 2021 to 2025. Once, at the end.

`strategy.py` holds the rules. `build_archive.py` rebuilds `archive_prices.csv`, the backup prices for stocks Yahoo no longer has.

Rows marked `inferred` in `index_changes.csv` still need a source.
