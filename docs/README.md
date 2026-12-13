# AI Gym Coach

Start with the [Overview](process/reports/AI_Gym_Coach_Overview.docx) for my self-assessment, teacher feedback and evidence for each learning outcome.

- [Impact Statement](process/reports/Impact_Statement_AI_Gym_Coach.docx)
- [Phase 3 Development Report](process/reports/Phase_3_Development_Report_AI_Gym_Coach.docx)
- [Data Quality Assessment](process/reports/Data_Quality_Assessment_AI_Gym_Coach.docx)
- [AI Coach Evaluation](process/reports/AI_Coach_Evaluation_Report.docx)
- [Security and GDPR](process/reports/Security_and_GDPR_Assessment_AI_Gym_Coach.docx)
- [Personal Reflection and AI-Augmented Learning](process/reports/Personal_Reflection_and_AI_Augmented_Learning.docx)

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
| [Feedback log](process/feedback-log.md) | Every teacher's feedback, what I did with it, and the evidence |
| [Phase 3 record](process/reflection-phase3.md) | LO1 to LO6 for Phase 3, AI-use log and reflection |
| [Sprint notes](data-quality/sprint-notes/) | Data notes from Phase 2 (Word) |
| [Phase 3 report](process/reports/) | Development report (Word), updated 2026-12-12 with the work up to then |
| [Impact statement](process/reports/Impact_Statement_AI_Gym_Coach.docx) | LO1, all 11 TICT categories, Word version |

## Evidence per learning outcome

| Learning outcome | Evidence | Still to do |
|---|---|---|
| **LO1** Responsible AI for Society | [Impact statement](process/reports/Impact_Statement_AI_Gym_Coach.docx); [GDPR assessment](security-privacy/gdpr.md); [security](security-privacy/security.md); privacy and security in the [README](../README.md#run-the-app); [AI coach model card](ai-models/model-card-coach.md) (what the AI never gets, bias); injury field and the 50+ rule in the [decision log](process/decisions.md); bias check in the [calorie model card](ai-models/model-card-calories.md#bias-check-test-set-app-only-random-forest-vs-met-formula); coach scores per persona in the [coach evaluation](../evaluation/README.md#bias) | Check legal and privacy points with Mara |
| **LO2** Data and Knowledge Stewardship | [Data quality assessment](data-quality/data-quality.md) (ISO/IEC 5259-2); [dataset choices](data-quality/dataset-choices.md) (why each dataset, cleaning); [data README](../data/README.md) (sources, licences); [sprint notes](data-quality/sprint-notes/); cleaning in `src/data_prep.py`, reproducible build tested in `tests/test_build_processed.py`; [formulas with sources](app-design/formulas.md) | Compare the assessment with the full standard if the school gives access |
| **LO3** Model Interaction and Adaptation | [Coach evaluation](../evaluation/README.md) (prompt v1 → v4); [AI coach model card](ai-models/model-card-coach.md); [feasibility notebook](../notebooks/coach_feasibility.ipynb); [calorie experiment](ai-models/model-card-calories.md); [learning model plan](ai-models/learning-model/README.md) | Check a sample of v4 replies independently; build and test the learning model |
| **LO4** Professional Standard | 130 automated tests; [decision log](process/decisions.md); model cards; versioned prompts; git history; [Phase 3 record](process/reflection-phase3.md#lo4-professional-standard) | Let 1–2 people test the app and write down what they did and what changed |
| **LO5** Personal Leadership, **LO6** AI-Augmented Learning | [Phase 3 record](process/reflection-phase3.md); [decision log](process/decisions.md); AI use in the [Phase 3 report](process/reports/) | Record the next independent check and its outcome |


## What remains to be tested

- Check a random sample of v4 replies independently. The [rating review](../evaluation/agreement_review.md) covers v1 and v3.
- Ask gym members to check a coach reply against a training log in a supervised prototype test using simulated data.
- Discuss the injury field and consent with Mara. See the [privacy questions](security-privacy/gdpr.md).
- Test the [proposed learning model](ai-models/learning-model/README.md) against a simple baseline. The current coach reads updated summaries and its weights stay fixed.
