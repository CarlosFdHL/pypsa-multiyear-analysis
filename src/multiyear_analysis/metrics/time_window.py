"""Select the snapshots of a time window."""

import pandas as pd


def time_window(df, start=None, end=None):
    """Rows of a time-indexed frame between `start` and `end` ('YYYY-MM-DD', both days included)."""
    lo = pd.Timestamp(start) if start else df.index[0]
    hi = pd.Timestamp(end) + pd.Timedelta(days=1) if end else df.index[-1] + pd.Timedelta(seconds=1)
    out = df[(df.index >= lo) & (df.index < hi)]
    if out.empty:
        raise ValueError(f"No snapshots between {lo} and {hi}; data covers {df.index[0]} to {df.index[-1]}")
    return out
