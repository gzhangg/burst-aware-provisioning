#!/usr/bin/env python3
"""Compare fresh manuscript-budget estimates with the original archived CSVs."""
import argparse
from pathlib import Path
import sys
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

TABLES = [
    ("fixed_mean_grid", "fixed_mean_grid_10rep", ["beta", "eta"], ["mean"]),
    ("epsilon_sensitivity", "epsilon_sensitivity_10rep", ["epsilon"], ["iid", "severe", "ratio"]),
    ("linear_codesign", "linear_codesign_10rep", ["condition", "tau"], ["mean"]),
    ("responsive_degradation", "responsive_degradation_10rep", ["condition", "tau"], ["mean"]),
    ("nonlinear_codesign", "nonlinear_codesign_c2_10rep", ["condition", "tau"], ["mean"]),
    ("runlength_scaling", "runlength_scaling_10rep", ["eta"], ["mu"]),
]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True, help="Output directory of full-mode run")
    parser.add_argument("--output", type=Path, default=Path("reference_comparison.csv"))
    args = parser.parse_args()
    ref = Path(__file__).resolve().parents[1] / "data" / "reference"
    rows = []
    for fresh, archived, keys, metrics in TABLES:
        a = pd.read_csv(ref / (archived + ".csv"))
        b = pd.read_csv(args.run / "data" / (fresh + ".csv"))
        joined = a[keys + metrics].merge(b[keys + metrics], on=keys, how="outer",
                                           suffixes=("_archived", "_fresh"), indicator=True,
                                           validate="one_to_one")
        if not joined["_merge"].eq("both").all():
            raise ValueError(f"Grid mismatch: {fresh}")
        for metric in metrics:
            old, new = joined[metric+"_archived"], joined[metric+"_fresh"]
            if old.isna().any() or new.isna().any():
                raise ValueError(f"Unexpected missing main-study result: {fresh}/{metric}")
            diff = (new-old).abs()
            rows.append(dict(experiment=fresh, metric=metric, rows=len(joined),
                             max_abs_difference=diff.max(),
                             max_relative_difference=(diff/old.abs()).max(),
                             exact_float_match=bool((old==new).all())))
    report = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(args.output, index=False)
    print(report.to_string(index=False))

if __name__ == "__main__":
    main()
