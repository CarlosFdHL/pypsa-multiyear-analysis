"""One row per extracted network with costs and load shedding per year, from summary.csv.

Units: costs in bn EUR per year, energy in TWh per year, peaks in GW, CO2 in Mt per year
(totals of the modelled horizon divided by nyears).
Columns: run, scenario, network, role, weather_year, nyears, capex, opex, shed_cost, total
(capex + opex + shed_cost), system (capex + opex), shed_twh_<type>, shed_twh_total,
shed_peak_gw_<type> and co2_mt when the summary has them.
"""

import numpy as np
import pandas as pd

from multiyear_analysis.io.collect import collect
from multiyear_analysis.io.paths import DATA_DIR

TYPES = ("electricity", "heat")


def validation_results(index, data_dir=DATA_DIR, roles=("design", "validation")):
    index = index[index["role"].isin(roles)]
    s = collect("summary", index, data_dir)
    if s.empty:
        return pd.DataFrame()
    years = s["nyears"].astype(float)
    out = s[["role", "weather_year", "nyears"]].copy()
    out["capex"] = s["capex"] / years / 1e9
    out["opex"] = s["opex_excl_shed"] / years / 1e9
    out["shed_cost"] = s["shed_cost"] / years / 1e9
    out["system"] = out["capex"] + out["opex"]
    out["total"] = out["system"] + out["shed_cost"]
    for kind in TYPES:
        out[f"shed_twh_{kind}"] = s.get(f"shed_energy_{kind}", 0.0) / years / 1e6
        out[f"shed_cost_{kind}"] = s.get(f"shed_cost_{kind}", 0.0) / years / 1e9
        out[f"shed_peak_gw_{kind}"] = s.get(f"shed_peak_{kind}", np.nan) / 1e3
    out["shed_twh_total"] = out[[f"shed_twh_{k}" for k in TYPES]].sum(axis=1)
    out["co2_mt"] = s.get("co2_atmosphere_net", np.nan) / years / 1e6
    return out.reset_index()


def by_weather_year(results, run, scenario, column, weather_years=None):
    """Values of `column` of the validation networks of one design, indexed by weather year."""
    sel = results[(results["run"] == run) & (results["scenario"] == scenario)
                  & (results["role"] == "validation")]
    s = sel.set_index("weather_year")[column].astype(float)
    s.index = s.index.astype(int)
    return s if weather_years is None else s.reindex(list(weather_years))
