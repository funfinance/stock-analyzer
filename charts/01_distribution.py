import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import streamlit as st
from utils import make_bins, build_table, get_current_bin

TITLE = "Distribution"


def render(ctx):
    counts, edges = make_bins(ctx.prices, ctx.bin_size)
    table = build_table(counts, edges)
    current_price = ctx.prices.iloc[-1]
    current_bin = get_current_bin(table, current_price)

    fig, ax = plt.subplots(figsize=(11, 5), constrained_layout=True)
    fig.suptitle(f"{ctx.stock_name} ({ctx.symbol})  —  {ctx.field.capitalize()} Price Distribution\n"
                 f"{ctx.start} ~ {ctx.end}  |  bin={ctx.bin_size}  |  n={len(ctx.prices)} days",
                 fontsize=11, fontweight="bold")

    colors = plt.cm.RdYlGn(np.linspace(0.15, 0.85, len(table)))
    bars = ax.bar(range(len(table)), table["Probability"] * 100,
                  color=colors, edgecolor="white", linewidth=0.5, width=0.85)
    y_max = (table["Probability"] * 100).max()

    for bar, (_, row) in zip(bars, table.iterrows()):
        if row["Probability"] >= 0.02:
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + y_max * 0.01,
                    f"{row['Probability']:.1%}", ha="center", va="bottom", fontsize=7)

    if not current_bin.empty:
        idx = current_bin.index[0]
        bars[idx].set_edgecolor("navy"); bars[idx].set_linewidth(2.5)
        ax.annotate(f"Now: {current_price:.1f}",
                    xy=(idx, bars[idx].get_height()),
                    xytext=(min(idx+1, len(table)-1), bars[idx].get_height() + y_max*0.08),
                    arrowprops=dict(arrowstyle="->", color="navy", lw=1.4),
                    fontsize=9, color="navy", fontweight="bold")

    ax.set_xticks(range(len(table)))
    ax.set_xticklabels(table["Range"], rotation=40, ha="right", fontsize=7.5)
    ax.set_ylabel("Probability (%)"); ax.set_ylim(0, y_max * 1.25)
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f%%"))
    ax.grid(axis="y", alpha=0.3)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)

    ax2 = ax.twinx()
    ax2.plot(range(len(table)), table["Cumulative"] * 100,
             color="steelblue", linewidth=2, marker="o", markersize=3)
    ax2.set_ylabel("Cumulative (%)", color="steelblue")
    ax2.tick_params(axis="y", labelcolor="steelblue")
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_ylim(0, 115)
    for h in [50, 80]:
        ax2.axhline(h, color="steelblue", linestyle="--", alpha=0.3, linewidth=1)

    st.pyplot(fig, width="stretch")
    plt.close(fig)
