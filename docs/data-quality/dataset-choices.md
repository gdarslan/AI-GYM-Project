# Dataset selection and preparation · LO2

I needed exercise descriptions for the workout log and recorded sessions for the calorie experiment. The two tasks called for different checks. This document explains which fields I retained, how I cleaned them and why some sources were unsuitable.

[Licences and downloads](../../data/README.md) · [Quality measures](data-quality.md)

![Training volume by muscle group across the last two and four weeks](../process/figures/lo2-volume-per-muscle.png)

## How I found the datasets

I searched Kaggle and GitHub for exercise, calorie and strength data. I took the datasets that came up and
looked suitable; the other results were similar, so I think the choice was fair. Each one was then checked
against the rules below.

## How I choose a dataset

A dataset is only used when it passes these checks, in this order:

1. **Licence:** may I use it, and may I store it? If not, it is dropped (ExerciseDB) or kept local only (the
   calorie data).
2. **Real or made up:** is it collected from real people or events, and does the source say how? Data that looks
   generated is only used for experiments, never for numbers the app shows.
3. **Right columns:** does it have what the task needs, and nothing personal that the task does not need?
4. **Fits the users:** are the people in the data like the app's users? If not, the difference is written down
   and checked.

## Overview

| Dataset | Source | Used for | Status |
|---|---|---|---|
| free-exercise-db | GitHub | Exercise library and muscle mapping | Used in the app, cleaned |
| megaGym | Kaggle | Exercise descriptions, backup muscle mapping | Used in the app, cleaned |
| Compendium of Physical Activities 2024 | Published research | MET values for calories (`data/activities.csv`) | Used in the app |
| Exercise + Calories (fmendes) | Kaggle | Training the calorie model | Experiment only, kept local |
| Gym Members | Kaggle | Testing the calorie model on other data | Experiment only |
| OpenPowerlifting | openpowerlifting.org | Training and testing the learning model | Downloaded and checked, **not cleaned yet** |
| ExerciseDB | Paid API | First muscle mapping | **Dropped** on 2026-10-23 |

## Used in the app

### free-exercise-db

- **Source:** [GitHub: yuhonas/free-exercise-db](https://github.com/yuhonas/free-exercise-db), pinned to commit
  `f00c92c`. The Unlicense (public domain).
- **Why this one:** it replaced ExerciseDB, whose terms forbid storing the data. It is free to store, and every
  exercise has primary **and** secondary muscles, which the muscle map needs (megaGym only has one muscle per
  exercise).
- **Used:** 876 exercises: name, primary and secondary muscles, equipment, level.
- **Cleaning (done, `clean_free_exercise_db` in `src/data_prep.py`):**
  - The download date and commit columns are dropped (they are recorded in `data/README.md`).
  - Names are lowercased so they match megaGym.
  - The code checks that every id is unique and every exercise has a primary muscle.
  - Missing equipment, force and mechanic are left empty, not guessed.

### megaGym

- **Source:** [Kaggle: niharika41298/gym-exercise-data](https://www.kaggle.com/datasets/niharika41298/gym-exercise-data).
  CC0 (public domain); the author says it was scraped from various internet sources.
- **Why this one:** free-exercise-db has no exercise descriptions. megaGym has them, and its free licence allows
  storing them.
- **Used:** descriptions, copied onto the 190 library exercises with the same name (only descriptions longer than
  20 characters). Its muscle column is a backup mapping.
- **Left out:** the rating columns: 65% missing, many 0s, and "Average" is given even to 0 ratings.
- **Cleaning (done, `clean_megagym` in `src/data_prep.py`):**
  - 9 exact duplicate rows dropped (2,918 → 2,909).
  - The column `BodyPart` actually holds the muscle (Quadriceps, Lats), so it is renamed `primary_muscle`.
  - Text columns trimmed and lowercased. Missing equipment (32 rows) and descriptions are left empty.

### Compendium of Physical Activities 2024

- **Source:** [Herrmann et al., 2024](https://pacompendium.com/adult-compendium/), published research.
- **Why this one:** the standard scientific list of how much energy an activity costs (MET). The trained calorie
  model failed (see below), so the app uses this formula instead.
- **Used:** the MET value for weight training ([formulas.md](../app-design/formulas.md)), and for 12 classes such
  as yoga and Pilates, with a Compendium code per value, in `data/activities.csv`.

## Experiment only: the calorie model

### Exercise + Calories (fmendes)

- **Source:** [Kaggle: fmendes/fmendesdat263xdemos](https://www.kaggle.com/datasets/fmendes/fmendesdat263xdemos).
  **No licence** given, so it is kept on my laptop and never shared.
- **Why this one:** it has the columns a calorie model needs: gender, age, height, weight, duration, heart rate
  and calories, for 15,000 sessions.
- **Cleaning (done, `load_training_data`):** `exercise.csv` and `calories.csv` are joined one-to-one on the user
  id; gender is lowercased. No rows are removed: there are no missing or impossible values.
- **Left out:** body temperature. 63% of the sessions are at 40 °C or more, which is not believable, so no
  app-facing model uses it.
- **What I found:** the data looks generated (no collection method; calories barely depend on body weight,
  r = 0.04). So I treat it as synthetic, and the app does not use the model trained on it.

### Gym Members

- **Source:** [Kaggle: valakhorasani/gym-members-exercise-dataset](https://www.kaggle.com/datasets/valakhorasani/gym-members-exercise-dataset).
  Apache 2.0.
- **Why this one:** a second dataset from another source, to test whether the calorie model works outside its own
  training data.
- **Cleaning (done, `convert_gym_members`):** units converted to the training format (metres → cm, hours →
  minutes), columns renamed. It has no body temperature.
- **What I found:** every model trained on fmendes failed here (negative R²), and in this data too every workout
  type burns about the same per hour. This is why the app uses the formula.

## Planned: the learning model

### OpenPowerlifting

- **Source:** [openpowerlifting.org/data](https://www.openpowerlifting.org/data), the bulk CSV. Snapshot of
  2026-12-05, downloaded 2026-12-09. Public domain; attribution is asked, and given in `data/README.md`.
- **Why this one:**
  - The learning model must learn how real strength progress behaves: fast gains at first, then slowing down and
    plateaus. Test users that I make up myself only show the patterns I put in, so they cannot prove that.
  - OpenPowerlifting has real, dated results (4.1 million, from 1964 to 2026) with a real 1RM for squat, bench
    press and deadlift.
  - It is public domain, and 99.7% of the results come from official competitions.
- **Used (plan, 7 of 42 columns):** date, sex, age, body weight, and the best squat, bench press and deadlift,
  plus a lifter number.
- **Professional data: a risk and an advantage.**
  - **Risk:** these are competition athletes, not ordinary gym-goers. They are stronger and more experienced,
    so a model that learns from them may expect too much, or the wrong pattern, from a beginner.
  - **Advantage:** they are real people with real, lifted results, not numbers made up by a program, so the
    progress pattern in it (fast gains, then slowing down and plateaus) is real.
  - **Who it helps most:** the app's **expert** users, who train most like these lifters. For beginners it fits
    least, which is why each user's own gain is learned from their own workouts.
- **Left out, and why:**
  - **Names:** they are personal data under GDPR, even though they are public. They are replaced by a number on
    loading and never shown.
  - Attempts, federation, competition name and town, scores: the model does not need them (data minimisation).
  - Other equipment and events: only "raw full power" (no supportive equipment, all three lifts), because
    results with other equipment cannot be compared.
- **Cleaning (to do, in `src/data_prep.py`):**

  | Problem found in the raw file | Size | Cleaning step |
  |---|---|---|
  | Disqualified (DQ, DD) or no-show (NS) entries | 6.7% of all rows | Left out |
  | Failed lifts stored as negative numbers | 0.1% per lift | Left out |
  | A missing lift | about 2% | Rows without all three lifts left out |
  | Age missing | 14% of rows | Kept; only left out of the age check |
  | The same lifter twice on one day (two divisions) | 12.7% of rows | Keep one row per lifter and date (the best) |
  | Lifters with too few results to show progress | — | Only lifters with 5 or more competitions |
  | Two people with the same name merged | Unknown | Flagged by the 25% jump check |

  After cleaning, about **59,715 lifters with 472,065 results** remain. They are split **by lifter**, 70% to
  learn and 30% to test, with the same share of women in both, so no lifter is in both parts.
- **What does not fit, and what I do about it:**
  - Powerlifters compete about every 24 weeks; app users train every week.
  - Their median gain is only 0.24% a week, much lower than my first guesses for beginners.
  - 45% are from the USA, and there are about two men for every woman.
  - So only the general shape of progress is learned from this data. Each user's own level and gain come from
    their own workouts, and the results are reported for women and men, and for over and under 50, separately.
    See the [learning model plan](../ai-models/learning-model/README.md).

## Dropped

### ExerciseDB

- **Why dropped (2026-10-23):** its terms of use say the data belongs to AscendAPI, access needs a paid
  subscription, and the data may not be stored. A saved copy would break the terms. free-exercise-db replaced it.

## How to check this

- Every processed file is rebuilt by code from the raw files: `python -m src.build_processed`. Running it again
  gives identical files (`tests/test_build_processed.py`).
- Raw data is never committed, so data whose licence does not allow sharing is never shared.
