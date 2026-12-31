import pandas as pd
import streamlit as st
import yfinance as yf


def _fetch_prices_uncached(symbol, start, end, field):
    symbol = str(symbol).strip().upper()
    if not symbol:
        return None, None, None
    end_inclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(start=str(start), end=end_inclusive, auto_adjust=False)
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
    name = info.get("longName") or info.get("shortName") or symbol
    currency = info.get("currency") or ""
    return df[col].dropna(), name, currency


@st.cache_data(ttl=300, show_spinner=False)
def fetch_prices(symbol, start, end, field):
    return _fetch_prices_uncached(symbol, start, end, field)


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
