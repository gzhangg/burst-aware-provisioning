"""Exploratory, event-driven study of conditional concurrency for the expanded burst-aware provisioning study.

Reuses the November 2026 paper's deterministic fast-path service and the
mean-preserving two-state Markov escalation model. Full-strength processing is
an independent single server; preemptive priority to confirmed escalations,
FIFO within each priority, perfect preemption/cancellation, reusable speculative
progress, identical service rate for all full jobs. This code is exploratory,
NOT a production device model or a reproduced published result.
"""
import numpy as np
from collections import deque
from dataclasses import dataclass


def generate_trace(n, seed, arrival_model='poisson', tau=0.6, beta=1., eta=0.98,
                   p_mean=0.1, pi_d=0.05):
    rng = np.random.default_rng(seed)
    if arrival_model == 'regular': gaps = np.ones(n)
    elif arrival_model == 'erlang4': gaps = rng.gamma(4, .25, n)
    elif arrival_model == 'poisson': gaps = rng.exponential(1., n)
    else: raise ValueError(arrival_model)
    arrivals = np.cumsum(gaps)
    b = np.maximum.accumulate(arrivals)  # overwritten with proper FCFS fast completions
    prev=-1.e30
    for i,a in enumerate(arrivals):
        prev=max(a,prev)+tau
        b[i]=prev
    p_d = p_mean + beta*(1.-p_mean)
    p_n = (p_mean-pi_d*p_d)/(1.-pi_d)
    events = np.empty(n, dtype=np.int8)
    st = rng.random() < pi_d
    ch=rng.random(n); new=rng.random(n); outcome=rng.random(n)
    for i in range(n):
        events[i]=outcome[i] < (p_d if st else p_n)
        if ch[i]<1-eta: st = (new[i]<pi_d)
    return arrivals, b, events, p_n, p_d


@dataclass
class Policy:
    name: str
    mode: str = 'sequential'  # sequential, oracle, always, deadline, deadline_markov, risk, risk_overlap, opportunistic
    margin: float = 0.0  # deadline prediction window beyond just crossing
    p_threshold: float = 0.1
    min_saved: float = 0.001
    hard_limit: float = np.inf  # max spec occupation before B per request: unused


def simulate(a, b, ev, mu, policy, tau=.6, L=5., warmup=5000,
             p_n=.052631578947, p_d=1., pi_d=.05, eta=.98):
    """Return tail fraction, wasted processing per request, policy stats, direct latencies.

    Events are processed in chronological order. Fast completions b[i] are known
    at arrival a[i] because deterministic FCFS fast service and jobs ahead are
    already in the fast queue. E_i is never exposed to decisions at a_i.
    """
    n=len(a); s=1./mu
    # status: 0=none, 1=speculative, 2=confirmed, 3=finished, 4=cancelled
    status=np.zeros(n,dtype=np.int8)
    rem=np.zeros(n)
    finish=np.full(n,np.nan)
    success_finished=np.zeros(n,dtype=np.int8)
    spec_selected=np.zeros(n,dtype=np.int8)
    wasted=np.zeros(n)
    cqueue=deque(); squeue=deque()
    cwork=0.; specwork=0.
    active=-1; now=a[0]
    # observability: last completed fast result index and posterior after that result
    last_obs=-1; posterior=pi_d
    selected=0
    def pick():
        nonlocal active
        if active>=0: return
        while cqueue:
            j=cqueue.popleft()
            if status[j]==2 and rem[j]>1.e-12:
                active=j
                return
        while squeue:
            j=squeue.popleft()
            if status[j]==1 and rem[j]>1.e-12:
                active=j
                return

    def advance(t):
        nonlocal now, active, cwork, specwork
        # process internal service completions, and accrue service exactly
        while now < t-1.e-13:
            pick()
            if active<0:
                now=t
                break
            j=active
            dt=min(t-now, rem[j])
            rem[j]-=dt
            if status[j]==2: cwork-=dt
            elif status[j]==1: specwork-=dt
            now+=dt
            if rem[j] <= 1.e-11:
                rem[j]=0.
                status[j]=3
                finish[j]=now
                active=-1
        now=max(now,t)

    ia=0; ib=0
    # The two external event streams are sorted; process completion first on ties
    while ia<n or ib<n:
        if ib<n and (ia==n or b[ib] <= a[ia]):
            t=b[ib]
            advance(t)
            j=ib
            if ev[j]:
                if status[j]==0:  # no prelaunch
                    status[j]=2; rem[j]=s; cwork+=s; cqueue.append(j)
                elif status[j]==1:
                    status[j]=2
                    cwork+=rem[j]; specwork-=rem[j]
                    if active!=j: cqueue.append(j)
                elif status[j]==3:
                    pass  # speculative work already complete; useful upon failure
                else: raise RuntimeError(('unexpected failure state',status[j]))
            else:
                if status[j]==1:
                    wasted[j]=s-rem[j]
                    specwork-=rem[j]
                    status[j]=4; rem[j]=0.
                    if active==j: active=-1
                elif status[j]==3:
                    wasted[j]=s
                elif status[j]==0: pass
                else: raise RuntimeError(('unexpected success state',status[j]))
            # Bayes filter: at B_j all earlier outcomes have already been observed.
            predictive = pi_d+(eta**(j-last_obs))*(posterior-pi_d)
            prob=predictive*p_d+(1-predictive)*p_n
            if ev[j]: numerator=predictive*p_d; denom=prob
            else: numerator=predictive*(1-p_d); denom=1-prob
            posterior=numerator/max(denom,1.e-30)
            last_obs=j
            ib+=1
            # confirmed jobs preempt speculative processing (priority), but not other confirmed.
            if active>=0 and status[active]==1 and cwork>1.e-12:
                squeue.append(active)
                active=-1
            pick()
        else:
            t=a[ia]
            advance(t)
            j=ia
            F=b[j]-t
            # Use only confirmed work available now. Speculative backlog excluded from predicted deadline.
            seq_est=max(F,cwork)+s
            early_est=max(F,cwork+s)
            direct_saving=max(0.,seq_est-early_est)
            pred_b = pi_d+(eta**(j-last_obs))*(posterior-pi_d)
            p_pred=(1-pred_b)*p_n+pred_b*p_d
            if policy.mode=='sequential': launch=False
            elif policy.mode=='oracle': launch=bool(ev[j])  # explicitly noncausal benchmark
            elif policy.mode=='always': launch=True
            elif policy.mode=='risk': launch=(p_pred>=policy.p_threshold)
            elif policy.mode=='risk_overlap': launch=(p_pred>=policy.p_threshold and direct_saving>=policy.min_saved)
            elif policy.mode=='opportunistic': launch=(cwork<=1.e-12)
            elif policy.mode in ('deadline','deadline_markov'):
                launch=(direct_saving>=policy.min_saved and seq_est>=L-policy.margin)
                if policy.mode=='deadline_markov': launch=launch and p_pred>=policy.p_threshold
            else: raise ValueError(policy.mode)
            if launch:
                status[j]=1; rem[j]=s; specwork+=s; squeue.append(j)
                spec_selected[j]=1; selected+=1
            ia+=1
            pick()
    # drain necessary full processing: all speculative jobs must be cancelled by their fast completion
    advance(now + cwork + specwork + 1.)
    assert not np.any(np.isnan(finish[ev.astype(bool)])), 'unfinished confirmed full job'
    latency = np.where(ev.astype(bool),np.maximum(finish,b)-a,b-a)
    idx=slice(warmup,n)
    tail=float(np.mean(latency[idx]>L+1.e-10))
    stats={'p_late':tail,'wasted_work_per_request':float(np.mean(wasted[idx])),
           'spec_selected_fraction':float(np.mean(spec_selected[idx])),
           'escalation_fraction':float(np.mean(ev[idx])),
           'mean_latency':float(np.mean(latency[idx])),
           'n_measured':n-warmup}
    return stats,latency


def seq_closed_form(a,b,ev,mu,L=5.,warmup=5000):
    s=1/mu; free=0.; n=len(a)
    lat=np.zeros(n)
    for i in range(n):
        if ev[i]:
            free=max(free,b[i])+s
            lat[i]=free-a[i]
        else: lat[i]=b[i]-a[i]
    return {'p_late':float(np.mean(lat[warmup:]>L+1.e-10)),
            'mean_latency':float(np.mean(lat[warmup:]))},lat


def find_capacity(a,b,ev,pol,tau=.6,low=.2,high=2.5,L=5.,eps=.001,
                  warmup=5000,p_n=.05263,p_d=1.,pi_d=.05,eta=.98,steps=12):
    while simulate(a,b,ev,high,pol,tau=tau,L=L,warmup=warmup,p_n=p_n,p_d=p_d,pi_d=pi_d,eta=eta)[0]['p_late']>eps:
        high*=1.4
        if high>50: return float('nan'),{}
    for _ in range(steps):
        mid=(low+high)/2
        s,_=simulate(a,b,ev,mid,pol,tau=tau,L=L,warmup=warmup,p_n=p_n,p_d=p_d,pi_d=pi_d,eta=eta)
        if s['p_late']>eps: low=mid
        else: high=mid
    return high,simulate(a,b,ev,high,pol,tau=tau,L=L,warmup=warmup,p_n=p_n,p_d=p_d,pi_d=pi_d,eta=eta)[0]


if __name__=='__main__':
    for model in ['regular','erlang4','poisson']:
        a,b,e,pn,pd=generate_trace(40000,533,arrival_model=model,tau=.6)
        for mu in [.3,.6,1.2,2.]:
            d,l=simulate(a,b,e,mu,Policy('Sequential'),tau=.6,warmup=1500,p_n=pn,p_d=pd)
            ref,ref_l=seq_closed_form(a,b,e,mu,warmup=1500)
            assert abs(d['p_late']-ref['p_late'])<1e-12 and np.max(abs(l-ref_l))<1e-7, (model,mu,d,ref,np.max(abs(l-ref_l)))
        print(model,'sequential validated',flush=True)
        for mode in ['oracle','always','deadline','deadline_markov']:
            pol=Policy(mode,mode,margin=1.,p_threshold=.1)
            d,l=simulate(a,b,e,1.65,pol,tau=.6,warmup=1500,p_n=pn,p_d=pd)
            print(' ',mode,{k:round(v,5) if isinstance(v,float) else v for k,v in d.items()},flush=True)
