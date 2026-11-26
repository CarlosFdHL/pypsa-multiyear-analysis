"""Load shedding from shedding.parquet + shedding_generators.csv + snapshots.csv.

energy [MWh] = p * sign * weight
cost   [EUR] = p * marginal_cost * weight   (same as the term in the objective)
peak   [MW]  = max over snapshots of sum(p * sign)

`by` groups the result: any of "type", "carrier", "bus", "weather_year"; () gives the total.
"""

from multiyear_analysis.metrics.weights import weights

STATIC_KEYS = ("type", "carrier", "bus")


def _check_by(by):
    by = (by,) if isinstance(by, str) else tuple(by)
    unknown = set(by) - set(STATIC_KEYS) - {"weather_year"}
    if unknown:
        raise ValueError(f"Cannot group by {sorted(unknown)}")
    return by


def _weighted_sum(per_snapshot, generators, snapshots, by):
    """Sum over snapshots of per-snapshot values x energy weight, grouped by `by`."""
    by = _check_by(by)
    weighted = per_snapshot.mul(weights(snapshots, "energy"), axis=0)
    if "weather_year" in by:
        table = weighted.groupby(snapshots["weather_year"]).sum().stack()
        table.index.names = ["weather_year", "name"]
    else:
        table = weighted.sum()
        table.index.name = "name"
    if not by:
        return float(table.sum())

    df = table.rename("value").reset_index()
    for key in by:
        if key in STATIC_KEYS:
            df[key] = df["name"].map(generators[key])
    return df.groupby(list(by))["value"].sum()


def shed_energy(shedding, generators, snapshots, by=("type",)):
    """Shed energy [MWh] grouped by `by`."""
    return _weighted_sum(shedding * generators["sign"], generators, snapshots, by)


def shed_cost(shedding, generators, snapshots, by=("type",)):
    """Cost of load shedding [EUR] grouped by `by`."""
    if generators["time_varying_cost"].any():
        raise ValueError("Time-varying shedding cost: use shed_cost from summary.csv")
    return _weighted_sum(shedding * generators["marginal_cost"], generators, snapshots, by)


def shed_peak(shedding, generators, by=("type",)):
    """Peak shed power [MW]: maximum over snapshots of the summed shedding of each group."""
    by = _check_by(by)
    if "weather_year" in by:
        raise ValueError("shed_peak does not group by weather_year; slice the snapshots instead")
    power = shedding * generators["sign"]
    if not by:
        return float(power.sum(axis=1).max())
    keys = [generators[k].reindex(power.columns).to_numpy() for k in by]
    return power.T.groupby(keys).sum().T.max().rename_axis(list(by)).sort_index()
