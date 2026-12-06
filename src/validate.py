
"""Lightweight validation suite for the simulator and analysis."""

from __future__ import annotations
import math
import numpy as np

from .config import PI_D, PI_N
from .model import (
    original_state_probabilities, generate_escalation_trace,
    generate_arrivals, fast_path_completion, violation_rate,
    prepare_trace, stable_seed, backlog_samples_regular, minimum_feasible_rate,
    multiplicative_state_probabilities
)
from .analytics import theta_star, degraded_run_length


def run_validations(verbose: bool = True):
    passed = []

    def check(name, cond):
        if not bool(cond):
            raise AssertionError(name)
        passed.append(name)
        if verbose:
            print("PASS:", name)

    # 1. Mean preservation identity
    pe,beta=0.10,0.75
    p_n,p_d=original_state_probabilities(pe,beta)
    check("mean preservation", abs(PI_N*p_n+PI_D*p_d-pe)<1e-12)

    # 2. beta=0 gives identical state escalation probabilities
    p_n,p_d=original_state_probabilities(0.10,0.0)
    check("beta=0 iid state probabilities", abs(p_n-0.10)<1e-12 and abs(p_d-0.10)<1e-12)

    # 3. beta=1 gives p_D=1
    _,p_d=original_state_probabilities(0.10,1.0)
    check("beta=1 p_D=1", abs(p_d-1.0)<1e-12)

    # 4. Fast path under regular arrivals
    a=generate_arrivals(100,"regular",seed=1)
    b=fast_path_completion(a,0.2)
    check("regular fast path exact", np.allclose(b,a+0.2))

    # 5. No-backlog boundary produces no full-strength waiting
    # All requests escalate: strongest possible regular-arrival stress case.
    escalates = np.ones(32, dtype=np.uint8)
    q = backlog_samples_regular(escalates, 0, 1.0, 1.0)
    a = generate_arrivals(len(escalates), "regular", seed=1)
    b = fast_path_completion(a, 0.2)
    miss = violation_rate(a, b, escalates, 0, 1.0, 1.25)
    check("no-backlog boundary (all escalations)", np.all(q == 0.0) and miss == 0.0)

    # 6. Stationary degraded fraction
    n=300_000
    p_n,p_d=original_state_probabilities(0.10,1.0)
    states,esc=generate_escalation_trace(n,p_n,p_d,0.9,stable_seed("validation","stationary"))
    check("stationary degraded fraction", abs(states.mean()-PI_D)<0.01)

    # 7. Overall escalation probability
    check("overall escalation frequency", abs(esc.mean()-0.10)<0.01)

    # 8. Degraded run length approximately correct
    # collect complete D runs
    runs=[]
    run=0
    for s in states:
        if s:
            run += 1
        elif run:
            runs.append(run); run=0
    empirical=np.mean(runs)
    theory=degraded_run_length(0.9)
    check("degraded run length", abs(empirical-theory)/theory<0.12)

    # 9. Transition N->D approximately correct
    n0=states[:-1]==0
    empirical_nd=np.mean(states[1:][n0]==1)
    theory_nd=PI_D*(1-0.9)
    check("N->D transition", abs(empirical_nd-theory_nd)<0.002)

    # 10. Transition D->N approximately correct
    d0=states[:-1]==1
    empirical_dn=np.mean(states[1:][d0]==0)
    theory_dn=PI_N*(1-0.9)
    check("D->N transition", abs(empirical_dn-theory_dn)<0.01)

    # 11. Covariance lag-1 sign / scale
    y=esc.astype(float)*2.0
    empirical_cov=np.cov(y[:-1],y[1:],ddof=0)[0,1]
    theory_cov=(2.0**2)*PI_N*PI_D*(p_d-p_n)**2*(0.9**1)
    check("service-demand covariance", abs(empirical_cov-theory_cov)/theory_cov<0.15)

    # 12. eta=0 removes temporal state persistence
    states0,esc0=generate_escalation_trace(n,p_n,p_d,0.0,stable_seed("validation","eta0"))
    ac=np.corrcoef(esc0[:-1],esc0[1:])[0,1]
    check("eta=0 near-independent escalations", abs(ac)<0.02)

    # 13. Fixed-seed reproducibility
    s1,e1=generate_escalation_trace(1000,p_n,p_d,0.75,12345)
    s2,e2=generate_escalation_trace(1000,p_n,p_d,0.75,12345)
    check("fixed-seed reproducibility", np.array_equal(s1,s2) and np.array_equal(e1,e2))

    # 14. iid analytical theta* = log 9 for PE=.1, SE=2, Delta=1
    theta=theta_star(0.10,0.0,0.0,0.5,1.0)
    check("iid theta*=log 9", abs(theta-math.log(9))<1e-8)

    # Additional deterministic checks, matching the mathematical recursions.
    pattern = np.array([1, 1, 0, 0, 1, 0], dtype=np.uint8)
    expected_q = np.array([0., 1., 2., 1., 0., 1.])
    check("hand-worked backlog sequence", np.array_equal(
        backlog_samples_regular(pattern, 0, 0.5), expected_q))
    a = generate_arrivals(len(pattern), "regular", seed=1)
    b = fast_path_completion(a, 0.2)
    # Latencies: 2.2, 3.2, 0.2, 0.2, 2.2, 0.2.
    check("hand-worked end-to-end deadline misses", abs(
        violation_rate(a, b, pattern, 0, 0.5, 2.5) - 1/6) < 1e-12)
    check("overloaded backlog grows", np.array_equal(
        backlog_samples_regular(np.ones(8, dtype=np.uint8), 0, 0.5),
        np.arange(8, dtype=float)))
    _, e = generate_escalation_trace(n, 0.1, 0.1, 0.98, 321)
    check("beta=0 empirical iid", abs(np.corrcoef(e[:-1], e[1:])[0,1]) < 0.02)
    pn, pd = multiplicative_state_probabilities(0.10, 3.0)
    check("responsive model mean preservation", abs(PI_N*pn+PI_D*pd-0.10)<1e-12
          and abs(pd-0.30)<1e-12)
    tr = prepare_trace(warmup=0, measured=1, tau=0.2, pe=1.0,
                       beta=0.0, eta=0.0, seed=1)
    rate = minimum_feasible_rate(tr, 2.2, 0.0)
    check("bisection on one request", 0.5 <= rate <= 0.500002)

    if verbose:
        print(f"\n{len(passed)} validation checks passed.")
    return passed


if __name__ == "__main__":
    run_validations()
