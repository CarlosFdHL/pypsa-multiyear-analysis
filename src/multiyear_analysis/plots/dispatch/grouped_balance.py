"""Supply or withdrawal per technology label at a group of bus carriers, ready to plot.

Raw carriers are mapped with map_technology, except storage, which is labelled by direction:
PHS -> PHS discharger / PHS charger; batteries (stores, storage units, (home) battery chargers and
dischargers, BEV chargers, V2G) -> Battery discharger / Battery charger.
"""

from multiyear_analysis.metrics.energy_balance import balance_power
from multiyear_analysis.plots.style.carrier_groups import map_technology

DISCHARGER = ("discharger", "v2g")
CHARGER = ("charger",)


def direction_label(carrier, direction):
    c = carrier.lower()
    if c == "":
        return "Load"                       # loads without carrier
    supply = direction == "supply"
    if c == "phs":
        return "PHS discharger" if supply else "PHS charger"
    if "battery" in c or "bev" in c or "v2g" in c:
        if any(k in c for k in DISCHARGER):
            return "Battery discharger"
        if any(k in c for k in CHARGER):
            return "Battery charger"
        return "Battery discharger" if supply else "Battery charger"
    return map_technology(carrier)


def grouped_balance(balance, bus_carriers, direction, start=None, end=None, exclude=(), scale=1.0):
    """Power per technology label (snapshots x label), multiplied by `scale`, excluded labels dropped."""
    power = balance_power(balance, bus_carriers, start, end) * scale
    labels = [direction_label(c, direction) for c in power.columns]
    grouped = power.T.groupby(labels).sum().T
    return grouped.drop(columns=[c for c in grouped.columns if c in set(exclude)])


def drop_small(df, threshold):
    """Drop columns whose mean absolute value is below `threshold` (plot units)."""
    return df.loc[:, df.abs().mean() >= threshold]
