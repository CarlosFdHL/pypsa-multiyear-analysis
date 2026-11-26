"""Total system cost from summary.csv (decided 2026-11-25/26).

total = capex + opex_excl_shed + shed_cost
summary.csv stores totals over the modelled horizon. By default every part is divided by `nyears`
(sum of objective weights / 8760), giving EUR per year, so that single- and multi-year designs
are comparable. Use per_year=False for the horizon totals.
"""

import numpy as np

PARTS = ["capex", "opex_excl_shed", "shed_cost"]


def system_cost(summary, per_year=True, scale=1e9):
    """Cost parts and total per row of `summary` (one network or a collected table).

    scale: divide by this number (default 1e9 -> bn EUR, per year if per_year).
    """
    missing = set(PARTS) - set(summary.columns)
    if missing:
        raise KeyError(f"summary lacks {sorted(missing)}")
    cost = summary[PARTS].astype(float).copy()
    cost["total"] = cost[PARTS].sum(axis=1)
    if "total_cost" in summary and not np.allclose(cost["total"], summary["total_cost"], rtol=1e-9):
        raise ValueError("total_cost in summary.csv differs from capex + opex_excl_shed + shed_cost")
    if per_year:
        if "nyears" not in summary:
            raise KeyError("summary lacks nyears: re-extract it or use per_year=False")
        cost = cost.div(summary["nyears"].astype(float), axis=0)
    return cost / scale
