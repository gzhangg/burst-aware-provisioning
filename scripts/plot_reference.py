
#!/usr/bin/env python3
"""Regenerate the manuscript's data-driven Figures 4-9 from the archived CSVs."""

from pathlib import Path
import shutil
import pandas as pd

from src.plots import (
    figure4_fixed_mean, figure5_epsilon, figure6_linear,
    figure7_responsive, figure8_nonlinear, figure9_runlength
)

root=Path(__file__).resolve().parent
data=root/"reference_data"
out=root/"reference_figures"
out.mkdir(exist_ok=True)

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
