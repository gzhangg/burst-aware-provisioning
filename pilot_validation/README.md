# Exploratory conditional-concurrency pilot

This separate pilot is reported in Section 7 of the expanded manuscript. It uses synthetic Poisson arrivals, three paired traces per configuration, and idealized preemption/cancellation and reuse of speculative progress. The pilot is **preliminary** and was not independently rerun during the main-study reproducibility audit. It does not demonstrate hardware speedups or statistically significant gains.

The supplied raw and summary CSVs are retained unchanged. The plotting asset is [Figure 10](../figures/fig10_conditional_concurrency_pilot.png).

The driver appends to `latency_ratio_results.csv`. To rerun without modifying the supplied data, first copy the entire `pilot_validation/` folder to a separate working directory, remove the copied results CSV there, and run from that directory, e.g. `python latency_ratio_sensitivity.py severe_persistent 0.5`. The main-study pipeline does not execute this pilot. The original aggregation/plotting workflow for the pilot has not been independently verified.
