# How much does AI impact development speed? (Paradis and others, 2024): code written from the paper

What was done and how it was checked: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

The authors published no code and no data. The participant records are internal to Google. This folder holds Python code, written from the paper (arXiv 2410.12944v3; ICSE-SEIP 2025), that goes from four per-participant files to Table III, Models 1 to 3, and the Welch t-test of page 8. It was run only on made-up files, which say nothing about the study.

## What each file does

- `code/settings.py`: every choice the paper leaves open, as a named switch. `out/choices.tsv` gives the place in the paper for each.
- `code/pipeline.py`: time on task from the telemetry (workspace creation to the last IDE event), the covariates from the questionnaire, the level table and the assignment, OLS with classical standard errors, and the Welch t-test.
- `code/run_all.py`: one command; writes `out/analysis_file.csv`, `out/table3.tsv` and `out/results.txt`.
- `test/make_fake.py`: the made-up files. `test/run_tests.py`: counts, a second version of Model 2 with statsmodels, seven planted errors, and the check against the moments of Table I. `test/rounding_diagnostic.py`: added after the first moments run, draws Table I within its rounding. `test/switch_runs.py`: Model 2 under each alternative switch.

## Input layout (one folder, CSV with a header; column names are ours)

- `assignment.csv`: participant_id, condition (AI or noAI).
- `telemetry_events.csv`: participant_id, timestamp (ISO 8601), surface, event (workspace_created, all_tests_passed and other IDE events).
- `pretask_questionnaire.csv`: participant_id, coding_hours_per_day (1 to 7 or "8 or more"), ai_freq_<area> for the 13 areas of page 6, top_languages (";" separated), datalog_expertise (Learner, Practitioner, Advanced, Expert).
- `levels.csv`: participant_id, level (3 to 7).

## How to run

    python3 test/make_fake.py inputs/madeup
    python3 code/run_all.py inputs/madeup out
    python3 test/run_tests.py inputs/madeup /tmp/scratch295
