
"""Experiment sweeps used by the manuscript."""

from __future__ import annotations

from pathlib import Path
import math
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

from . import config
from .model import (
    prepare_trace,
    minimum_feasible_rate,
    original_state_probabilities,
    multiplicative_state_probabilities,
    stable_seed,
)
from .analytics import degraded_run_length


def ci95(values: list[float]) -> tuple[float, float, float, float]:
    a = np.asarray(values, dtype=float)
    # Infeasible traces return NaN. Summaries are conditional on finite runs;
    # use the actual number of finite runs for the uncertainty calculation.
    a = a[np.isfinite(a)]
    if len(a) == 0:
        return (float("nan"),) * 4
    mean = float(np.mean(a))
    if len(a) <= 1:
        return mean, 0.0, mean, mean
    sd = float(np.std(a, ddof=1))
    if sd == 0.0:
        return mean, sd, mean, mean
    half = float(student_t.ppf(0.975, len(a)-1) * sd / math.sqrt(len(a)))
    return mean, sd, mean-half, mean+half


def linear_pe(tau: float) -> float:
    x = (tau - 0.05) / 0.75
    return 0.30 - 0.25 * x


def nonlinear_pe(tau: float, c: float = 2.0) -> float:
    x = (tau - 0.05) / 0.75
    return 0.05 + 0.25 * (math.exp(-c*x) - math.exp(-c)) / (1.0 - math.exp(-c))


def _budget(mode: str, fixed: bool):
    if mode == "full":
        return config.FULL_FIXED if fixed else config.FULL_CODESIGN
    return config.QUICK_FIXED if fixed else config.QUICK_CODESIGN


def run_fixed_mean_grid(mode: str = "full") -> pd.DataFrame:
    b = _budget(mode, fixed=True)
    rows = []

    for beta in config.BETAS:
        for eta in config.ETAS:
            vals = []
            for rep in range(b.reps):
                seed = stable_seed("fixed-grid", beta, eta, rep)
                tr = prepare_trace(
                    warmup=b.warmup, measured=b.measured,
                    tau=config.FIXED_TAU, pe=config.FIXED_PE,
                    beta=beta, eta=eta, seed=seed,
                )
                vals.append(minimum_feasible_rate(tr, config.FIXED_L, config.FIXED_EPS))

            mean, sd, lo, hi = ci95(vals)
            rows.append(dict(beta=beta, eta=eta, mean=mean, sd=sd, ci_lo=lo, ci_hi=hi))

    return pd.DataFrame(rows)


def run_epsilon_sensitivity(mode: str = "full") -> pd.DataFrame:
    b = _budget(mode, fixed=True)
    rows = []

    for eps in config.EPS_GRID:
        vals_iid = []
        vals_severe = []

        for rep in range(b.reps):
            # Use separate traces for iid and severe; each rate bisection is fixed-trace.
            seed_iid = stable_seed("eps", eps, "iid", rep)
            tr_iid = prepare_trace(
                warmup=b.warmup, measured=b.measured,
                tau=config.FIXED_TAU, pe=config.FIXED_PE,
                beta=0.0, eta=0.0, seed=seed_iid,
            )
            vals_iid.append(minimum_feasible_rate(tr_iid, config.FIXED_L, eps))

            seed_s = stable_seed("eps", eps, "severe", rep)
            tr_s = prepare_trace(
                warmup=b.warmup, measured=b.measured,
                tau=config.FIXED_TAU, pe=config.FIXED_PE,
                beta=1.0, eta=0.98, seed=seed_s,
            )
            vals_severe.append(minimum_feasible_rate(tr_s, config.FIXED_L, eps))

        mi, sdi, ilo, ihi = ci95(vals_iid)
        ms, sds, slo, shi = ci95(vals_severe)

        ratios = np.asarray(vals_severe) / np.asarray(vals_iid)
        mr, sdr, rlo, rhi = ci95(ratios.tolist())

        rows.append(dict(
            epsilon=eps,
            iid=mi, iid_lo=ilo, iid_hi=ihi,
            severe=ms, severe_lo=slo, severe_hi=shi,
            ratio=mr, ratio_lo=rlo, ratio_hi=rhi,
        ))

    return pd.DataFrame(rows)


def _run_codesign_curve(pe_function, mode: str, experiment_name: str,
                        conditions=None) -> pd.DataFrame:
    b = _budget(mode, fixed=False)
    if conditions is None:
        conditions = config.CONDITIONS

    rows = []
    for condition, (beta, eta) in conditions.items():
        for tau in config.TAU_GRID:
            pe = pe_function(float(tau))
            p_n, p_d = original_state_probabilities(pe, beta)
            vals = []

            for rep in range(b.reps):
                seed = stable_seed(experiment_name, condition, tau, rep)
                tr = prepare_trace(
                    warmup=b.warmup, measured=b.measured,
                    tau=float(tau), pe=pe, beta=beta, eta=eta, seed=seed,
                )
                vals.append(minimum_feasible_rate(tr, config.FIXED_L, config.FIXED_EPS))

            mean, sd, lo, hi = ci95(vals)
            rows.append(dict(
                condition=condition, beta=beta, eta=eta, tau=tau,
                PE=pe, pN=p_n, pD=p_d,
                mean=mean, sd=sd, ci_lo=lo, ci_hi=hi
            ))
    return pd.DataFrame(rows)


def run_linear_codesign(mode: str = "full") -> pd.DataFrame:
    return _run_codesign_curve(linear_pe, mode, "linear-codesign")


def run_nonlinear_codesign(mode: str = "full", c: float = 2.0) -> pd.DataFrame:
    return _run_codesign_curve(lambda tau: nonlinear_pe(tau, c), mode, f"nonlinear-c{c:g}")


def run_responsive_degradation(mode: str = "full") -> pd.DataFrame:
    b = _budget(mode, fixed=False)
    rows = []

    specs = [
        ("iid", 1.0, 0.0),
        ("responsive k=2", 2.0, 0.95),
        ("responsive k=3", 3.0, 0.95),
    ]

    for condition, k, eta in specs:
        for tau in config.TAU_GRID:
            pe = linear_pe(float(tau))
            p_n, p_d = multiplicative_state_probabilities(pe, k)
            vals = []

            for rep in range(b.reps):
                seed = stable_seed("responsive", condition, tau, rep)
                tr = prepare_trace(
                    warmup=b.warmup, measured=b.measured,
                    tau=float(tau), pe=pe, k=k, eta=eta, seed=seed,
                )
                vals.append(minimum_feasible_rate(tr, config.FIXED_L, config.FIXED_EPS))

            mean, sd, lo, hi = ci95(vals)
            rows.append(dict(
                condition=condition, k=k, eta=eta, tau=tau, PE=pe,
                pN=p_n, pD=p_d, mean=mean, sd=sd, ci_lo=lo, ci_hi=hi
            ))

    return pd.DataFrame(rows)


def run_runlength_scaling(mode: str = "full") -> pd.DataFrame:
    b = _budget(mode, fixed=True)
    rows = []

    for eta in config.RUNLENGTH_ETAS:
        vals = []
        for rep in range(b.reps):
            seed = stable_seed("runlength", eta, rep)
            tr = prepare_trace(
                warmup=b.warmup, measured=b.measured,
                tau=config.FIXED_TAU, pe=config.FIXED_PE,
                beta=1.0, eta=float(eta), seed=seed,
            )
            vals.append(minimum_feasible_rate(tr, config.FIXED_L, config.FIXED_EPS))

        mean, sd, lo, hi = ci95(vals)
        ld = degraded_run_length(float(eta))
        rows.append(dict(
            eta=eta, LD=ld, inv_LD=1.0/ld,
            mu=mean, mu_lo=lo, mu_hi=hi,
            gap=1.0-mean, gap_times_LD=(1.0-mean)*ld
        ))

    return pd.DataFrame(rows)


def run_arrival_variability(mode: str = "full") -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Supporting appendix study.

    Returns:
      summary table at the lowest observed / representative point per condition,
      full severe-persistent curves for Figure 10.
    """
    if mode == "full":
        reps, warmup, measured = (
            config.ARRIVAL_N_REPS, config.ARRIVAL_WARMUP, config.ARRIVAL_MEASURED
        )
    else:
        reps, warmup, measured = 1, 2_000, 8_000

    arrival_models = [
        ("regular", 0.0),
        ("erlang4", 0.5),
        ("poisson", 1.0),
        ("gamma_stress", 2.0),
    ]
    conditions = {
        "iid": (0.0, 0.0),
        "Moderate": (0.50, 0.75),
        "Severe persistent": (1.0, 0.95),
    }

    full_rows = []
    for arrival_name, cv in arrival_models:
        for condition, (beta, eta) in conditions.items():
            for tau in config.TAU_GRID:
                pe = linear_pe(float(tau))
                vals = []
                for rep in range(reps):
                    seed = stable_seed("arrival", arrival_name, condition, tau, rep)
                    tr = prepare_trace(
                        warmup=warmup, measured=measured,
                        tau=float(tau), pe=pe, beta=beta, eta=eta, seed=seed,
                        arrival_model=arrival_name,
                    )
                    vals.append(minimum_feasible_rate(tr, config.FIXED_L, config.FIXED_EPS))

                mean, sd, lo, hi = ci95(vals)
                full_rows.append(dict(
                    arrival_model=arrival_name, CV=cv, condition=condition,
                    tau=tau, mean=mean, sd=sd, ci_lo=lo, ci_hi=hi,
                    feasible_reps=int(np.isfinite(vals).sum()), total_reps=reps,
                ))

    full = pd.DataFrame(full_rows)

    # Summary table: minimum finite rate over tau for each model/condition.
    summary_rows = []
    for arrival_name, cv in arrival_models:
        row = {"arrival_model": arrival_name, "CV": cv}
        sub_a = full[full.arrival_model == arrival_name]
        for condition in conditions:
            vals = sub_a[sub_a.condition == condition]["mean"].to_numpy()
            row[condition] = float(np.nanmin(vals))
        summary_rows.append(row)

    return pd.DataFrame(summary_rows), full
