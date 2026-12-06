#!/usr/bin/env python3
"""Compute Figure 3's fresh full-budget empirical slopes on integer thresholds."""
import argparse
from pathlib import Path
import sys
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.model import prepare_trace, backlog_samples_regular, stable_seed
from src.analytics import theta_star

CASES = [("iid", 0., 0., 2, 4), ("moderate", .5, .75, 3, 12),
         ("strong", .75, .9, 10, 54), ("severe", 1., .95, 35, 175)]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("tail_slope_audit.csv"))
    args = parser.parse_args()
    rows = []
    for name, beta, eta, low, high in CASES:
        tr = prepare_trace(warmup=100_000, measured=1_500_000, tau=.2, pe=.1,
                           beta=beta, eta=eta, seed=stable_seed("tail-slope", name))
        q = backlog_samples_regular(tr.escalates, 100_000, .5, 1.)
        theta = theta_star(.1, beta, eta, .5, 1.)
        # Same seed, trace, and fit bounds as Figure 3; only distinct thresholds.
        xs = np.arange(low, high+1, dtype=float)
        survival = np.array([np.mean(q>=x) for x in xs])
        mask = survival>0
        fit = -np.polyfit(xs[mask], np.log(survival[mask]), 1)[0]
        rows.append(dict(case=name, analytical_theta=theta, empirical_theta=fit,
                         relative_difference=abs(fit-theta)/theta,
                         positive_thresholds=int(mask.sum()), minimum_observed_tail_probability=survival[mask].min()))
    report = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(args.output, index=False)
    print(report.to_string(index=False))

if __name__ == "__main__":
    main()
