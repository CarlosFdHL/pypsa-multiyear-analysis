"""Axis helpers shared by the time-series plots."""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd


def style_axis(ax):
    """No top/right spines, dashed horizontal grid, arrow heads on the axes."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.yaxis.grid(True, linestyle="--", alpha=0.4, zorder=0)
    ax.set_axisbelow(True)
    ax.plot(0, 1, transform=ax.transAxes, marker="^", color="black",
            markersize=6, clip_on=False, zorder=5, linestyle="none")
    ax.plot(1, 0, transform=ax.transAxes, marker=">", color="black",
            markersize=6, clip_on=False, zorder=5, linestyle="none")


def format_time_axis(ax, index):
    """Date ticks adapted to the plotted span, at most 5 labels."""
    span = index[-1] - index[0] if len(index) > 1 else pd.Timedelta(days=1)
    if span <= pd.Timedelta(days=3):
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d %Hh"))
    else:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=5, prune="both"))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")


def bar_widths(index):
    """Width of each bar in days (matplotlib date units) = time to the next snapshot,
    so that segments of different lengths are drawn with their real duration."""
    if len(index) < 2:
        return [0.125] * len(index)
    gaps = (index[1:] - index[:-1]) / pd.Timedelta(days=1)
    return list(gaps) + [gaps[-1]]


def stack_bars(ax, df, color_map, hatch_map, alpha=0.85, zorders=None):
    """Stacked bars of the columns of df; returns the plotted column names in order."""
    widths = bar_widths(df.index)
    bottom = pd.Series(0.0, index=df.index)
    for col in df.columns:
        ax.bar(df.index, df[col], bottom=bottom, width=widths, align="edge",
               color=color_map.get(col, "#AAAAAA"), hatch=hatch_map.get(col), alpha=alpha,
               linewidth=0, label=col, zorder=(zorders or {}).get(col, 2))
        bottom = bottom + df[col]
    return list(df.columns)
