# Improvement of "Computing Inequality: Have Computers Changed the Labor Market?" (Autor, Katz and Krueger)

Quarterly Journal of Economics 113(4), November 1998, pp. 1169-1213.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: the authors' Stata code for
Table V, translated to Python, so that the result runs again with free software. The table relates the rise of computer use at work to the
share of college graduates in 191 industries. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://academic.oup.com/qje/article-pdf/113/4/1169/5406877/113-4-1169.pdf.
- **The authors' data, Stata code and log for Table V** (public, no account): `akk-comp_table5.zip`, entry "Table 5" of this paper on
  https://economics.mit.edu/people/faculty/david-h-autor/data-archive. The direct address and the sha256 are in `improved/inputs/SOURCES.tsv`.
  The same page has the files for the other tables.

## Running

Python 3.11 with numpy, pandas and scipy. From `improved/`, with `akk-comp_table5.zip` in `inputs/`:

    python3 code/run_all.py inputs

It takes a few seconds, writes the results to `out/`, and stops with an error when a check fails.
