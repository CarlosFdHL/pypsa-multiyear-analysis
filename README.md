# pypsa-multiyear-analysis

Analysis and figures of the multi-year PyPSA-Eur resilience paper.

The PyPSA networks are never opened here. They are reduced on Sophia by the separate repo
**pypsa-network-extraction**; this repo downloads the extracted files into `data/` (not versioned)
and does all analysis in `notebooks/` with the functions in `src/multiyear_analysis/`.

```
Sophia: pypsa-network-extraction                      this repo (local)
results/<run>/<scenario>/networks/*.nc
        │  bash extract.sh  (extract_config.yaml)
        ▼
data/<run>/<scenario>/...   ── sync.bat / ./sync.sh (sync_config.yaml) ──►  data/  ──►  notebooks/
```

## Workflow

1. **Sophia** (repo pypsa-network-extraction): choose runs, scenarios, networks and detail in its
   `extract_config.yaml` and run `bash extract.sh`.
2. **Local**: run `sync.bat` (Windows, double-click) or `./sync.sh`. Only new or changed files are
   downloaded; `data/index.csv` is rebuilt.
3. **Notebooks**:

```python
from multiyear_analysis.io import read_index, read, collect
from multiyear_analysis.metrics import system_cost, shed_energy
from multiyear_analysis.plots.dispatch import dispatch_inputs, plot_electricity_dispatch

index = read_index()
cost = system_cost(collect("summary", index[index.role == "validation"]))   # bn EUR per year
fig = plot_electricity_dispatch(**dispatch_inputs(run, scenario, "val_wy1962_3H"),
                                start="1962-11-01", end="1963-02-28")
```

## Repo layout

```
notebooks/            analysis and paper figures (outputs stripped)
data/                 extracted data, downloaded with sync (not in git)
config/               carrier_groups.yaml (technology labels), plotting.default.yaml (colours)
sync.bat, sync.sh, sync_config.yaml
src/multiyear_analysis/
  io/        paths, read, index, collect
  metrics/   weights, time_window, shedding, system_cost, energy_balance
  plots/     style/ (carrier groups, colours, axes), dispatch/ (electricity, heat, diff)
  sync/      remote listing, changed files, transfer (ssh + tar)
tests/        unit tests + tests/fixtures/data (toy networks extracted with
              pypsa-network-extraction/scripts/make_toy_data.py)
```

One function or one functionality per file; packages are folders.

## Data layout (written by pypsa-network-extraction)

```
data/
  index.csv                         one row per network (run, scenario, network, role, weather_year, checks_ok, datasets)
  <run>/
    config/                         copy of the run's yaml configs
    <scenario>/
      meta.json                     source files, modification times, code commit, check results
      capacities.csv                every asset of the design network (shared by the scenario)
      buses.csv                     carrier, location, country, x, y of every bus
      design/  val_wy<year>_<res>/  one folder per network
        snapshots.csv               timestamps, weightings (objective/generators/stores), weather_year
        summary.csv                 capex, opex_excl_shed, shed_cost, total_cost, nyears, shedding and VOLL per type
        prices.parquet              nodal prices of price_carriers
        global_constraints.csv      constant and shadow price
        supply_by_carrier.parquet   statistics.supply / withdrawal per (bus_carrier, carrier), Europe
        withdrawal_by_carrier.parquet
        <series>_by_carrier.parquet standard: generation, availability, link_p0..p4, store_e/p,
                                    storage_unit_p/soc, load, summed by carrier
        <series>.parquet            full detail only: the same per asset (+ line_p0)
        shedding.parquet            validation: dispatch of the load-shedding generators
        shedding_generators.csv     validation: carrier, type, bus, sign, marginal_cost
```

## Definitions (decided 2026-11-25/26)

- **Weather year**: July to June, labelled by the start year.
- **Load shedding**: cost `sum p * marginal_cost * w`, energy `sum p * sign * w`; VOLL from the network.
- **Total system cost**: `capex + opex_excl_shed + shed_cost`. summary.csv stores horizon totals;
  `metrics.system_cost` divides by `nyears` and returns EUR per year (`per_year=False` for totals).
- **Weights**: `metrics.weights(snapshots, kind)`: `energy` → generators, `storage` → stores,
  `cost` → objective. Never the spacing of the first two snapshots (wrong for segmented networks).
- **Technology labels**: `config/carrier_groups.yaml` (thesis `map_technology` with its bugs fixed).

## Setup

```bash
pip install -e ".[dev]"
pip install nbstripout && nbstripout --install
pytest
```
