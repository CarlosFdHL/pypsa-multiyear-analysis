"""Scenario folder names of the multi-year runs.

One year : weather_year_1985_626seg   (no "s")
Several  : weather_years_1985_1946_1252seg
"""

import re

PATTERN = re.compile(r"weather_years?_((?:\d{4}_)+)(\d+)seg")


def scenario_name(years, n_segments):
    """Scenario folder of the design with these years and this total number of segments."""
    years = list(years)
    prefix = "weather_year_" if len(years) == 1 else "weather_years_"
    return prefix + "_".join(map(str, years)) + f"_{n_segments}seg"


def parse_scenario(name):
    """weather_years_1941_1958_2920seg -> years, n_years, total segments, segments per year, hours."""
    m = PATTERN.fullmatch(name)
    if m is None:
        raise ValueError(f"Cannot parse scenario name: {name}")
    years = [int(y) for y in m.group(1).strip("_").split("_")]
    total = int(m.group(2))
    per_year = round(total / len(years))
    return {"scenario": name, "years": years, "n_years": len(years), "total_snapshots": total,
            "seg_per_year": per_year, "hours_eq": 8760 / per_year}
