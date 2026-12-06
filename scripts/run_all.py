
#!/usr/bin/env python3
"""Run the complete Burst-Aware Provisioning reproducibility pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# Also support direct execution via python scripts/<script>.py.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.validate import run_validations
from src.experiments import (
    run_fixed_mean_grid, run_epsilon_sensitivity, run_linear_codesign,
    run_responsive_degradation, run_nonlinear_codesign,
    run_runlength_scaling, run_arrival_variability,
)
from src.plots import plot_all


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--mode",choices=["quick","full"],default="quick",
                    help="quick = smoke test; full = manuscript budgets")
    ap.add_argument("--output",default="output")
    ap.add_argument("--skip-arrival",action="store_true",
                    help="Skip the supporting appendix arrival-variability sweep.")
    args=ap.parse_args()

    out=Path(args.output)
    data=out/"data"
    figs=out/"figures"
    data.mkdir(parents=True,exist_ok=True)
    figs.mkdir(parents=True,exist_ok=True)

    print("1/8 validation")
    run_validations()

    print("2/8 fixed-mean grid")
    run_fixed_mean_grid(args.mode).to_csv(data/"fixed_mean_grid.csv",index=False)

    print("3/8 epsilon sensitivity")
    run_epsilon_sensitivity(args.mode).to_csv(data/"epsilon_sensitivity.csv",index=False)

    print("4/8 linear co-design")
    run_linear_codesign(args.mode).to_csv(data/"linear_codesign.csv",index=False)

    print("5/8 responsive degradation")
    run_responsive_degradation(args.mode).to_csv(data/"responsive_degradation.csv",index=False)

    print("6/8 nonlinear co-design")
    run_nonlinear_codesign(args.mode,c=2.0).to_csv(data/"nonlinear_codesign.csv",index=False)

    print("7/8 high-persistence run-length")
    run_runlength_scaling(args.mode).to_csv(data/"runlength_scaling.csv",index=False)

    if not args.skip_arrival:
        print("8/8 supporting arrival variability")
        summary,full=run_arrival_variability(args.mode)
        summary.to_csv(data/"arrival_summary.csv",index=False)
        full.to_csv(data/"arrival_full.csv",index=False)

    print("Plotting figures")
    plot_all(data,figs,args.mode)
    print(f"Done. Outputs: {out.resolve()}")


if __name__=="__main__":
    main()
