# Project guide

The place to start: where the important documents are, what to tell the teacher, and what is still open.
Updated 2026-12-11.

## Read first

- [Personal notes](../personal/README.md): what to tell the teacher, and the learning model explained in plain
  words (straight line → Kalman filter).
- [Learning model plan](ai-models/learning-model/README.md): the model that will learn from each user's workouts, with its
  C4 architecture diagram. Planned, not built yet.

## Folders

| Folder | What is in it |
|---|---|
| [app-design/](app-design/) | How the app is built: architecture diagram, database schema, formulas with sources |
| [ai-models/](ai-models/) | The AI parts: model cards for the coach and the calorie experiment, the learning model plan |
| [data-quality/](data-quality/) | The data: quality assessment (ISO/IEC 5259-2) and the Phase 2 data notes |
| [security-privacy/](security-privacy/) | GDPR assessment and security: data, legal basis, rights, threats, measures, open gaps |
| [process/](process/) | How the project went: decision log, Phase 3 record and reflection, reports |

## Important documents

| Document | What it is for |
|---|---|
| [Main README](../README.md) | How to install and run the app; what each file does |
| [Coach evaluation](../evaluation/README.md) | How the AI coach is tested (28 questions, rubric) and the results for prompt v1, v3 and v4 |
| [Model card: AI coach](ai-models/model-card-coach.md) | The language model: what it gets, what it never gets, scores, known limitations |
| [Model card: calories](ai-models/model-card-calories.md) | The calorie model experiment, and why the app uses a formula instead |
| [Formulas and sources](app-design/formulas.md) | Every formula the app uses, with its source |
| [Database schema](app-design/database-schema.md) | What is stored, per table and column |
| [Architecture](app-design/architecture.svg) | How the parts of the current app connect (editable: [architecture.drawio](app-design/architecture.drawio)) |
| [Data quality assessment](data-quality/data-quality.md) | LO2: every data check linked to the ISO/IEC 5259-2 characteristics |
| [Dataset choices](data-quality/dataset-choices.md) | LO2: why each dataset was chosen, which parts are used, and how it is cleaned |
| [GDPR assessment](security-privacy/gdpr.md) | What personal data is processed, on which legal basis, the users' rights, risks and open gaps |
| [Security](security-privacy/security.md) | Threats, measures by OWASP Top 10 (web and LLM), the tests that check them, known weaknesses |
| [Data README](../data/README.md) | Datasets, licences, and why ExerciseDB was dropped |
| [Decision log](process/decisions.md) | The main choices, when and why, with evidence |
| [Feedback log](process/feedback-log.md) | Every teacher's feedback, what I did with it, and the evidence (draft) |
| [Phase 3 record](process/reflection-phase3.md) | LO1 to LO6 for Phase 3, AI-use log and reflection (draft) |
| [Sprint notes](data-quality/sprint-notes/) | Data notes from Phase 2 (Word) |
| [Phase 3 report](process/reports/) | Development report (Word), updated 2026-12-12 with the work up to then |
| [Impact statement](process/reports/Impact_Statement_AI_Gym_Coach.docx) | LO1, all 11 TICT categories, Word version of 2026-12-11 ([online version](https://claude.ai/artifact/FKyWE2b8YzTxjon2LR4hrR)) |

## Evidence per learning outcome

| Learning outcome | Evidence | Still to do |
|---|---|---|
| **LO1** Responsible AI for Society | [Impact statement](process/reports/Impact_Statement_AI_Gym_Coach.docx); [GDPR assessment](security-privacy/gdpr.md); [security](security-privacy/security.md); privacy and security in the [README](../README.md#run-the-app); [AI coach model card](ai-models/model-card-coach.md) (what the AI never gets, bias); injury field and the 50+ rule in the [decision log](process/decisions.md); bias check in the [calorie model card](ai-models/model-card-calories.md#bias-check-test-set-app-only-random-forest-vs-met-formula); coach scores per persona in the [coach evaluation](../evaluation/README.md#bias) | Check legal and privacy points with Mara |
| **LO2** Data and Knowledge Stewardship | [Data quality assessment](data-quality/data-quality.md) (ISO/IEC 5259-2); [dataset choices](data-quality/dataset-choices.md) (why each dataset, cleaning); [data README](../data/README.md) (sources, licences); [sprint notes](data-quality/sprint-notes/); cleaning in `src/data_prep.py`, reproducible build tested in `tests/test_build_processed.py`; [formulas with sources](app-design/formulas.md) | Check the data quality draft; align it with the full standard if the school gives access |
| **LO3** Model Interaction and Adaptation | [Coach evaluation](../evaluation/README.md) (prompt v1 → v4); [AI coach model card](ai-models/model-card-coach.md); [feasibility notebook](../notebooks/coach_feasibility.ipynb); [calorie experiment](ai-models/model-card-calories.md); [learning model plan](ai-models/learning-model/README.md) | Settle the 8 agreement-check scores that are 2 points apart; build and test the learning model |
| **LO4** Professional Standard | 130 automated tests; [decision log](process/decisions.md); model cards; versioned prompts; git history; [Phase 3 record](process/reflection-phase3.md#lo4-professional-standard) | Let 1–2 people test the app and write down what they did and what changed |
| **LO5** Personal Leadership, **LO6** AI-Augmented Learning | [Phase 3 record](process/reflection-phase3.md) (draft); [decision log](process/decisions.md); AI use in the [Phase 3 report](process/reports/) | Fill in the [fill in] parts and rewrite in your own words |

## Still open

| # | What | Who | Status |
|---|---|---|---|
| 1 | Agreement check: score 10 coach answers yourself (`evaluation/agreement_check.csv`) | You | **Scored 10 of 10** (same score 30–60%, at most 1 apart 70–90%, see [summary](../evaluation/summary.md)). Left: decide who is right where you disagree, fix those scores, write the conclusion |
| 2 | Impact statement (TICT) | You, Claude checks | **Done:** all 11 sections written; [Word version](process/reports/Impact_Statement_AI_Gym_Coach.docx) of 2026-12-11 |
| 3 | Data quality table linked to ISO/IEC 5259-2 (LO2) | Claude drafts, you check | Draft done ([data-quality.md](data-quality/data-quality.md)): all 23 characteristics, 15 measures, OpenPowerlifting measured. You check |
| 4 | Let 1–2 people test the app (LO4) | You | Not started |
| 5 | Phase 3 record: LO1 to LO6, reflection and AI-use log | Claude drafted on request, you finish | Shortened draft ([reflection-phase3.md](process/reflection-phase3.md)); [fill in] parts left: personal parts and the levels table |
| 6 | Learning model | Claude builds, you learn how it works | Not started yet (was planned for 2026-12-10); OpenPowerlifting downloaded and measured |
| 7 | Update the Phase 3 report | Claude, at your request | **Done 2026-12-12**: evaluation v1 to v4, injury field, GDPR and security assessments, data quality, limitations and next steps. Read it through |
| 8 | GDPR and security gaps that can be fixed in the prototype: delete `logs/coach_log.jsonl`; make gender and height optional; anonymise the username in the audit log when an account is deleted; add the user's audit entries to the export | Claude | **Done 2026-12-09** ([gdpr.md](security-privacy/gdpr.md) section 9; privacy notice v1.2, 130 tests pass) |
| 9 | Ask Mara the 5 legal questions (health data, legal basis, 50+ rule, OpenPowerlifting, audit log) | You | Open ([gdpr.md](security-privacy/gdpr.md) section 10) |
| 10 | Only before a real launch: HTTPS, database encryption, package scan (`pip-audit`), data-breach procedure, full DPIA | Not for this prototype | Written down as known weaknesses ([security.md](security-privacy/security.md) section 5, [gdpr.md](security-privacy/gdpr.md) gaps 5 and 6) |
