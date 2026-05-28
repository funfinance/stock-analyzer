import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from utils import make_bins, build_table, build_year_matrix, get_current_bin

TITLE = "Year Breakdown"


def render(ctx):
    counts, edges = make_bins(ctx.prices, ctx.bin_size)
    table = build_table(counts, edges)
    year_matrix = build_year_matrix(ctx.prices, edges)
    current_bin = get_current_bin(table, ctx.prices.iloc[-1])
    years = year_matrix.columns.tolist()
    year_colors = plt.cm.tab10(np.linspace(0, 0.9, len(years)))

    fig, ax = plt.subplots(figsize=(11, 4), constrained_layout=True)
    bot = np.zeros(len(table))
    for yr, color in zip(years, year_colors):
        vals = year_matrix[yr].values if yr in year_matrix.columns else np.zeros(len(table))
        ax.bar(range(len(table)), vals, bottom=bot, color=color,
               label=str(yr), width=0.85, edgecolor="white", linewidth=0.3)
        bot += vals

    if not current_bin.empty:
        ax.axvline(current_bin.index[0], color="navy", linewidth=1.5, linestyle="--", alpha=0.6)

    ax.set_xticks(range(len(table)))
    ax.set_xticklabels(table["Range"], rotation=40, ha="right", fontsize=7.5)
    ax.set_ylabel("Trading days")
    ax.set_title("Year breakdown per price bin", fontsize=10, pad=6)
    ax.legend(title="Year", fontsize=8, title_fontsize=8,
              ncol=min(len(years), 8), loc="upper center",
              bbox_to_anchor=(0.5, -0.28), bbox_transform=ax.transAxes, frameon=False)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)

    st.pyplot(fig, width="stretch")
    plt.close(fig)
