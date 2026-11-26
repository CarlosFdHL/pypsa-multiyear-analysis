"""Snapshot weights by purpose (decided 2026-11-25).

kind="energy"   generators column: generators, loads, links, load shedding, balances
kind="storage"  stores column: store levels and their changes
kind="cost"     objective column: opex per snapshot, durations for time averages and price RMSE
"""

COLUMN = {"energy": "generators", "storage": "stores", "cost": "objective"}


def weights(snapshots, kind):
    """Weight [h] of each snapshot for `kind`, from snapshots.csv."""
    if kind not in COLUMN:
        raise ValueError(f"kind must be one of {sorted(COLUMN)}, got {kind!r}")
    return snapshots[COLUMN[kind]].rename(f"weight_{kind}")
