# Local reproducibility audit — 2026-12-05

The main-study audit was performed offline on the original public snapshot (`9641a67c871cb86f374efc08b7ed85e5071fee27`). The revised repository integrates that audit with the updated expanded manuscript. The original manuscript and schematic remain archived; archived CSVs, simulator dynamics, random seed scheme, analytical model and manuscript experiment budgets are preserved. The only change to experimental aggregation is the handling and reporting of infeasible replications; the main six studies have no such missing values.

## Environment and executed workflows

Python 3.13.5; NumPy 2.3.5; pandas 2.2.3; SciPy 1.17.0; Matplotlib 3.10.8; Numba 0.65.1. Linux, with the noninteractive Matplotlib Agg backend. Existing installed dependencies were used; a fresh package installation and other operating systems were not tested.

| Workflow | Status |
|---|---|
| `python -m src.validate` | Passed: 20 checks |
| `python -m scripts.plot_reference --output reference_figures` | Passed: six archived-data figures (4–9) |
| Direct invocation of `scripts/plot_reference.py` from outside the repository | Passed |
| `python -m scripts.run_all --mode quick --output quick_output` | Passed: eight CSVs, ten figures |
| `python -m scripts.run_all --mode full --output full_output` | Passed: eight CSVs, ten figures, all manuscript-budget sweeps including arrival variability |
| `python -m scripts.compare_reference --run full_output --output reference_comparison.csv` | Passed: grids matched, exact numerical equality not achieved |
| `python -m scripts.audit_tail_slopes --output tail_slope_audit.csv` | Passed: fresh slope estimates; incorporated into revised manuscript |

The logs and summary comparison CSVs are in `audit/`. The `reproduction/` directory contains the newly generated full-budget and quick-budget CSVs and figures plus the archived-data redraws. The schematic in the evidence bundle was regenerated separately after the final cosmetic queue illustration adjustment; this does not affect the simulation. Full and quick runs use their respective original budgets and deterministic seeds. Quick-mode results are only smoke-test outputs, not publication estimates.

## Principal numerical results

| Metric | Archived | Fresh full-budget |
|---|---:|---:|
| Fixed mean iid rate (beta=0, eta=0) | 0.441177 | 0.441177 |
| Fixed mean severe rate (beta=1, eta=0.98) | 0.982956 | 0.981475 |
| Ratio of fixed-mean estimated rates | 2.228032 | 2.224673 |
| Sensitivity-study ratio at epsilon=0.001 | 2.221565 | 2.220742 |
| Min/max sensitivity-study ratio | 1.925970–2.807744 | 1.934438–2.807375 |
| Run-length scaling descriptive R² | 0.998991 | 0.999284 |

The fixed-mean ratio is a ratio of mean rates; the sensitivity study reports the mean of paired replication-wise ratios. They are separate experiments. All six main-study CSV grids match the archives. The largest relative difference in the principal rate/ratio columns is 2.72% (linear co-design); this does not establish equivalence of all interval estimates. See `audit/reference_comparison.csv` for per-table details. The code's seed derivation and model implementation were retained; the precise cause of the archive-vs-rerun differences has not been established. The numerical values are independently rerun from the available code, not independent external validation. The original data are not silently overwritten.

The severe linear co-design curve remains nearly flat (fresh range 0.952494–0.962053); the responsive variants decline toward the upper fast-path grid endpoint. The nonlinear iid low point is near tau=0.70. The run-length relationship remains a descriptive heuristic, not a theorem. These support the original qualitative conclusions.

## Historical discrepancy and updated Figure 3

The original manuscript reports relative slope differences of 0.6%, 0.3%, 1.9%, and 7.8% (iid, moderate, strong, severe). The supplied plotting code does not reproduce these numbers. It originally used a 60-point continuous threshold grid, even though the normalized queue in this experiment has integer-valued backlog (service time 2, arrival interval 1). This repeats survival probabilities at noninteger thresholds and distorts the fit, especially in the iid case. The corrected code uses each integer threshold once, retaining the original seeds, simulation lengths, and fit bounds. A fresh calculation gives:

| Case | Analytical decay rate | Fresh fitted rate | Relative difference |
|---|---:|---:|---:|
| iid | 2.197225 | 2.238614 | 1.88% |
| moderate | 0.667839 | 0.641177 | 3.99% |
| strong | 0.159903 | 0.179119 | 12.02% |
| severe | 0.045845 | 0.050099 | 9.28% |

The directional tail-decay effect is supported, but the original all-four-cases-within-8% claim was not reproduced. The revised manuscript now reports these fresh estimates in Section 4.4 and Figure 3 and acknowledges threshold-range sensitivity. No seed or fit-range search was performed to obtain more favorable agreement. The analytical result is an asymptotic slope, not an exact finite-deadline probability. The prior 8% claim is superseded, not independently recovered.

## Appendix arrival variability

Fresh full-budget results are in `reproduction/full_budget/data/`. There are 192 design points: 150 have all three replications feasible within the search bracket, 42 have none; no mixed-feasibility points occurred in this run. The code now reports finite-replication counts and computes conditional confidence summaries using the actual finite sample count. A missing rate means no feasible rate was found under the implemented deadline test and finite search bracket, not necessarily a proof of physical impossibility. In quick mode, a one-replication interval has no inferential significance. The archived reference folder does not contain Appendix arrival data. Its fresh full-budget summary supports the qualitative trend, but does not exactly match the original paper's Table 2. For example, the severe gamma-stress minimum is 2.021 in this run versus 2.102 in the paper. The revised Appendix B reports the fresh results.

## Manuscript and figure provenance

The current expanded manuscript is `paper/Burst_Aware_Provisioning_Tail_Latency.pdf`; its LaTeX source is `paper/main.tex`. Section 4.4, Figure 3, Section 5.1, Figure 1, and Appendix B/Figure 11 were revised. Figures 4–9 and the primary fixed-mean table retain archived values. Fresh main-study outputs are in `reproduction/full_budget/`, smoke-test outputs in `reproduction/quick_budget/`, and archived-data redraws in `reproduction/archived_figures/`. The original public PDF and original schematic are preserved under `paper/archive/` and `figures/archive/`. The original-assets checksum list refers to paths in the original snapshot; use the archived paths for the two replaced files.

The expanded manuscript includes a separate preliminary conditional-concurrency pilot (Figure 10); its supplied code and data are preserved under `pilot_validation/` but were not independently rerun. The main-study script names its arrival plot `fig10_arrival_robustness.png` for compatibility with its original numbering; it is Figure 11 in the expanded manuscript.

The original audit is retained in `audit/2026-12-05_initial_audit.md` as a historical record. Its pending manuscript revisions have been addressed, but exact reproduction of all archived primary results has not been achieved.

## Scope

This audit does not establish a new queueing theorem, hardware validation, finite-sample guarantees, or correctness outside the studied parameter ranges. The pilot remains preliminary. A full mathematical peer review and clean dependency installation on other operating systems have not been conducted.

## Repository packaging verification

After reorganizing the revised manuscript into the existing public repository layout, the standalone validation suite passed 20/20 checks, the quick pipeline produced eight CSVs and ten figures, the archived plotting command generated six figures, and the comparison script reproduced the prior comparison table. The new quick run matched 8/8 retained quick CSVs byte-for-byte. The manuscript source compiled with pdfLaTeX and the supplied `paper/main.bbl` to 37 pages; extracted text matches the previously compiled revised PDF exactly. BibTeX was not available in this packaging environment; the bibliography was reused, not regenerated. The earlier full-budget run is preserved under `reproduction/full_budget/` and was not repeated for packaging. The pilot remains unverified. See `audit/release_*.log` for the current code checks.
