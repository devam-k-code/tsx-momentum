import importlib
import sys
import unittest
from unittest.mock import patch


class TestMainImport(unittest.TestCase):
    def test_import_does_not_download(self):
        # drop any cached copy so import runs top-level code
        sys.modules.pop("main", None)
        with patch("requests.get") as mock_get:
            with patch("yfinance.download") as mock_download:
                main = importlib.import_module("main")
        mock_get.assert_not_called()
        mock_download.assert_not_called()
        self.assertTrue(callable(main.main))


if __name__ == "__main__":
    unittest.main()
