# the final test, 2021 to 2025. meant to be run ONCE, after the rules are frozen.
# it refuses to run if there are uncommitted changes or if it has been run before.
import os
import subprocess
from datetime import datetime

import pandas as pd

from strategy import run, summary

LOG = "final_test_log.txt"
SENTENCE = "my rules are frozen"

if os.path.exists(LOG):
    raise SystemExit("already run, the result is in " + LOG)

changed = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout
if changed.strip():
    raise SystemExit("commit your changes first, so the frozen rules are on record:\n" + changed)

if input(f'This opens the sealed years for good. Type "{SENTENCE}" to go on: ') != SENTENCE:
    raise SystemExit("not run")

before = pd.read_csv("tsx60_monthly.csv", index_col=0, parse_dates=True)
sealed = pd.read_csv("sealed/do_not_open.csv", index_col=0, parse_dates=True)
prices = pd.concat([before, sealed])

members = pd.read_csv("membership.csv", index_col=0, parse_dates=True)
us_since = pd.read_csv("cross_listed.csv", parse_dates=["us_since"]).set_index("ticker")["us_since"]
members = members.reindex(prices.index, fill_value=False)
prices = prices.reindex(columns=members.columns)

# formed dec 2020 to nov 2025, earns jan 2021 to dec 2025
gross, net = run(prices, members, us_since, "2020-12-01", "2025-11-01")
result = f"""run on {datetime.now():%Y-%m-%d %H:%M}, {len(gross)} months

before costs
{summary(gross)}

after costs
{summary(net)}
"""
with open(LOG, "w") as f:
    f.write(result)
print(result)
