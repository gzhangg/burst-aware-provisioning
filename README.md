# Burst-Aware Provisioning for Progressive Protection Under Tail-Latency Constraints

Gianna Zhang · 2026

[Research page](https://gzhangg.github.io/burst-aware.html) · [Revised manuscript (PDF)](paper/Burst_Aware_Provisioning_Tail_Latency.pdf) · [Reproducibility report](REPRODUCIBILITY.md)

## Research question

Progressive protection lets most operations complete on a low-latency fast path and sends difficult cases to a slower full-strength path. If difficult cases arrive together, the fallback queue may grow even when its average load is unchanged. **How much processing capacity is needed to meet a tail-latency constraint when escalations are bursty rather than independent?** And how does this affect the value of spending more time on preliminary protection?

![Progressive protection and equal-mean escalation patterns](figures/progressive_protection.png)

## Main findings

- A mean-preserving two-state Markov model separates average escalation frequency from burst severity and persistence. Under regular arrivals, three boundaries distinguish average stability, degraded-state local stability and absence of backlog.
- In the archived fixed-mean experiment, at 10% average escalation probability and a deadline-violation target of 0.001, severe persistent bursts require about **2.23×** the full-strength rate of independent escalation (0.983 vs. 0.441, normalized incoming rate 1). The fresh full-budget rerun gives about 2.22×.
- Across the tested deadline-violation targets from 1e-4 to 1e-2, the severe/iid ratio is about **1.9–2.8×**. These are simulation estimates for the specified model, not universal hardware provisioning factors.
- Applying established queue-tail theory yields an asymptotic decay rate. Fresh empirical slope fits differ from analytical rates by about 1.9%, 4.0%, 12.0%, and 9.3% across four settings. The ordering is consistent; a finite-deadline guarantee does not follow from the asymptotic slope alone.
- The best balance between fast-path effort and full-strength processing depends on the protection mechanism. The apparent severe-case flattening largely disappears when degraded requests remain responsive to fast-path effort.

![Archived fixed-mean provisioning results](figures/fixed_mean_provisioning.png)

![Revised empirical and analytical tail slopes](figures/fig3_tail_slope_validation.png)

The expanded paper also reports a **preliminary** conditional-concurrency pilot (Section 7), exploring whether selectively starting fallback processing early can help. Its code and supplied results are separate from the main-study rerun and were not independently verified during this revision.

## Reproducing the main study

Run from the repository root with Python 3.11+ (the prior audit used Python 3.13.5 on Linux).

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.validate
```

The standalone suite checks 20 implementation properties, including the regular-arrival no-backlog boundary, hand-worked backlog and latency calculations, Markov statistics, mean preservation and fixed-seed reproducibility.

```bash
# Quick pipeline smoke test (not manuscript-budget estimates)
python -m scripts.run_all --mode quick --output quick_output

# Full main-study experiment budget, including arrival variability
python -m scripts.run_all --mode full --output full_output

# Redraw archived-data Figures 4–9 without rerunning simulations
python -m scripts.plot_reference --output reference_figures

# Compare the full rerun with original archived CSVs
python -m scripts.compare_reference --run full_output --output reference_comparison.csv

# Recalculate the Figure 3 empirical slopes
python -m scripts.audit_tail_slopes --output tail_slope_audit.csv
```

Use fresh output directories. Archived primary values and fresh outputs are not identical; the prior audit found differences of up to about 2.7% in compared principal estimates. See the [reproducibility report](REPRODUCIBILITY.md) for details. The revised Figure 3 and Appendix B use the fresh data; Figures 4–9 and the main fixed-mean table retain the original archived values. The main-study run does not execute the separate pilot.

## Repository layout

```text
paper/                 Current PDF, LaTeX source, bibliography, original archived PDF
src/                   Model, analysis, experiments, figures and validation
scripts/               Simulation, archived-plot and comparison commands
data/reference/        Original six archived main-study CSVs (unchanged)
figures/               Manuscript figures and compatibility filenames
reproduction/          Prior full/quick outputs and archived-data redraws
audit/                 Logs, numerical comparisons, historical audit and checksums
pilot_validation/       Preliminary conditional-concurrency source and supplied CSVs
```

The manuscript can be compiled with pdfLaTeX and BibTeX from `paper/`; see [paper build notes](paper/README.md). The main-study plotting code retains its original numbering for the arrival-variability plot (Figure 10 in the original paper, Figure 11 in the expanded manuscript). The public PDF filename and existing figure aliases are preserved for stable links.

## Scope

This is a mechanism-agnostic, synthetic model of progressive protection. It uses a single fallback server, deterministic service times, and representative fast-path tradeoff curves. Calibration on device traces and extension to parallel resources remain open questions. The simulation does not establish hardware performance or a new general queueing theorem.

## Acknowledgment and license

Research advised by [Professor Kanad Basu](https://faculty.rpi.edu/kanad-basu), Rensselaer Polytechnic Institute. Code is released under the [MIT License](LICENSE). See [CITATION.cff](CITATION.cff) for citation information.
