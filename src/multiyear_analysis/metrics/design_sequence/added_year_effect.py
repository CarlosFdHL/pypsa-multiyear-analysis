"""Effect of the year added in each step k -> k+1 of a design sequence.

x          : value of design k in the year that is added next (its validation on that year)
delta_mean : mean over val_years of (design k+1 - design k); delta_min / delta_max: range
"""

import numpy as np
import pandas as pd

from multiyear_analysis.metrics.validation_results import by_weather_year


def added_year_effect(results, profile, column, val_years):
    val_years = list(val_years)
    rows = []
    for k in range(1, profile.n_years):
        before_scen, after_scen = profile.scenarios[k - 1], profile.scenarios[k]
        added = profile.year_sequence[k]
        before = by_weather_year(results, profile.run, before_scen, column, val_years + [added])
        after = by_weather_year(results, profile.run, after_scen, column, val_years)
        delta = after - before.reindex(val_years)
        rows.append({
            "step": k,
            "label": f"{k}\u2192{k + 1}",
            "added_year": added,
            "scenario_before": before_scen,
            "scenario_after": after_scen,
            "x": before.get(added, np.nan),
            "before_mean": before.reindex(val_years).mean(),
            "after_mean": after.mean(),
            "delta_mean": delta.mean(),
            "delta_min": delta.min(),
            "delta_max": delta.max(),
        })
    out = pd.DataFrame(rows)
    out.attrs["column"] = column
    return out
