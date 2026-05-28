import numpy as np
import pandas as pd


def make_bins(prices, bin_size):
    lo = np.floor(prices.min() / bin_size) * bin_size
    hi = np.ceil(prices.max()  / bin_size) * bin_size
    edges = np.arange(lo, hi + bin_size, bin_size)
    counts, edges = np.histogram(prices, bins=edges)
    return counts, edges


def build_table(counts, edges):
    total = counts.sum()
    rows, cumulative = [], 0.0
    for i, c in enumerate(counts):
        prob = c / total if total > 0 else 0
        cumulative += prob
        rows.append({"Range": f"{edges[i]:.1f} – {edges[i+1]:.1f}",
                     "lower": edges[i], "upper": edges[i+1],
                     "Count": int(c),
                     "Probability": round(prob, 4),
                     "Cumulative": round(cumulative, 4)})
    return pd.DataFrame(rows)


def build_year_matrix(prices, edges):
    tmp = pd.DataFrame({"price": prices.values}, index=prices.index)
    tmp.index = pd.to_datetime(tmp.index).tz_localize(None)
    tmp["year"] = tmp.index.year
    tmp["bin"]  = pd.cut(tmp["price"], bins=edges, labels=False, right=False)
    matrix = tmp.groupby(["bin", "year"], observed=True).size().unstack(fill_value=0)
    return matrix.reindex(range(len(edges) - 1), fill_value=0)


def get_current_bin(table, current_price):
    return table[(table["lower"] <= current_price) & (table["upper"] > current_price)]
