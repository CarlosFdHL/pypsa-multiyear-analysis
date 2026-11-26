"""Supply and withdrawal per carrier at a group of bus carriers, from supply/withdrawal_by_carrier.

Power [MW] per snapshot, or energy [MWh] weighted with the energy weights (never with the
spacing of the first two snapshots, which is wrong for segmented networks).
"""

from multiyear_analysis.metrics.time_window import time_window
from multiyear_analysis.metrics.weights import weights

# Bus-carrier groups as in pypsa-eur plotting.balance_timeseries.carrier_groups
BUS_CARRIER_GROUPS = {
    "electricity": ["AC", "low voltage"],
    "all heat": ["urban central heat", "urban decentral heat", "rural heat",
             "residential urban decentral heat", "residential rural heat",
             "services urban decentral heat", "services rural heat"],
    "urban heat": ["urban central heat", "urban decentral heat"],
    "rural heat": ["rural heat"],
}


def _bus_carriers(bus_carriers):
    if isinstance(bus_carriers, str):
        return BUS_CARRIER_GROUPS.get(bus_carriers, [bus_carriers])
    return list(bus_carriers)


def balance_power(balance, bus_carriers, start=None, end=None):
    """Power [MW] per carrier (snapshots x carrier) at the given bus carriers or group name
    (a key of BUS_CARRIER_GROUPS, e.g. "electricity" or "all heat"; any other string is one bus carrier).

    balance: supply_by_carrier or withdrawal_by_carrier as read from disk.
    """
    selected = balance.loc[:, balance.columns.get_level_values("bus_carrier").isin(_bus_carriers(bus_carriers))]
    power = selected.T.groupby(level="carrier").sum().T.astype(float)
    if start or end:
        power = time_window(power, start, end)
    return power


def balance_energy(balance, snapshots, bus_carriers, start=None, end=None):
    """Energy [MWh] per carrier over the window."""
    power = balance_power(balance, bus_carriers, start, end)
    return power.mul(weights(snapshots, "energy").reindex(power.index), axis=0).sum()
