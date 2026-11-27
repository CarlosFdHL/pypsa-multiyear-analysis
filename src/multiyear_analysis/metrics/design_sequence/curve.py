"""Mean, min and max over the validation years of one column, for each design of a sequence."""

import pandas as pd

from multiyear_analysis.metrics.validation_results import by_weather_year

COLUMNS = ["profile", "n_years", "added_year", "scenario", "mean", "min", "max", "n_val"]


def sequence_curve(results, profile, column, val_years):
    """One row per k = 1..N (design with k years). Missing validation networks are reported."""
    rows = []
    for k, scenario in enumerate(profile.scenarios, start=1):
        s = by_weather_year(results, profile.run, scenario, column, val_years)
        missing = [y for y, v in s.items() if pd.isna(v)]
        if missing:
            print(f"missing: {profile.run}/{scenario} on {missing}")
        rows.append({"profile": profile.run, "n_years": k, "added_year": profile.year_sequence[k - 1],
                     "scenario": scenario, "mean": s.mean(), "min": s.min(), "max": s.max(),
                     "n_val": int(s.notna().sum())})
    return pd.DataFrame(rows, columns=COLUMNS)
