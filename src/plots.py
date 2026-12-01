"""Charts for the README and notebook. One accent hue per series, recessive axes."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#9c9c9c"
INK, INK_2 = "#191919", "#666666"
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
    "axes.edgecolor": "#cccccc", "axes.labelcolor": INK_2, "axes.titlecolor": INK,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#ececec",
    "grid.linewidth": 0.8, "axes.axisbelow": True, "xtick.color": INK_2, "ytick.color": INK_2,
    "font.size": 10, "legend.frameon": False, "lines.linewidth": 2,
})


def _note(fig, text="Source: Central Bank of Kenya, Mobile Payments statistics"):
    fig.text(0.01, -0.02, text, fontsize=8, color=INK_2)


def growth(d: pd.DataFrame, path):
    """Accounts and agents since 2007 - two panels, never a dual axis."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    axes[0].plot(d.index, d["registered_accounts_mn"], color=BLUE)
    axes[0].set(title="Registered mobile money accounts", ylabel="Millions")
    axes[1].plot(d.index, d["active_agents"] / 1000, color=AQUA)
    axes[1].set(title="Active mobile money agents", ylabel="Thousands")
    for ax, col, fmt in [(axes[0], "registered_accounts_mn", "{:.1f}M"), (axes[1], "active_agents", "{:,.0f}k")]:
        last = d.index[-1]
        v = d[col].iloc[-1] / (1000 if col == "active_agents" else 1)
        ax.annotate(fmt.format(v), (last, v), xytext=(-14, 12), textcoords="offset points",
                    ha="right", fontsize=9, color=INK)
    fig.tight_layout()
    _note(fig)
    fig.savefig(path)
    plt.close(fig)


def value_trend(d: pd.DataFrame, path, start="2015"):
    s = d["agent_cico_value_ksh_bn"].loc[start:]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(s.index, s, color=BLUE, lw=1.4, alpha=0.45, label="Monthly value")
    ax.plot(s.index, s.rolling(12).mean(), color=BLUE, lw=2.4, label="12-month average")
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"), color=GREY, alpha=0.15, lw=0)
    ax.text(pd.Timestamp("2020-04-15"), s.max() * 0.97, "COVID\nshock", ha="center", va="top", fontsize=8, color=INK_2)
    ax.set(title="Agent cash-in/cash-out value has stalled since 2022",
           ylabel="KSh billions per month")
    ax.legend(loc="upper left")
    fig.tight_layout()
    _note(fig)
    fig.savefig(path)
    plt.close(fig)


def squeeze(d: pd.DataFrame, path, start="2015"):
    """Three ratios as small multiples."""
    x = d.loc[start:]
    panels = [("txn_per_agent", "Transactions per agent per month", "{:,.0f}", AQUA),
              ("value_per_account_ksh", "Cash-in/out value per account (KSh/month)", "{:,.0f}", BLUE),
              ("value_per_txn_ksh", "Average transaction size (KSh)", "{:,.0f}", ORANGE)]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    for ax, (col, title, fmt, c) in zip(axes, panels):
        r = x[col].rolling(12).mean()
        ax.plot(x.index, x[col], color=c, lw=1, alpha=0.35)
        ax.plot(x.index, r, color=c, lw=2.2)
        ax.set_title(title, fontsize=10.5)
        ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.xaxis.set_major_locator(mdates.YearLocator(3))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.set_xlim(x.index[0], x.index[-1] + pd.DateOffset(months=22))
        ax.annotate(fmt.format(r.iloc[-1]), (x.index[-1], r.iloc[-1]), xytext=(5, 0),
                    textcoords="offset points", ha="left", va="center", fontsize=9, color=INK)
    fig.suptitle("More agents and accounts, but each one handles less cash (12-month averages)",
                 fontweight="bold", fontsize=12, x=0.01, ha="left", color=INK)
    fig.tight_layout()
    _note(fig)
    fig.savefig(path)
    plt.close(fig)


def seasonality(total: pd.Series, per_day: pd.Series, path):
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True)
    for ax, s, title in [(axes[0], total, "Monthly total"), (axes[1], per_day, "Per day (calendar effect removed)")]:
        vals = (s.values - 1) * 100
        colors = [ORANGE if m in (2, 12) else BLUE for m in s.index]
        ax.bar(months, vals, color=colors, width=0.62)
        ax.axhline(0, color="#999999", lw=1)
        ax.set_title(title)
        ax.grid(axis="x", visible=False)
        for i, v in enumerate(vals):
            if s.index[i] in (2, 12):
                ax.text(i, v + (0.4 if v >= 0 else -0.4), f"{v:+.1f}%", ha="center",
                        va="bottom" if v >= 0 else "top", fontsize=9, color=INK)
    axes[0].set_ylabel("% above / below the 12-month trend")
    axes[0].set_ylim(-6, 9.5)
    fig.suptitle("December is a real peak; February's dip is just a short month (2015-2025 average)",
                 fontweight="bold", fontsize=12, x=0.01, ha="left", color=INK)
    fig.tight_layout()
    _note(fig)
    fig.savefig(path)
    plt.close(fig)


def backtest_bars(summary: pd.DataFrame, chosen: str, path):
    s = summary["Average error (MAPE %)"].sort_values()
    fig, ax = plt.subplots(figsize=(8, 3.4))
    colors = [BLUE if n == chosen else GREY for n in s.index]
    ax.barh(s.index[::-1], s.values[::-1], color=colors[::-1], height=0.55)
    for i, v in enumerate(s.values[::-1]):
        ax.text(v + 0.1, i, f"{v:.1f}%", va="center", fontsize=9, color=INK)
    ax.grid(axis="y", visible=False)
    ax.set(title="Forecast error on 4 unseen 12-month periods (lower is better)",
           xlabel="Average absolute % error (MAPE)")
    fig.savefig(path)
    plt.close(fig)


def fan(actual: pd.Series, fc: pd.DataFrame, title: str, ylabel: str, path, show_from="2022-01-01"):
    a = actual.loc[show_from:]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(a.index, a, color=INK_2, lw=1.8, label="Actual")
    joined = pd.concat([a.iloc[-1:], fc["forecast"]])
    ax.fill_between(fc.index, fc["lower_95"], fc["upper_95"], color=BLUE, alpha=0.12, lw=0, label="95% range")
    ax.fill_between(fc.index, fc["lower_80"], fc["upper_80"], color=BLUE, alpha=0.25, lw=0, label="80% range")
    ax.plot(joined.index, joined.values, color=BLUE, lw=2.2, label="Forecast")
    ax.axvline(a.index[-1], color="#cccccc", lw=1, ls="--")
    ax.set(title=title, ylabel=ylabel)
    ax.legend(loc="upper left", ncols=4)
    fig.tight_layout()
    _note(fig, "Source: Central Bank of Kenya; forecast by author (ARIMA on log value per day)")
    fig.savefig(path)
    plt.close(fig)
