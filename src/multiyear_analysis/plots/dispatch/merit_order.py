"""Order of the stacked technologies: mean marginal cost of each label, with fixed overrides."""

import pandas as pd

from multiyear_analysis.plots.style.carrier_groups import map_technology

# Fuel and resource generators that are not power plants
GEN_DROP = {"solid biomass", "biogas", "gas", "oil", "oil primary", "coal", "lignite", "uranium",
            "co2", "methanol", "ammonia", "naphtha", "kerosene", "gas pipeline"}


def marginal_cost_by_label(capacities, buses=None, bus_carriers=None):
    """Mean marginal cost per technology label, from capacities.csv.

    With bus_carriers (and buses), only generators on those buses and links whose bus1 is on them.
    """
    caps = capacities.reset_index()
    gens = caps[(caps.component == "Generator") & ~caps.carrier.isin(GEN_DROP)]
    links = caps[(caps.component == "Link") & (caps.carrier != "DC")]
    if bus_carriers is not None:
        bus_carrier = buses["carrier"]
        gens = gens[gens.bus.map(bus_carrier).isin(bus_carriers)]
        links = links[links.bus1.map(bus_carrier).isin(bus_carriers)]
    both = pd.concat([gens, links])
    if both.empty:
        return pd.Series(dtype=float)
    return both.groupby(both.carrier.map(map_technology))["marginal_cost"].mean()


def merit_sorted(columns, marginal_cost, overrides):
    """Columns sorted by override value if given, else by marginal cost (0 if unknown)."""
    return sorted(columns, key=lambda c: overrides.get(c, marginal_cost.get(c, 0.0)))
