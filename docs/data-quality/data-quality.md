# Data quality assessment · LO2

**Draft · 9 December 2026**

A complete dataset can still give misleading predictions. All 15,000 training sessions have calorie labels, yet their durations cover almost none of the second dataset. This assessment examines completeness, consistency and fitness for each intended use.

The assessment uses the public structure of **ISO/IEC 5259-2:2024**. The measures below are project-specific and await comparison with the full standard.

**Sources:**
- **Characteristic names and clause numbers:** taken from the standard's public table of contents (preview).
- **Not yet consulted:** the full text with its own measure definitions. It is a paid standard; access through the school is asked for.
- **Explanations:** mine, based on ISO/IEC 25012, which the standard builds on.
- **Measures:** my own measurement functions in the same form as the standard's (X = A / B).
- **To do when the full text is available:** align the measure names and functions with the standard.

## How this document follows the standard

| Part of ISO/IEC 5259-2 | Where in this document |
|---|---|
| 5.1 Data quality components in the data life cycle | [1. Data and life cycle](#1-data-and-life-cycle): where in the life cycle each check is done |
| 5.2 Data quality model; 7 Implementing a data quality model for an ML task | [2. Data quality model per task](#2-data-quality-model-per-task): which characteristics matter for which task, and why |
| 6 Data quality characteristics and measures | [3. Measures](#3-measures) and [4. Assessment per characteristic](#4-assessment-per-characteristic) |
| Annex A Design and document of a measurement function | [3. Measures](#3-measures): each measure has a function, its inputs, a target and a result |
| 8 Data quality reporting | [3. Measures](#3-measures) (the report table) and [6. Main findings](#6-main-findings) |

## 1. Data and life cycle

| Data | What it is | Used for | Life-cycle stages checked |
|---|---|---|---|
| Exercise + Calories (Kaggle) | 15,000 sessions with person data and calories | Calorie model experiment (not used in the app) | Collection (origin), preparation, training |
| Gym Members (Kaggle) | 973 sessions | Transfer test of the calorie model | Collection, preparation, evaluation |
| free-exercise-db (GitHub) | 876 exercises with primary and secondary muscles | The app's exercise library and muscle mapping | Collection, preparation, use |
| megaGym (Kaggle) | 2,918 exercises (2,909 after cleaning) | Exercise descriptions and backup muscle mapping | Collection, preparation, use |
| `data/activities.csv` (own) | 12 classes with Compendium MET values | Calorie estimate for classes | Collection (source per value), use |
| App data (own) | Users' logged workouts and sets | Progress analysis, AI coach, learning model | Collection (input checks), use, deletion |
| OpenPowerlifting (downloaded 2026-12-09) | 4.1 million real competition results, public domain | Training and testing the learning model | Collection, preparation, training, evaluation ([section 5](#5-openpowerlifting-first-assessment)) |

Where each stage is checked:

- **Collection:** origin and licence (`data/README.md`); input validation in the app.
- **Preparation:** `src/data_prep.py`, rebuilt by `src/build_processed.py`.
- **Training and evaluation:** `notebooks/`.
- **Use:** checks in `src/progress.py` and the API.
- **Deletion:** deleting an account removes all of that user's data.

## 2. Data quality model per task

The standard lets you choose the characteristics that matter for a task; not every characteristic matters for every
dataset.

| Task | Data | Most important characteristics | Why |
|---|---|---|---|
| **A. Calorie model** (experiment) | Exercise + Calories, Gym Members | Accuracy, credibility, representativeness, diversity, balance, relevance, effectiveness | A model is only as good as how real and representative its training data is |
| **B. Exercise library and muscle mapping** (app analytics) | free-exercise-db, megaGym, activities | Completeness, consistency, understandability, precision, compliance, balance | Wrong or missing muscles give wrong heatmaps and wrong "neglected muscle" advice |
| **C. User data in the app** (progress, AI coach) | App data | Accuracy (input), completeness, currentness, timeliness, identifiability, compliance, auditability, availability, portability, recoverability | Health-related personal data that the advice is based on (GDPR art. 9) |
| **D. Learning model** (planned) | OpenPowerlifting, app data | Accuracy, completeness, consistency, credibility, similarity, representativeness, balance, identifiability, compliance, traceability | Training data for a model whose predictions are shown to users |

## 3. Measures

Each measure is a measurement function X = A / B. A and B are its inputs.

- **Targets:** my own thresholds. The reason for each is under [Why these targets](#why-these-targets).
- **Results:** measured on 2026-12-09 on the processed files (`python -m src.build_processed`) and the Sprint 2
  data notes.

| ID | Characteristic | Measurement function | Data | Result | Target | Met? |
|---|---|---|---|---|---|---|
| M1 | 6.2.2 Completeness | X = 1 − A / B; A = empty values in required columns, B = all values in required columns | Calorie data, Gym Members; free-exercise-db (name, primary muscle) | 1.00 for all | 1.00 | Yes |
| M2 | 6.2.2 Completeness | Same function, optional columns | free-exercise-db equipment, mechanic; megaGym description | 0.91, 0.90; 0.47 | Report only | — |
| M3 | 6.2.1 Accuracy (syntactic) | X = A / B; A = values inside the physically possible range, B = all values | Calorie data, all columns | 1.00 | 1.00 | Yes |
| M4 | 6.2.1 Accuracy (semantic) | X = A / B; A = sessions with a body temperature of 40.0 °C or more, B = all sessions | Calorie data | 0.63 (median 40.2 °C) | ≤ 0.01 | **No** |
| M5 | 6.2.3 Consistency | X = 1 − A / B; A = `User_ID`s without exactly one match in the other file, B = all `User_ID`s | exercise.csv + calories.csv | 1.00 | 1.00 | Yes |
| M6 | 6.2.3 Consistency | X = A / B; A = megaGym muscle names that exist in free-exercise-db, B = all megaGym muscle names | Both exercise tables | 1.00 (tested) | 1.00 | Yes |
| M7 | 6.2.4 Credibility | Pearson r between calories and body weight (physiology: clearly positive) | Calorie data; Gym Members | 0.04; 0.10 | r ≥ 0.3 | **No** |
| M8 | 6.5.2 Balance | X = A / B; A = size of the smallest group, B = size of the largest group | Gender: calorie data; Gym Members | 0.99; 0.90 | ≥ 0.8 | Yes |
| M9 | 6.5.2 Balance | Same function | Exercise level; primary muscle (free-exercise-db) | 0.11 (57 expert vs 525 beginner); 0.05 (8 vs 148) | Report only | — |
| M10 | 6.5.3 Diversity | X = A / B; A = age span covered by the data, B = age span the app allows (16–100) | Calorie data (20–79); Gym Members (18–59) | 0.70; 0.49 | Report only | — |
| M11 | 6.5.7 Representativeness | X = A / B; A = test rows inside the training range, B = all test rows | Gym Members vs calorie data: duration; kcal per minute | 0.001 (1 of 973); 0.32 | ≥ 0.9 | **No** |
| M12 | 6.5.8 Similarity | X = A / B; A = exact duplicate rows, B = all rows | megaGym before → after cleaning; calorie data | 0.003 (9 of 2,918) → 0; 0 | 0 | Yes |
| M13 | 6.3.5 Traceability | X = A / B; A = processed files rebuilt byte-identical from raw, B = all processed files | `data/processed/` | 1.00 (4 of 4, tested) | 1.00 | Yes |
| M14a | 6.3.2 Compliance | X = A / B; A = external datasets with a known licence, B = external datasets used | The 4 Kaggle and GitHub datasets | 0.75 (Exercise + Calories has none) | 1.00 | **No** |
| M14b | 6.3.2 Compliance | X = A / B; A = datasets stored and shared only as their licence or terms allow, B = all datasets considered (including the dropped ExerciseDB) | 5 datasets | 1.00 (after dropping ExerciseDB) | 1.00 | Yes |
| M15 | 6.5.5 Identifiability | X = A; A = personal fields (age, gender, height, weight, username) in the AI coach's context | App, coach prompt | 0 (tested in `tests/test_api.py`) | 0 | Yes |

### Why these targets

- **1.00 or 0 (M1, M3, M5, M6, M12, M13, M14a, M14b, M15):** anything else is an error by definition.
  - **M1:** an empty required value breaks the calculation for that row.
  - **M3:** an impossible value is always wrong.
  - **M5:** a join that loses or repeats rows changes the training data without notice.
  - **M6:** a muscle name missing from the main list would never appear on the heatmap.
  - **M12:** duplicates give some records double weight.
  - **M13:** a file that cannot be rebuilt cannot be traced to its source.
  - **M14a, M14b:** a dataset without a known licence cannot be shared safely.
  - **M15:** data minimisation, GDPR art. 5(1)(c).
- **M4, at most 1% of sessions at 40 °C or more:** a core temperature above 40 °C is the threshold for exertional
  heat stroke, a medical emergency (Armstrong et al., 2007, ACSM position stand on exertional heat illness). In
  normal sessions of at most 30 minutes it should hardly ever occur. The 1% itself is a judgement call.
- **M7, r ≥ 0.3:** physiology says calories = MET × body weight × hours, so at the same activity and duration,
  calories rise in proportion to weight. Real data should therefore show at least a medium correlation; 0.3 is the
  usual boundary for "medium" (Cohen, 1988). This is a low bar, and the data fails it.
- **M8, ≥ 0.8:** a judgement call: the smaller group is at least 80% of the larger one. It is the same level as the
  "four-fifths rule" used in fairness checks (US EEOC, 1978), but here it is only borrowed as a rule of thumb.
- **M11, ≥ 0.9:** a judgement call. A test only shows how well a model generalises when most test rows lie inside
  what it was trained on; otherwise it measures extrapolation.
- **"Report only" (M2, M9, M10):** there is no correct value. Optional fields may be empty, and some muscles really
  have fewer exercises. The numbers are reported so their effect can be judged.

**Planned, once real users log workouts (6.2.1):**

- X = refused entries / all entries.
- X = sessions flagged as a likely typo / all sessions. A session is flagged when it jumps more than 25% from the
  learning model's prediction.

## 4. Assessment per characteristic

All 23 characteristics of the standard, with what was found and done. "—" means no extra action was needed.

### 6.2 Inherent data quality characteristics

| Characteristic | What it means (after ISO/IEC 25012) | Finding in this project | Action |
|---|---|---|---|
| **6.2.1 Accuracy** | Values represent the true value, in form and in meaning | Calorie data: no impossible values (M3), but 63% of sessions have a body temperature of 40 °C or more (M4). The app refuses impossible input: age outside 16–100, body weight outside 30–300 kg, reps over 100, set weight over 500 kg, RPE outside 1–10, dates in the future | `Body_Temp` left out of every app-facing model. Validation in `app/schemas.py`, tested |
| **6.2.2 Completeness** | All expected values are there | Required columns complete (M1). Optional columns partly empty (M2); empty secondary muscles (31%) are mostly real, not missing | Missing values left empty, not guessed. 190 library exercises get a megaGym description. The API refuses a set without reps or duration (422) |
| **6.2.3 Consistency** | Free of contradiction, and coherent with other data | Gym Members used hours and metres; gender was written differently | Converted to minutes and cm, gender lowercased, the join checked 1-to-1 (M5), the same 17 muscle names in both tables (M6) |
| **6.2.4 Credibility** | Data is regarded as true and believable | Neither calorie dataset says how it was collected. Calories barely depend on weight (M7). In Gym Members, yoga and HIIT burn the same (717–724 kcal/h) | Both treated as **synthetic**. A high R² is not presented as real accuracy. The app uses the MET formula from the Compendium of Physical Activities |
| **6.2.5 Currentness** | Data is of the right age for its use | free-exercise-db pinned to commit `f00c92c`, downloaded 2026-10-23. Next-session targets use only the last 4 weeks | Snapshot and licence dates recorded in `data/README.md` |

### 6.3 Inherent and system-dependent data quality characteristics

| Characteristic | What it means (after ISO/IEC 25012) | Finding in this project | Action |
|---|---|---|---|
| **6.3.1 Accessibility** | Data can be accessed, also by people who need assistive technology | The app shows data in tables and charts with text labels; it has not been tested with a screen reader | Not assessed yet: a limitation |
| **6.3.2 Compliance** | Data follows standards, regulations and licences | One dataset without a known licence (M14a). ExerciseDB's terms forbid storing its data. App data is health-related (GDPR art. 9) | Exercise + Calories used locally only, for the experiment, and never shared (M14b). ExerciseDB dropped. Raw data and `app.db` never committed. Explicit opt-in consent with a version check |
| **6.3.3 Efficiency** | Data can be processed with appropriate resources | Rebuilding the processed files takes seconds; the progress analysis runs on every request | — |
| **6.3.4 Precision** | Values are exact enough to tell cases apart | The Epley 1RM is reliable only at low reps. Cardio "level 1–10" differs between machines | Targets rounded to 2.5 kg (plate steps). The learning model will use only sets of 1–12 reps. A cardio level is only compared within the same exercise |
| **6.3.5 Traceability** | There is a trail of where data came from and what was changed | Every processed file can be rebuilt from its source (M13) | Cleaning in `src/data_prep.py`, sources and commits in `data/README.md`. Coach answers logged with prompt version and model name. Evaluation scores have `scored_by` |
| **6.3.6 Understandability** | Data can be read and interpreted, with clear names and units | megaGym's `BodyPart` really holds the primary muscle; its ratings say "Average" even for a 0 rating | `BodyPart` renamed `primary_muscle`, rating columns dropped (also 65% missing). Columns documented in `docs/app-design/database-schema.md` |

### 6.4 System-dependent data quality characteristics

| Characteristic | What it means (after ISO/IEC 25012) | Finding in this project |
|---|---|---|
| **6.4.1 Availability** | Data can be retrieved by authorised users and applications | Local SQLite; the AI coach runs locally too (Ollama). Without the language model the app still works, only the coach is off. Users see only their own data |
| **6.4.2 Portability** | Data can be moved to another system and keep its quality | Full export as JSON (`GET /me/export`, GDPR right to data portability). Processed files are plain CSV |
| **6.4.3 Recoverability** | Data keeps its quality after a failure | Processed files can always be rebuilt from raw. The app database has no automatic backup yet: a limitation, acceptable for a local prototype without real users |

### 6.5 Additional data quality characteristics (for analytics and ML)

| Characteristic | What it means | Finding in this project | Action |
|---|---|---|---|
| **6.5.1 Auditability** | Changes to data can be checked afterwards | An audit log of account and admin events (no training data in it); consent version and time per user | Re-consent is asked when the privacy notice changes |
| **6.5.2 Balance** | Groups are evenly represented | Gender balanced (M8). Exercise levels and muscles are not (M9); cardio has 14 exercises against 584 strength | Suggestions mix levels. 12 classes added in `activities.csv`. The neglected-muscle check works per muscle, so a small group is not overlooked |
| **6.5.3 Diversity** | The data covers the range of people and situations | Ages 20–79 and sessions of 1–30 minutes in the calorie data (M10) | A reason the calorie model is not used in the app |
| **6.5.4 Effectiveness** | The data is fit to reach the goal of the ML task | R² 0.998 on the calorie data, not realistic for real energy use; on Gym Members every model does worse than predicting the average (negative R²) | The calorie model stays an experiment (`docs/ai-models/model-card-calories.md`) |
| **6.5.5 Identifiability** | Data can identify a person | The app asks no name or e-mail, only a username. `User_ID` in the calorie data is used only for joining. The coach gets no personal fields (M15) and never the injured areas | See [section 5](#5-openpowerlifting-first-assessment) for the names in OpenPowerlifting |
| **6.5.6 Relevance** | Only data that helps the task is used | Heart rate needs a sensor; body temperature does not exist in Gym Members | An "app-only" model without both. The coach gets no personal fields and at most 8 next-session targets. Planned (prompt v5): learned predictions only for the exercise asked about, because more numbers made it invent more (prompt v3) |
| **6.5.7 Representativeness** | The data looks like the people the app is for | The two calorie datasets barely overlap (M11) | Gym Members results reported as an extrapolation test, not as real accuracy |
| **6.5.8 Similarity** | Duplicate or near-identical records | 9 exact duplicates in megaGym (M12). Calorie data: 1 row equal to another once `User_ID` is ignored | megaGym duplicates dropped; the calorie row kept (with few values per column, a coincidence) |
| **6.5.9 Timeliness** | Data is available in time for its use | Progress, targets and coach context are recalculated on every request, so a logged workout counts at once | — |

## 5. OpenPowerlifting: first assessment

[OpenPowerlifting](https://www.openpowerlifting.org/data) will be the training and test data of the learning
model (task D, see `docs/ai-models/learning-model/README.md`). It has one row per lifter per competition, with:

- the date
- the best squat, bench press and deadlift
- sex, age (when known) and body weight

**Snapshot:** `openpowerlifting-2026-12-05-80016dd6.csv`, downloaded 2026-12-09.

- **Size:** 4,086,070 results of 1,023,529 lifters at 64,581 competitions, from 1964 to 2026.
- **Measured on:** the raw file, before any cleaning, with a check script (not yet part of the app).
- **"Raw full power":** the category used below, meaning equipment `Raw` and event `SBD` (squat, bench press and
  deadlift).
- **Not done yet:** the steps marked *to do* happen in the cleaning code.

| Characteristic | Risk in this data | Measure | Result (raw file) | Target | Action |
|---|---|---|---|---|---|
| **6.2.1 Accuracy** | Failed lifts are negative numbers; disqualified (DQ, DD) and no-show (NS) entries have no valid result | X = valid results / all raw full-power results | 0.959 (6.7% of all rows are DQ, DD or NS; 0.1% failed best lifts per lift) | 1.00 after cleaning | Invalid rows left out and counted (*to do*) |
| **6.2.2 Completeness** | A lift, the age or the body weight can be empty | X = 1 − empty / expected, in the raw full-power rows | Squat 0.98, bench 0.98, deadlift 0.98, body weight 1.00, sex 1.00, date 1.00; age 0.86 (known for 92% of the lifters used) | 1.00 for date, sex and lifts after cleaning; age reported | Rows without all three lifts left out; without age, a lifter is only left out of the age check |
| **6.2.3 Consistency** | Different equipment and events are not comparable | X = rows in the chosen category / all rows | 0.30 (1,216,351 raw full-power rows; Raw is 48% of all rows, full power 72%) | Only this category used | Other categories left out |
| **6.2.4 Credibility** | Results are entered by volunteers from federation results | X = results from sanctioned competitions / all results | 0.997 (76% also in drug-tested categories) | Report | High; volunteer entry stated as a limitation |
| **6.2.5 Currentness** | The data is updated regularly | Snapshot date recorded | 2026-12-05, latest competition 2026-11-30 | Recorded | — |
| **6.3.2 Compliance** | Licence; **names of real people are personal data under GDPR even when public** | Licence read in `LICENSE.txt` | Public domain (all copyright waived; attribution asked, not required) | Licence allows the use | Attribution added in `data/README.md`. Names removed on loading (*to do*); GDPR side discussed with Mara |
| **6.3.5 Traceability** | A new download gives different data | Snapshot file name, date and source recorded | Recorded in `data/README.md` | Rebuild gives the same files | Cleaning as code in `src/data_prep.py` (*to do*) |
| **6.5.2 Balance** | Fewer women | X = women / men among the lifters used | 0.53 (20,644 women, 39,066 men, 5 Mx) | Reported; same share in train and test | Split stratified by sex; results for women and men separately (*to do*) |
| **6.5.3 Diversity** | Few older lifters and few beginners | Share of lifters ever aged 50+; share of results in a lifter's first two years | 0.099 (5,932 lifters aged 50+); 0.52 of the results | Reported | Both groups reported separately (*to do*) |
| **6.5.4 Effectiveness** | The data must show the pattern the model has to learn: a gain that changes over time | Median squat change from one competition to the next, and the share that went down | +6.2% at the 2nd competition, +3.2% at the 4th, +1.4% at the 10th; went down 14% → 23% → 34% of the time | The pattern is visible | It is: gains slow down and plateaus become common, which a straight line cannot follow (supports the Kalman filter) |
| **6.5.5 Identifiability** | Every row carries the lifter's name | X = rows with a name after loading | Not loaded yet | 0 | Names replaced by a number on loading (*to do*) |
| **6.5.6 Relevance** | Many columns are not needed (attempts, federation, meet town, scores) | Columns kept / columns in the file | Plan: 7 of 42 (date, sex, age, body weight, the three best lifts) plus a lifter number | — | Data minimisation |
| **6.5.7 Representativeness** | Powerlifters are not the app's users | Time between results; country of the lifters used; progress rate | **Median 168 days between competitions** (10% under 7 weeks, 10% over 69 weeks) against weekly sessions in the app. USA 45%, Canada 7%, England 5%. **Median gain only 0.24% a week** between the 1st and 2nd competition, falling to 0.05% | Reported | The learned *Q* is compared with a default *Q* on app-like data. The plan's prior of 1% a week for beginners is about 4× the fastest median here, so the priors are reconsidered. The USA skew is stated as a limitation |
| **6.5.8 Similarity** | The same lifter twice at one competition (two divisions); two people under one name; the same lifter in training and test | X = rows with the same lifter and date / rows; X = lifters in both training and test / lifters | **0.127** (147,763 rows); split not made yet | 0; 0 | Keep one row per lifter and date (the best). Split by lifter (*to do*). Two people who share a name are only told apart (`#1`, `#2`) when the database knows it; otherwise their results merge and look like a sudden jump, which the 25% jump check flags |

After cleaning and the filter of at least 5 competitions, **59,715 lifters with 472,065 results** remain
(median 7 competitions per lifter).

## 6. Main findings

1. **Clean but not credible.** The calorie data has no missing or impossible values (M1, M3), but fails the
   plausibility and credibility measures (M4, M7) and is treated as synthetic. This is why the app uses a formula
   from the literature instead of the trained model.
2. **Not representative.** The two calorie datasets barely overlap (M11).
3. **OpenPowerlifting: real and credible, but a different group.** It is public domain, 99.7% from sanctioned
   competitions, and shows the pattern the learning model must learn: gains that slow down and plateaus
   ([section 5](#5-openpowerlifting-first-assessment)). But the lifters compete about every 24 weeks, gain far less
   per week than the plan's priors assume, and 45% are from the USA. And 12.7% of the rows are the same lifter twice
   on one day, so the cleaning step is needed.
4. **Traceable and compliant.** Every processed file can be rebuilt byte for byte (M13), data whose licence does not
   allow it is never shared (M14b), and the AI coach never gets personal fields (M15).

## 7. Limitations of this assessment

- **Measures and targets:** they are my own, not yet the functions from the full text of ISO/IEC 5259-2. Each
  target has a reason; some are judgement calls and are marked as such.
- **App data:** there are no real users yet, so the app's checks prevent bad input but have not measured real data.
- **Accessibility (6.3.1):** not assessed.
- **OpenPowerlifting:** measured on the raw file. The cleaning steps marked *to do* and the train/test split are
  not done yet; their results follow when the learning model is built.

## References

- Armstrong, L. E., Casa, D. J., Millard-Stafford, M., Moran, D. S., Pyne, S. W., & Roberts, W. O. (2007).
  American College of Sports Medicine position stand: Exertional heat illness during training and competition.
  *Medicine & Science in Sports & Exercise, 39*(3), 556–572.
- Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2nd ed.). Lawrence Erlbaum.
- ISO/IEC 5259-2:2024. *Artificial intelligence: Data quality for analytics and machine learning (ML), Part 2:
  Data quality measures.* ISO/IEC.
- ISO/IEC 25012:2008. *Software engineering: Software product Quality Requirements and Evaluation (SQuaRE), Data
  quality model.* ISO/IEC.
- U.S. Equal Employment Opportunity Commission et al. (1978). *Uniform Guidelines on Employee Selection
  Procedures*, 29 CFR part 1607.
