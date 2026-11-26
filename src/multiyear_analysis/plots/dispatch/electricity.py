"""Electricity dispatch figure (ported from mscthesis plot_dispatch_stats_bar.py).

Row 0  electricity supply (+) and withdrawal (-) per technology at AC + low voltage buses
Row 1  battery state of charge, one y axis per battery carrier
Row 2  hydro reservoir, PHS and H2 state of charge, each with its own y axis

Changes with respect to the thesis version:
  - data from supply/withdrawal_by_carrier (no network needed); raw carrier names grouped with the
    fixed carrier groups (H2 turbines and fuel cells are no longer dropped as "relation")
  - battery charge/discharge labelled by direction from the same data (no separate link series)
  - bar widths and shedding energy use the real snapshot durations (correct for segmented networks)
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from multiyear_analysis.metrics.energy_balance import BUS_CARRIER_GROUPS, balance_energy
from multiyear_analysis.plots.dispatch.grouped_balance import drop_small, grouped_balance
from multiyear_analysis.plots.dispatch.merit_order import marginal_cost_by_label, merit_sorted
from multiyear_analysis.plots.dispatch.storage_levels import (energy_capacity,
                                                              energy_capacity_by_carrier,
                                                              soc_by_carrier, soc_series)
from multiyear_analysis.plots.style.axes import format_time_axis, stack_bars, style_axis
from multiyear_analysis.plots.style.colors import get_color_map, get_hatch_map

POWER_SCALE = {"MW": 1.0, "GW": 1e-3, "TW": 1e-6}
ENERGY_SCALE = {"MWh": 1.0, "GWh": 1e-3, "TWh": 1e-6}

ELECTRICITY = BUS_CARRIER_GROUPS["electricity"]
EXCLUDE = {"Heat shedding", "relation", "El. distribution grid", "Gas pipeline"}

MERIT_ORDER_OVERRIDES = {
    "Battery discharger": 500, "Battery charger": 199, "PHS charger": 9999, "PHS discharger": 499,
    "Resistive heater": 100, "H2 electrolysis": 200, "Fuel cell": 300, "H2 Turbine": 400,
    "Load shedding": 10000,
}

SOC_COLORS = ["#1B5E20", "#E65100", "#1565C0", "#6A1B9A", "#B71C1C",
              "#004D40", "#F9A825", "#37474F", "#AD1457", "#00695C"]


def is_battery(c):
    return "battery" in c and "home" not in c


def is_hydro(c):
    return c in {"hydro", "reservoir"}


def is_phs(c):
    return c in {"phs", "pumped hydro storage", "pumped-hydro"}


def is_h2(c):
    return "h2" in c


def electricity_frames(supply, withdrawal, start, end, scale, threshold, resample=None):
    """(supply, demand) per technology in plot units; demand negative."""
    sup = grouped_balance(supply, ELECTRICITY, "supply", start, end, EXCLUDE, scale)
    dem = -grouped_balance(withdrawal, ELECTRICITY, "withdrawal", start, end, EXCLUDE, scale)
    if resample:
        sup, dem = sup.resample(resample).mean(), dem.resample(resample).mean()
    return drop_small(sup, threshold), drop_small(dem, threshold)


def print_load_shedding(supply, snapshots, start, end):
    energy = balance_energy(supply, snapshots, ELECTRICITY, start, end)
    shed = energy[[c for c in energy.index if c == "elec load"]].sum()
    print(f"[LOAD SHEDDING]  {start} -> {end} | total = {shed / 1e6:.4f} TWh")


def _soc_axis(ax_base, i, step, side_counts):
    """First series on the base axis, the rest on twin axes alternating left/right."""
    if i == 0:
        return ax_base
    ax = ax_base.twinx()
    side = "left" if i % 2 == 0 else "right"
    offset = side_counts[side] * step
    side_counts[side] += 1
    if side == "left":
        ax.yaxis.set_label_position("left")
        ax.yaxis.tick_left()
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_position(("outward", offset))
    else:
        ax.spines["right"].set_position(("outward", offset))
    ax.spines["top"].set_visible(False)
    return ax


def _plot_soc(ax, series, cap, label, color, unit, as_pct, linewidth=1.6, alpha=1.0):
    if as_pct and cap > 0:
        series, top, unit = series / cap * 100, 100.0, "%"
    else:
        top = cap if cap > 0 else (series.max() * 1.1 if series.max() > 0 else 1.0)
    ax.plot(series.index, series.values, color=color, linewidth=linewidth, alpha=alpha, zorder=3)
    ax.set_ylim(0, top)
    ax.set_ylabel(f"{label} ({unit})", color=color, fontweight="bold")
    ax.tick_params(axis="y", labelcolor=color)
    if unit == "%":
        ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=100, decimals=0))
    return Line2D([0], [0], color=color, linewidth=linewidth, alpha=alpha, label=label)


def _top_columns(df, n):
    if n is None or df.empty:
        return list(df.columns)
    return list(df.abs().sum().nlargest(n).index)


def plot_electricity_dispatch(supply, withdrawal, snapshots, capacities, start, end,
                              store_e=None, storage_unit_soc=None, buses=None, title=None,
                              figsize=(16, 13), unit_power="GW", unit_energy="TWh", fontsize=16,
                              fontstyle="serif", resample=None, legend_top_n=None,
                              battery_soc_pct=False, storage_soc_pct=False, threshold=0.5):
    """Three-panel electricity dispatch figure for one network between start and end (days included).

    threshold: technologies with a mean below this value (in unit_power) are not drawn.
    """
    plt.rcParams.update({"font.family": fontstyle, "font.size": fontsize, "axes.labelsize": fontsize,
                         "xtick.labelsize": fontsize - 1, "ytick.labelsize": fontsize - 1,
                         "legend.fontsize": fontsize - 1})
    scale_p, scale_e = POWER_SCALE[unit_power], ENERGY_SCALE[unit_energy]
    color_map, hatch_map = get_color_map(), get_hatch_map()

    sup, dem = electricity_frames(supply, withdrawal, start, end, scale_p, threshold, resample)
    print_load_shedding(supply, snapshots, start, end)

    mc = marginal_cost_by_label(capacities)
    sup = sup[merit_sorted(sup.columns, mc, MERIT_ORDER_OVERRIDES)]
    dem = dem[merit_sorted(dem.columns, mc, MERIT_ORDER_OVERRIDES)]

    fig = plt.figure(figsize=figsize)
    gs = GridSpec(3, 1, figure=fig, height_ratios=[3, 1, 1], hspace=0.50)
    ax_d, ax_bat, ax_soc = (fig.add_subplot(gs[i]) for i in range(3))

    # dispatch
    pos = stack_bars(ax_d, sup, color_map, hatch_map)
    neg = stack_bars(ax_d, dem, color_map, hatch_map)
    ax_d.axhline(0, color="black", linewidth=0.8, zorder=3)
    ax_d.set_ylabel(unit_power)
    index = sup.index if not sup.empty else dem.index
    for ax in (ax_d, ax_bat, ax_soc):
        ax.set_xlim(index[0], index[-1])
        style_axis(ax)
        format_time_axis(ax, index)

    # battery state of charge
    bat = soc_by_carrier(store_e, is_battery, start, end)
    bat.update(soc_by_carrier(storage_unit_soc, is_battery, start, end))
    caps = energy_capacity_by_carrier(capacities, bat)
    step = 80 if battery_soc_pct else 60
    counts = {"left": 1, "right": 0}
    bat_handles = []
    for i, (carrier, series) in enumerate(bat.items()):
        ax = _soc_axis(ax_bat, i, step, counts)
        label = " ".join(w if w.isupper() else w.capitalize() for w in carrier.split()) + " SOC"
        bat_handles.append(_plot_soc(ax, series * scale_e, caps[carrier] * scale_e, label,
                                     SOC_COLORS[i % len(SOC_COLORS)], unit_energy, battery_soc_pct,
                                     alpha=0.6))

    # hydro, PHS and H2 state of charge
    storages = [
        ("Hydro", soc_series(storage_unit_soc, is_hydro, start, end), energy_capacity(capacities, is_hydro),
         color_map.get("Reservoir & Dam", "#0D3B6E")),
        ("PHS", soc_series(storage_unit_soc, is_phs, start, end), energy_capacity(capacities, is_phs),
         color_map.get("Pumped hydro storage", "#006064")),
        ("H2", soc_series(store_e, is_h2, start, end), energy_capacity(capacities, is_h2),
         color_map.get("H2 storage", "#6A0060")),
    ]
    storages = [s for s in storages if not s[1].empty and s[1].abs().max() > 0]
    counts = {"left": 1, "right": 0}
    soc_handles = []
    for i, (label, series, cap, color) in enumerate(storages):
        ax = _soc_axis(ax_soc, i, 80 if storage_soc_pct else 60, counts)
        soc_handles.append(_plot_soc(ax, series * scale_e, cap * scale_e, label + " SOC", color,
                                     unit_energy, storage_soc_pct))
    if not storages:
        ax_soc.set_visible(False)
    if not bat:
        ax_bat.set_visible(False)

    # legends, stacked to the right of the panels
    def patch(label):
        return Patch(facecolor=color_map.get(label, "#AAAAAA"), hatch=hatch_map.get(label),
                     edgecolor="grey", alpha=0.85, label=label)

    top_pos, top_neg = _top_columns(sup, legend_top_n), _top_columns(dem, legend_top_n)
    handles = ([Line2D([], [], color="none", label="  Supply (+)")] + [patch(c) for c in pos if c in top_pos]
               + [Line2D([], [], color="none", label="  Demand (−)")] + [patch(c) for c in neg if c in top_neg])
    x_legend = 1.1 if (battery_soc_pct or storage_soc_pct) else 1.06
    ax_d.legend(handles=handles, loc="upper left", bbox_to_anchor=(x_legend, 1.0),
                frameon=True, framealpha=0.9, handlelength=1.2)
    if bat_handles:
        ax_bat.legend(handles=bat_handles, loc="upper left", bbox_to_anchor=(x_legend, 1.0), framealpha=0.9)
    if soc_handles:
        ax_soc.legend(handles=soc_handles, loc="upper left", bbox_to_anchor=(x_legend, 1.0), framealpha=0.9)

    if title:
        fig.suptitle(title, fontweight="bold")
    fig.subplots_adjust(left=0.08, right=0.78, top=0.93, hspace=0.50)
    return fig
