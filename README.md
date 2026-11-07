# Burst-Aware Provisioning for Progressive Protection

**Under tail-latency constraints**

[Research page](https://gzhangg.github.io/burst-aware.html) ·
[Paper](paper/Burst_Aware_Provisioning_Tail_Latency.pdf)

Burst-Aware Provisioning studies progressive-protection systems in which most
operations complete on a low-latency fast path while difficult cases escalate
to slower full-strength processing.

The central research question is:

> **How much full-strength processing capability is needed when difficult cases
> arrive in bursts rather than independently, even if their average frequency
> is unchanged?**

The project combines queueing theory, Markov modeling, Monte Carlo simulation,
and sensitivity analysis to separate **average escalation frequency** from
**temporal concentration**.

---

## Motivation

Progressive protection reduces common-case overhead by reserving expensive
fallback processing for difficult operations. But once fallback work is rare
and conditional, provisioning from its average frequency alone can be
misleading.

Two systems can generate the same amount of full-strength work on average while
producing very different queue buildup and tail latency if one system receives
mostly isolated escalations and the other receives persistent bursts.

This project studies that gap between average load and temporal concentration.

---

## Main findings

- At fixed average escalation probability, stronger and more persistent bursts
  require substantially more full-strength capability.

- Across tested tail-violation targets from `1e-4` to `1e-2`, the
  severe-persistent / iid provisioning ratio ranges from about **1.9× to 2.8×**.

- The exact fast-path/full-strength co-design conclusion is **model-dependent**.
  When degraded requests remain responsive to fast-path effort, the
  severe-case flattening in the original extreme model largely disappears.

- Under high persistence, the finite provisioning point moves toward the
  degraded-state local-stability boundary. The run-length scaling shown in the
  study is treated as an exploratory heuristic rather than a theorem.

The robust conclusion is therefore about **provisioning**: temporal
concentration matters even when average escalation frequency does not change.
The preferred balance between fast-path effort and full-strength processing
depends more strongly on the underlying protection mechanism.

---

## Analytical model

The model uses a nominal state and a degraded state. Burst severity controls the
contrast between their escalation probabilities, while burst persistence
controls how long the environment tends to remain in one state.

For request `i`, fast-path completion is

```text
B_i = max(A_i, B_{i-1}) + tau
```

and an escalated request requires deterministic full-strength service

```text
S_E = 1 / mu_E.
```

The full-strength workload evolves as

```text
Q_{i+1} = max(0, Q_i + Y_i - (B_{i+1} - B_i)).
```

Under regular arrivals, the model identifies three useful provisioning
boundaries:

- a **mean-stability floor**,
- a **degraded-state local-stability boundary**, and
- a **no-backlog boundary**.

The same model also yields an analytical backlog tail-decay rate that connects
greater burst persistence with heavier backlog tails.

---

## Repository structure

```text
.
├── README.md
├── LICENSE
├── CITATION.cff
├── requirements.txt
├── paper/
│   └── Burst_Aware_Provisioning_Tail_Latency.pdf
├── src/
│   ├── config.py
│   ├── model.py
│   ├── analytics.py
│   ├── experiments.py
│   ├── plots.py
│   └── validate.py
├── scripts/
│   ├── run_all.py
│   └── plot_reference.py
├── data/
│   └── reference/
└── figures/
```

---

## Reproducing the study

Python 3.11+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run a short smoke test:

```bash
python scripts/run_all.py --mode quick --output quick_output
```

Run the manuscript-budget simulation suite:

```bash
python scripts/run_all.py --mode full --output full_output
```

The full run uses longer traces and multiple independent replications and can
take substantially longer than the smoke test.

### Exact archived outputs

`data/reference/` contains the CSV outputs used for the current manuscript's
headline simulations. These files can be used to redraw the current result
figures without rerunning the Monte Carlo experiments.

From the repository root:

```bash
python scripts/plot_reference.py
```

---

## Validation

The code includes checks for:

- mean-preserving escalation probability
- iid limits
- stationary state fractions
- transition probabilities
- degraded-run length
- service-demand covariance
- regular-arrival fast-path timing
- fixed-seed reproducibility
- the no-backlog boundary
- the normalized iid tail-decay result

---

## Scope

This is a mechanism-agnostic systems model. The full-strength path may represent
stronger decoding, rereading, retransmission, or another expensive fallback
action.

The current model uses a single full-strength server and synthetic fast-path
tradeoff curves. A hardware-specific study should replace those curves with
measured or otherwise validated data and can extend the model to parallel
resources and variable full-strength service times.

---

## Paper

The current manuscript is available in [`paper/`](paper/).

---

## Acknowledgment

This research was conducted under the guidance of
[Professor Kanad Basu](https://faculty.rpi.edu/kanad-basu)
at Rensselaer Polytechnic Institute (RPI).

---

## License

Code is released under the MIT License.
