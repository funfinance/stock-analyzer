import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from utils import make_bins, build_table, build_year_matrix, get_current_bin

TITLE = "Current Bin Pie"


def render(ctx):
    counts, edges = make_bins(ctx.prices, ctx.bin_size)
    table = build_table(counts, edges)
    year_matrix = build_year_matrix(ctx.prices, edges)
    current_bin = get_current_bin(table, ctx.prices.iloc[-1])
    years = year_matrix.columns.tolist()
    year_colors = plt.cm.tab10(np.linspace(0, 0.9, len(years)))
    color_map = {yr: year_colors[i] for i, yr in enumerate(years)}

    fig, ax = plt.subplots(figsize=(7, 7), constrained_layout=True)
    if not current_bin.empty:
        bin_idx  = current_bin.index[0]
        pie_vals = {yr: int(year_matrix.loc[bin_idx, yr])
                    for yr in years
                    if yr in year_matrix.columns and year_matrix.loc[bin_idx, yr] > 0}
        if pie_vals:
            labels = [str(yr) for yr in pie_vals]
            sizes  = list(pie_vals.values())
            colors = [color_map[int(l)] for l in labels]
            ax.pie(sizes, labels=labels, colors=colors,
                   autopct="%1.1f%%", startangle=90,
                   textprops={"fontsize": 9})
            ax.set_title(f"Current price bin  {current_bin.iloc[0]['Range']}\nYear distribution",
                         fontsize=11)
        else:
            ax.axis("off")
    else:
        ax.axis("off")

    st.pyplot(fig, width="stretch")
    plt.close(fig)
