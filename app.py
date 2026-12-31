import glob
import importlib.util
import sys
import pandas as pd
import streamlit as st

from data import fetch_prices, ChartCtx
from utils import make_bins, suggest_bin_size

# ── page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Stock Price Distribution",
    page_icon="📈",
    layout="centered",
)

st.title("📈 Stock Price Distribution Analyzer")
st.caption("Enter any ticker to see historical price range probabilities.")

# ── sidebar inputs ────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Settings")
    symbol_input = st.text_input("Ticker symbol", value="7203.T",
                                 help="e.g. 7203.T  2046.T  VOO  AAPL  0700.HK")
    auto_bin = st.checkbox("Auto bin size", value=False,
                           help="Choose a round bin size automatically for the selected ticker")
    bin_size_input = st.number_input("Bin size", min_value=0.01, value=500.0, step=50.0,
                                     disabled=auto_bin)
    field = st.selectbox("Price field", ["close", "open", "high", "low"])
    start = st.date_input("Start date", value=pd.Timestamp("2015-01-01"), max_value=pd.Timestamp.today())
    end   = st.date_input("End date",   value=pd.Timestamp.today(),      max_value=pd.Timestamp.today())
    go    = st.button("Generate Chart", type="primary", use_container_width=True)

# ── auto-discover chart modules ───────────────────────────────────────────────
def load_charts():
    modules = []
    for path in sorted(glob.glob("charts/*.py")):
        name = path.replace("/", ".").replace("\\", ".")[:-3]
        spec = importlib.util.spec_from_file_location(name, path)
        mod  = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        modules.append(mod)
    return modules

# ── session persistence so sorting/downloading never wipes results ───────────
if go:
    cleaned = symbol_input.strip().upper()
    if not cleaned:
        st.warning("Please enter a ticker symbol before generating the chart.")
        st.stop()
    if start >= end:
        st.warning("Start date must be before end date.")
        st.stop()
    st.session_state["active_query"] = {
        "symbol": cleaned,
        "start": str(start),
        "end": str(end),
        "field": field,
        "auto_bin": auto_bin,
        "bin_size": bin_size_input,
    }

active = st.session_state.get("active_query")

# ── main page ─────────────────────────────────────────────────────────────────
if active:
    symbol = active["symbol"]
    with st.spinner(f"Fetching {symbol} ..."):
        prices, stock_name, currency = fetch_prices(symbol, active["start"], active["end"], active["field"])

    if prices is None or len(prices) == 0:
        st.error(f"No data for **{symbol}**. Check the ticker symbol.")
    else:
        effective_bin = suggest_bin_size(prices) if active["auto_bin"] else active["bin_size"]
        try:
            make_bins(prices, effective_bin)
        except ValueError as e:
            st.warning(str(e))
            st.stop()

        st.subheader(f"{stock_name}  ({symbol})" + (f"  ·  {currency}" if currency else ""))

        ctx = ChartCtx(prices, symbol, stock_name, currency, active["field"], active["start"], active["end"], effective_bin)

        def fmt(v):
            return f"{v:,.0f}" if v >= 100 else f"{v:,.2f}"
        cur_label = f" ({currency})" if currency else ""
        pct = float((prices <= prices.iloc[-1]).mean() * 100)
        col1, col2, col3, col4 = st.columns(4)
        col1.metric(f"Current price{cur_label}", fmt(prices.iloc[-1]), f"P{pct:.0f} in range", delta_color="off")
        col2.metric("Trading days",              len(prices))
        col3.metric(f"Min{cur_label}",           fmt(prices.min()))
        col4.metric(f"Max{cur_label}",           fmt(prices.max()))

        st.success(f"Loaded {symbol} (bin size: {effective_bin:g}).")
        st.divider()

        charts = load_charts()
        tabs   = st.tabs([m.TITLE for m in charts])
        for tab, mod in zip(tabs, charts):
            with tab:
                try:
                    mod.render(ctx)
                except Exception as e:
                    st.error(f"Failed to render **{mod.TITLE}**: {e}")
else:
    st.info("👈 Enter a ticker symbol in the sidebar and click **Generate Chart**.")
    st.markdown("""
    **Ticker examples:**
    | Market | Example |
    |---|---|
    | Japan (TSE) | `7203.T` `2046.T` `1655.T` `2569.T` |
    | US stocks / ETF | `AAPL` `VOO` `SPY` |
    | Hong Kong | `0700.HK` |
    | London | `AZN.L` `SHEL.L` |
    | Frankfurt | `BMW.DE` `SAP.DE` |
    | Shanghai | `600519.SS` |
    | Shenzhen | `000858.SZ` |
    """)
