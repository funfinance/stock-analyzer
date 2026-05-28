import matplotlib.pyplot as plt
import streamlit as st

TITLE = "Sparkline"


def render(ctx):
    current_price = ctx.prices.iloc[-1]

    fig, ax = plt.subplots(figsize=(11, 2.5), constrained_layout=True)
    ax.plot(ctx.prices.index, ctx.prices.values, color="gray", linewidth=0.9)
    ax.axhline(current_price, color="navy", linestyle="--", linewidth=1, alpha=0.7)
    ax.set_ylabel(ctx.field.capitalize()); ax.set_xlabel("Date")
    ax.tick_params(axis="x", labelrotation=30, labelsize=7)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.3)

    st.pyplot(fig, width="stretch")
    plt.close(fig)
