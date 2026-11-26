"""Stack a one-row file (e.g. summary) of many networks into one table."""

import pandas as pd

from multiyear_analysis.io.paths import DATA_DIR
from multiyear_analysis.io.read import read

KEY = ["run", "scenario", "network"]


def collect(name, index, data_dir=DATA_DIR):
    """Concatenate file `name` of every network in `index` (rows of index.csv).

    Returns one row per network, indexed by (run, scenario, network), with the index columns
    (role, weather_year, resolution) in front. Networks without the file are skipped.
    """
    frames, missing = [], 0
    for row in index.itertuples(index=False):
        try:
            df = read(name, row.run, row.scenario, row.network, data_dir)
        except FileNotFoundError:
            missing += 1
            continue
        df = df.reset_index(drop=True)
        df.insert(0, "resolution", row.resolution)
        df.insert(0, "weather_year", row.weather_year)
        df.insert(0, "role", row.role)
        df.index = pd.MultiIndex.from_tuples([(row.run, row.scenario, row.network)] * len(df), names=KEY)
        frames.append(df)
    if missing:
        print(f"{name}: missing for {missing} networks")
    return pd.concat(frames) if frames else pd.DataFrame()
