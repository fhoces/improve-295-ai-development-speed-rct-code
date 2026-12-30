# Improvement report: How much does AI impact development speed?

| | |
|---|---|
| Study | How much does AI impact development speed? An enterprise-based randomized controlled trial |
| Authors | Elise Paradis, Kate Grey, Quinn Madison, Daye Nam, Andrew Macvean, Vahid Meimand, Nan Zhang, Ben Ferrari-Church, Satish Chandra (Google), 2024 |
| Version used | arXiv 2410.12944v3, 11 November 2024 (https://arxiv.org/abs/2410.12944v3). The ICSE-SEIP 2025 proceedings copy (DOI 10.1109/icse-seip66354.2025.00060, pages 618-629) is behind a paywall and was not read. |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code written from the paper, from per-participant records to Table III; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 4.06 dollars at API list prices: 2.10 for the searches, the code and its checks and 1.96 for the second check and this repository |

## 1. Summary
The authors published no code and no data; the participant records are internal to Google. This repository adds Python code, written from the paper, that goes from per-participant records shaped as the paper describes them to Table III, Model 2 (the authors' best estimate: about 21 percent less time on the task with AI). The code was tested on made-up files only, so the new score says the method can now be run as written, not that the result was reproduced.

## 2. What the authors published
The paper (arXiv, three versions; ICSE-SEIP 2025). The task instructions are offered on request (footnote 1, page 4). No code, data or data statement. Searched on 28 December 2026: GitHub repository search by title (0 results), DataCite (0), Zenodo (0), Crossref (only the ICSE-SEIP 2025 record, no supplement or data link), the ICSE 2025 artifact evaluation track page (no entry for this paper), Google Research publications (no page found at the expected address). The census search of November 2026 had found nothing in OSF, Harvard Dataverse, Hugging Face or the arXiv source files either.

## 3. What was improved
Code (folder `code/`). One command builds the analysis file and Table III, Models 1 to 3. Time on task runs from the creation of the study workspace to the last IDE event (page 5). The five covariates are built as pages 5 and 6 state: five or more coding hours a day; 13 areas of AI use, each counted when used more than once a week; level 3 to 7; C++ among the top three languages; data logging expertise 0 to 3. The model is OLS of the natural log of minutes, with a constant. The effect in percent is (1 - exp(b)) x 100 (page 6). The code also runs the Welch t-test on log time of page 8.

Settings (file `code/settings.py`). Every choice the paper leaves open is a named switch, with its place in the paper.

Tests (folder `test/`). A generator of made-up files with the shape the paper describes: 96 participants, 48 per arm, 3 non-completers, one blank language answer, files in different row orders, and some participants still working after the tests pass. A second version of Model 2, written separately with other libraries. Seven planted errors. A check against the moments printed in Table I.

## 4. How it was checked
- Counts on the made-up files: 96 rows, 48 per arm, 3 non-completers kept, 95 language answers. Passed.
- The second version gives the same Model 2 coefficients, standard errors and adjusted R2, to 1e-8. Passed.
- Seven planted errors, each caught: hours cut at four, "about once a week" counted as frequent, arms swapped, base-10 log, non-completers dropped, time ending when the tests pass, levels matched by row order instead of by participant. The last two were added at the second check: on the first made-up files they passed every test, because all files shared one row order and nobody worked after the tests passed. The made-up files were changed so that both are caught.
- Moments check. OLS depends on the data only through means, standard deviations and correlations, and Table I prints these for the five Model 2 variables. Our estimator on a matrix with exactly these moments gives ExpCon -0.233 (s.e. 0.138) against the printed -0.24 (0.14). The other values: AvgProgHrsDay -0.377 (0.147) against -0.38 (0.15), Level -0.154 (0.078) against -0.16 (0.08), NbrHighFreqAreas -0.001 (0.025) against 0.00 (0.03), constant 5.389 (0.369) against 5.41 (0.37). Adjusted R2 0.091 against 0.095, model p 0.013 against 0.011. All standard errors round to the print. Two coefficients miss by one unit in the last digit and the constant by two, so the check fails the rule set before it was run (each value rounds to the print). A diagnostic added after that first run, and marked as such, draws Table I's values within their rounding: every printed Model 2 value then falls in the range of the results (the constant 5.41 in about one draw in ten). So the gap can come from the rounding of Table I. The result is consistent with 96 rows, a constant and the usual (classical) standard errors, but it cannot settle idle time or the other choices that act before the moments are formed. This check is arithmetic on numbers the authors printed. It is not a reproduction and it does not count toward the score.
- A run from a clean copy gave the same files.
- Second check, by a new agent that did not build the code: its own version of the chain, written from the paper and the frozen note before reading this code, gives the same Model 2 on the made-up files to ten digits. Its own OLS from Table I gives the same moments result (ExpCon -0.233, s.e. 0.138).

## 5. What it does not do
It does not reproduce the paper's result: the records are internal to Google, and the code never ran on them. The numbers it prints on the made-up files say nothing about the study. The task itself, the questionnaire wording and the telemetry format are not public; the column names and answer labels are ours. Model 4 and the other interactions of page 9 are not built, nor Tables I and II.

## 6. Choices the paper does not state
- Base of the log: natural (Table I's mean of 4.46 gives 86 minutes; the percent formula needs it).
- Idle time: the whole span from workspace creation to the last event. Switch: active time with gaps cut at 10 minutes.
- Non-completers: kept with their time, since Table I and Table III show 96 rows while 93 completed. Switch: drop.
- Standard errors: classical. Switches: HC1, HC3. The moments check fits classical errors, but it cannot rule out the others.
- Constant: included (Table III prints one; the equation on page 6 omits it).
- Confidence interval: t-based. Switch: normal.
- A blank area answer counts as no frequent use. Switch: drop the row.
- The blank language answer: dropped only from Models 1 and 3.
- The t-test of page 8 is a Welch test on the 93 completers (its 83.6 degrees of freedom and group sizes of 47 and 46 point there).
Details: `out/choices.tsv`.

## 7. How to get the data
The participant records (IDE telemetry, the pre-task questionnaire, the level table, the assignment) are held by Google and are not public. Access would have to be asked of the authors. Nothing was obtained. The repository holds no data; the made-up files are made by `test/make_fake.py`.

## 8. How to run it
Python 3.11 with numpy and scipy; the tests also use pandas and statsmodels. From the folder `improved/`:
- `python3 test/make_fake.py inputs/madeup` makes the made-up files.
- `python3 code/run_all.py inputs/madeup out` builds the analysis file, Table III and the t-test.
- `python3 test/run_tests.py inputs/madeup <scratch folder>`, `python3 test/rounding_diagnostic.py` and `python3 test/switch_runs.py inputs/madeup` run the checks.
With the authors' records in the same four files, the second command would give their Table III only if their choices are those in `code/settings.py`; it has never been run on their records.

## 9. Files
There is no `original/` folder: the authors published no code or data. `improved/` holds `code/` (settings, pipeline, one command), `test/` (made-up file generator, tests, moments check, rounding diagnostic, switch runs), `out/` (results on made-up files, checks, choices), `inputs/SOURCES.tsv` (what each input is and the hash of each made-up file) and `log/frozen.txt` (the choices fixed before any run, with dated lines added later).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
