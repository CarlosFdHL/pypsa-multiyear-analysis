"""Per sequence: first and final value, area under the curve, convergence and monotonicity."""

import numpy as np
import pandas as pd


def sequence_summary(curves, tol=0.10):
    """curves: concatenated sequence_curve tables. tol: "within" tolerance of the final value."""
    out = []
    for name, c in curves.sort_values("n_years").groupby("profile", sort=False):
        final = c["mean"].iloc[-1]
        within = c[c["mean"] <= final * (1 + tol) + 1e-9]
        out.append({
            "profile": name,
            "k1": c["mean"].iloc[0],
            "final": final,
            "auc_x_years": float((c["mean"].rolling(2).mean() * c.n_years.diff()).sum()),
            f"k_within_{int(tol * 100)}pct": int(within.n_years.iloc[0]) if not within.empty else np.nan,
            "non_monotonic_steps": int((c["mean"].diff() > 0).sum()),
        })
    return pd.DataFrame(out).set_index("profile")
