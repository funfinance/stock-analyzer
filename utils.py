import math
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

MAX_BINS = 200


def suggest_bin_size(prices, target_bins=12):
    """Pick a clean 1/2/5 * 10^k bin size for the observed price range."""
    span = float(prices.max() - prices.min())
    if span <= 0 or target_bins <= 0:
        return 1.0
    raw = span / target_bins
    exp = math.floor(math.log10(raw))
    base = 10 ** exp
    frac = raw / base
    if frac <= 1.5:
        step = 1.0 * base
    elif frac <= 3.5:
        step = 2.0 * base
    elif frac <= 7.5:
        step = 5.0 * base
    else:
        step = 10.0 * base
    return max(0.01, round(step, 4))


def make_bins(prices, bin_size):
    if len(prices) == 0:
        raise ValueError("Price series is empty.")
    if bin_size <= 0 or not math.isfinite(bin_size):
        raise ValueError("Bin size must be a positive finite number.")
    pmin = float(prices.min())
    pmax = float(prices.max())
    lo = float(np.floor(pmin / bin_size) * bin_size)
    hi = float(np.floor(pmax / bin_size + 1) * bin_size)
    n_bins = int(round((hi - lo) / bin_size))
    if n_bins < 1:
        n_bins = 1
        hi = lo + bin_size
    if n_bins > MAX_BINS:
        raise ValueError(f"Too many bins ({n_bins} > {MAX_BINS}); increase Bin size.")
    edges = np.linspace(lo, hi, n_bins + 1)
    counts, edges = np.histogram(prices, bins=edges)
    return counts, edges


def build_table(counts, edges):
    total = counts.sum()
    rows, cumulative = [], 0.0
    for i, c in enumerate(counts):
        prob = c / total if total > 0 else 0.0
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
    # Match np.histogram's closed upper edge so exact-maximum prices are never dropped.
    tmp["bin"] = pd.cut(tmp["price"], bins=edges, labels=False, right=False)
    at_upper = tmp["bin"].isna() & np.isclose(tmp["price"], edges[-1])
    tmp.loc[at_upper, "bin"] = len(edges) - 2
    matrix = tmp.groupby(["bin", "year"], observed=True).size().unstack(fill_value=0)
    return matrix.reindex(range(len(edges) - 1), fill_value=0)


def get_current_bin(table, current_price):
    hit = table[(table["lower"] <= current_price) & (table["upper"] > current_price)]
    if hit.empty and len(table) > 0 and np.isclose(current_price, table["upper"].iloc[-1]):
        return table.iloc[[-1]]
    return hit


def year_color_map(years):
    """Assign distinct colors across multi-decade ranges (avoid tab10 collisions)."""
    n = len(years)
    if n == 0:
        return {}
    cmap = plt.cm.tab20 if n <= 20 else plt.cm.turbo
    if n == 1:
        return {years[0]: cmap(0.0)}
    return {yr: cmap(i / (n - 1) if n > 20 else i % 20) for i, yr in enumerate(years)}
