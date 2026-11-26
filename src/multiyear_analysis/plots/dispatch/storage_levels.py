"""State of charge and energy capacity of storage carriers, from store_e / storage_unit_soc by carrier."""

import pandas as pd

from multiyear_analysis.metrics.time_window import time_window


def soc_series(by_carrier, match, start=None, end=None):
    """Sum of the columns (carriers) for which match(carrier.lower()) is true."""
    if by_carrier is None or by_carrier.empty:
        return pd.Series(dtype=float)
    cols = [c for c in by_carrier.columns if match(c.lower())]
    if not cols:
        return pd.Series(dtype=float)
    out = by_carrier[cols].sum(axis=1).astype(float)
    return time_window(out.to_frame(), start, end).iloc[:, 0] if (start or end) else out


def soc_by_carrier(by_carrier, match, start=None, end=None):
    """{carrier: series} for the matching carriers."""
    if by_carrier is None or by_carrier.empty:
        return {}
    cols = [c for c in by_carrier.columns if match(c.lower())]
    df = by_carrier[cols].astype(float)
    if start or end:
        df = time_window(df, start, end)
    return {c: df[c] for c in cols if df[c].abs().max() > 0}


def energy_capacity(capacities, match):
    """Energy capacity [MWh] of matching stores (e_nom_opt) and storage units (p_nom_opt * max_hours)."""
    caps = capacities.reset_index()
    caps = caps[caps.carrier.str.lower().map(match)]
    stores = caps[caps.component == "Store"].nom_opt.sum()
    units = caps[caps.component == "StorageUnit"]
    hours = units["max_hours"].fillna(0) if "max_hours" in units else 0
    return float(stores + (units.nom_opt * hours).sum())


def energy_capacity_by_carrier(capacities, carriers):
    return {c: energy_capacity(capacities, lambda x, c=c: x == c.lower()) for c in carriers}
