# Decision log

The main choices in this project, when they were made, why, and where the evidence is. Newest at the bottom.
Dates come from the commit history and the sprint notes.

| Date | Decision | Why | Evidence |
|---|---|---|---|
| 2026-10-08 | Start with a calorie prediction model (Linear Regression and Random Forest against the MET formula) | First project idea: predict calories burned per gym session | [Calorie notebook](../../notebooks/calorie_model_starter.ipynb) |
| 2026-10-23 | Treat both calorie datasets as **synthetic** | No collection method described; calories barely depend on body weight (r = 0.04); every workout type burns the same per hour | [Sprint notes](../data-quality/sprint-notes/), [data quality 6.2.4](../data-quality/data-quality.md) |
| 2026-10-23 | **Drop ExerciseDB**, use free-exercise-db | ExerciseDB's terms forbid storing its data; free-exercise-db is public domain | [data/README.md](../../data/README.md) |
| 2026-10-23 | Keep raw data out of git; rebuild processed files by code | Licences not confirmed for every dataset; reproducible, byte-identical rebuild | `tests/test_build_processed.py` |
| 2026-11-13 | **The AI coach becomes the main AI feature**; calories become a secondary experiment | Teacher's feedback: why use AI for something a formula can calculate? My own data analysis agreed | [Phase 3 report](reports/) |
| 2026-11-13 | Use the MET formula in the app, not the trained calorie model | Trained models only win on synthetic data and all fail on a second dataset (negative R²) | [Model card: calories](../ai-models/model-card-calories.md) |
| 2026-11-13 | Local language model (Llama 3.2 3B through Ollama), not a cloud API | No health data leaves the laptop, no costs; fits a 4 GB GPU | [Model card: coach](../ai-models/model-card-coach.md) |
| 2026-11-13 | **The code calculates, the AI explains** | Feasibility test: 1 of 5 facts right from the raw workout log, 5 of 5 from calculated key findings | [Feasibility notebook](../../notebooks/coach_feasibility.ipynb) |
| 2026-11-13 | Build the whole app first, improve the AI after | A working, demonstrable product before tuning the coach | [Phase 3 report](reports/) |
| 2026-11-13 | Privacy by design: explicit consent, a separate AI consent, no name or e-mail, hashed passwords | Workout and body data can be health data (GDPR art. 9) | [README](../../README.md), `tests/test_api.py` |
| 2026-12-07 | Score the evaluation with an AI judge, and check a sample of 10 myself | 80 answers × 4 scores is too much to score by hand; the sample shows if the judge can be trusted | [evaluation/README.md](../../evaluation/README.md), `evaluation/agreement_check.csv` |
| 2026-12-07 | Classes such as yoga and Pilates get their own MET values | 60 minutes of yoga was counted as weight training (MET 5.0) | [formulas.md](../app-design/formulas.md), `data/activities.csv` |
| 2026-12-08 | **Prompt v4:** copy targets exactly, refuse "ignore your instructions", match the experience level | v3 made up weights (105.3 kg instead of 90 kg) and followed a prompt injection | [evaluation/README.md](../../evaluation/README.md) |
| 2026-12-08 | Exercise suggestions by experience level; no expert exercises suggested from age 50 | Beginners should not get technical lifts; a cautious default, not a medical rule | `suggested_levels` in `src/progress.py` |
| 2026-12-09 | **Injured areas** field: left out of suggestions and targets, never sent to the AI | Teacher's suggestion at the demo; designed so the app never diagnoses or advises treatment | [README](../../README.md), `INJURY_AREAS` in `src/progress.py` |
| 2026-12-09 | Privacy notice v1.1: existing users agree again | The notice changed, so earlier consent no longer covers it | `CONSENT_VERSION` in `app/schemas.py` |
| 2026-12-09 | Correct my earlier claim that "the AI learns from every workout" | It was not true: the app recalculates with fixed rules and the language model is frozen | [Talking points](../../personal/talking-points.md) |
| 2026-12-09 | **Add a learning model: a Kalman filter per user and exercise**, not a straight line | A straight line misses plateaus; the Kalman filter learns a gain that changes over time, with a range | [Learning model plan](../ai-models/learning-model/README.md) |
| 2026-12-09 | Train and test the learning model on **OpenPowerlifting**, not only made-up users | Made-up users follow patterns I wrote myself, the same problem as the synthetic calorie data | [Learning model plan](../ai-models/learning-model/README.md) |
| 2026-12-09 | Learning is a separate consent, **off by default** | Explicit, opt-in consent for health data; the learned numbers are deleted with the workouts | [Learning model plan](../ai-models/learning-model/README.md) |
| 2026-12-09 | GDPR fixes after the assessment: AI coach consent no longer pre-ticked; gender and height optional; username removed from the audit log on deletion; own audit entries in the export; privacy notice v1.2 | The [GDPR assessment](../security-privacy/gdpr.md) found that these broke the app's own rules (consent, minimisation, erasure, access) | [gdpr.md](../security-privacy/gdpr.md) section 9, `tests/test_api.py` |
| 2026-12-11 | Add a **classic ML model** (gradient boosting) as a fifth baseline for the learning model | To show with numbers why a Kalman filter per user and not a normal ML model; trained on public OpenPowerlifting data only | [Learning model plan](../ai-models/learning-model/README.md) |
