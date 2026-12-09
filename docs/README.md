# Project guide

The place to start: where the important documents are, what to tell the teacher, and what is still open.
Updated 2026-12-09.

## Read first

- [Personal notes](../personal/README.md): what to tell the teacher, and the learning model explained in plain
  words (straight line → Kalman filter).
- [Learning model plan](learning-model/README.md): the model that will learn from each user's workouts, with its
  C4 architecture diagram. Planned, not built yet.

## Important documents

| Document | What it is for |
|---|---|
| [Main README](../README.md) | How to install and run the app; what each file does |
| [Coach evaluation](../evaluation/README.md) | How the AI coach is tested (28 questions, rubric) and the results for prompt v1, v3 and v4 |
| [Model card: AI coach](model-card-coach.md) | The language model: what it gets, what it never gets, scores, known limitations |
| [Model card: calories](model-card-calories.md) | The calorie model experiment, and why the app uses a formula instead |
| [Formulas and sources](formulas.md) | Every formula the app uses, with its source |
| [Database schema](database_schema.md) | What is stored, per table and column |
| [Architecture](architecture.svg) | How the parts of the current app connect (editable: [architecture.drawio](architecture.drawio)) |
| [Data quality assessment](data-quality.md) | LO2: every data check linked to the ISO/IEC 5259-2 characteristics |
| [Data README](../data/README.md) | Datasets, licences, and why ExerciseDB was dropped |
| [Decision log](decisions.md) | The main choices, when and why, with evidence |
| [Sprint notes](sprint-notes/) | Data notes from Phase 2 (Word) |
| [Phase 3 report](reports/) | Development report (Word); needs an update for the work since 2026-12-08 |
| [Impact statement](https://claude.ai/artifact/FKyWE2b8YzTxjon2LR4hrR) | LO1, TICT categories (Claude Docs; export to Word to hand in) |

## Evidence per learning outcome

| Learning outcome | Evidence | Still to do |
|---|---|---|
| **LO1** Responsible AI for Society | [Impact statement](https://claude.ai/artifact/FKyWE2b8YzTxjon2LR4hrR); privacy and security in the [README](../README.md#run-the-app); [AI coach model card](model-card-coach.md) (what the AI never gets, bias); injury field and the 50+ rule in the [decision log](decisions.md); bias check in the [calorie model card](model-card-calories.md#bias-check-test-set-app-only-random-forest-vs-met-formula) | Finish the impact statement; check legal and privacy points with Mara |
| **LO2** Data and Knowledge Stewardship | [Data quality assessment](data-quality.md) (ISO/IEC 5259-2); [data README](../data/README.md) (sources, licences); [sprint notes](sprint-notes/); cleaning in `src/data_prep.py`, reproducible build tested in `tests/test_build_processed.py`; [formulas with sources](formulas.md) | Check the data quality draft; align it with the full standard if the school gives access |
| **LO3** Model Interaction and Adaptation | [Coach evaluation](../evaluation/README.md) (prompt v1 → v4); [AI coach model card](model-card-coach.md); [feasibility notebook](../notebooks/coach_feasibility.ipynb); [calorie experiment](model-card-calories.md); [learning model plan](learning-model/README.md) | Finish the agreement check; build and test the learning model |
| **LO4** (user testing) | None yet | Let 1–2 people test the app and write down what they did and what changed |
| **LO5, LO6** (reflection, AI-use log) | [Decision log](decisions.md) as input; AI use described in the [Phase 3 report](reports/) | Write the reflection and the AI-use log |

## Still open

| # | What | Who | Status |
|---|---|---|---|
| 1 | Agreement check: score 10 coach answers yourself (`evaluation/agreement_check.csv`) | You | 5 of 10 done |
| 2 | Impact statement (TICT) | You, Claude checks | 2 of 11 sections done |
| 3 | Data quality table linked to ISO/IEC 5259-2 (LO2) | Claude drafts, you check | Draft done ([data-quality.md](data-quality.md)): all 23 characteristics, 15 measures, OpenPowerlifting measured. You check |
| 4 | Let 1–2 people test the app (LO4) | You | Not started |
| 5 | Reflection and AI-use log (LO5, LO6) | You | Not started |
| 6 | Learning model | Claude builds, you learn how it works | Planned for 2026-12-10 |
| 7 | Update the Phase 3 report | You | Not started |
