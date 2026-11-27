"""Which designs of a sequence and which of their validation networks have been extracted."""

import pandas as pd


def sequence_availability(index, profile, weather_years):
    """One row per design: extracted or not, and the weather years without a validation network."""
    rows = []
    for k, scenario in enumerate(profile.scenarios, start=1):
        sel = index[(index["run"] == profile.run) & (index["scenario"] == scenario)]
        have = set(sel.loc[sel["role"] == "validation", "weather_year"].dropna().astype(int))
        rows.append({"run": profile.run, "n_years": k, "scenario": scenario,
                     "design": bool((sel["role"] == "design").any()),
                     "missing_validation": sorted(set(weather_years) - have)})
    return pd.DataFrame(rows)
