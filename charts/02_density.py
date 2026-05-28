import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from scipy.stats import gaussian_kde

TITLE = "Density"


def render(ctx):
    current_price = ctx.prices.iloc[-1]
    kde = gaussian_kde(ctx.prices.values, bw_method="scott")
    pr  = ctx.prices.max() - ctx.prices.min()
    x   = np.linspace(ctx.prices.min() - pr*0.1, ctx.prices.max() + pr*0.1, 500)
    y   = kde(x); y_peak = y.max()

    x_left,  y_left  = x[x <= current_price], y[x <= current_price]
    x_right, y_right = x[x >= current_price], y[x >= current_price]
    ta = np.trapezoid(y, x)
    lp = np.trapezoid(y_left,  x_left)  / ta
    rp = np.trapezoid(y_right, x_right) / ta

    fig, ax = plt.subplots(figsize=(11, 4), constrained_layout=True)
    ax.fill_between(x_left,  y_left,  alpha=0.55, color="#E07070", label=f"Below  {lp:.1%}")
    ax.fill_between(x_right, y_right, alpha=0.55, color="#5BBF6A", label=f"Above  {rp:.1%}")
    ax.plot(x, y, color="dimgray", linewidth=1.5)
    ax.axvline(current_price, color="navy", linewidth=1.8, linestyle="--")

    now_offset = pr * 0.15 if current_price < ctx.prices.max() - pr * 0.2 else -pr * 0.15
    ax.annotate(f"Now\n{current_price:.1f}",
                xy=(current_price, y_peak * 0.3),
                xytext=(current_price + now_offset, y_peak * 0.6),
                color="navy", fontsize=8.5, fontweight="bold",
                ha="left" if now_offset > 0 else "right",
                arrowprops=dict(arrowstyle="->", color="navy", lw=1.4))

    for xm, yd, txt, col in [
        ((x.min()+current_price)/2, float(kde(np.array([(x.min()+current_price)/2]))[0]), f"{lp:.1%}", "#8B0000"),
        ((current_price+x.max())/2, float(kde(np.array([(current_price+x.max())/2]))[0]), f"{rp:.1%}", "#1A5C2A"),
    ]:
        ax.text(xm, max(yd, y_peak*0.05)*0.55, txt,
                ha="center", fontsize=12, fontweight="bold", color=col)

    ax.set_xlabel(f"{ctx.field.capitalize()} Price"); ax.set_ylabel("Density")
    ax.set_title("Price Density  —  historical % below / above current price", fontsize=10)
    ax.legend(fontsize=9, loc="upper left"); ax.set_ylim(bottom=0)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)

    st.pyplot(fig, width="stretch")
    plt.close(fig)
