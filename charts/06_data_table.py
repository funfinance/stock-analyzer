import streamlit as st
from utils import make_bins, build_table

TITLE = "Data Table"


def render(ctx):
    counts, edges = make_bins(ctx.prices, ctx.bin_size)
    table = build_table(counts, edges)

    display = table[["Range", "Count", "Probability", "Cumulative"]].copy()
    display["Probability"] = display["Probability"] * 100
    display["Cumulative"]  = display["Cumulative"] * 100
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        column_config={
            "Count": st.column_config.NumberColumn("Count", format="%d"),
            "Probability": st.column_config.NumberColumn("Probability", format="%.2f%%"),
            "Cumulative": st.column_config.NumberColumn("Cumulative", format="%.2f%%"),
        },
    )
    csv = display.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download CSV",
        data=csv,
        file_name=f"{ctx.symbol}_{ctx.field}_distribution.csv",
        mime="text/csv",
    )
