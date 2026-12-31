import importlib.util
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

import data
import utils

_spec = importlib.util.spec_from_file_location("density_chart", "charts/02_density.py")
_density = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_density)


class StockAnalyzerTests(unittest.TestCase):
    def test_exact_upper_boundary_consistency(self):
        idx = pd.date_range("2024-01-01", periods=4, freq="D")
        prices = pd.Series([100.0, 150.0, 199.0, 200.0], index=idx)
        counts, edges = utils.make_bins(prices, 50.0)
        table = utils.build_table(counts, edges)
        matrix = utils.build_year_matrix(prices, edges)

        self.assertEqual(int(counts.sum()), len(prices))
        self.assertEqual(int(matrix.values.sum()), len(prices))
        cur = utils.get_current_bin(table, 200.0)
        self.assertEqual(len(cur), 1)
        self.assertEqual(int(cur.iloc[0]["Count"]), 1)

    def test_constant_price_and_max_bins_cap(self):
        idx = pd.date_range("2024-01-01", periods=3, freq="D")
        const_prices = pd.Series([100.0, 100.0, 100.0], index=idx)
        counts, edges = utils.make_bins(const_prices, 10.0)
        self.assertEqual(int(counts.sum()), 3)
        self.assertGreater(edges[-1], edges[0])

        wide_prices = pd.Series([0.0, 5000.0], index=pd.date_range("2024-01-01", periods=2))
        with self.assertRaises(ValueError):
            utils.make_bins(wide_prices, 1.0)

    def test_suggest_bin_size_and_year_colors(self):
        self.assertGreaterEqual(utils.suggest_bin_size(pd.Series([10.0, 12.0])), 0.01)
        self.assertGreater(utils.suggest_bin_size(pd.Series([1000.0, 4000.0])), 100.0)

        colors = utils.year_color_map(list(range(2015, 2027)))
        self.assertEqual(len(colors), 12)
        self.assertEqual(len({tuple(c) for c in colors.values()}), 12)

    def test_density_guards_and_non_negative_domain(self):
        self.assertIsNone(_density.compute_density([10.0], 10.0))
        self.assertIsNone(_density.compute_density([10.0, 10.0, 10.0], 10.0))

        res = _density.compute_density([0.5, 1.0, 1.5, 2.0, 2.5], 1.2)
        self.assertIsNotNone(res)
        self.assertGreaterEqual(res["x"].min(), 0.0)
        self.assertAlmostEqual(res["lp"] + res["rp"], 1.0, places=6)

    def test_fetch_prices_inclusive_end_and_symbol_trim(self):
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = pd.DataFrame(
            {"Close": [100.0, 105.0]},
            index=pd.date_range("2025-05-01", periods=2),
        )
        mock_ticker.info = {"shortName": "Apple", "currency": "USD"}
        with patch.object(data.yf, "Ticker", return_value=mock_ticker) as ctor:
            prices, name, cur = data._fetch_prices_uncached("  aapl ", "2025-05-01", "2025-05-02", "close")
        ctor.assert_called_once_with("AAPL")
        _, kwargs = mock_ticker.history.call_args
        self.assertEqual(kwargs["end"], "2025-05-03")
        self.assertEqual(name, "Apple")
        self.assertEqual(cur, "USD")
        self.assertEqual(len(prices), 2)


if __name__ == "__main__":
    unittest.main()
