"""Networks sorted from lowest to highest total load shedding (load_shedding_ranking notebook)."""

import numpy as np

TYPES = ("electricity", "heat")


def shedding_ranking(results, energy_unit=("GWh", 1e3), cost_unit=("MEUR", 1e3)):
    """results: validation_results table (per year). Units: (label, multiplier from TWh / bn EUR)."""
    e_lab, e_fac = energy_unit
    c_lab, c_fac = cost_unit
    total = f"total shed [{e_lab}]"
    out = results[["run", "scenario", "network"]].copy()
    out[total] = results["shed_twh_total"] * e_fac
    for k in TYPES:
        out[f"{k} shed [{e_lab}]"] = results[f"shed_twh_{k}"] * e_fac
    out[f"total shed cost [{c_lab}]"] = results["shed_cost"] * c_fac
    for k in TYPES:
        out[f"{k} shed cost [{c_lab}]"] = results[f"shed_cost_{k}"] * c_fac
    energy_mwh = results["shed_twh_total"] * 1e6
    out["avg shed price [EUR/MWh]"] = np.where(energy_mwh > 0, results["shed_cost"] * 1e9 / energy_mwh, np.nan)
    return out.sort_values(total).reset_index(drop=True)
