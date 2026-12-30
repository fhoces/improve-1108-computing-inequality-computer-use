# Improvement report: computers and the share of college graduates by industry, in Python

| | |
|---|---|
| Study | Computing Inequality: Have Computers Changed the Labor Market? |
| Authors | David H. Autor, Lawrence F. Katz and Alan B. Krueger, 1998 |
| Version used | Quarterly Journal of Economics 113(4), November 1998, pp. 1169-1213, https://academic.oup.com/qje/article-pdf/113/4/1169/5406877/113-4-1169.pdf. Code, data and log for Table V as posted on an author's data page, with a log of 12 August 2008 |
| Census score before | 3 of 6: code and data are public, and the code needs Stata, a licensed program |
| Census score after | 5 of 6: the main result about computers runs again with free software from the authors' prepared data; marks "our translation; the authors' prepared data" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6 (claude-opus-5-6), under the census project's improvement protocol |
| Cost | 2.61 dollars at API list prices: 1.51 for the searches, the code and its checks and 1.10 for the second check and this repository |

## 1. Summary

The authors published the data, the Stata code and the log of Table V, but the code runs only with a Stata licence. This improvement translates that code to Python and runs it on the authors' file. The main result, a faster rise in the share of college graduates in industries where computer use at work rose more (coefficient .152, standard error 0.025 in the paper), comes out as 0.1524191 with 0.0248412, the same digits as the authors' log. The score of 5, not 6, means that the chain starts from averages by industry that the authors made, not from the survey records.

## 2. What the authors published

- The data page of one author at MIT (https://economics.mit.edu/people/faculty/david-h-autor/data-archive) has nine files for this paper: workbooks for Tables I to IV, and data, code and logs for Tables V to VIII and Figure I. The file for Table V was downloaded again on 25 December 2026. It is the same as the copy scored in the census.
- That file holds averages by industry and year from the Current Population Survey (CPS), the Stata code, its log and a file saved in the middle of the run. The code that made the averages is not in it.
- The code and its log are a later version than the article. The dated comments in the code are of 1995 and 1996, and the log closed on 12 August 2008.
- The same page has a table that links the industry codes of 1970, 1980 and 1990, among the files of a later paper (`ind6090.zip`). It has the same number of industries, 194, as the data used here. It was not used.
- Searches on 25 December 2026 for newer materials: GitHub (two searches) and DataCite. Neither returned anything for this paper.

## 3. What was improved

- **The translation** (`code/table5.py`). It builds the change in the share of each education group from 1979 to 1993, the change in computer use from 1984 to 1993, the weights, and the ten regressions of the authors' code. Eight of them are the columns of Table V. The other two, on the average years of education, are in the log and not in the table.
- **One command** (`code/run_all.py`). It runs the regressions, compares them with the authors' files and the printed table, and writes everything to `out/`.
- **What the main number says.** In an industry where the share of workers who use a computer rose by 10 percentage points more between 1984 and 1993, the share of college graduates rose by 0.15 percentage points more in each year from 1979 to 1993. The authors say that this link may not be a causal effect.

## 4. How it was checked

The builder ran the checks below, and a second agent, which did not build it, ran them again. The results are in `out/checks.txt`.

- **Main number.** 0.1524191 against .152 in the paper and .1524191 in the log. Standard error 0.0248412 against 0.025 and .0248412. The rule, written before the run, asked for the three printed digits. The numbers of the paper and the log were known by then.
- **Second calculation.** Before it opened our code, the second agent computed Table V in R, from the rules in `log/frozen.txt`, the paper and the authors' files. It got 0.152419 with standard error 0.024841, 191 industries.
- **Printed Table V.** With all 64 numbers of the table typed in, all 64 round to the printed digits: coefficients, standard errors, R2, number of industries and average changes. In the first run it was 63 of 64. Our check had taken the average changes of part (2) over 190 industries, and the authors' code takes them once, over 191. The check was corrected, and the authors' code and log confirm the correction: they have one summary, on 191 industries, and the paper prints the same four averages in both parts. No regression changed. The repository does not repeat the authors' table: the test file has only the coefficient, its standard error and the number of industries, and empty places for the other 61 numbers. So `out/checks.txt` shows 3 of 3.
- **The authors' log.** All 400 numbers in its summaries and regressions are equal to the last digit shown.
- **The file saved in the middle of the run.** All 4,656 cells (194 industries, 24 variables) are equal in single precision.
- **Tests that must fail.** Without weights the coefficient is 0.044. With the change in computer use from 1984 to 1989 it is 0.188. With the changes in computer use shuffled across industries it is 0.036. None gives .152.
- **Planted error.** With the weights, the list of dropped industries, the lagged education or the formula of the standard errors changed in a copy, the program reports failed checks and stops. With the targets changed in place of the code, the checks fail and our Table V stays the same: no target enters the calculation.
- **Clean copy.** A run from a new folder gave the same four output files.

## 5. What it does not do

- It does not build the averages by industry from the CPS records. That needs the CPS files of October 1984 and October 1993 (computer use), the CPS records of 1979 and 1993 (education) and, for part (2), May 1974. A script did not get the October files: the listing of CPS files at the National Bureau of Economic Research refused it, and the public folder of the Census Bureau starts in 1994.
- It does not cover Tables VI to VIII or Figure I, which test the link with other data.
- It does not judge whether computers caused the change in education.

## 6. Choices the paper does not state

The full list is in `out/choices.tsv`. All of them come from the authors' code or log, except the last.

- **Industries left out.** The data have 194 industries and the table uses 191. Two (codes 301 and 332) have a missing change. The authors' code also leaves out codes 122 and 301, which it calls suspect. The paper gives the number 191 and not the reason. With industry 122 kept, the coefficient is 0.1524192. One more industry (code 790) has no data for 1974 and leaves part (2) only, which has 190.
- **Order of the steps.** The employment shares behind the weights are computed after these industries leave.
- **Kind of weights and errors.** Analytic weights and classical standard errors, as in the log.
- **Single precision.** Stata stores new variables with about seven digits. The translation does the same. In double precision the coefficient has the same seven digits.

## 7. How to get the data

One file, `akk-comp_table5.zip` (213,236 bytes), from the data page named in section 2, entry "Table 5" of this paper. The download is free and needs no account. `inputs/SOURCES.tsv` has the direct address and the sha256. No licence is stated, so the repository does not hold the file.

## 8. How to run it

Python 3.11 with numpy 1.26, pandas 2.2 and scipy 1.13. From the folder `improved/`, with `akk-comp_table5.zip` in `inputs/`:

    python3 code/run_all.py inputs

It takes a few seconds. It stops with a message when the file is missing, and with an error when a check fails.

## 9. Files

- `code/`: the translation (`table5.py`), the reader of the authors' log (`authors_log.py`) and the command (`run_all.py`).
- `inputs/SOURCES.tsv`: the address and the sha256 of the data file.
- `test/printed_table_v.tsv`: the three printed numbers of the main result, and empty places for the rest of Table V, to be typed in from page 1190 of the article. Used only by the checks.
- `out/`: our Table V, the checks, the industries left out, the diagnostics and the choices.
- `log/frozen.txt`: the rule and the choices, written before the run, with the additions made after it.
