"""Small reproducible latency-ratio sensitivity study for the conditional-concurrency pilot.

Synthetic model only, not a calibrated protection architecture. Uses the existing
2026 conditional-concurrency event-driven queue model without modifying its core dynamics.
Run: python latency_ratio_sensitivity.py <case> <tau>
Examples: python latency_ratio_sensitivity.py independent 0.4
          python latency_ratio_sensitivity.py severe_persistent 0.6
"""
from pathlib import Path
import csv, sys, time
import numpy as np
ROOT=Path(__file__).resolve().parent
from conditional_execution_study import generate_trace, find_capacity, Policy

OUT=ROOT/'latency_ratio_results.csv'
SEEDS=(61001,61002,61003)
N=80000
WARM=8000
STEPS=10
POLICIES=(
 Policy('Sequential','sequential'),
 Policy('Deadline-window','deadline',margin=1.0,min_saved=.001),
 Policy('Risk+overlap','risk_overlap',p_threshold=.2,min_saved=.10),
)
fields=['case','beta','eta','tau','seed','policy','mu','S_E','tau_over_S_E','capacity_search_resolution','p_late','fast_only_p_late','wasted_work_per_request','wasted_full_job_equiv','selected_fraction','escalation_fraction','n_measured']

def run(case,tau):
    if case=='independent': beta,eta=0.,0.
    elif case=='severe_persistent':beta,eta=1.,.98
    else:raise ValueError(case)
    start=time.monotonic()
    with OUT.open('a',newline='') as f:
      writer=csv.DictWriter(f,fieldnames=fields)
      if f.tell()==0: writer.writeheader()
      for seed in SEEDS:
        a,b,e,pn,pd=generate_trace(N,seed,arrival_model='poisson',tau=tau,beta=beta,eta=eta)
        fast_late=float(np.mean((b[WARM:]-a[WARM:])>5.))
        seedresults={}
        for pol in POLICIES:
            mu,st=find_capacity(a,b,e,pol,tau=tau,L=5.,eps=.001,warmup=WARM,p_n=pn,p_d=pd,eta=eta,steps=STEPS)
            if not st: raise RuntimeError('capacity unavailable')
            row={'case':case,'beta':beta,'eta':eta,'tau':tau,'seed':seed,'policy':pol.name,
                  'mu':mu,'S_E':1/mu,'tau_over_S_E':tau*mu,
                  'capacity_search_resolution':(2.5-.2)/(2**STEPS),
                  'p_late':st['p_late'],'fast_only_p_late':fast_late,
                  'wasted_work_per_request':st['wasted_work_per_request'],
                  'wasted_full_job_equiv':mu*st['wasted_work_per_request'],
                  'selected_fraction':st['spec_selected_fraction'],
                  'escalation_fraction':st['escalation_fraction'],
                  'n_measured':st['n_measured']}
            writer.writerow(row);f.flush()
            seedresults[pol.name]=mu
        seq=seedresults['Sequential']
        dl=100*(seq-seedresults['Deadline-window'])/seq
        overlap=100*(seq-seedresults['Risk+overlap'])/seq
        print(f'{case:18s} tau={tau:.1f} seed={seed} seq={seq:.4f} deadline={dl:+.2f}% risk+overlap={overlap:+.2f}% fast_only={fast_late:.5f} elapsed={time.monotonic()-start:.1f}s',flush=True)

if __name__=='__main__':run(sys.argv[1],float(sys.argv[2]))
