import matplotlib.pyplot as plt
import streamlit as st
from utils import make_bins, build_table, build_year_matrix, get_current_bin, year_color_map

TITLE = "Current Bin Pie"


def render(ctx):
    counts, edges = make_bins(ctx.prices, ctx.bin_size)
    table = build_table(counts, edges)
    year_matrix = build_year_matrix(ctx.prices, edges)
    current_bin = get_current_bin(table, ctx.prices.iloc[-1])
    years = year_matrix.columns.tolist()
    color_map = year_color_map(years)

    if current_bin.empty:
        st.info("No historical records in the current price bin.")
        return

    bin_idx = current_bin.index[0]
    pie_vals = {yr: int(year_matrix.loc[bin_idx, yr])
                for yr in years
                if yr in year_matrix.columns and year_matrix.loc[bin_idx, yr] > 0}
    if not pie_vals:
        st.info("No historical records in the current price bin.")
        return

    fig, ax = plt.subplots(figsize=(7, 7), constrained_layout=True)
    labels = [str(yr) for yr in pie_vals]
    sizes  = list(pie_vals.values())
    colors = [color_map[int(l)] for l in labels]
    ax.pie(sizes, labels=labels, colors=colors,
           autopct="%1.1f%%", startangle=90,
           textprops={"fontsize": 9})
    ax.set_title(f"Current price bin  {current_bin.iloc[0]['Range']}\nYear distribution",
                 fontsize=11)

    st.pyplot(fig, width="stretch")
    plt.close(fig)
