"""Read the data a dispatch figure needs for one network."""

from multiyear_analysis.io.paths import DATA_DIR
from multiyear_analysis.io.read import read


def dispatch_inputs(run, scenario, network, data_dir=DATA_DIR):
    """Keyword arguments for plot_electricity_dispatch / plot_heat_dispatch.

    Usage: plot_electricity_dispatch(**dispatch_inputs(run, scen, net), start=..., end=...)
    """
    def net(name):
        return read(name, run, scenario, network, data_dir)

    return {
        "supply": net("supply_by_carrier"),
        "withdrawal": net("withdrawal_by_carrier"),
        "snapshots": net("snapshots"),
        "store_e": net("store_e_by_carrier"),
        "storage_unit_soc": net("storage_unit_soc_by_carrier"),
        "capacities": read("capacities", run, scenario, data_dir=data_dir),
        "buses": read("buses", run, scenario, data_dir=data_dir),
    }
