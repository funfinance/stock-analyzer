# Stock Price Distribution Analyzer

A statistical visualization tool for stock price distributions. Most brokerage apps and financial platforms (Yahoo Finance, Bloomberg, etc.) show you price charts and fundamentals — but none of them tell you *where the current price sits in its own history*. This tool fills that gap.

## What insight does this give you?

When you're deciding whether to buy a stock, standard tools show you:
- Price chart (what happened)
- P/E ratio, volume, moving averages

What they don't show you:
- **How often has this stock traded at the current price level?** (probability distribution)
- **Is the current price historically cheap or expensive?** (percentile position)
- **Which years drove the price into this range?** (year breakdown)
- **What % of trading days were below/above the current price?** (KDE density)

This tool answers all of the above using historical data — a statistical perspective on entry decisions that most free, consumer-facing platforms don't surface.

## Charts

| Tab | What it shows |
|-----|---------------|
| **Distribution** | Probability histogram — how often each price range occurred, with cumulative % line |
| **Density** | Smooth price distribution curve — what % of trading days were below/above current price |
| **Year Breakdown** | Stacked bar chart — which years contributed to each price bin |
| **Current Bin Pie** | Pie chart — year breakdown specifically for the current price range |
| **Sparkline** | Full price history with current price marked |
| **Data Table** | Raw numbers: count, probability, cumulative % per bin |

## Supported Markets

Data is sourced from yfinance (Yahoo Finance). Use the exchange suffix as follows:

| Market | Suffix | Example |
|--------|--------|---------|
| Japan (TSE) | `.T` | `7203.T`, `1655.T` |
| US stocks / ETF | none | `AAPL`, `VOO`, `SPY` |
| Hong Kong | `.HK` | `0700.HK` |
| London | `.L` | `AZN.L` |
| Frankfurt | `.DE` | `SAP.DE` |
| Shanghai | `.SS` | `600519.SS` |
| Shenzhen | `.SZ` | `000858.SZ` |

> **Note:** Mutual funds and investment trusts (e.g. Japanese 投資信託) are not listed on exchanges and are not supported by yfinance. Use an equivalent listed ETF instead (e.g. `2563.T` for a JPY-denominated S&P 500 ETF).

## Contributing

To add a new chart, create `charts/07_your_chart.py` with two things:

```python
TITLE = "My Chart"   # tab label

def render(ctx):
    # ctx.prices   — price Series
    # ctx.symbol, ctx.stock_name, ctx.currency
    # ctx.field, ctx.start, ctx.end, ctx.bin_size
    ...
```

The file will be picked up automatically — no changes to any other file needed. Use the numeric prefix to control tab order.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## Deploy to Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in
3. Click **New app** → select your repo → set main file to `app.py` → Deploy

No API keys or secrets required.

## Bin size reference

| Price range | Suggested bin size |
|-------------|-------------------|
| < 500 JPY | 5 / 10 |
| 500–5,000 JPY | 50 / 100 |
| > 5,000 JPY | 200 / 500 |
| US stocks (e.g. VOO ~$500) | 10 / 20 |

Aim for 5–20 bins for best readability.
