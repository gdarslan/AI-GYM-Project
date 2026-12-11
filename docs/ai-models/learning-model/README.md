# Learning progression model: plan

**Status:** planned on 2026-12-09; not built yet (checked 2026-12-11). Nothing in this folder exists in the app yet.

The app gets a small machine-learning model that learns, from each user's own workouts, how fast that user gets
stronger on each exercise. It predicts their estimated 1-rep max (1RM) a few weeks ahead, with a range, and the
prediction gets more precise with every workout they log. Because it learns a speed that can change over time, it
also notices when progress slows down or stalls. The AI coach does not learn: it receives the learned numbers and
explains them.

## What learns and what does not

| Part | Learns? | What it does |
|---|---|---|
| **Progression model** (new, `src/learning.py`) | **Yes**, from the user's own workouts | Tracks each exercise's current strength level and weekly gain; predicts the 1RM in 4 weeks, with a range |
| Calculations (`src/progress.py`) | No, fixed formulas | Estimated 1RM per session (Epley), volume, neglected muscles, targets, "stalled" or "improving" |
| AI coach (llama3.2:3b via Ollama) | No, the model is frozen | Explains the numbers it is given; remembers only the last 6 questions and answers of the open conversation |

## How it learns: a Bayesian trend model (Kalman filter), per user and per exercise

**Type of learning:** online Bayesian learning of a time series (a *local linear trend* model, solved with a
Kalman filter). It is updated with every new workout, personalised (one small model per user and exercise), and
starts from a prior so it also works with very little data.

For each exercise the model keeps two hidden numbers, its *state*: the current strength **level** (kg, the true
1RM) and the weekly **gain** (kg per week). Each session's estimated 1RM is a noisy measurement of the level.

- **Before any data (the prior):** the gain starts at a typical value for the user's experience level, as a share
  of their 1RM: beginner 1%, intermediate 0.5%, advanced 0.25% a week. These numbers are assumptions to be checked.
- **Between two sessions** (Δt weeks apart), the level moves on by gain × Δt, and both numbers may drift a little,
  so the model can follow progress that speeds up, slows down or stalls. The longer the gap, the less certain it is:

$$
x_{t|t-1} = F\,x_{t-1}, \qquad P_{t|t-1} = F\,P_{t-1}\,F^\top + Q\,\Delta t, \qquad
x = \begin{pmatrix}\text{level}\\ \text{gain}\end{pmatrix}, \quad F = \begin{pmatrix}1 & \Delta t\\ 0 & 1\end{pmatrix}
$$

- **With each session** the measured 1RM corrects the state. The Kalman gain *K* decides how much: much when the
  model is unsure (early on), little when it has seen many sessions. This is the learning step:

$$
K = \frac{P_{t|t-1} H^\top}{H P_{t|t-1} H^\top + R}, \qquad x_t = x_{t|t-1} + K\,(y_t - H x_{t|t-1}), \qquad
P_t = (I - K H)\,P_{t|t-1}, \qquad H = (1\;\;0)
$$

- **Prediction:** 1RM in 4 weeks = level + 4 × gain. Fewer than 3 sessions of an exercise: no prediction, "too
  little data".
- **The 80% range:** the filter runs its predict step 4 weeks ahead without a measurement, which gives the expected
  1RM and its variance (the uncertainty of the state plus the noise of one session's measurement). Assuming a normal
  distribution, 80% of outcomes lie within 1.28 standard deviations of the expected value:

$$
\hat{y} = H\,x_{+4}, \qquad s^2 = H\,P_{+4}\,H^\top + R, \qquad \text{80\% range} = \hat{y} \pm 1.28\,s
$$

- **Why 80% and not 95%:** a 95% range is about 1.5 times as wide (1.96 instead of 1.28 standard deviations), so with
  little data it says little to a user. 80% is
  a common choice for forecasts shown to people (Prophet, a widely used forecasting library, uses it by default).
  Whether the 80% is honest is measured, not assumed (coverage, below).
- **The shared settings, and where each comes from.** Besides each user's state, the model has three settings that
  are the same for everyone. They cannot all come from the same place:

  | Setting | What it means | Where it comes from |
  |---|---|---|
  | *Q* | How fast the level and the weekly gain may change over time | **Learned** from real lifters (OpenPowerlifting, training lifters only) by maximum likelihood |
  | *R* | How far one gym session's estimated 1RM is from the true level (good day, bad day, Epley error) | **Assumption** (a few % of the 1RM), checked with coverage on my own training. Competitions measure a real 1RM, so they cannot show how noisy an estimate from a gym session is |
  | Prior gain per level | The starting guess before any data (1%, 0.5%, 0.25% a week) | **Assumption**, source still to find. OpenPowerlifting has no experience level, and its lifters are mostly not beginners |

  Maximum likelihood: for every competition, the filter gives the probability of the result that really came next;
  the *Q* that makes the real histories most probable wins (`scipy.optimize.minimize` on the negative
  log-likelihood). The noise of a competition result is learned with it, but only used for this data:

$$
\log L(Q) = -\frac{1}{2} \sum_t \left( \log 2\pi S_t + \frac{v_t^2}{S_t} \right), \qquad
v_t = y_t - H x_{t|t-1}, \qquad S_t = H P_{t|t-1} H^\top + R
$$

  So there are two kinds of learning: **training** (once, offline, on many real lifters: how fast progress
  changes) and **online learning** (live, per user: that user's level and weekly gain). The test lifters are never
  used for training.
- The model is recalculated from the user's workouts when needed (milliseconds, plain numpy), so no extra model
  file is stored.

**Which sets it learns from (data quality)**

- Only weighted sets of 1–12 reps: the Epley formula gets unreliable at higher reps. Bodyweight exercises are left
  out at first.
- One value per session: the best estimated 1RM of that session.
- A session that jumps more than 25% away from the prediction is skipped and flagged as a likely typo (for example
  800 kg instead of 80 kg); it is not deleted.

**Why this method**

| Option | Why (not) |
|---|---|
| Fine-tune the language model on user data | Not possible on a 4 GB GPU; one user's data can never be removed from it again (GDPR right to erasure) |
| One model trained on all users together | Mixes people's health data; needs many users, which a student app does not have |
| Neural network per user | Far too little data per person |
| Bayesian straight line per user (first design) | Works with little data, but assumes a constant gain: it misses plateaus and slow-downs, and can say "+0.5 kg a week" while the progress page says "stalled". Kept as a baseline |
| **Bayesian trend model, Kalman filter (chosen)** | Works from the first sessions thanks to the prior, learns with each workout, follows a gain that changes over time, handles irregular gaps between sessions, gives a range instead of false precision, explainable in two numbers (level and weekly gain), deleted with the account |

## Architecture

![Architecture of the learning progression model](architecture.svg)

A [C4 model](https://c4model.com) component diagram (level 3): it zooms into the API application and shows the
containers around it. The component with the red border is the new part that learns; dashed red relationships only
carry data when the user has given the consent they need. Editable version: [architecture.drawio](architecture.drawio).

## Privacy (GDPR)

- **Opt-in:** a new, separate consent "Let the app learn from my workouts", **off by default** (GDPR art. 9(2)(a):
  explicit consent for health data; a switch that is on by default is not valid consent).
- **Only the user's own data:** each model sees one user's workouts, never anyone else's.
- **Erasure is real:** switching it off, or deleting the account, removes the learned numbers, because they are
  calculated from the workouts and not stored separately.
- **To the AI coach** go only the learned numbers (weekly gain, predicted 1RM and range), and only when both the
  AI coach consent and the learning consent are on. The model runs on this laptop.
- The privacy notice gets a new version, so existing users are asked to agree again.

## The AI coach and the learned numbers

- The coach gets predictions only for the exercises the question is about (or the 3 most recent ones), not for
  every exercise: in the evaluation, more numbers in the context made the model invent more (prompt v3).
- Prompt v5 tells it to quote a prediction as an estimate with its range, never to calculate with it, and that
  "stalled" or "improving" always comes from the app's key findings (the last 4 weeks), while the prediction looks
  4 weeks ahead.
- Two new evaluation questions check this, for example "What will my bench press be in a month?".

## How we prove that it learns (LO3)

A notebook (`notebooks/progression_model.ipynb`) replays workout histories session by session (a walk-forward
evaluation: the model never sees the future). After every session it predicts the next 1RM: 4 weeks later for app data, the next competition for
OpenPowerlifting.

**Real data: OpenPowerlifting.** Made-up users follow patterns I wrote myself, so a good score on them proves
little (the same problem as the synthetic calorie data).
[OpenPowerlifting](https://www.openpowerlifting.org/data) has about 4.1 million results from 64,581 powerlifting competitions,
released into the public domain (snapshot of 2026-12-05, licence checked and noted in `data/README.md`).
Each competition gives a real, lifted 1RM for squat, bench press and deadlift, with the date: real strength
histories with plateaus, slow-downs and long, irregular gaps.

- Used: lifters with at least 5 competitions in the same category (raw, full power). Names are dropped on loading
  and replaced by a number (data minimisation), even though the data is public.
- Left out: failed lifts (stored as negative numbers), lifters who were disqualified or did not show up (`Place`
  DQ, DD or NS) and results without a date. Otherwise the model would learn drops that never happened.
- **Split by lifter**, not by date: about 70% of the lifters to learn *Q*, 30% for the test. No lifter is in both,
  so the test shows how the model does on people it has never seen. The prediction here is "the next competition".

**What this data can and cannot show:**

- It **can** show whether the method works on real strength progress: does a model whose gain may change predict
  real lifters' next results better than a straight line or a fixed rule, and are its ranges honest?
- It **cannot** show how well the app works for its users: competitions are months apart, measure a real 1RM and
  are mostly done by experienced lifters, while the app has weekly sessions, an estimated 1RM, and beginners too.
  That is checked on my own logged training (one person: a first check, not proof) and on made-up users, for
  example a beginner, someone with deload weeks, and someone with typos (does the typo check work?).

**Powerlifters are not the app's users: what we do about it.** The app is for ordinary gym-goers, and powerlifters
are stronger, train more regularly, and are about two men for every woman. So the data is used only for what does carry over:

- **Only the general shape of progress comes from it** (*Q*: fast gains at first, slowing down, plateaus). Each
  user's own level and weekly gain are never taken from powerlifters: they are learned online from that user's
  own workouts.
- **Closest to ordinary gym-goers: the start of a career.** The test results are also given separately for each
  lifter's first competitions (the first two years), when they are least like elite lifters.
- **Safety check:** on the app-like data (my own training and the made-up users), the *Q* learned from
  OpenPowerlifting is compared with a simple default *Q*. If the learned one is not better there, the app uses the
  default, and that is reported as a result.
- **Bias check:** the notebook reports the share of women and of lifters aged 50+ in the data, and the test
  results for women and men and for under and over 50 separately (the app already treats 50+ users more carefully).
  A clear difference is written down as a limitation in the model card and the impact statement.

**Compared with five baselines:**

1. **No change:** the last estimated 1RM stays the same.
2. **Fixed rule:** +2.5 kg a week for everyone.
3. **Prior only:** the starting assumption, never updated with the user's data.
4. **Bayesian straight line:** the first design.
5. **Classic machine learning:** a gradient-boosting regression model trained once on the same training lifters.
   It predicts the next 1RM from the last 1RM, the gain so far, the number of earlier results, the weeks since
   the last one, sex, age and body weight. It answers the question "why not a normal ML model?" with numbers.
   Unlike the Kalman filter, it does not update per user after training and gives no range, so only its error is
   compared. It is trained on public OpenPowerlifting data only, never on app users' data.

**Two measures:**

- **Error:** the mean absolute error in kg against the number of sessions seen, the **learning curve**. If the
  model learns, its error drops with more sessions and ends below all baselines.
- **Honest ranges (coverage):** how often the real 1RM falls inside the 80% range. Close to 80% means the ranges
  can be trusted; far below means the model is overconfident.

## Build plan

- [ ] `src/learning.py`: Kalman filter, prior per experience level, set filter and typo check, prediction with range, tests (3 h)
- [ ] OpenPowerlifting: download, licence check in `data/README.md`, cleaning in `src/data_prep.py` (lifters with 5+ competitions, names removed, failed lifts and DQ/DD/NS left out, one row per lifter and date), split by lifter and stratified by sex; data quality measures from `docs/data-quality/data-quality.md` section 5 (1.5 h)
- [ ] Training: learn *Q* by maximum likelihood on the training lifters (1.5 h)
- [ ] Notebook: walk-forward learning curve and coverage on the test lifters, five baselines, plus made-up users and my own training; results for early-career lifters, by sex and by age (50+); learned vs default *Q* on app-like data; written up as evidence (3 h)
- [ ] Classic ML baseline (baseline 5): gradient boosting on the training lifters, same walk-forward test, error only (2 h, optional: cut together with the screens)
- [ ] Database and API: consent `consent_learning` (off by default), `GET /me/predictions`, export (1.5 h)
- [ ] Screens: switch on the Privacy page, predictions with range on the Progress page (1.5 h)
- [ ] AI coach: predictions for the asked exercise, prompt v5, two evaluation questions (1.5 h)
- [ ] Model card for the progression model, README, architecture diagram updated (1 h)

About 16.5 hours in total. If time runs out, cut the screens, prompt v5 and the classic ML baseline first, never `src/learning.py`, the
training or the notebook: the teacher's focus is the model and its testing.

## Open questions

- Prior values (1%, 0.5%, 0.25% a week) and *R* for gym sessions: find a source. First data check: OpenPowerlifting
  lifters gain a median of only 0.24% a week between their 1st and 2nd competition (0.05% later), so 1% for
  beginners may be too high, although gym beginners start earlier than competitors (`docs/data-quality/data-quality.md`, section 5).
- Use the learned weekly gain to size the next-session weight step? A second step, only after the learning curve
  shows the model is reliable.
- *Q* is learned from experienced competitive lifters: does it also fit beginners, who progress faster? Checked on
  the made-up beginner and my own training.

The teacher confirmed on 2026-12-09 that the AI model and its testing and explanation matter most for LO3.
