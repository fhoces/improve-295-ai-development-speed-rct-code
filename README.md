# Improvement of "How much does AI impact development speed? An enterprise-based randomized controlled trial" (Paradis and others)

arXiv 2410.12944v3, 11 November 2024; also ICSE-SEIP 2025, pages 618-629.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper by the census project, that goes from per-participant records to Table III (Model 2: about 21 percent less time with AI), tested on made-up files. It was never run on the authors' data. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2410.12944v3. The proceedings version: https://doi.org/10.1109/icse-seip66354.2025.00060 (behind a paywall). The authors published no code and no data. Section 2 of the report lists the places searched.
- **Task instructions**: available from the authors on request (footnote 1 of the paper).
- **Participant records** (IDE telemetry, pre-task questionnaire, level table, assignment): internal to Google, not public. Access would have to be asked of the authors.

## Running

Python 3 with numpy and scipy; the tests also use pandas and statsmodels. From `improved/`:

    python3 test/make_fake.py inputs/madeup       # made-up files, shaped as the paper describes
    python3 code/run_all.py inputs/madeup out     # Table III and the t-test on the made-up files
    python3 test/run_tests.py inputs/madeup /tmp/scratch295   # tests, planted errors, moments check

The input layout is in `improved/README.md`.
