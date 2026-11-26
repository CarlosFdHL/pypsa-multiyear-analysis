"""Difference of electricity production between two networks, B − A (ported from plot_dispatch_stats_diff.py).

Only production (supply at AC + low voltage) is compared; consumers and storage charging are left out.
Positive contributions are stacked upwards, negative downwards; the black line is the net Δ.
Both networks must cover the same snapshots in the window (e.g. two designs validated on one year).
"""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from multiyear_analysis.plots.dispatch.electricity import (ELECTRICITY, EXCLUDE, MERIT_ORDER_OVERRIDES,
                                                           POWER_SCALE)
from multiyear_analysis.plots.dispatch.grouped_balance import grouped_balance
from multiyear_analysis.plots.dispatch.merit_order import marginal_cost_by_label, merit_sorted
from multiyear_analysis.plots.style.axes import bar_widths, format_time_axis, style_axis
from multiyear_analysis.plots.style.colors import get_color_map, get_hatch_map

SUPPLY_EXCLUDE = EXCLUDE | {"Battery charger", "PHS charger", "H2 electrolysis", "Resistive heater",
                            "Heat pump"}


def production(supply, start, end, scale):
    return grouped_balance(supply, ELECTRICITY, "supply", start, end, SUPPLY_EXCLUDE, scale)


def plot_electricity_dispatch_diff(supply_a, supply_b, capacities_a, start, end, label_a="A", label_b="B",
                                   title=None, figsize=(16, 6), unit_power="GW", fontsize=16,
                                   fontstyle="serif", resample=None, legend_top_n=None,
                                   show_residual=True, threshold=0.5, color_overrides=None):
    """Δ production per technology = network B − network A. Returns (ax, fig)."""
    plt.rcParams.update({"font.family": fontstyle, "font.size": fontsize, "axes.labelsize": fontsize,
                         "xtick.labelsize": fontsize - 1, "ytick.labelsize": fontsize - 1,
                         "legend.fontsize": fontsize - 1})
    scale = POWER_SCALE[unit_power]
    color_map, hatch_map = get_color_map(), get_hatch_map()
    color_map.update(color_overrides or {})

    a, b = production(supply_a, start, end, scale), production(supply_b, start, end, scale)
    if not a.index.equals(b.index):
        raise ValueError("The two networks have different snapshots in the window")
    cols = sorted(set(a.columns) | set(b.columns))
    diff = b.reindex(columns=cols, fill_value=0.0) - a.reindex(columns=cols, fill_value=0.0)
    if resample:
        diff = diff.resample(resample).mean()
    diff = diff.loc[:, diff.abs().mean() >= threshold]
    diff = diff[merit_sorted(diff.columns, marginal_cost_by_label(capacities_a), MERIT_ORDER_OVERRIDES)]

    fig, ax = plt.subplots(figsize=figsize)
    widths = bar_widths(diff.index)
    pos_bottom = pd.Series(0.0, index=diff.index)
    neg_bottom = pd.Series(0.0, index=diff.index)
    drawn = []
    for col in diff.columns:
        for part, bottom in ((diff[col].clip(lower=0), pos_bottom), (diff[col].clip(upper=0), neg_bottom)):
            if part.abs().sum() == 0:
                continue
            ax.bar(diff.index, part, bottom=bottom, width=widths, align="edge", linewidth=0, alpha=0.85,
                   color=color_map.get(col, "#AAAAAA"), hatch=hatch_map.get(col), zorder=2)
            bottom += part
            if col not in drawn:
                drawn.append(col)

    if show_residual:
        ax.plot(diff.index, diff.sum(axis=1).values, color="black", linewidth=1.2, zorder=4)
    ax.axhline(0, color="black", linewidth=0.8, zorder=3)
    ax.set_ylabel(f"Δ production ({unit_power})")
    ax.set_xlim(diff.index[0], diff.index[-1])
    style_axis(ax)
    format_time_axis(ax, diff.index)

    if legend_top_n is not None:
        top = set(diff.abs().sum().nlargest(legend_top_n).index)
        drawn = [c for c in drawn if c in top]
    handles = [Line2D([], [], color="none", label=f"  Δ = {label_b} − {label_a}")]
    handles += [Patch(facecolor=color_map.get(c, "#AAAAAA"), hatch=hatch_map.get(c), edgecolor="grey",
                      alpha=0.85, label=c) for c in drawn]
    if show_residual:
        handles.append(Line2D([0], [0], color="black", linewidth=1.2, label="Net Δ"))
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.02, 1.0), frameon=True, framealpha=0.9)

    if title:
        fig.suptitle(title, fontweight="bold")
    fig.subplots_adjust(left=0.08, right=0.78, top=0.90)
    return ax, fig
