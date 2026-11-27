"""Warnings about order profiles: different final year sets, validation years used in a design."""


def check_order_profiles(profiles, val_years):
    if not val_years:
        print("WARNING: no validation years")
    final_sets = {p.run: frozenset(p.year_sequence) for p in profiles}
    if len(set(final_sets.values())) > 1:   # allowed (e.g. a run not finished yet)
        print("NOTE: profiles do not end in the same year set:")
        all_years = set().union(*final_sets.values())
        for run, years in final_sets.items():
            print(f"  {run}: {len(years)} years, missing {sorted(all_years - years)}")
    for p in profiles:
        overlap = set(p.year_sequence) & set(val_years)
        if overlap:
            print(f"WARNING: {p.run} uses validation years in the design: {sorted(overlap)}")
