# Change log — offline maintenance draft (2026-12-05)

- `scripts/run_all.py`, `scripts/plot_reference.py`, `scripts/__init__.py`: support documented module commands and direct script execution. The archived figure script locates `data/reference/` from the repository root, accepts an output path, and has a main guard.
- `src/validate.py`: replace the finite-value-only no-backlog test with an all-escalation workload and latency test; add six checks (hand-worked queue, hand-worked deadline misses, overload, empirical beta=0 independence, responsive mean preservation, bisection). Total: 20 checks.
- `src/experiments.py`: correctly handle no finite replications and compute conditional intervals using the finite count; add feasible/total counts to appendix results. No changes to model, budgets, seeds, or main-study estimation for finite results.
- `src/plots.py`: correct the same-mean schematic counts; fit Figure 3 on distinct integer thresholds; handle insufficient positive-survival observations in quick mode. The original slope-fit claim is not reproduced; see audit.
- `figures/progressive_protection_corrected.png`: corrected illustration, separate from original archived asset.
- `scripts/compare_reference.py`, `scripts/audit_tail_slopes.py`: add reproducible numerical comparisons and tail-slope audit.
- `README.md`, `REPRODUCIBILITY.md`, `audit/`: clarify run instructions, scope, exact versus approximate reproducibility, audit evidence, and unresolved manuscript provenance.
- Original manuscript, original reference data and original figures retained unchanged.

## Integrated manuscript and repository revision

- Replaced canonical PDF with the revised expanded manuscript and added its LaTeX source. Retained the original PDF and schematic under archive paths.
- Updated Figure 1, Section 4.4/Figure 3, Section 5.1, and Appendix B/Figure 11; retained archived main-study values and Figures 4–9.
- Bundled the recorded full/quick outputs separately and updated documentation to reconcile the historical audit.
- Retained the exploratory pilot code and data; it was not independently rerun.
- Preserved the original public paths and six reference CSVs.

- Public packaging: renamed the pilot scripts and CSVs to descriptive research-oriented names; updated imports, output paths, and README commands. Numerical data and manuscript are unchanged.
