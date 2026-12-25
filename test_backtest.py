import unittest

import pandas as pd

from backtest import pick


class TestPick(unittest.TestCase):
    def setUp(self):
        idx = pd.to_datetime(["2020-01-31", "2020-02-29"])
        self.signal = pd.DataFrame(
            {
                "A": [1.0, 5.0],
                "B": [2.0, 4.0],
                "C": [3.0, 3.0],
                "D": [4.0, 2.0],
                "E": [5.0, 1.0],
                "EXTRA": [100.0, -100.0],
            },
            index=idx,
        )
        self.fwd = pd.DataFrame(
            {
                "A": [0.10, 0.12],
                "B": [0.20, 0.24],
                "C": [0.30, 0.30],
                "D": [0.40, 0.05],
                "E": [0.50, -0.02],
                "EXTRA": [9.99, -9.99],
            },
            index=idx,
        )
        self.cols = ["A", "B", "C", "D", "E"]

    def test_top_picks(self):
        got = pick(self.signal, self.fwd, self.cols, top=True)
        expected = pd.Series([0.45, 0.18], index=self.signal.index)
        pd.testing.assert_series_equal(got, expected)

    def test_bottom_picks(self):
        got = pick(self.signal, self.fwd, self.cols, top=False)
        expected = pd.Series([0.10, -0.02], index=self.signal.index)
        pd.testing.assert_series_equal(got, expected)

    def test_ignores_missing_signal(self):
        signal = self.signal.iloc[[0]].copy()
        signal.loc[signal.index[0], "E"] = float("nan")
        got = pick(signal, self.fwd.iloc[[0]], self.cols, top=True)
        # 4 valid stocks give ranks 0.25..1.0, so only D meets >= 0.8
        expected = pd.Series([0.40], index=signal.index)
        pd.testing.assert_series_equal(got, expected)


if __name__ == "__main__":
    unittest.main()
