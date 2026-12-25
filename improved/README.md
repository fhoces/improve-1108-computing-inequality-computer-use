# Computing Inequality (Autor, Katz and Krueger, 1998): Table V in Python

The report is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: the one command. It runs the regressions and the checks.
- `code/table5.py`: the translation of the authors' Stata code.
- `code/authors_log.py`: reads the numbers of the authors' log, for the checks only.
- `inputs/SOURCES.tsv`: address and sha256 of the one input, `akk-comp_table5.zip`. Put the file in this folder.
- `test/printed_table_v.tsv`: the three printed numbers of the main result. The other 61 places are empty. To check the whole table, type the
  numbers in from page 1190 of the article. Empty places are not checked.
- `out/`: our Table V, the checks, the industries left out, the diagnostics and the choices.
- `log/frozen.txt`: the rule and the choices, written before the run, with the additions made after it.
