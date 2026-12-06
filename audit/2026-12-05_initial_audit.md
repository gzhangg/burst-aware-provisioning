# Local reproducibility audit — 2026-12-05

This is an offline maintenance draft for the author to review. It was built from the supplied `burst-aware-provisioning-main.zip` (archive comment `9641a67c871cb86f374efc08b7ed85e5071fee27`). No GitHub access or publishing was performed. The original manuscript, original figure assets, archived CSVs, simulator dynamics, random seed scheme, analytical model, and manuscript experiment budgets are preserved. The new corrected schematic is a separate asset. The only change to experimental aggregation is the handling and reporting of infeasible replications; the main six studies have no such missing values.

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
| `python -m scripts.audit_tail_slopes --output tail_slope_audit.csv` | Passed: fresh slope estimates; discrepancy with manuscript remains |

The logs and summary comparison CSVs are in `audit/`. The separate audit-evidence ZIP contains the newly generated full-budget and quick-budget CSVs and figures plus the archived-data redraws. The schematic in the evidence bundle was regenerated separately after the final cosmetic queue illustration adjustment; this does not affect the simulation. Full and quick runs use their respective original budgets and deterministic seeds. Quick-mode results are only smoke-test outputs, not publication estimates.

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

## Important unresolved issue: Figure 3

The original manuscript reports relative slope differences of 0.6%, 0.3%, 1.9%, and 7.8% (iid, moderate, strong, severe). The supplied plotting code does not reproduce these numbers. It originally used a 60-point continuous threshold grid, even though the normalized queue in this experiment has integer-valued backlog (service time 2, arrival interval 1). This repeats survival probabilities at noninteger thresholds and distorts the fit, especially in the iid case. The corrected code uses each integer threshold once, retaining the original seeds, simulation lengths, and fit bounds. A fresh calculation gives:

| Case | Analytical decay rate | Fresh fitted rate | Relative difference |
|---|---:|---:|---:|
| iid | 2.197225 | 2.238614 | 1.88% |
| moderate | 0.667839 | 0.641177 | 3.99% |
| strong | 0.159903 | 0.179119 | 12.02% |
| severe | 0.045845 | 0.050099 | 9.28% |

The directional tail-decay effect is supported, but **the manuscript's all-four-cases-within-8% claim is not reproduced**. Rare-tail fits are sensitive to the sample, threshold range and lattice treatment. Do not claim the old 8% bound as verified. The author should recover the exact original Figure 3 generation code/seeds/fit ranges if possible or revise the manuscript's Figure 3, caption and associated paragraph to describe the new estimates and the finite-sample limitations. No seed or fit-range search was performed to obtain more favorable agreement. The original PDF is preserved pending author review. The analytical result is an asymptotic slope, not an exact finite-deadline probability; this discrepancy is not evidence against the main provisioning result.

## Appendix arrival variability

Fresh full-budget results are in the separate evidence ZIP. There are 192 design points: 150 have all three replications feasible within the search bracket, 42 have none; no mixed-feasibility points occurred in this run. The code now reports finite-replication counts and computes conditional confidence summaries using the actual finite sample count. A missing rate means no feasible rate was found under the implemented deadline test and finite search bracket, not necessarily a proof of physical impossibility. In quick mode, a one-replication interval has no inferential significance. The archived reference folder does not contain Appendix arrival data. Its fresh full-budget summary supports the qualitative trend, but does not exactly match the original paper's Table 2. For example, the severe gamma-stress minimum is 2.021 in this run versus 2.102 in the paper. A fresh replication report is provided rather than changing the paper.

## Manuscript and figure provenance

The PDF inside the ZIP is not byte-identical to the separately uploaded PDF titled `Burst_Aware_Provisioning_Tail_Latency.pdf`; the extracted texts also differ (e.g., the abstract reports 2.22× versus approximately 2.2× and the nonlinear co-design wording differs). The ZIP manuscript is the authoritative input for this maintenance pass; neither version was edited. Before publication the author should select the intended manuscript version and synchronize it with the public website and code. The corrected schematic is `figures/progressive_protection_corrected.png`; the original diagram had three scattered versus four clustered escalations despite the same-mean caption. The new diagram uses three in each sequence. Queue icons are schematic, not a calculated time series. Original figure assets are preserved; the new plots are separately identified. Figures 4–9 are reproducible redraws of the archived CSVs, not guaranteed pixel-identical to the paper's embedded images.

## Scope and remaining actions

- Review this maintenance draft, especially the slope discrepancy, before public use.
- Recover provenance of original archived seeds and figure-generation scripts, or publish a clearly versioned updated manuscript/outputs based on the rerun. Do not silently replace archived results.
- Synchronize the project page to the chosen manuscript. In particular, remove the old all-four-within-8% claim unless the original experiment is recovered and reproduced.
- This audit does not establish a new queueing theorem, hardware validation, finite-sample guarantees, or code behavior beyond the studied parameter ranges. A full mathematical peer review has not been conducted.
