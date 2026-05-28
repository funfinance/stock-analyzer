import pandas as pd
import yfinance as yf


def fetch_prices(symbol, start, end, field):
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(start=str(start), end=str(end), auto_adjust=False)
    except Exception:
        return None, None, None
    if df.empty:
        return None, None, None
    col = field.capitalize()
    if col not in df.columns:
        return None, None, None
    try:
        info = ticker.info
    except Exception:
        info = {}
    name     = info.get("longName") or info.get("shortName") or symbol
    currency = info.get("currency") or ""
    return df[col].dropna(), name, currency


class ChartCtx:
    def __init__(self, prices, symbol, stock_name, currency, field, start, end, bin_size):
        self.prices     = prices
        self.symbol     = symbol
        self.stock_name = stock_name
        self.currency   = currency
        self.field      = field
        self.start      = start
        self.end        = end
        self.bin_size   = bin_size
