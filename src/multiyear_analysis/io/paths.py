"""Layout of the data folder: data/<run>/<scenario>/<network>/<file>."""

from multiyear_analysis.config import REPO_ROOT

DATA_DIR = REPO_ROOT / "data"


def scenario_dir(run, scenario, data_dir=DATA_DIR):
    return data_dir / run / scenario


def network_dir(run, scenario, network, data_dir=DATA_DIR):
    return data_dir / run / scenario / network
