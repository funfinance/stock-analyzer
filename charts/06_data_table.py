import streamlit as st
from utils import make_bins, build_table

TITLE = "Data Table"


def render(ctx):
    counts, edges = make_bins(ctx.prices, ctx.bin_size)
    table = build_table(counts, edges)

    display = table[["Range", "Count", "Probability", "Cumulative"]].copy()
    display["Probability"] = display["Probability"].map("{:.2%}".format)
    display["Cumulative"]  = display["Cumulative"].map("{:.2%}".format)
    st.dataframe(display, width="stretch", hide_index=True)
