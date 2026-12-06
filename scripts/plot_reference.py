
#!/usr/bin/env python3
"""Regenerate the manuscript's data-driven Figures 4-9 from the archived CSVs."""

from pathlib import Path
import sys

# Also support direct execution via python scripts/<script>.py.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import argparse
import pandas as pd

from src.plots import (
    figure4_fixed_mean, figure5_epsilon, figure6_linear,
    figure7_responsive, figure8_nonlinear, figure9_runlength
)

def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=root / "reference_figures")
    args = parser.parse_args()
    data = root / "data" / "reference"
    out = args.output
    out.mkdir(parents=True, exist_ok=True)

    figure4_fixed_mean(pd.read_csv(data/"fixed_mean_grid_10rep.csv"),
                       out/"fig4_tail_safe_rate.png")
    figure5_epsilon(pd.read_csv(data/"epsilon_sensitivity_10rep.csv"),
                    out/"fig5_epsilon_sensitivity.png")
    figure6_linear(pd.read_csv(data/"linear_codesign_10rep.csv"),
                   out/"fig6_linear_codesign.png")
    figure7_responsive(pd.read_csv(data/"responsive_degradation_10rep.csv"),
                       out/"fig7_responsive_degradation.png")
    figure8_nonlinear(pd.read_csv(data/"nonlinear_codesign_c2_10rep.csv"),
                      out/"fig8_nonlinear_codesign.png")
    figure9_runlength(pd.read_csv(data/"runlength_scaling_10rep.csv"),
                      out/"fig9_runlength_scaling.png")
    print("Wrote:", out)


if __name__ == "__main__":
    main()
