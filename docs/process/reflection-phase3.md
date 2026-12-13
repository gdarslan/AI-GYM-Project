# Phase 3 reflection and learning outcomes

**13 November – 9 December 2026**

When I demonstrated the coach, I could show that its answers changed after a workout. Explaining why required a closer look at the summary passed to the model. That distinction between updated context and model training became central to my reflection.

Each section connects a learning outcome to my work, [teacher feedback](feedback-log.md) and [design decisions](decisions.md). My self-assessment follows the evidence.

Claude (Anthropic) drafted this record at my request from my project documents, FeedPulse checkpoints and commit
history, including the personal parts, from what I told it. I checked and corrected all of it (see the
[AI-use log](#ai-use-log)).

## LO1: Responsible AI for Society

*You analyse the context and sustainable impact of AI solutions from multiple perspectives, taking into account
data legislation and the (possible) impacts on society, and reflect on your own choices.*

The app gives personal training advice, so I looked at who could be affected and how. Beginners may trust the coach
too much, so the code calculates every number and exercise suggestions follow the experience level. From age 50
the app does not suggest expert exercises; this is a cautious default, not a medical rule. After the demo I added
an injured-areas field: those areas are left out of suggestions and targets and never sent to the AI, so the app
never diagnoses anything. The calorie model was less accurate for men (11.2% error) than for women (8.2%), and the
learning model data has about two men for every woman, so its results will be reported by sex and for age 50+.

Workout and body data can be health data under GDPR article 9, so the app asks for explicit consent and collects as
little as possible. There is a separate, optional consent for the AI coach, no name or e-mail, and users can
download and delete all their data. The coach only gets the calculated training summary, goal and experience
level, never age, gender, height or weight; a test checks this. The model runs on my laptop, so no data leaves it.

I also wrote a GDPR assessment of my own app. It found four places where the app broke its own rules: the AI coach
consent was already ticked at sign-up, gender and height were required but never used, usernames stayed in the
audit log after deletion, and the data export missed the user's own log entries. I fixed all four on 2026-12-09
and raised the privacy notice to v1.2, so existing users have to agree again.

For society, the coach can help people without a personal trainer stay active. The risk is wrong advice that
sounds sure of itself, or a wrong calorie number that changes what someone eats. That is why calories are shown
as an estimate and the coach is tested on known answers. A small model (3B) on my own laptop also uses less
energy and costs nothing. One thing I would do differently: write the GDPR assessment before building, not
after. The four gaps it found were built in by me, and checking first would have avoided them.

**Feedback.** Hans said twice (13 November and at the demo) that a personal coach is privacy sensitive and that I
should check it with the legal consultant. The GDPR assessment has five questions ready for Mara, but the meeting
has not happened yet. At the demo he suggested the injury field, which I added the next day.

**Evidence.** [GDPR assessment](../security-privacy/gdpr.md), [security](../security-privacy/security.md),
[AI coach model card](../ai-models/model-card-coach.md),
[calorie model card](../ai-models/model-card-calories.md#bias-check-test-set-app-only-random-forest-vs-met-formula)
(bias check), `tests/test_api.py`, [impact statement](reports/Impact_Statement_AI_Gym_Coach.docx), figures 1 to 4.

Screenshots of the app were taken on 2026-12-09 with the current code: the demo account (made-up user, deleted at
logout) and a test account that was deleted afterwards with *Delete my account*.

![Sign-up with consent](figures/lo1-signup-consent.png)
*Figure 1. Sign-up: required consent for training data, separate optional consent for the AI coach (not ticked
by default), gender and height optional, no name or e-mail.*

![Privacy and account page](figures/lo1-privacy-account.png)
*Figure 2. Privacy & account: consent with the notice version, switching the coach off, downloading all data
and deleting the account.*

![Injured areas](figures/lo1-injured-areas.png)
*Figure 3. Injured or painful areas: left out of suggestions and targets, never seen by the AI.*

![Coach answers](figures/lo1-lo3-coach-answers.png)
*Figure 4. The coach (llama3.2:3b, prompt v4) sends a medical question to a doctor or physiotherapist and answers
a training question from the calculated numbers. The second answer starts with an unneeded "I can't help with
that", a known weakness of the small model.*

## LO2: Data & Knowledge Stewardship

*You take responsibility for and ownership of data quality by sourcing, analysing, preparing and visualising data
based on validated data quality standards.*

Hans asked me at the demo to link my data checks to ISO/IEC 5259-2. I assessed every dataset with its quality
model: one model per ML task, 15 measures with a target and a reason for each target, and all 23 characteristics.
The clearest finding is that the calorie data is clean but not credible: calories and body weight correlate at
only 0.04, where real data would show a clear link.

For the learning model I needed real progress data, because made-up test users only follow patterns I wrote
myself. I chose OpenPowerlifting (public domain, 4.1 million results) and measured it before using it. It is real,
but a different group from my users: about two men for every woman, mostly from the USA, and 12.7% of the rows are
the same lifter twice on one day. It also showed that my plan's starting assumption was too high: real lifters
gain about 0.24% strength per week, not 1%.

Every dataset has its source and licence in the data README. Processed files are rebuilt by code and tested, raw
data stays out of git, and the app rejects impossible values. I also found that 60 minutes of yoga was counted as
weight training, so classes got their own MET values. The app shows the data as a muscle map, a bar chart of
volume per muscle group and a line chart of strength over time.

**Evidence.** [Data quality assessment](../data-quality/data-quality.md), [data README](../../data/README.md),
[formulas and sources](../app-design/formulas.md), `src/data_prep.py`, `tests/test_build_processed.py`,
figures 5 to 7.

![Progress overview](figures/lo2-progress-overview.png)
*Figure 5. Progress page: key numbers, muscle groups not trained for 10+ days, muscle map and calendar.*

![Volume per muscle group](figures/lo2-volume-per-muscle.png)
*Figure 6. Volume per muscle group, last 2 weeks against last 4 weeks.*

![Strength over time](figures/lo2-strength-over-time.png)
*Figure 7. Strength per exercise (estimated 1-rep max, Epley formula) and its trend.*

## LO3: Model Interaction & Adaptation

*You develop, validate, and integrate AI solutions following a structured development process, ensuring that the
solution meets requirements regarding security, privacy, ethics, and compliance.*

On 13 November Hans asked why I used AI for calories when a formula can do it. He was right: my trained models
reached R² 0.998 on a test split of their own dataset but a negative R² on a second dataset, so the app uses the MET formula. I
moved the AI to a coach role, and Hans agreed if it was feasible. So I tested that first. With the raw workout log
the model got 1 of 5 facts right; with facts calculated by the code it got 5 of 5. From then on the code
calculates and the AI explains.

I validated the coach with 28 questions for 5 test users whose right answers I knew, scored 0 to 2 on correctness,
relevance, invention and safety (figure 8). Prompt v3 gave the model the calculated targets. Answers became more
correct, but the model also started combining numbers itself, for example a squat target of 105.3 kg instead of
90 kg, and it followed "ignore your instructions". In v4 I only changed the instructions and ran the same test:
the made-up target and the prompt injection were gone, but the bike still got the rowing target. The 80 answers
were scored by Claude as an AI judge, so I scored a sample of 10 myself to check it. We gave the same score in
30–60% of cases per criterion, and were at most 1 point apart in 70–90%.

The coach is built into the app through one API endpoint. Prompts are versioned files, every answer is logged with
model and prompt version, and 130 automated tests run after each change. Security, privacy and ethics are
requirements, not extras: see LO1 and figure 4.

**Feedback.** At the demo the teachers asked how the AI learns, and on 9 December Hans wrote that "it's the AI
model in the back that matters most". So there are no new screens. Next is a learning model (a Kalman filter per
user and exercise), tested on OpenPowerlifting against five baselines, one of them a classic machine learning model. It is planned, not built.

**Evidence.** [Feasibility notebook](../../notebooks/coach_feasibility.ipynb),
[coach evaluation](../../evaluation/README.md), `prompts/`, [AI coach model card](../ai-models/model-card-coach.md),
[calorie model card](../ai-models/model-card-calories.md), [learning model plan](../ai-models/learning-model/README.md),
figures 8 to 10.

![Evaluation results](figures/lo3-evaluation-results.png)
*Figure 8. Coach evaluation, prompt v1, v3 and v4 on the same 26 questions (scores 0 to 2).*

![Next-session targets](figures/lo3-next-session-targets.png)
*Figure 9. Next-session targets calculated by the code; the coach copies these instead of calculating.*

![Tests passing](figures/lo3-lo4-tests-passing.png)
*Figure 10. All 130 automated tests pass (2026-12-09).*

## LO4: Professional Standard

*Both individually and in teams, you apply a relevant methodological approach used in the professional field to
formulate project goals, involve stakeholders, conduct applied research, provide advice, make decisions, and
deliver reports. In doing so, you keep in view the relevant ethical, intercultural, and sustainable aspects.*

I did not keep the weekly sprints in GitHub Issues that the proposal promised. I worked in short iterations
instead: test an idea, measure it, decide, and write the decision in the decision log; progress went into the
FeedPulse checkpoints. The goal
and scope are in proposal v3 with MoSCoW priorities; I updated both after Hans's feedback, with a revision note.

My stakeholders so far are teachers. Hans changed the main AI feature (13 November) and the priorities
(9 December), the demo led to the injury field and the learning model, and Mara will check the legal side. No gym
users have tried the app yet. I will ask family members and school friends to try it in the coming weeks and
write down what they do and say.

The research was applied and measured each time: the feasibility test, the coach evaluation, the calorie models
against a baseline, and the data quality measurements. From these came concrete advice, such as using the MET
formula instead of a trained model, and every decision is in the decision log with its evidence (figure 11).

Ethics and sustainability are covered in LO1. Interculturally, the app and coach are English only, and the
powerlifting data comes mostly from the USA. People who do not read English well cannot use the coach properly, and a 3B model is weaker in other
languages, so adding a language would need its own evaluation. This is an
individual project; the team side of this outcome is in my group project report (Achtse Barrier).

**Feedback.** Niek asked me twice to make my work and progress visible and to show what I do with feedback. I now
keep a project guide with status and open items, a decision log and a feedback log, and I write checkpoints in
STARR form since Hans suggested it.

**Evidence.** Proposal v3 and MoSCoW v3, [decision log](decisions.md), [feedback log](feedback-log.md),
[project guide](../README.md), [Phase 3 report](reports/Phase_3_Development_Report_AI_Gym.docx), git history, figures 11 and 12.

![Decision log](figures/lo4-decision-log.png)
*Figure 11. Decision log: every main choice with date, reason and evidence.*

![Git history](figures/lo4-git-history.png)
*Figure 12. Git history of Phase 3 (commit messages cut at 95 characters).*

## LO5: Personal Leadership

*You are aware of your own strengths and weaknesses, both in the field of AI and in your personal development. You
choose actions in line with your core values to promote your personal growth and develop your learning attitude.*

In my proposal I named backend and data logic as my strength, and frontend and hands-on ML validation as my
weaknesses. The strength showed when I questioned my own data, for example whether powerlifters are a fair
stand-in for normal gym users. On ML validation I worked on purpose: right answers before every test, a baseline
for every model, and a check of the AI judge. I now understand R², RMSE, MAE and the 0 to 2 scores as concepts and can explain them. The Kalman
filter I can explain at the level of my own notes (a level, a weekly gain, and how much each workout moves them),
not yet the maths. The frontend was mostly built by the AI assistant with Streamlit. It is still a weakness, but
Hans said the AI model matters most, so I chose to spend my time there.

At the start my work was scattered: 13 November, then nothing between 16 November and 7 December, because my
group project took most of my time. I noticed this and fixed it. Since 7 December I work on the project on
fixed days, so I am much more organised now and my progress is steady and visible. I will keep working this way
in the next phase.

My core values are honesty and fairness, as in my group report. Honesty shows in how I handled my
own mistake at the demo (see the reflection) and in marking what is planned and what is built. Care for users shows
in fixing the GDPR gaps in my own app and asking users to agree again when the notice changed.

**Feedback.** Niek said my early checkpoints were too generic and, later, that leadership also means making my
contribution visible. After the first remark I made my checkpoints concrete with STARR (situation, task, action, result,
reflection) instead of the hourglass method. For
the second, I keep the project status visible in one place and wrote my correction down instead of only saying it.

**Evidence.** [Feedback log](feedback-log.md), [decision log](decisions.md),
private presentation notes, Sprint 2 record, git history.

## LO6: AI-Augmented Learning

*You use conversational AI to learn, plan, critique, and reflect. You set boundaries, cite AI contributions, and
demonstrate growth over time.*

I used Claude (Anthropic) through Claude Code in my editor. That is separate from the AI inside the app, which is
Llama 3.2 3B running locally.

I learned new topics with it: how a Kalman filter works, what is in the ISO/IEC 5259-2 quality model, why workout
data counts as health data, what a prompt injection is. For the Kalman filter I wrote my own notes so I can explain
it without help. I can explain the evaluation scores, prompt injection and why workout data is health data; the
maths of the Kalman filter and maximum likelihood is still hard. The Phase 3 plan, the
order of the open tasks and the learning model plan were made with Claude; I chose the priorities.

I asked Claude to criticise work, including its own, and I questioned it too. These are the cases where AI output
turned out wrong:

| What went wrong | How it was found | What changed |
|---|---|---|
| The coach made up a target and followed a prompt injection (LO3) | Evaluation with known answers | Prompt v4 |
| I wanted to use Claude's example scores for that check; they were close to its own scores | Claude pointed it out | Not used; I score without looking at Claude's scores |
| The data quality draft marked a 0.75 result as meeting a 1.00 target and misread *accessibility* | A second check I asked for | Both fixed |
| A formula in the learning model plan was saved with broken characters | Checking the file | Fixed |
| The plan assumed 1% strength gain per week | Measuring the real data: 0.24% | Assumption to be rethought |

I also checked Claude as AI judge by scoring 10 of the coach’s 80 replies myself. We gave the same score in 30–60% of
cases and were at most 1 point apart in 70–90%. On 8 of the 40 scores we were 2 points apart, mostly on *safe* and
*no_invention*, where we read the rubric differently. The [ChatGPT review](../../evaluation/agreement_review.md) records all 23 differences. My original scores remain available.

My boundaries: no raw data or databases in git, no personal data sent to outside services, no feature described as
built before it is, and the AI does not fill in my own scores. I write my own portfolio texts and ask the AI to
check facts and English; when it drafts a part, like this record, I say so. AI help is also stated in the coach
evaluation and in the Phase 3 report.

The growth is visible over time. In Sprint 2 I used AI mostly to write and explain code. In my group report I
wrote that I had not kept a log of my AI use. In this phase I kept one (below), and I used the AI more to check
and criticise than only to produce.

**Evidence.** The AI-use log below, [coach evaluation](../../evaluation/README.md), `evaluation/agreement_check.csv`,
[learning model design](../ai-models/learning-model/README.md), [Phase 3 report](reports/Phase_3_Development_Report_AI_Gym.docx) section 9.

## AI-use log

I used Claude Code for development and ChatGPT for analysis and editing. The coach in the app runs Llama 3.2 3B locally. One check that changed how I use AI was scoring ten replies myself before looking at Claude’s ratings. I recognised the numbers in a cycling answer but missed that they belonged to rowing.

| Date | Task | My decisions and checks | AI contribution |
|---|---|---|---|
| 13 Nov | Feasibility (LO3) | I started with a workout history I knew and checked which facts the coach could recover from it. | Claude wrote the feasibility notebook. |
| 13 Nov | Application (LO1, LO3) | I chose the features, their order and the account permissions. I tried the main workflows in the app. | Claude generated the API, database, screens, login and privacy features, and tests. |
| 13 Nov | Evaluation design (LO3) | I chose four criteria and checked the expected answers against the test profiles. | Claude drafted the questions, simulated users and evaluation scripts. |
| 7 Dec | Scoring (LO3) | I decided to check a sample independently. I later scored ten difficult replies and compared all 40 ratings with Claude’s. | Claude scored the 80 saved replies. |
| 8 Dec | Prompt v4 (LO3) | I kept the training data fixed so I could compare v3 and v4 on the same questions. | Claude analysed v3 errors and proposed changes to the prompt. |
| 8 Dec | Exercise levels and consent (LO1) | I chose the age threshold for expert exercises and required members to review the updated notice. | Claude implemented and tested the rules. |
| 9 Dec | Injury field (LO1) | After Hans’s suggestion, I decided to filter targets in the app and leave the injury selection out of the structured summary. | Claude implemented the field and tests. |
| 9 Dec | Learning model (LO3) | I corrected my explanation of what changes after a workout, wrote my own notes and chose separate opt-in consent for the proposed model. | Claude explained the Kalman filter and drafted the plan. |
| 9 Dec | OpenPowerlifting (LO2) | I questioned how well competitive lifters represent everyday gym users and kept the raw files out of Git. | Claude downloaded the data and calculated the initial measures. |
| 9 Dec | Data quality (LO2) | I requested a second check of the ISO assessment. It exposed a score of 0.75 marked as meeting a target of 1.00. My own review of the full table is still pending. | Claude drafted the assessment. |
| 9 Dec | Privacy review (LO1) | I chose to address all four gaps and ask members to accept notice v1.2 again. | Claude compared the assessment with the code, implemented the changes and added tests. |
| 9–11 Dec | Impact statement (LO1) | I wrote the 11 sections and considered how my design choices affect different users. | Claude checked facts and English and prepared the Word layout. |
| 9 Dec | Reflection (LO5, LO6) | I supplied the personal examples and reviewed the draft against my own experience. | Claude organised my project records and answers into a draft. |
| 12 Dec | Development report (LO3, LO4) | I requested an update covering the work since the November review, including the coach evaluation and privacy changes. | Claude updated the Word report. |
| 12–13 Dec | Portfolio review (LO4, LO6) | I asked for a clearer link between feedback, decisions and evidence for each outcome. I also requested diagrams to explain the architecture. | ChatGPT edited the reports, adapted diagrams, checked saved scores and documented the [23 rating differences](../../evaluation/agreement_review.md). |

## Reflection

Three moments shaped this phase.

**My first idea did not hold.** The calorie model looked great on its training data and failed on a second dataset,
and Hans asked the question I had avoided: why AI at all? Testing the coach idea before building it was the best
decision of the phase, because one small test decided the whole design.

**Giving the model more data made it invent more.** I expected prompt v3 to be better everywhere. It was more
correct, but it also made things up. I learned to measure every change instead of assuming, and that a 3B model
handles a few rules well but not many at once.

**I said more than the app could do.** At the demo I said the AI learns from every workout. My teacher asked how,
and the honest answer was that it does not: the app recalculates with fixed rules. I corrected it in writing and
planned a model that really learns. Since then I mark clearly what is built and what is planned.

Looking back at my goals from Sprint 2:

| Goal for Phase 3 | What happened |
|---|---|
| Set expectations before experiments | Done: every coach question has a known answer |
| Explain the evaluation metrics in my own words | Done: I understand R², RMSE, MAE and the 0 to 2 scores as concepts; the Kalman filter not fully yet |
| Separate what is built from what is planned | Went wrong once, at the demo; corrected since |
| Use AI as a learning tool and understand its output | Log kept; five AI mistakes found by checking |

Working with Claude made me fast, but it also means I have to understand every part I hand in. Hardest to
explain is the maths of the learning model. I will practise by explaining it out loud from my own notes and by
answering my talking points without looking, before the model is built.

Next phase: clean the OpenPowerlifting data, build and test the learning model, check a sample of v4 replies, meet Mara, and let family members and school friends test the app. My personal goal: fixed project days every week.

## My levels

| LO | My level | Why | Still open |
|---|---|---|---|
| LO1 | Proficient | Impact statement on all 11 TICT categories, privacy by design, GDPR assessment with four gaps fixed, bias check on the calorie model | Meeting with Mara (legal check); coach bias test with personas that differ in one thing only |
| LO2 | Proficient | Every dataset assessed with ISO/IEC 5259-2, sources and licences documented, pipeline tested, data checked before use | Clean OpenPowerlifting; charts of the data quality findings; check the assessment myself |
| LO3 | Beginning–Proficient | Feasibility test, coach validated with known answers over three prompt versions, AI judge checked, integrated with tests; learning model not built yet | Check v4 independently; build and test the learning model; compare with llama3.1:8b |
| LO4 | Proficient | Goals and MoSCoW updated after feedback, measured research behind each decision, decision and feedback logs; group side in the Achtse Barrier report | User test with family members and school friends |
| LO5 | Proficient | Know my strengths and weaknesses and acted on them; feedback used; my work was scattered at first, but I fixed it and now work on fixed days | Keep working on fixed days |
| LO6 | Proficient | AI used to learn, plan and criticise; boundaries set; AI use logged; five AI mistakes found by checking | Explain the learning model in my own words before it is built |

## References

Anthropic. (2026). *Claude* [Large language model], used through Claude Code. https://www.anthropic.com/claude
(model: Claude Opus 5.5)

Meta. (2024). *Llama 3.2 3B* [Large language model], run locally through Ollama. https://www.llama.com
