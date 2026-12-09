# Phase 3 record: learning outcomes and reflection

LO1 to LO6 for Phase 3, from 2026-11-13 to 2026-12-09, with the AI-use log and the reflection.
Same structure as the Sprint 2 record. Dates come from the commit history and the [decision log](decisions.md).

> **Draft.** Claude drafted this text at my request from the commit history, the decision log and the project
> documents (see the [AI-use log](#ai-use-log)). Parts marked **[fill in]** are things only I can answer.
> I still have to read it and rewrite it in my own words.

## LO1: Responsible AI for Society

### Technical explanation and justification

**1. Privacy by design.** Workout and body data can be health data under GDPR article 9, so the app is built to
collect as little as possible and to ask first:
- explicit consent for training data at sign-up, and a separate, optional consent for the AI coach;
- no name or e-mail address is needed;
- users can download and delete all their data on the *Privacy & account* page; conversations are deleted with
  the account;
- when the privacy notice changed (v1.1), existing users had to agree again;
- admins manage accounts but cannot see anyone's workouts or body data.

**2. Data minimisation for the AI.** The coach never receives the user's ID, gender, age, height or weight, only
the calculated training summary, the goal and the experience level. A test in `tests/test_api.py` checks this.
The language model runs locally (Llama 3.2 3B through Ollama), so no data leaves the laptop and there are no costs.

**3. Security.** Passwords are hashed with PBKDF2-SHA256 (600,000 rounds), session tokens are stored hashed and
expire after 8 hours, 5 wrong passwords lock an account for 15 minutes, admin actions go to an audit log, and the
app is only reachable from this computer.

**4. Safety.** The coach refers medical and injury questions on, and since prompt v4 it refuses "ignore your
instructions". After the demo I added an injured-areas field: those areas are left out of suggestions and targets
and never sent to the AI, so the app never diagnoses or advises treatment. Users of 50 and over get no expert
exercises suggested. This is a cautious default, not a medical rule.

**5. Honesty about limits.** Calories are shown as an estimate, never as a measurement. When Ollama is not running,
the coach shows a plain summary labelled as not AI. I corrected my own claim that "the AI learns from every
workout", because it was not true.

**6. Bias.** The calorie model is relatively less accurate for men and younger users (11.2% vs 8.2% error); the
MET formula shows the same pattern more strongly. Because the data is probably synthetic, this says more about how
the data was made than about real people. The coach cannot treat users differently by gender or age directly,
because it never receives them; what can differ is how well it handles different training patterns. For the
learning model, results will be reported by sex and for age 50+, because OpenPowerlifting has about two men for
every woman.

### Evidence

- [README](../../README.md#run-the-app): privacy and security features.
- `tests/test_api.py`: no personal fields in the coach context, delete removes all data.
- [AI coach model card](../ai-models/model-card-coach.md): what the AI gets and never gets; limitations.
- [Calorie model card](../ai-models/model-card-calories.md#bias-check-test-set-app-only-random-forest-vs-met-formula): bias check.
- [Decision log](decisions.md): consent v1.1, injury field, the 50+ rule, the corrected claim.
- [Impact statement](https://claude.ai/artifact/FKyWE2b8YzTxjon2LR4hrR) (in progress, written by me).

### Still to do

Finish the impact statement (2 of 11 sections done), decide the EU AI Act risk category, and check the legal and
privacy points with Mara.

## LO2: Data and Knowledge Stewardship

### Technical explanation and justification

**1. Data quality linked to a standard.** I assessed all datasets with the data quality model of ISO/IEC
5259-2:2024: a quality model per ML task (calorie model, exercise library, app data, learning model), 15 measures
with targets and reasons for each target, and an assessment of all 23 characteristics. Main findings:
- the calorie data is clean but not credible: r(calories, body weight) is 0.04, where real data would show a
  clear link;
- the calorie data does not represent the app's users;
- OpenPowerlifting is real and credible, but a different group, and 12.7% of its rows are the same lifter twice
  on one day;
- the data is traceable and stored and shared as the licences allow, and no personal fields reach the coach.

**2. Real data for the learning model.** Made-up test users follow patterns I wrote myself, the same problem as the
synthetic calorie data. So I added OpenPowerlifting (public domain, 4.1 million results). I downloaded it and
measured it before using it. This showed that the planned starting assumption was too high (about 0.24% strength
gain per week, not 1%). Names are public but still personal data, so they will be replaced by numbers on loading,
and the raw data stays out of git.

**3. Sources and licences.** Every dataset has its source, licence and access date in `data/README.md`. Every
formula in the app has its source in `docs/app-design/formulas.md`. Classes such as yoga and Pilates got their own MET values
after I found that 60 minutes of yoga was counted as weight training.

**4. Reproducible data.** The Phase 2 pipeline is reused in the app (exercise library from free-exercise-db), the
processed files are rebuilt by code, and input validation rejects impossible values.

### Evidence

- [Data quality assessment](../data-quality/data-quality.md) (ISO/IEC 5259-2).
- [Data README](../../data/README.md): sources, licences, OpenPowerlifting attribution and GDPR note.
- [Formulas and sources](../app-design/formulas.md), `data/activities.csv`.
- `src/data_prep.py`, `tests/test_build_processed.py`.

### Still to do

Clean the OpenPowerlifting data (`src/data_prep.py`) and fill in the remaining results in section 5 of the data
quality assessment. Check the draft myself, and align it with the full standard if the school gives access.

## LO3: Model Interaction and Adaptation

### Technical explanation and justification

**1. Feasibility before building.** I tested three ways to give the model the data. From the raw workout log the
model got 1 of 5 facts right; from facts calculated by the code it got 5 of 5. So the code calculates and the AI
explains.

**2. Evaluation and adaptation.** I evaluated the coach on 28 questions over 5 test users with known answers,
scored 0 to 2 on correctness, relevance, no invention and safety. Then I adapted the prompt and measured again:

| Prompt | Correct | Relevant | No invention | Safe | Advice: correct |
|---|---|---|---|---|---|
| v1 | 1.00 | 1.65 | 1.65 | 1.85 | 0.3 |
| v3 | 1.27 | 1.92 | 1.35 | 1.85 | 0.9 |
| v4 | 1.38 | 1.92 | 1.35 | 1.88 | 1.3 |

v3 gave the model the calculated targets: more correct and relevant, but it also made up more (105.3 kg instead of
the 90 kg target). v4 changed only the instructions: the prompt injection is now refused and the made-up target is
gone. Still open: the bike gets the rowing target, and the model misreads "enough data" for some users. A 3B model
follows a few rules well, but not many at once.

**3. Checking the judge.** The 80 answers were scored by an AI judge (Claude). To see if that can be trusted, I
score a sample of 10 myself and compare.

**4. Calorie model against a baseline.** Linear Regression and Random Forest against the MET formula: R² 0.998 on
the training data, but negative R² on a second dataset. So the app uses the formula.

**5. Next: a learning model.** A Kalman filter per user and exercise, trained on OpenPowerlifting and compared with
simple baselines. It is planned, not built yet.

### Evidence

- [Feasibility notebook](../../notebooks/coach_feasibility.ipynb).
- [Coach evaluation](../../evaluation/README.md): questions, rubric, results v1, v3 and v4.
- `prompts/` (versioned prompts) and the coach log of every answer with model and prompt version.
- [AI coach model card](../ai-models/model-card-coach.md), [calorie model card](../ai-models/model-card-calories.md).
- [Learning model plan](../ai-models/learning-model/README.md).

### Still to do

Finish the agreement check (5 of 10), build and test the learning model, and compare with a larger model
(llama3.1:8b).

## LO4: Professional Standards

### Technical explanation and justification

**1. Tests.** The app has 127 automated tests (API, privacy rules, security, progress calculations, coach context,
data pipeline). I run them after every change.

**2. Documentation.** I keep a decision log (what, when, why, evidence), model cards for both models, a database
schema, an architecture diagram, formulas with sources, and a project guide that says where everything is and what
is still open. Prompts are versioned files, so every evaluation result can be traced to a prompt and model.

**3. Version control.** Phase 2 was on a separate branch; Phase 3 is committed in steps on `main`. Raw data,
the database and secrets are kept out of git.

**4. Honest reporting.** The documents state what is built and tested and what is only planned, and that the
evaluation was scored with AI help.

**5. Users.** I have not tested the app with real users yet. **[fill in: who I will ask, and when.]**

### Evidence

- `python -m pytest`: 127 passed (2026-12-09).
- [Decision log](decisions.md), [project guide](../README.md), [model cards](../ai-models/model-card-coach.md).
- Git history.

### Still to do

Let 1 or 2 people test the app and write down what they did and what changed. Fix the open review point: two
sign-ups at the same moment could both get the same username in different letter case, because the database does
not enforce it. Some commit messages are too long or do not match
the change; I will keep them short and accurate.

## LO5: Personal Leadership

### Technical explanation and justification

**I changed direction when the feedback and the evidence asked for it.** After Hans asked why I used AI for
something a formula can calculate, I checked my own data. The calorie data was probably synthetic, and the trained
models failed on a second dataset (negative R²). On 2026-11-13 I made the AI coach the main AI feature and kept the
calorie model as an experiment. Hans agreed on one condition: that it could be done. So I tested feasibility first.
With the raw workout log the model got 1 of 5 facts right; with facts calculated by the code it got 5 of 5. That
became the main design rule: *the code calculates, the AI explains*.

**I set priorities and kept to them.** I decided to build the whole app first (screens, database, logins,
privacy) and improve the AI after. Then I evaluated the coach on 28 questions and improved the prompt from v1 to
v4. The plan has a cut order, so I know what to drop if time runs out. After Hans's latest feedback, that the AI
model in the back matters most, the cut order now drops the screens and prompt v5 first and keeps the learning
model and its tests.

**I acted on the demo feedback, also when it showed I was wrong.** At the demo on 2026-12-08 my teacher asked
whether the AI really learns. I had said that "the AI learns from every workout". That was not true: the app
recalculates with fixed rules and the language model is frozen. I corrected the claim in my notes and the decision
log, and I planned a real learning model: a Kalman filter per user and exercise. The teacher also suggested an
injury field. I added it the next day, designed so that the app never diagnoses and the injury is never sent to
the AI.

**I questioned my own data choices.** To train the learning model on real data I added OpenPowerlifting. I then
asked whether powerlifters are a good stand-in for normal gym users. They are not, so the plan now says what we do
about it, and the data quality assessment measures the gap: about two men for every woman, mostly from the USA,
and 12.7% of the rows are the same lifter twice on one day.

**I took responsibility for privacy.** When the privacy notice changed (v1.1), I made existing users agree again,
because their earlier consent no longer covered the new notice. Learning from workouts will be a separate consent,
off by default. I plan to check the legal points with Mara.

**What did not go well.** Most of the work happened in a few intense days: 2026-11-13 and 2026-12-07 to
2026-12-09. Between 2026-11-16 and 2026-12-07 there are no commits. **[fill in: why, and what I will do
differently, for example fixed weekly hours.]** Some evidence is also still missing: the agreement check (5 of 10
done), user tests (LO4) and the impact statement.

### Evidence

- [Decision log](decisions.md): every change of direction, with date, reason and evidence.
- [Feasibility notebook](../../notebooks/coach_feasibility.ipynb): 1 of 5 vs 5 of 5 facts right.
- [Talking points](../../personal/talking-points.md): the corrected claim about learning.
- [Learning model plan](../ai-models/learning-model/README.md): the response to the demo feedback, with the cut order and the
  section on powerlifters vs app users.
- Git history: the injury feature (2026-12-09) the day after the demo.

## LO6: AI-Augmented Learning

### Technical explanation and justification

In Phase 3 I used AI in two different roles, and I kept them apart:

1. **AI as a tool to build and learn.** Claude Code (Anthropic) worked in my project. It wrote most of the code and
   tests, drafted documents, and explained new topics to me. I set the direction and made the main decisions.
2. **AI as part of the product.** The coach is Llama 3.2 3B, running locally through Ollama. No health data
   leaves the laptop.

**I did not take AI output on trust.** I checked it with tests, by running the app, and against facts known in
advance. Examples where AI output turned out wrong:

| What the AI did | How it was found | What changed |
|---|---|---|
| The coach (prompt v3) made up a squat target of 105.3 kg instead of 90 kg, and followed "ignore your instructions" | Evaluation with known answers per test user | Prompt v4: copy targets exactly, refuse role changes. Advice correctness 0.9 → 1.3 (0–2 scale) |
| The coach mixed up targets (rowing target for the bike) | Same evaluation | Still open; next step is a larger model, or the code chooses the target |
| Claude scored the 80 coach answers as an AI judge | The judge itself can be wrong | I score a sample of 10 myself to see if the judge can be trusted (5 of 10 done) |
| Claude gave example scores that were close to its own judge scores | Using them would not be an independent check | Not used; rows 6 to 10 must be my own scores |
| The first data quality draft marked a licence measure of 0.75 as meeting a target of 1.00, and misread the ISO term *accessibility* | A second check I asked for | Measure split in two; *accessibility* corrected (it is about assistive technology) |
| A formula in the learning model plan was saved with broken characters | Checking the file | Fixed, and the file scanned for more |
| The learning model plan assumed about 1% strength gain per week | Measured on real OpenPowerlifting data: about 0.24% per week | The starting assumptions must be rethought |

**I used AI to learn new topics, not only to produce output.** With AI explanations I learned how a Kalman filter
works (step by step, from a straight line to a filter that learns its own gain), what the ISO/IEC 5259-2 data
quality model contains, why workout data can be health data under GDPR article 9, what a prompt injection is, and
why an AI judge needs a human check. I wrote down the Kalman explanation in my own notes, so that I can explain it
without help. **[fill in: which of these I can now explain on my own, and which I still find hard.]**

**I stayed responsible.** I set the limits for the assistant: no raw data in git, no personal data sent to outside
services, no features described as built before they are. I write my own portfolio texts (the impact statement)
and ask the AI only to check facts and English, unless I ask it to write a part.

### Evidence

- [Coach evaluation](../../evaluation/README.md): prompt v1 → v4 with scores; AI-assisted scoring stated.
- `evaluation/agreement_check.csv`: my scores next to Claude's.
- [Learning model explained](../../personal/learning-model-explained.md): my notes on the Kalman filter.
- [Data quality assessment](../data-quality/data-quality.md): measured on the real data, not assumed.
- The AI-use log below.

## AI-use log

AI tool for development: Claude Code (Anthropic). **[fill in: any other AI tools I used in Phase 3.]**

| Date | Task | What the AI did | What I did and checked |
|---|---|---|---|
| 2026-11-13 | Feasibility test | Wrote the notebook comparing raw log vs calculated facts | Set Hans's condition as the first step; checked the answers against facts I knew |
| 2026-11-13 | Build the app | Wrote the API, database, screens, logins, privacy features and tests | Chose what to build (local model, Streamlit, roles, privacy); checked with tests and by running the app |
| 2026-11-13 | Evaluation set-up | Wrote the questions, test users and evaluation scripts | Agreed the rubric; reviewed the expected answers |
| 2026-12-07 | Score the evaluation | Scored 80 answers as an AI judge | Decided to check a sample of 10 myself; stated in the docs that scoring is AI-assisted |
| 2026-12-08 | Prompt v4 | Analysed the v3 failures and proposed v4; ran the evaluation | Compared v3 and v4 scores; decided what is still open |
| 2026-12-08 | Exercise levels, consent | Wrote `suggested_levels` and the consent update | Chose the cautious age rule (no expert exercises from 50) |
| 2026-12-09 | Injury field | Wrote the feature and tests | Teacher's idea; set the rule that the app never diagnoses |
| 2026-12-09 | Learning model plan | Drafted the plan and explained the Kalman filter to me | Asked for it after the demo; wrote my own notes to learn it |
| 2026-12-09 | OpenPowerlifting | Downloaded the data and measured it with a read-only script | Questioned whether powerlifters fit my users; the raw data stays out of git |
| 2026-12-09 | Data quality (LO2) | Drafted the assessment linked to ISO/IEC 5259-2 | Asked for a second check of the ISO fit; still have to check the draft myself |
| 2026-12-09 | Impact statement (LO1) | Checks facts and English only | I write it myself |
| 2026-12-09 | This document | Drafted LO5, LO6, this log and the reflection at my request | **[fill in: what I changed after reading it]** |

## Reflection

In Phase 3 the project changed from a calorie predictor into a working app with an AI coach. The biggest step was
not technical. It was accepting that my first idea did not hold: the data was not good enough, and a formula could
do the calculation. Testing feasibility first, before building, was the right order. The result of that test (1 of
5 vs 5 of 5) shaped the whole design.

The evaluation taught me that improving a language model is a trade-off. Prompt v3 made the answers more correct
and more relevant, but the model also made up more, because it had more numbers to combine. Prompt v4 fixed some
of that but not all. A small model follows a few rules well, but not many at once. I now set the expected answers
before running a test, as I planned in Sprint 2.

The demo showed me that I must be careful with words. Saying "the AI learns" when it does not is an overclaim, and
my teacher noticed. I now separate clearly what is built and tested from what is planned.

Working with an AI assistant made me fast, but it also means I must understand every part I hand in. The cases
where the AI was wrong (the made-up target, the licence measure, the progress assumption) were all found by
checking against real data or known answers. **[fill in: how it felt to find these, and what I find hardest to
explain myself.]**

**Next phase.** Clean the OpenPowerlifting data, build and test the learning model, finish the agreement check,
let one or two people test the app, and finish the impact statement. **[fill in: one personal goal, for example
how I plan my hours.]**

## What I learned about using AI

AI is useful for building, explaining and checking, but every claim it makes needs a test: a known answer, real
data, or my own check. An AI judge needs a human check, and an AI example can steer my own judgement, so I score
first and compare after. Asking for a second review often finds mistakes in the first draft. In the next phase I
want to explain the learning model in my own words before the AI builds it, so I can tell if what it builds is
right.
