"""Heat dispatch figure for one heat sector (ported from plot_heat_dispatch_sector.py).

Row 0  heat supply (+) and withdrawal (-) per technology at the buses of the sector
Row 1  state of charge of the thermal storage of the sector, one y axis per storage type

Same changes as the electricity figure: data from the extracted files, fixed carrier groups,
real snapshot durations.
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from multiyear_analysis.metrics.energy_balance import balance_energy
from multiyear_analysis.plots.dispatch.electricity import ENERGY_SCALE, POWER_SCALE
from multiyear_analysis.plots.dispatch.grouped_balance import drop_small, grouped_balance
from multiyear_analysis.plots.dispatch.merit_order import marginal_cost_by_label, merit_sorted
from multiyear_analysis.plots.dispatch.storage_levels import energy_capacity, soc_series
from multiyear_analysis.plots.style.axes import format_time_axis, stack_bars, style_axis
from multiyear_analysis.plots.style.colors import get_color_map, get_hatch_map

SECTOR_BUS_CARRIERS = {
    "urban": ["urban central heat", "urban decentral heat"],
    "rural": ["rural heat"],
    "both": ["urban central heat", "urban decentral heat", "rural heat"],
}

# (label, store carrier keywords, line style, sectors)
TES_COMPONENTS = [
    ("Water tanks", {"urban central water tanks", "urban decentral water tanks"}, "-", {"urban", "both"}),
    ("Water pits", {"urban central water pits"}, "-", {"urban", "both"}),
    ("Rural water tanks", {"rural water tanks"}, "-", {"rural", "both"}),
    ("Pit TES", {"pit tes", "pit thermal", "seasonal tes"}, "-.", {"urban", "rural", "both"}),
]
TES_COLORS = {"Water tanks": "#EF6C00", "Water pits": "#C8C109", "Rural water tanks": "#8D6E63"}
TES_SPINE_OFFSET = 70

EXCLUDE = {"relation", "Gas pipeline", "CCS", "El. distribution grid"}
SHEDDING = "Heat shedding"
MERIT_OVERRIDES = {"Heat pump": 50, "Water pits": 800, "Water tanks": 900, SHEDDING: 10_000}


def heat_frames(supply, withdrawal, bus_carriers, start, end, scale, threshold, resample=None):
    sup = grouped_balance(supply, bus_carriers, "supply", start, end, EXCLUDE, scale)
    dem = -grouped_balance(withdrawal, bus_carriers, "withdrawal", start, end, EXCLUDE, scale)
    if resample:
        sup, dem = sup.resample(resample).mean(), dem.resample(resample).mean()
    return drop_small(sup, threshold), drop_small(dem, threshold)


def plot_heat_dispatch(supply, withdrawal, snapshots, capacities, buses, start, end, heat_sector="urban",
                       store_e=None, storage_unit_soc=None, title=None, figsize=(16, 11), unit_power="GW",
                       unit_energy="TWh", fontsize=11, fontstyle="serif", resample=None,
                       merit_order_overrides=None, tes_soc_pct=False, threshold=0.5):
    """Heat dispatch of one sector ('urban', 'rural' or 'both') between start and end (days included)."""
    if heat_sector not in SECTOR_BUS_CARRIERS:
        raise ValueError(f"heat_sector must be one of {list(SECTOR_BUS_CARRIERS)}")
    bus_carriers = SECTOR_BUS_CARRIERS[heat_sector]
    overrides = {**MERIT_OVERRIDES, **(merit_order_overrides or {})}
    plt.rcParams.update({"font.family": fontstyle, "font.size": fontsize, "axes.labelsize": fontsize,
                         "xtick.labelsize": fontsize - 1, "ytick.labelsize": fontsize - 1,
                         "legend.fontsize": max(fontsize - 3, 7)})
    scale_p, scale_e = POWER_SCALE[unit_power], ENERGY_SCALE[unit_energy]
    color_map, hatch_map = get_color_map(), get_hatch_map()

    sup, dem = heat_frames(supply, withdrawal, bus_carriers, start, end, scale_p, threshold, resample)
    shed = balance_energy(supply, snapshots, bus_carriers, start, end).get("heat shed", 0.0)
    print(f"[HEAT SHEDDING – {heat_sector.upper()}]  {start} -> {end} | total = {shed / 1e6:.4f} TWh")

    mc = marginal_cost_by_label(capacities, buses, bus_carriers)
    sup = sup[merit_sorted(sup.columns, mc, overrides)]
    dem = dem[merit_sorted(dem.columns, mc, overrides)]

    tes = []
    for label, keywords, style, sectors in TES_COMPONENTS:
        if heat_sector not in sectors:
            continue
        match = (lambda kw: lambda c: any(k in c for k in kw))(keywords)
        series = soc_series(store_e, match, start, end) * scale_e
        if not series.empty and series.abs().max() > 0:
            tes.append((label, series, energy_capacity(capacities, match) * scale_e, style))

    fig = plt.figure(figsize=figsize)
    gs = GridSpec(2, 1, figure=fig, height_ratios=[4, 1.4] if tes else [1, 0.001], hspace=0.50)
    ax_d = fig.add_subplot(gs[0])
    zorders = {c: 6 if c == SHEDDING else (4 if c in ("Water tanks", "Water pits") else 2)
               for c in list(sup.columns) + list(dem.columns)}
    pos = stack_bars(ax_d, sup, color_map, hatch_map, zorders=zorders)
    neg = stack_bars(ax_d, dem, color_map, hatch_map, zorders=zorders)
    ax_d.axhline(0, color="black", linewidth=0.8, zorder=3)
    ax_d.set_ylabel(unit_power)
    index = sup.index if not sup.empty else dem.index
    axes = [ax_d]

    tes_handles = []
    if tes:
        ax_base = fig.add_subplot(gs[1])
        axes.append(ax_base)
        for i, (label, series, cap, style) in enumerate(tes):
            ax = ax_base if i == 0 else ax_base.twinx()
            if i > 1:
                ax.spines["right"].set_position(("outward", TES_SPINE_OFFSET * (i - 1)))
            color = TES_COLORS.get(label, f"C{i}")
            if tes_soc_pct and cap > 0:
                series, top, ylabel = series / cap * 100, 100.0, f"{label} (%)"
                ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=100, decimals=0))
            else:
                top, ylabel = (cap if cap > 0 else series.max() * 1.1), f"{label} ({unit_energy})"
            ax.plot(series.index, series.values, color=color, linewidth=1.8, linestyle=style, zorder=3)
            ax.set_ylim(0, top)
            ax.set_ylabel(ylabel, color=color, fontweight="bold")
            ax.tick_params(axis="y", labelcolor=color)
            tes_handles.append(Line2D([0], [0], color=color, linewidth=1.8, linestyle=style, label=label))

    for ax in axes:
        ax.set_xlim(index[0], index[-1])
        style_axis(ax)
        format_time_axis(ax, index)

    def patch(label):
        return Patch(facecolor=color_map.get(label, "#AAAAAA"), hatch=hatch_map.get(label),
                     edgecolor="#B71C1C" if label == SHEDDING else "grey", alpha=0.85, label=label)

    handles = ([Line2D([], [], color="none", label="  Supply (+)")] + [patch(c) for c in pos]
               + [Line2D([], [], color="none", label="  Demand (−)")] + [patch(c) for c in neg])
    ax_d.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.06, 1.0), frameon=True, framealpha=0.9)
    if tes_handles:
        axes[1].legend(handles=tes_handles, loc="upper left", bbox_to_anchor=(1.06, 1.0), framealpha=0.9)

    if title:
        fig.suptitle(title, fontsize=fontsize + 2, fontweight="bold")
    fig.subplots_adjust(left=0.08, right=0.78, top=0.93, hspace=0.50)
    return fig
