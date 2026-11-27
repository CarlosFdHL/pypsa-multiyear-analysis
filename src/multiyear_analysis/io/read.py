"""Read one extracted file."""

import pandas as pd

from multiyear_analysis.io.paths import DATA_DIR, network_dir, scenario_dir

# Files that are not time series; every other file has a timestamp index
STATIC = {"summary", "capacities", "buses", "shedding_generators", "global_constraints",
          "energy_totals", "marginal_costs", "solver_stats"}
# Files with a multi-level index
MULTI_INDEXED = {"capacities": [0, 1], "marginal_costs": [0, 1], "energy_totals": [0, 1, 2]}
# Files where an empty string is a value (loads without carrier), not a missing value
KEEP_EMPTY = {"energy_totals"}
# Files with (bus_carrier, carrier) columns
MULTI_HEADER = {"supply_by_carrier", "withdrawal_by_carrier"}


def _find(folder, name):
    for suffix in (".parquet", ".csv"):
        path = folder / f"{name}{suffix}"
        if path.exists():
            return path
    raise FileNotFoundError(f"{name} not found in {folder}")


def read(name, run, scenario, network=None, data_dir=DATA_DIR):
    """Read file `name` (without extension) of a network, or of the scenario if network is None.

    Examples: read("summary", run, scen, "val_wy1941_3H"); read("capacities", run, scen)
    """
    folder = scenario_dir(run, scenario, data_dir) if network is None \
        else network_dir(run, scenario, network, data_dir)
    path = _find(folder, name)
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    header = [0, 1] if name in MULTI_HEADER else 0
    df = pd.read_csv(path, index_col=MULTI_INDEXED.get(name, 0), header=header,
                     keep_default_na=name not in KEEP_EMPTY)
    if name not in STATIC:
        df.index = pd.DatetimeIndex(df.index, name="snapshot")
    return df
