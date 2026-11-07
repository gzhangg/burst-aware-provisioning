
"""Analytical calculations for the regular-arrival two-state model."""

from __future__ import annotations

import math
import numpy as np

from .config import PI_D, PI_N
from .model import original_state_probabilities


def transition_matrix(eta: float, pi_d: float = PI_D) -> np.ndarray:
    pi_n = 1.0 - pi_d
    return np.array([
        [1.0 - pi_d * (1.0 - eta), pi_d * (1.0 - eta)],
        [pi_n * (1.0 - eta), 1.0 - pi_n * (1.0 - eta)],
    ])


def g_state(theta: float, p: float, s_e: float, delta: float) -> float:
    return math.exp(-theta * delta) * ((1.0 - p) + p * math.exp(theta * s_e))


def largest_eigenvalue(
    theta: float,
    pe: float,
    beta: float,
    eta: float,
    mu_e: float,
    delta: float = 1.0,
) -> float:
    p_n, p_d = original_state_probabilities(pe, beta)
    s_e = 1.0 / mu_e
    g_n = g_state(theta, p_n, s_e, delta)
    g_d = g_state(theta, p_d, s_e, delta)
    m = np.diag([g_n, g_d]) @ transition_matrix(eta)
    return float(np.max(np.linalg.eigvals(m).real))


def theta_star(
    pe: float,
    beta: float,
    eta: float,
    mu_e: float,
    delta: float = 1.0,
) -> float:
    """Positive solution of Lambda(theta)=1."""
    lo = 1e-10
    hi = 0.2

    while largest_eigenvalue(hi, pe, beta, eta, mu_e, delta) <= 1.0:
        hi *= 1.5
        if hi > 100:
            return float("nan")

    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if largest_eigenvalue(mid, pe, beta, eta, mu_e, delta) > 1.0:
            hi = mid
        else:
            lo = mid

    return 0.5 * (lo + hi)


def degraded_run_length(eta: float, pi_d: float = PI_D) -> float:
    return 1.0 / ((1.0 - pi_d) * (1.0 - eta))


def mean_stability_floor(lam: float, pe: float) -> float:
    return lam * pe


def degraded_local_boundary(lam: float, p_d: float) -> float:
    return lam * p_d


def no_backlog_boundary(lam: float) -> float:
    return lam
