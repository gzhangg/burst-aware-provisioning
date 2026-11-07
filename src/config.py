
"""Canonical parameters for the Burst-Aware Provisioning study."""

from dataclasses import dataclass
import numpy as np

PI_D = 0.05
PI_N = 1.0 - PI_D

# Fixed-mean provisioning study
FIXED_DELTA = 1.0
FIXED_LAMBDA = 1.0
FIXED_TAU = 0.20
FIXED_PE = 0.10
FIXED_L = 5.0
FIXED_EPS = 1e-3

BETAS = (0.0, 0.25, 0.50, 0.75, 1.0)
ETAS = (0.0, 0.25, 0.50, 0.75, 0.90, 0.95, 0.98)

# Headline settings
CONDITIONS = {
    "iid": (0.0, 0.0),
    "moderate": (0.50, 0.75),
    "strong": (0.75, 0.90),
    "severe persistent": (1.0, 0.95),
}

# Co-design tau grid
TAU_GRID = np.round(np.arange(0.05, 0.8001, 0.05), 10)

EPS_GRID = np.array([1e-4, 2e-4, 5e-4, 1e-3, 2e-3, 5e-3, 1e-2])

RUNLENGTH_ETAS = np.array([0.90, 0.93, 0.95, 0.97, 0.98, 0.99])

# Manuscript simulation budgets
FIXED_WARMUP = 100_000
FIXED_MEASURED = 400_000
CODESIGN_WARMUP = 60_000
CODESIGN_MEASURED = 250_000
N_REPS = 10

# Supporting arrival-variability study kept in the appendix
ARRIVAL_N_REPS = 3
ARRIVAL_WARMUP = 60_000
ARRIVAL_MEASURED = 250_000

# Bisection
BISECTION_ITERS = 20
MU_HIGH_START = 1.0
MU_HIGH_MAX = 16.0

# Deterministic master seed. Individual experiment seeds are derived from it.
MASTER_SEED = 20261107

@dataclass(frozen=True)
class Budget:
    reps: int
    warmup: int
    measured: int

FULL_FIXED = Budget(N_REPS, FIXED_WARMUP, FIXED_MEASURED)
FULL_CODESIGN = Budget(N_REPS, CODESIGN_WARMUP, CODESIGN_MEASURED)

# Convenient fast smoke-test budget.
QUICK_FIXED = Budget(2, 5_000, 20_000)
QUICK_CODESIGN = Budget(2, 3_000, 12_000)
