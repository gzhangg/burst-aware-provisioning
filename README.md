# Burst-Aware Provisioning for Progressive Protection

**Gianna Zhang · 2026**

This repository contains the simulation, analytical helpers, validation checks,
reference outputs, and manuscript for:

> **Burst-Aware Provisioning for Progressive Protection Under Tail-Latency Constraints**

## Research question

Progressive protection keeps most operations on a low-latency fast path and
sends difficult cases to slower full-strength processing. This project asks:

**How much full-strength processing capability is needed when difficult cases
occur in bursts rather than independently, even if their average frequency is
the same?**

The model separates **average escalation frequency** from **temporal
concentration** so burstiness can be studied without simultaneously increasing
the average fallback load.

## Main findings

- At fixed average escalation probability, stronger and more persistent bursts
  require substantially more full-strength capability.
- Across tested tail-violation targets from `1e-4` to `1e-2`, the
  severe-persistent / iid provisioning ratio ranges from about **1.9× to 2.8×**.
- The exact fast-path/full-strength co-design conclusion is **model-dependent**:
  when degraded requests remain responsive to fast-path effort, the severe-case
  flattening in the original extreme model largely disappears.
- Under high persistence, the finite provisioning point moves toward the
  degraded-state local-stability boundary; the run-length scaling shown here is
  treated as an exploratory heuristic, not a theorem.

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

The full run includes longer traces and multiple independent replications and
can take substantially longer than the smoke test.

## Exact archived outputs

`data/reference/` contains the CSV outputs used for the current manuscript's
headline simulations. These can be used to redraw the current result figures
without rerunning the Monte Carlo experiments.

From the repository root:

```bash
python scripts/plot_reference.py
```

## Model summary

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

The original mean-preserving burst model uses a nominal state and a degraded
state. Burst severity changes the contrast between their escalation
probabilities, while persistence controls how long the environment tends to
remain in one state.

## Validation

The code includes validation checks for:

- mean-preserving escalation probability,
- iid limits,
- stationary state fractions,
- transition probabilities,
- degraded-run length,
- service-demand covariance,
- regular-arrival fast-path timing,
- fixed-seed reproducibility,
- the no-backlog boundary,
- and the normalized iid tail-decay check.

## Scope

This is a mechanism-agnostic systems model. The full-strength path may represent
stronger decoding, rereading, retransmission, or another expensive fallback
action. The current model uses a single full-strength server and synthetic
fast-path tradeoff curves; hardware-specific work should replace those curves
with measured data.

## Paper

The current manuscript is available in [`paper/`](paper/).

## License

Code is released under the MIT License.
