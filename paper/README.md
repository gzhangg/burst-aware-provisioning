# Manuscript

The current compiled PDF is `Burst_Aware_Provisioning_Tail_Latency.pdf`. `main.tex` and `references.bib` are its revised LaTeX sources, with figure paths adjusted for the repository layout. Compile from this directory:

```bash
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

For Overleaf, upload this folder and the repository-level `figures/` directory preserving their relative layout, or use the standalone LaTeX package. The original November 2026 public PDF is in `archive/`. The expanded paper contains a preliminary conditional-concurrency pilot, not independently rerun during the main-study audit.

If BibTeX is unavailable, the supplied `main.bbl` is sufficient for the unchanged bibliography: run `pdflatex main.tex` twice. The repository-layout source was successfully rebuilt this way.
