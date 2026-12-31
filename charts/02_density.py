import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from scipy.stats import gaussian_kde

TITLE = "Density"
_trapz = getattr(np, "trapezoid", np.trapz)


def compute_density(prices, current_price, n_points=500):
    vals = np.asarray(prices, dtype=float)
    vals = vals[np.isfinite(vals)]
    if len(vals) < 2:
        return None
    pmin, pmax = float(vals.min()), float(vals.max())
    pr = pmax - pmin
    if pr <= 0:
        return None
    kde = gaussian_kde(vals, bw_method="scott")
    lo = max(0.0, pmin - pr * 0.1) if pmin >= 0 else pmin - pr * 0.1
    hi = pmax + pr * 0.1
    # Insert current_price directly so left/right integrals share an exact boundary.
    x = np.sort(np.unique(np.append(np.linspace(lo, hi, n_points), float(current_price))))
    y = kde(x)
    ta = float(_trapz(y, x))
    if ta <= 0 or not np.isfinite(ta):
        return None
    mask_l = x <= current_price
    mask_r = x >= current_price
    x_left, y_left = x[mask_l], y[mask_l]
    x_right, y_right = x[mask_r], y[mask_r]
    lp = float(_trapz(y_left, x_left) / ta) if len(x_left) >= 2 else 0.0
    lp = min(max(lp, 0.0), 1.0)
    rp = 1.0 - lp
    emp_pct = float((vals <= current_price).mean())
    return {
        "x": x, "y": y, "y_peak": float(y.max()),
        "x_left": x_left, "y_left": y_left,
        "x_right": x_right, "y_right": y_right,
        "lp": lp, "rp": rp, "emp_pct": emp_pct, "pr": pr,
    }


def render(ctx):
    current_price = float(ctx.prices.iloc[-1])
    res = compute_density(ctx.prices.values, current_price)
    if res is None:
        st.info("Not enough price variation to estimate a density curve.")
        return

    x, y, y_peak = res["x"], res["y"], res["y_peak"]
    x_left, y_left = res["x_left"], res["y_left"]
    x_right, y_right = res["x_right"], res["y_right"]
    lp, rp, emp_pct, pr = res["lp"], res["rp"], res["emp_pct"], res["pr"]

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

    for seg_x, seg_y, txt, col in [
        (x_left, y_left, f"{lp:.1%}", "#8B0000"),
        (x_right, y_right, f"{rp:.1%}", "#1A5C2A"),
    ]:
        if len(seg_x) >= 2:
            xm = float((seg_x[0] + seg_x[-1]) / 2)
            yd = float(np.interp(xm, seg_x, seg_y))
            ax.text(xm, max(yd, y_peak * 0.05) * 0.55, txt,
                    ha="center", fontsize=12, fontweight="bold", color=col)

    ax.set_xlabel(f"{ctx.field.capitalize()} Price"); ax.set_ylabel("Density")
    ax.set_title(f"Price Density  —  KDE below/above current (empirical percentile: {emp_pct:.1%})", fontsize=10)
    ax.legend(fontsize=9, loc="upper left"); ax.set_ylim(bottom=0)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)

    st.pyplot(fig, width="stretch")
    plt.close(fig)
