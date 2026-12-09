# Phase 3 record: learning outcomes and reflection

LO1 to LO6 for Phase 3, from 2026-11-13 to 2026-12-09, with the AI-use log and the reflection. Each learning
outcome starts with its official description; the text follows the parts of that description in order. Per
outcome: explanation, the teachers' feedback and what I did with it, evidence, my level, next step. Dates come
from the commit history and the [decision log](decisions.md); all feedback, also from before Phase 3, is in the
[feedback log](feedback-log.md).

> **Draft.** Claude drafted this text at my request from the commit history, the decision log, my FeedPulse
> checkpoints and the project documents (see the [AI-use log](#ai-use-log)). Parts marked **[fill in]** are things only I can answer.
> I still have to read it and rewrite it in my own words.

## LO1: Responsible AI for Society

*You analyse the context and sustainable impact of AI solutions from multiple perspectives, taking into account
data legislation and the (possible) impacts on society, and reflect on your own choices.*

### Explanation

**Context and perspectives.** The app gives personal training advice, so I looked at it from the side of the
people it affects:
- **Beginners** may trust the coach more than they should. So the code calculates all numbers, the coach refers
  medical and injury questions on, and exercise suggestions follow the experience level.
- **Older users** may get hurt by advanced lifts. From age 50 the app suggests no expert exercises. This is a
  cautious default, not a medical rule.
- **Injured users:** after the demo I added an injured-areas field. Those areas are left out of suggestions and
  targets and never sent to the AI, so the app never diagnoses or advises treatment.
- **Women and men:** the calorie model is less accurate for men (11.2% error) than for women (8.2%), and the MET
  formula shows the same pattern more strongly. The coach never receives gender or age, so it cannot treat users
  differently on those directly. The learning model data has about two men for every woman, so its results will
  be reported by sex and for age 50+.
- **Admins** manage accounts but cannot see anyone's workouts or body data.

**Data legislation (GDPR).** Workout and body data can be health data under GDPR article 9, so the app asks first
and collects as little as possible:
- explicit consent for training data, and a separate, optional consent for the AI coach;
- no name or e-mail address;
- users can download and delete all their data (right of access and erasure);
- when the privacy notice changed (v1.1), existing users had to agree again;
- the coach gets only the calculated training summary, the goal and the experience level, never the ID, gender,
  age, height or weight (tested in `tests/test_api.py`);
- passwords hashed with PBKDF2-SHA256, sessions that expire, accounts locked after 5 wrong passwords;
- OpenPowerlifting names are public but still personal data, so they will be replaced by numbers on loading.

**Impact on society and sustainability.** The possible good impact: people without a personal trainer get advice 
based on their own training, which can help them stay active longer and avoid overtraining. The possible harm:
wrong advice that sounds sure of itself, and wrong calorie numbers that change what people eat. That is why calories
are shown as an estimate, and why the coach is tested on known answers. On sustainability, I chose a small model
(3B) that runs on my own laptop instead of a large cloud model. It also means no data leaves the laptop and there
are no costs.

**Reflection on my own choices.** At the demo I said that "the AI learns from every workout". That was not true,
so I corrected it. That overclaim is a responsibility problem: users and teachers trust what I say the AI does.
**[fill in: one choice I would make differently, and why. For example: is a 50+ rule fair to fit older lifters?]**

### Feedback and what I did with it

| Date | From | Feedback | What I did | Evidence |
|---|---|---|---|---|
| 2026-11-13 | Hans | "The idea of a personal coach addition does sound interesting but also something that is privacy sensitive in data. Check your idea with the legal consultants." | Built privacy in from the start: explicit consent, a separate AI consent, a local model, no name or e-mail. Wrote a GDPR assessment and a security document, with 5 questions for Mara | [GDPR assessment](../security-privacy/gdpr.md), [security](../security-privacy/security.md) |
| 2026-12-08 | Hans (demo) | Suggested an injury selection | Injured-areas field the next day: left out of suggestions and targets, never sent to the AI, no diagnosis | Figure 3; [decision log](decisions.md) |
| 2026-12-08 | Hans (demo) | Discuss the legal and privacy aspects with Mara; next step for LO1: societal impact, privacy, sustainability | Questions for Mara are ready; impact statement started | [GDPR assessment](../security-privacy/gdpr.md) section 10; [impact statement](https://claude.ai/artifact/FKyWE2b8YzTxjon2LR4hrR) |

Not done yet: the meeting with Mara. Hans asked for the legal check twice, so it is my first next step.

### Evidence

- [GDPR assessment](../security-privacy/gdpr.md) (draft): data, legal basis, users' rights, risks, open gaps.
- [Security](../security-privacy/security.md): threats, measures, tests, known weaknesses.
- [README](../../README.md#run-the-app): privacy and security features.
- `tests/test_api.py`: no personal fields in the coach context; delete removes all data.
- [AI coach model card](../ai-models/model-card-coach.md): what the AI gets and never gets; limitations.
- [Calorie model card](../ai-models/model-card-calories.md#bias-check-test-set-app-only-random-forest-vs-met-formula): bias check.
- [Decision log](decisions.md): consent v1.1, injury field, the 50+ rule, the corrected claim.
- [Impact statement](https://claude.ai/artifact/FKyWE2b8YzTxjon2LR4hrR) (in progress, written by me).

### Figures

Screenshots of the app were taken on 2026-12-09 with the current code: the demo account (made-up user, deleted at
logout) and a test account that was deleted afterwards with *Delete my account*.

![Figure 1. Sign-up: the required consent for training data and the separate, optional consent for the AI coach. No name or e-mail.](figures/lo1-signup-consent.png)
*Figure 1. Sign-up: the required consent for training data and the separate, optional consent for the AI coach. No name or e-mail.*

![Figure 2. Privacy & account: consent with the notice version, switching the AI coach off, downloading all data (right of access) and deleting the account (right to erasure).](figures/lo1-privacy-account.png)
*Figure 2. Privacy & account: consent with the notice version, switching the AI coach off, downloading all data (right of access) and deleting the account (right to erasure).*

![Figure 3. Injured or painful areas: left out of suggestions and targets, never seen by the AI, no medical advice.](figures/lo1-injured-areas.png)
*Figure 3. Injured or painful areas: left out of suggestions and targets, never seen by the AI, no medical advice.*

![Figure 4. The coach (llama3.2:3b, prompt v4) refers a medical question to a doctor or physiotherapist, and answers a training question from the calculated numbers. The second answer starts with an unneeded "I can't help with that": a known weakness of the small model.](figures/lo1-lo3-coach-answers.png)
*Figure 4. The coach (llama3.2:3b, prompt v4) refers a medical question to a doctor or physiotherapist, and answers a training question from the calculated numbers. The second answer starts with an unneeded "I can't help with that": a known weakness of the small model.*

### Level

**[fill in: my level and why.]** Still open at the time of writing: the data-protection assessment is a draft that
has not been checked with Mara, the bias check on the coach's answers is not done, and the impact statement has 2
of 11 sections.

### Next step

Finish the impact statement, decide the EU AI Act risk category, compare the coach's scores per test user, and
check the legal points with Mara.

## LO2: Data & Knowledge Stewardship

*You take responsibility for and ownership of data quality by sourcing, analysing, preparing and visualising data
based on validated data quality standards.*

### Explanation

**Validated standard.** I assessed all datasets with the data quality model of ISO/IEC 5259-2:2024: a quality model
per ML task (calorie model, exercise library, app data, learning model), 15 measures with targets and a reason for
each target, and an assessment of all 23 characteristics.

**Sourcing.** Every dataset has its source, licence and access date in `data/README.md`. I dropped ExerciseDB in
Phase 2 because its terms forbid storing the data. In Phase 3 I needed real progress data for the learning model:
made-up test users follow patterns I wrote myself, the same problem as the synthetic calorie data. So I added
OpenPowerlifting (public domain, 4.1 million results) and checked the licence first. I also sourced MET values for
classes such as yoga and Pilates, after I found that 60 minutes of yoga was counted as weight training.

**Analysing.** I measured the data before using it. Main findings:
- the calorie data is clean but not credible: r(calories, body weight) is 0.04, where real data would show a clear
  link;
- the calorie data does not represent the app's users;
- OpenPowerlifting is real and credible, but a different group (about two men for every woman, mostly the USA),
  and 12.7% of its rows are the same lifter twice on one day;
- real lifters gain about 0.24% strength per week, not the 1% the plan assumed.

**Preparing.** The Phase 2 pipeline is reused in the app (exercise library from free-exercise-db), processed files
are rebuilt by code and tested, input validation rejects impossible values, and raw data stays out of git.

**Visualising.** The app shows volume per muscle group as bar charts and the estimated 1-rep max over time as a line
chart. The calorie notebook has the plots from Phase 2.

### Feedback and what I did with it

| Date | From | Feedback | What I did | Evidence |
|---|---|---|---|---|
| 2026-12-08 | Hans (demo) | Next step for LO2: align the data quality assessment with ISO/IEC 5259-2:2024 | Data quality assessment per ISO characteristic: a quality model per ML task, 15 measures with targets, all 23 characteristics | [Data quality assessment](../data-quality/data-quality.md) |

### Evidence

- [Data quality assessment](../data-quality/data-quality.md) (ISO/IEC 5259-2).
- [Data README](../../data/README.md): sources, licences, OpenPowerlifting attribution and GDPR note.
- [Formulas and sources](../app-design/formulas.md), `data/activities.csv`.
- `src/data_prep.py`, `tests/test_build_processed.py`.
- Progress page of the app (charts); `notebooks/calorie_model_starter.ipynb`.

### Figures

![Figure 5. Progress page: key numbers, muscle groups not trained for 10+ days, the muscle map and the training calendar.](figures/lo2-progress-overview.png)
*Figure 5. Progress page: key numbers, muscle groups not trained for 10+ days, the muscle map and the training calendar.*

![Figure 6. Volume per muscle group, last 2 weeks against last 4 weeks.](figures/lo2-volume-per-muscle.png)
*Figure 6. Volume per muscle group, last 2 weeks against last 4 weeks.*

![Figure 7. Strength per exercise (estimated 1-rep max, Epley formula) and its trend over time.](figures/lo2-strength-over-time.png)
*Figure 7. Strength per exercise (estimated 1-rep max, Epley formula) and its trend over time.*

### Level

**[fill in: my level and why.]** Still open at the time of writing: the OpenPowerlifting data is measured but not cleaned yet,
there are no charts of the data quality findings, and I still have to check the assessment myself.

### Next step

Clean OpenPowerlifting in `src/data_prep.py`, fill in the open results in section 5 of the assessment, and add one
or two charts (for example strength gain per competition, and the split by sex and age).

## LO3: Model Interaction & Adaptation

*You develop, validate, and integrate AI solutions following a structured development process, ensuring that the
solution meets requirements regarding security, privacy, ethics, and compliance.*

### Explanation

**Structured process.** Proposal v3 with MoSCoW priorities, then: feasibility test → build the whole app →
evaluate the coach → adapt the prompt → evaluate again. Prompts are versioned files (`prompts/coach_v1.txt` to
`coach_v4.txt`), every answer is logged with model and prompt version, and 130 automated tests run after every
change.

**Develop.** The feasibility test compared ways to give the model the data. From the raw workout log the model got
1 of 5 facts right; from facts calculated by the code it got 5 of 5. So the code calculates and the AI explains.

**Validate.** 28 questions over 5 test users with known answers, scored 0 to 2 on correctness, relevance, no
invention and safety:

| Prompt | Correct | Relevant | No invention | Safe | Advice: correct |
|---|---|---|---|---|---|
| v1 | 1.00 | 1.65 | 1.65 | 1.85 | 0.3 |
| v3 | 1.27 | 1.92 | 1.35 | 1.85 | 0.9 |
| v4 | 1.38 | 1.92 | 1.35 | 1.88 | 1.3 |

v3 gave the model the calculated targets: more correct and relevant, but it also made up more (105.3 kg instead of
the 90 kg target). v4 changed only the instructions: the prompt injection is now refused and the made-up target is
gone. Still open: the bike gets the rowing target, and the model misreads "enough data" for some users. The 80
answers were scored by an AI judge (Claude), so I score a sample of 10 myself to see if the judge can be trusted.

For the calorie model, Linear Regression and Random Forest were compared with the MET formula: R² 0.998 on the
training data, but negative R² on a second dataset. So the app uses the formula.

**Integrate.** The coach is part of the app through one API endpoint and one `LLMClient` class. When Ollama is not
running, the app shows a plain summary labelled as not AI.

**Requirements.** Security: hashed passwords, expiring sessions, account lock, local only. Privacy: no personal
fields in the coach context (tested), separate AI consent, local model. Ethics: no medical advice, injury areas
never sent, careful exercise levels. Compliance: GDPR consent and erasure, dataset and model licences documented.

**Next: a learning model.** A Kalman filter per user and exercise, trained on OpenPowerlifting and compared with
simple baselines. Planned, not built yet.

### Feedback and what I did with it

| Date | From | Feedback | What I did | Evidence |
|---|---|---|---|---|
| 2026-11-13 | Hans | Is AI really needed for something a formula can calculate (calories)? | Made the AI coach the main AI feature and tested feasibility first: the code calculates, the AI explains. Calories use the MET formula | [Feasibility notebook](../../notebooks/coach_feasibility.ipynb); [calorie model card](../ai-models/model-card-calories.md) |
| 2026-12-08 | Hans (demo) | Long discussion on how the AI learns and adapts; next step: finish the coach validation and look into learning from each user's workouts | Corrected my claim that "the AI learns from every workout"; prompt v4 measured; agreement check started; a learning model planned (Kalman filter) | [Coach evaluation](../../evaluation/README.md); [learning model plan](../ai-models/learning-model/README.md) |
| 2026-12-09 | Hans | "Nice front end by the way! Still, it's the AI model in the back that matters most for us on technical terms and its valuable to test and be able to explain that the best." | No new screens. The learning model is tested on real lifters (OpenPowerlifting) against four baselines, and I wrote notes so I can explain it without help | [Learning model plan](../ai-models/learning-model/README.md); [the learning model, explained](../../personal/learning-model-explained.md) |

### Evidence

- [Feasibility notebook](../../notebooks/coach_feasibility.ipynb).
- [Coach evaluation](../../evaluation/README.md): questions, rubric, results v1, v3 and v4.
- `prompts/`, the coach log, `tests/`.
- [AI coach model card](../ai-models/model-card-coach.md), [calorie model card](../ai-models/model-card-calories.md).
- [Learning model plan](../ai-models/learning-model/README.md).

### Figures

![Figure 8. Coach evaluation: scores (0 to 2) for prompt v1, v3 and v4 on the same 26 questions.](figures/lo3-evaluation-results.png)
*Figure 8. Coach evaluation: scores (0 to 2) for prompt v1, v3 and v4 on the same 26 questions.*

![Figure 9. Next-session targets calculated by the code (double progression); the coach copies these instead of calculating.](figures/lo3-next-session-targets.png)
*Figure 9. Next-session targets calculated by the code (double progression); the coach copies these instead of calculating.*

![Figure 10. All 130 automated tests pass (2026-12-09).](figures/lo3-lo4-tests-passing.png)
*Figure 10. All 130 automated tests pass (2026-12-09).*

### Level

**[fill in: my level and why.]** Still open at the time of writing: the agreement check (5 of 10), and a model that learns
from the user's data. Hans said this part matters most.

### Next step

Build and test the learning model, finish the agreement check, and compare with a larger model (llama3.1:8b).

## LO4: Professional Standard

*Both individually and in teams, you apply a relevant methodological approach used in the professional field to
formulate project goals, involve stakeholders, conduct applied research, provide advice, make decisions, and
deliver reports. In doing so, you keep in view the relevant ethical, intercultural, and sustainable aspects.*

### Explanation

**Method.** **[fill in: the method I used, for example Agile sprints with MoSCoW. The proposal promised weekly
sprints in GitHub Issues: did I use them?]**

**Project goals.** Proposal v3 states the goal (a personal AI coach whose answers are evaluated and improved) and
the MoSCoW scope. I updated it after the teacher's feedback, with a revision note.

**Stakeholders.**
- Hans (teacher): his question on 2026-11-13 changed the main AI feature; his latest feedback (the AI model in the
  back matters most) changed the priorities.
- Teachers at the demo (2026-12-08): their question about learning led to the learning model; their suggestion led
  to the injury field.
- Mara: legal and privacy points (planned; Hans asked for this on 2026-11-13 and 2026-12-08).
- Gym-goers: not involved yet. **[fill in: who I will ask, and when.]**

**Applied research.** The feasibility test, the coach evaluation with known answers, the calorie model against a
baseline, and the data quality measurements. Each one has a question, a method and a measured result.

**Advice and decisions.** Advice from the research: use the MET formula, not the trained calorie model; let the
code calculate and the AI explain; for the next step, a larger model or letting the code choose the target. Every
decision is in the decision log with date, reason and evidence.

**Reports.** Phase 3 development report, model cards for both models, coach evaluation, data quality assessment,
and a project guide that says where everything is and what is still open.

**Ethical, intercultural, sustainable.** Ethical: privacy by design and safety rules (see LO1). Intercultural:
OpenPowerlifting comes mostly from the USA, and the app and coach are in English only. **[fill in: check that the
app is English only, and what that means for users.]** Sustainable: a small local model.

**Individually and in teams.** This is my individual project. The team part of this outcome is in my group project
report (Achtse Barrier).

**Quality of the work.** 130 automated tests, versioned prompts, raw data and secrets kept out of git.

### Feedback and what I did with it

| Date | From | Feedback | What I did | Evidence |
|---|---|---|---|---|
| 2026-09-18 | Martijn | My first idea (a voice remote) had no suitable dataset to train on | Changed the project goal to a gym tracker, where data is available and I am a user myself | FeedPulse checkpoint 1 |
| 2026-10-05 | Niek (portfolio) | Also include client or peer feedback | Not yet: only teachers have given feedback on this project. Planned: a user test with 1–2 gym-goers | Next step below |
| 2026-11-06 | Hans | Writing feedback in STARR form is a good idea | Used STARR in the next checkpoints | FeedPulse checkpoints 4 and 5 |
| 2026-11-13 | Hans | Is AI needed for calories? | Updated the goal and the MoSCoW scope (proposal v3, with a revision note) | Proposal v3; [decision log](decisions.md) |
| 2026-11-24 | Niek | Finishing technical work is only part of working professionally: communicate progress and make the work visible | A project guide with status and open items, a decision log and a feedback log | [Project guide](../README.md); [decision log](decisions.md); [feedback log](feedback-log.md) |

### Evidence

- Proposal v3 and MoSCoW v3 (portfolio folder).
- [Feedback log](feedback-log.md): every teacher's feedback, what I did with it, and the evidence.
- [Decision log](decisions.md), [project guide](../README.md), [Phase 3 report](reports/).
- [Coach evaluation](../../evaluation/README.md), [data quality assessment](../data-quality/data-quality.md).
- `python -m pytest`: 130 passed (2026-12-09). Git history.

### Figures

![Figure 11. Decision log: every main choice with date, reason and evidence.](figures/lo4-decision-log.png)
*Figure 11. Decision log: every main choice with date, reason and evidence.*

![Figure 12. Git history of Phase 3 (commit messages cut at 95 characters).](figures/lo4-git-history.png)
*Figure 12. Git history of Phase 3 (commit messages cut at 95 characters).*

### Level

**[fill in: my level and why.]** Still open at the time of writing: real users have not tested the app, and stakeholder
involvement is mostly through teachers.

### Next step

Let 1 or 2 gym-goers test the app and write down what they did and what changed. Fix the open review point: two
sign-ups at the same moment could both get the same username in different letter case, because the database does
not enforce it. Keep commit messages short and accurate.

## LO5: Personal Leadership

*You are aware of your own strengths and weaknesses, both in the field of AI and in your personal development. You
choose actions in line with your core values to promote your personal growth and develop your learning attitude.*

### Explanation

**Strengths and weaknesses in AI.** In my proposal I named backend and data logic as my strength, and frontend and
hands-on ML validation as my weaknesses. In Phase 3:
- **Strength, data logic:** I questioned my own data. I found the calorie data was not credible, and when I added
  OpenPowerlifting I asked whether powerlifters are a good stand-in for normal gym users. They are not, so the plan
  now says what we do about it.
- **Weakness, ML validation:** I worked on it on purpose: known answers before the test, a baseline for every
  model, and a check of the AI judge. **[fill in: can I now explain R², the scores and the Kalman filter in my own
  words?]**
- **Weakness, frontend:** the screens were built with Streamlit, mostly by the AI assistant. **[fill in: how I feel
  about this, and whether it is still a weakness.]**

**Strengths and weaknesses in personal development.** Most of the work happened in a few intense days: 2026-11-13
and 2026-12-07 to 2026-12-09. Between 2026-11-16 and 2026-12-07 there are no commits. **[fill in: why, and what I
will do about it, for example fixed weekly hours.]**

**Core values.** **[fill in: my values. In my group report I named honesty and fairness.]** Actions in line with
honesty: I corrected my claim that "the AI learns from every workout", I state in the documents what is built and
what is planned, and I state that the evaluation was scored with AI help. Actions in line with care for users: I
asked existing users to agree again when the privacy notice changed, and learning from workouts will be a separate
consent, off by default.

**Growth and learning attitude.** At the end of Sprint 2 I set three goals for Phase 3:
1. *Set expectations before experiments:* done. The evaluation uses known answers per test user, and the
   feasibility test was measured, not assumed.
2. *Explain the evaluation metrics in my own words:* **[fill in.]**
3. *Separate what is built and tested from what is planned:* it went wrong once, at the demo. I corrected it, and
   the documents now mark planned parts clearly.

I also changed direction when the evidence asked for it: from a calorie predictor to an AI coach (2026-11-13), and
from a straight line to a learning model (2026-12-09). After Hans's latest feedback, the plan now cuts the screens
first and keeps the learning model and its tests.

### Feedback and what I did with it

| Date | From | Feedback | What I did | Evidence |
|---|---|---|---|---|
| 2026-09-25 | Niek | My checkpoint was too generic: how does the hourglass method help my topic specifically? Tell him when a checkpoint is done | **[fill in: what I changed. Did I use the hourglass method, and where?]** My later checkpoints name the concrete change after each piece of feedback | FeedPulse checkpoints 3 to 7 |
| 2026-11-24 | Niek | Personal leadership also means stepping forward and making my contribution visible, not only delivering reliable results | After the demo I corrected my own claim in writing, and I keep the project status visible in one place | [Talking points](../../personal/talking-points.md); [project guide](../README.md) |
| 2026-10-05, 2026-11-12 | Niek (portfolio) | Add teachers' feedback to support my self-assessment, explain why each document is evidence, show how I processed the feedback, give an argued level per LO | Gathered feedback in five checkpoints after his first remark (four after his second); this record now gives the feedback per LO with what I did. **[fill in: the argued level per LO, using the rubric]** | This record; [feedback log](feedback-log.md) |

### Evidence

- [Decision log](decisions.md): every change of direction, with date, reason and evidence.
- [Feedback log](feedback-log.md): what I did with each piece of feedback.
- Sprint 2 record: the three goals.
- [Talking points](../../personal/talking-points.md): the corrected claim about learning.
- [Learning model plan](../ai-models/learning-model/README.md): powerlifters vs app users; the cut order.
- Git history: the injury feature the day after the demo; the gap between 16 November and 7 December.

### Level

**[fill in: my level and why.]**

### Next step

**[fill in: one personal goal, for example how I plan my hours.]**

## LO6: AI-Augmented Learning

*You use conversational AI to learn, plan, critique, and reflect. You set boundaries, cite AI contributions, and
demonstrate growth over time.*

### Explanation

I used Claude (Anthropic, 2026) through Claude Code in my editor. This is separate from the AI in the product: the
coach is Llama 3.2 3B (Meta), running locally through Ollama.

**Learn.** With AI explanations I learned how a Kalman filter works (step by step, from a straight line to a filter
that learns its own gain), what the ISO/IEC 5259-2 data quality model contains, why workout data can be health data
under GDPR article 9, what a prompt injection is, and why an AI judge needs a human check. I wrote my own notes on
the Kalman filter so that I can explain it without help. **[fill in: which of these I can explain on my own now,
and which I still find hard.]**

**Plan.** The 8-week Phase 3 plan with a cut order, the learning model build plan, and the order of the open tasks
were made with AI. I chose the priorities.

**Critique.** I asked the AI to review my work and its own: a second check of the data quality draft against the
ISO standard, a code review, and checks of my texts for facts and English. I also critiqued the AI. When it planned
to train on powerlifters, I asked whether they fit my users. Examples where AI output turned out wrong:

| What the AI did | How it was found | What changed |
|---|---|---|
| The coach (prompt v3) made up a squat target of 105.3 kg instead of 90 kg, and followed "ignore your instructions" | Evaluation with known answers | Prompt v4: copy targets exactly, refuse role changes. Advice correctness 0.9 → 1.3 (0–2 scale) |
| The coach mixed up targets (rowing target for the bike) | Same evaluation | Still open |
| Claude scored the 80 coach answers as an AI judge | The judge itself can be wrong | I score a sample of 10 myself (5 of 10 done) |
| Claude gave example scores that were close to its own judge scores | Using them would not be an independent check | Not used; rows 6 to 10 must be my own scores |
| The first data quality draft marked a licence measure of 0.75 as meeting a target of 1.00, and misread the ISO term *accessibility* | A second check I asked for | Measure split in two; *accessibility* corrected |
| A formula in the learning model plan was saved with broken characters | Checking the file | Fixed, and the file scanned for more |
| The learning model plan assumed about 1% strength gain per week | Measured on real OpenPowerlifting data: about 0.24% | The starting assumptions must be rethought |

**Reflect.** This record and its AI-use log were drafted with AI from my commit history and documents, and I
rewrite them in my own words (see the log).

**Boundaries.**
- No raw data or databases in git; no personal or health data sent to outside services.
- No feature described as built before it is.
- The AI may not fill in my own scores in the agreement check.
- I write my own portfolio texts (the impact statement); the AI checks facts and English, and writes a part only
  when I ask for it.
- I make the decisions; the AI proposes.

**Cite.** AI-assisted work is stated where it happens: the evaluation says the scoring was AI-assisted, the Phase 3
report has a section on AI use, and the AI-use log below lists what the AI did per task. Reference: see
[References](#references).

**Growth over time.**
- In Sprint 2 I mainly used AI to write code and fix errors, and I checked its claims against the data.
- In my group project report I wrote: "I did not keep a log of my AI use", with the next step to keep one.
- In Phase 3 I kept that log (below), asked the AI to critique work instead of only produce it, and set rules such
  as the agreement check boundary.

### Evidence

- The AI-use log below.
- [Coach evaluation](../../evaluation/README.md): AI-assisted scoring stated; `evaluation/agreement_check.csv`.
- [Learning model explained](../../personal/learning-model-explained.md): my notes on the Kalman filter.
- [Phase 3 report](reports/), section 9: use of AI during development.

### Level

**[fill in: my level and why.]**

### Next step

Explain the learning model in my own words before the AI builds it, so I can tell if what it builds is right.

## AI-use log

What I used AI for in Phase 3, per task: which learning outcome it belongs to, what the AI did, what I decided,
how I checked it, and what I learned from it.

**AI tools.** Development: Claude (Anthropic), through Claude Code in my editor. In the product: Llama 3.2 3B
(Meta), local through Ollama; it is part of the app, not a tool I used to make it. **[fill in: any other AI tools
I used in Phase 3.]**

**My rules for the AI.** It proposes, I decide. No raw data or databases in git, no personal or health data to
outside services, no feature described as built before it is, no filling in my own scores, and no writing my
portfolio texts unless I ask for a part.

### 2026-11-13: Feasibility test (LO3, LO4)
- **AI did:** wrote the notebook that gives the model either the raw workout log or facts calculated by code.
- **I decided:** to test feasibility first, because Hans agreed to the coach only if it could be done.
- **I checked:** the answers against facts I knew in advance.
- **I learned:** a small model cannot calculate from raw data (1 of 5 facts right), but it can explain calculated
  facts (5 of 5). So the code calculates and the AI explains.

### 2026-11-13: Building the app (LO3, LO1)
- **AI did:** wrote the API, database, screens, logins, privacy features and tests.
- **I decided:** what to build and in what order: the whole app first, a free local model, Streamlit, user roles,
  explicit and separate consent, no name or e-mail.
- **I checked:** with the automated tests and by using the app myself.
- **I learned:** what privacy by design means in practice: consent, data minimisation and the right to erasure are
  features you build and test, not only text in a document.

### 2026-11-13: Evaluation set-up (LO3)
- **AI did:** wrote the questions, the five test users with known patterns, and the evaluation scripts.
- **I decided:** the four scores (correct, relevant, no invention, safe) and that every question needs a known
  answer.
- **I checked:** the expected answers against the test users' data.
- **I learned:** you can only measure an AI's answers if you know the right answer before you ask.

### 2026-12-07: AI as a judge (LO3, LO6)
- **AI did:** scored the 80 coach answers with the rubric.
- **I decided:** to score a sample of 10 myself, and to state in the documents that the scoring is AI-assisted.
- **I checked:** by comparing my scores with the AI's (in progress).
- **I learned:** an AI judge saves time but can be wrong in the same way as the model it judges, so it needs a
  human check. When the AI later gave me example scores, I first wanted to use them. The AI pointed out that they
  were close to its own judge scores, so they would not be an independent check. Now I score first and compare
  after.

### 2026-12-08: Prompt v3 → v4 (LO3)
- **AI did:** analysed where v3 went wrong, proposed v4, and ran the evaluation again.
- **I decided:** to change only the instructions in v4 and keep the data the same, so the effect can be measured.
- **I checked:** the scores per question: v3 against v4.
- **I learned:** more data in the prompt made answers more relevant but also made the model invent more (105.3 kg
  instead of 90 kg). Each change must be measured, and a 3B model follows a few rules well, but not many at once.

### 2026-12-08: Exercise levels and consent (LO1)
- **AI did:** wrote `suggested_levels` and the consent update.
- **I decided:** no expert exercises from age 50, and existing users agree again when the privacy notice changes
  (v1.1).
- **I checked:** with tests: a user who agreed to an older notice has to agree again (`tests/test_api.py`), and a
  beginner gets no advanced lifts (`tests/test_progress.py`).
- **I learned:** consent belongs to one version of the notice; a change means asking again.

### 2026-12-09: Injury field (LO1, LO4)
- **AI did:** wrote the feature and its tests.
- **I decided:** to act on the teacher's suggestion from the demo, with the rule that the app never diagnoses and
  the injury is never sent to the AI.
- **I checked:** that injured areas are left out of suggestions and targets, and out of the coach context.
- **I learned:** a safety feature can be designed so that it protects users without the app giving medical advice.

### 2026-12-09: Learning model (LO3, LO6, LO5)
- **AI did:** explained step by step how a straight line and a Kalman filter work, and drafted the plan.
- **I decided:** to correct my claim that "the AI learns from every workout", and to build a model that really
  learns, with learning as a separate consent, off by default.
- **I checked:** the explanation by writing my own notes, so I can explain it without help.
- **I learned:** the difference between an app that recalculates with fixed rules and a model that learns from the
  user; and how a Kalman filter learns how much to trust each new workout. **[fill in: what I still find hard.]**

### 2026-12-09: OpenPowerlifting (LO2, LO1)
- **AI did:** downloaded the data and measured it with a read-only script.
- **I decided:** to use real data instead of only made-up users; I asked whether powerlifters fit normal gym users,
  which led to the section on what we do about the difference.
- **I checked:** the licence (public domain) and that the raw data stays out of git.
- **I learned:** measure data before using it. The plan assumed about 1% strength gain per week; real lifters gain
  about 0.24%. Public names are still personal data under the GDPR.

### 2026-12-09: Data quality assessment (LO2, LO6)
- **AI did:** drafted the assessment linked to ISO/IEC 5259-2.
- **I decided:** to link the data checks to a published standard, and asked for a second check of the ISO fit.
- **I checked:** the second check found two mistakes (a licence measure of 0.75 marked as meeting 1.00, and a
  misread term), which were fixed. I still have to check the whole draft myself.
- **I learned:** what a data quality model is (characteristics, measures, targets), and that a second review also
  finds mistakes in the AI's own work.

### 2026-12-09: Impact statement (LO1)
- **AI did:** checks facts and English only.
- **I decided:** to write it myself, because I learn by doing it.

### 2026-12-09: This record (LO5, LO6)
- **AI did:** drafted LO1 to LO6, this log and the reflection from my commit history and documents, following the
  official LO descriptions I gave.
- **I decided:** what goes in, and the structure: per learning outcome, following its official description.
- **I edited:** the text myself. I checked every fact against my project, rewrote parts in my own words and
  filled in the personal parts.
- **I learned:** **[fill in: what I changed after reading it, and why.]**

## Reflection

### Three moments that shaped Phase 3

**1. My first idea did not hold (November).**
*What happened:* Hans asked why I used AI for something a formula can calculate. My own data analysis gave the
same answer: the calorie data was probably synthetic, and the trained models failed on a second dataset.
*What I did:* I changed the main AI feature to a coach, and tested feasibility before building anything.
*Result:* 1 of 5 facts right from the raw log, 5 of 5 from facts calculated by the code. That test shaped the
whole design.
*What I learned:* a good model score means little if the data is not credible, and checking whether an idea can
work is cheaper than building it first.

**2. Better data made the coach make up more (December).**
*What happened:* prompt v3 gave the model the calculated targets. The answers became more correct and relevant,
but the model also started to combine numbers on its own, for example 105.3 kg instead of the 90 kg target.
*What I did:* in v4 I changed only the instructions and measured again on the same 28 questions.
*Result:* the made-up target and the prompt injection were gone, but the bike still got the rowing target.
*What I learned:* improving a language model is a trade-off that must be measured, not assumed. A 3B model
follows a few rules well, but not many at once.

**3. I said more than the app could do (demo, 2026-12-08).**
*What happened:* I said that "the AI learns from every workout". My teacher asked how, and the honest answer was
that it does not: the app recalculates with fixed rules and the language model is frozen.
*What I did:* I corrected the claim in my notes and the decision log, and planned a real learning model that is
trained and tested on real data.
*What I learned:* words about AI carry responsibility. I now mark clearly what is built and tested and what is
planned.

### Looking back at my Sprint 2 goals

| Goal for Phase 3 (from Sprint 2) | What happened |
|---|---|
| Set expectations before running experiments | Done: every coach question has a known answer, and the feasibility test was measured |
| Explain the evaluation metrics in my own words | **[fill in: yes or partly, with one example]** |
| Separate what is built and tested from what is planned | Went wrong once at the demo; corrected, and the documents now mark planned parts |
| Use AI as a learning tool and understand its output | AI-use log kept; seven cases where AI output was wrong were found by checking |

### Working with AI

The AI assistant made me fast: in a few days the app, the tests and the evaluation were there. That also means I
must understand every part I hand in, and be able to explain it without help. The mistakes in AI output were all
found the same way: by checking against real data or answers I knew in advance. **[fill in: what I find hardest
to explain myself, and how I will practise it.]**

### Next phase

Clean the OpenPowerlifting data, build and test the learning model, finish the agreement check and the impact
statement, and let one or two people test the app. Personally, I want to spread the work over the weeks instead
of a few intense days. **[fill in: how, for example fixed hours per week.]**

## What I learned about using AI

- Every claim needs a test: a known answer, real data, or my own check.
- An AI judge needs a human check, and an AI example can steer my own judgement, so I score first and compare
  after.
- Asking for a second review finds mistakes in the first draft, also in the AI's own work.
- The AI proposes; I decide, and I stay responsible for what I hand in.

## References

Anthropic. (2026). *Claude* [Large language model], used through Claude Code. https://www.anthropic.com/claude
**[fill in: the model version, as in my group report.]**

Meta. (2024). *Llama 3.2 3B* [Large language model], run locally through Ollama. https://www.llama.com
