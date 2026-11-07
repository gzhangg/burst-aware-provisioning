
"""Simulation model for progressive protection with bursty escalation demand."""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Literal

import numpy as np
from numba import njit

from .config import PI_D, PI_N, MASTER_SEED, BISECTION_ITERS, MU_HIGH_START, MU_HIGH_MAX

ArrivalModel = Literal["regular", "erlang4", "poisson", "gamma_stress"]


def stable_seed(*parts, master_seed: int = MASTER_SEED) -> int:
    """Deterministically map an experiment description to a 32-bit RNG seed."""
    msg = "|".join(str(x) for x in (master_seed,) + parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(msg).digest()[:4], "little")


def original_state_probabilities(pe: float, beta: float,
                                 pi_d: float = PI_D) -> tuple[float, float]:
    """Original mean-preserving severity model."""
    pi_n = 1.0 - pi_d
    p_d = pe + beta * (1.0 - pe)
    p_n = (pe - pi_d * p_d) / pi_n
    _validate_probabilities(p_n, p_d)
    return p_n, p_d


def multiplicative_state_probabilities(pe: float, k: float,
                                       pi_d: float = PI_D) -> tuple[float, float]:
    """Responsive degraded-state variant: p_D=min(1,k P_E), p_N by mean preservation."""
    pi_n = 1.0 - pi_d
    p_d = min(1.0, k * pe)
    p_n = (pe - pi_d * p_d) / pi_n
    _validate_probabilities(p_n, p_d)
    return p_n, p_d


def _validate_probabilities(p_n: float, p_d: float) -> None:
    if not (-1e-12 <= p_n <= 1.0 + 1e-12 and -1e-12 <= p_d <= 1.0 + 1e-12):
        raise ValueError(f"Infeasible conditional probabilities p_N={p_n}, p_D={p_d}")


@njit(cache=True)
def _generate_escalations_from_uniforms(
    u_init: float,
    u_transition: np.ndarray,
    u_escalation: np.ndarray,
    p_n: float,
    p_d: float,
    eta: float,
    pi_d: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate Markov environment and escalation indicators from pre-generated uniforms."""
    n = len(u_escalation)
    states = np.empty(n, dtype=np.uint8)  # 0=N, 1=D
    escalates = np.empty(n, dtype=np.uint8)
    pi_n = 1.0 - pi_d

    state = 1 if u_init < pi_d else 0

    for i in range(n):
        states[i] = state
        p = p_d if state == 1 else p_n
        escalates[i] = 1 if u_escalation[i] < p else 0

        if i + 1 < n:
            if state == 0:
                # N -> D probability
                if u_transition[i] < pi_d * (1.0 - eta):
                    state = 1
            else:
                # D -> N probability
                if u_transition[i] < pi_n * (1.0 - eta):
                    state = 0

    return states, escalates


def generate_escalation_trace(
    n: int,
    p_n: float,
    p_d: float,
    eta: float,
    seed: int,
    pi_d: float = PI_D,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    u_init = float(rng.random())
    u_transition = rng.random(max(1, n - 1))
    u_escalation = rng.random(n)
    return _generate_escalations_from_uniforms(
        u_init, u_transition, u_escalation, p_n, p_d, eta, pi_d
    )


def generate_arrivals(n: int, model: ArrivalModel, seed: int,
                      mean_interarrival: float = 1.0) -> np.ndarray:
    """Generate arrival times A_i with mean interarrival `mean_interarrival`."""
    if model == "regular":
        gaps = np.full(n, mean_interarrival, dtype=np.float64)
        gaps[0] = 0.0
    else:
        rng = np.random.default_rng(seed)
        gaps = np.empty(n, dtype=np.float64)
        gaps[0] = 0.0
        if model == "erlang4":
            gaps[1:] = rng.gamma(shape=4.0, scale=mean_interarrival / 4.0, size=n - 1)
        elif model == "poisson":
            gaps[1:] = rng.exponential(scale=mean_interarrival, size=n - 1)
        elif model == "gamma_stress":
            # CV=2 => shape=1/CV^2=0.25; scale=mean/shape=4*mean.
            gaps[1:] = rng.gamma(shape=0.25, scale=4.0 * mean_interarrival, size=n - 1)
        else:
            raise ValueError(f"Unknown arrival model: {model}")

    return np.cumsum(gaps)


@njit(cache=True)
def fast_path_completion(arrivals: np.ndarray, tau: float) -> np.ndarray:
    """Single FCFS fast-path completion times B_i."""
    n = len(arrivals)
    b = np.empty(n, dtype=np.float64)
    prev = -1e300
    for i in range(n):
        start = arrivals[i] if arrivals[i] > prev else prev
        b[i] = start + tau
        prev = b[i]
    return b


@njit(cache=True)
def violation_rate(
    arrivals: np.ndarray,
    b: np.ndarray,
    escalates: np.ndarray,
    warmup: int,
    mu_e: float,
    deadline: float,
) -> float:
    """End-to-end deadline-miss fraction after warm-up."""
    n = len(arrivals)
    s_e = 1.0 / mu_e
    q = 0.0
    misses = 0
    measured = n - warmup

    for i in range(n):
        fast_latency = b[i] - arrivals[i]

        if escalates[i] == 1:
            t = fast_latency + q + s_e
        else:
            t = fast_latency

        if i >= warmup and t > deadline:
            misses += 1

        if i + 1 < n:
            y = s_e if escalates[i] == 1 else 0.0
            gap = b[i + 1] - b[i]
            q = q + y - gap
            if q < 0.0:
                q = 0.0

    return misses / measured


@njit(cache=True)
def backlog_samples_regular(
    escalates: np.ndarray,
    warmup: int,
    mu_e: float,
    delta: float = 1.0,
) -> np.ndarray:
    """Stationary-ish Q samples for regular-arrival tail-slope validation."""
    n = len(escalates)
    s_e = 1.0 / mu_e
    q = 0.0
    out = np.empty(n - warmup, dtype=np.float64)
    j = 0

    for i in range(n):
        if i >= warmup:
            out[j] = q
            j += 1

        y = s_e if escalates[i] == 1 else 0.0
        q = q + y - delta
        if q < 0.0:
            q = 0.0

    return out


@dataclass
class PreparedTrace:
    arrivals: np.ndarray
    completion: np.ndarray
    escalates: np.ndarray
    states: np.ndarray
    warmup: int
    measured: int
    pe: float
    p_n: float
    p_d: float
    tau: float


def prepare_trace(
    *,
    warmup: int,
    measured: int,
    tau: float,
    pe: float,
    eta: float,
    seed: int,
    beta: float | None = None,
    k: float | None = None,
    arrival_model: ArrivalModel = "regular",
    mean_interarrival: float = 1.0,
) -> PreparedTrace:
    if (beta is None) == (k is None):
        raise ValueError("Specify exactly one of beta or k.")

    n = warmup + measured

    if beta is not None:
        p_n, p_d = original_state_probabilities(pe, beta)
    else:
        p_n, p_d = multiplicative_state_probabilities(pe, k)

    arrivals = generate_arrivals(
        n, arrival_model, stable_seed(seed, "arrivals"), mean_interarrival
    )
    b = fast_path_completion(arrivals, tau)
    states, escalates = generate_escalation_trace(
        n, p_n, p_d, eta, stable_seed(seed, "environment")
    )

    return PreparedTrace(
        arrivals=arrivals,
        completion=b,
        escalates=escalates,
        states=states,
        warmup=warmup,
        measured=measured,
        pe=pe,
        p_n=p_n,
        p_d=p_d,
        tau=tau,
    )


def minimum_feasible_rate(
    trace: PreparedTrace,
    deadline: float,
    epsilon: float,
    iterations: int = BISECTION_ITERS,
) -> float:
    """Bisection on a fixed trace, matching the manuscript methodology."""

    # If the fast path alone violates the constraint, no full-strength rate is feasible.
    fast_latency = trace.completion[trace.warmup:] - trace.arrivals[trace.warmup:]
    if np.mean(fast_latency > deadline) > epsilon:
        return float("nan")

    lo = 1e-4
    hi = MU_HIGH_START

    # Expand upper bracket until feasible.
    while violation_rate(
        trace.arrivals, trace.completion, trace.escalates,
        trace.warmup, hi, deadline
    ) > epsilon:
        hi *= 2.0
        if hi > MU_HIGH_MAX:
            return float("nan")

    # lo should be infeasible in all study regimes; if not, return it conservatively.
    if violation_rate(
        trace.arrivals, trace.completion, trace.escalates,
        trace.warmup, lo, deadline
    ) <= epsilon:
        return lo

    for _ in range(iterations):
        mid = 0.5 * (lo + hi)
        miss = violation_rate(
            trace.arrivals, trace.completion, trace.escalates,
            trace.warmup, mid, deadline
        )
        if miss <= epsilon:
            hi = mid
        else:
            lo = mid

    return hi
