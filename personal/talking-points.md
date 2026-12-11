# What to tell the teacher

Talking points for the next meeting, as of 2026-12-09. Short sentences to say out loud, then the questions the
teacher is likely to ask, with answers. Everything here is true for the code as it is now; the learning model is a
plan, not built yet.

## 1. A correction first

"Last time I said the AI learns from every workout. That was not accurate. The app recalculates the numbers every
time I log a workout, but nothing learned anything: the calculations are fixed formulas, and the language model is
a pre-trained model that only explains the numbers it gets. Your questions made me look at this properly, and that
is why I am now adding a model that really learns."

## 2. What I changed since the demo

| Change | Why | Evidence |
|---|---|---|
| Prompt v4 for the AI coach | Fewer made-up numbers, refuses "ignore your instructions" | Correct score 1.00 (v1) → 1.27 (v3) → 1.38 (v4) on the same 26 questions; the prompt injection now fails |
| Answers fit the experience level | A beginner needs simpler words | Works for beginners, not yet for advanced users (measured: questions LV1, LV2) |
| Exercise suggestions by level | Beginners should not get technical lifts | Beginner: only easy; intermediate: easy and medium; advanced: all |
| No expert exercises from age 50 | Be careful with older users | Only left out of the suggestions; the search still finds them |
| **Injured areas (your suggestion)** | Don't suggest exercises for an injured shoulder or knee | Left out of suggestions, targets and coach advice; the AI never sees the injury |
| Privacy notice v1.1 | The notice changed, so users must agree again | Existing users see the new notice and agree or delete their data |
| 9 bug fixes after a code review | For example: a crashing language model now gives a fallback answer | 127 automated tests pass |

## 3. The plan: a model that really learns

"I am adding a small machine-learning model that learns, from each user's own workouts, how fast that user gets
stronger on each exercise. It predicts the 1-rep max four weeks ahead, with a range, and it gets more precise with
every workout. The language model does not learn; it only explains these learned numbers."

- **Two AI parts:** the learning model is a Kalman filter that I write in Python with NumPy; it learns from each
  user's workouts. The coach is Llama 3.2 3B (by Meta), run locally with Ollama; it is pre-trained and does not
  learn.
- **Method:** a Bayesian trend model solved with a Kalman filter. It keeps two numbers per exercise, the current
  level and the weekly gain, and updates them after every workout. The gain can change over time, so it notices a
  plateau.
- **Why not train the language model?** Not possible on my laptop, and one user's data can never be removed from
  it again, which conflicts with the GDPR right to erasure.
- **Why not one model for all users?** It would mix people's health data, and I don't have many users. The shared
  settings are trained on public OpenPowerlifting data, never on other app users.
- **My design changed:** I first planned a straight line. Then I realised strength gains slow down, so a straight
  line misses plateaus. The straight line is now one of the baselines the Kalman filter has to beat.
- **GDPR:** a separate consent, off by default. Each model uses only that user's data, and switching it off or
  deleting the account removes it.
- **Trained on real data:** how fast progress may change is learned by maximum likelihood on real strength
  histories from OpenPowerlifting (public competition results). Two other settings (how noisy a gym session is,
  the starting guess per level) are assumptions, because competition data cannot show them; the test checks them.
- **Proof that it learns:** a learning curve on real lifters it was never trained on, and on my own training. Its prediction error should drop
  as it sees more sessions and end below five baselines, including a classic ML model. I also check that its 80% range really
  contains the result about 80% of the time.

Details: [the learning model, explained](learning-model-explained.md) and the [plan with the C4 diagram](../docs/ai-models/learning-model/README.md).

## 4. Per learning outcome, in one sentence

- **LO1 (responsible AI):** "I am writing an impact statement with the TICT categories. Examples are the 50+ rule
  (safety versus treating people differently by age) and the injury field, which does not diagnose and keeps the
  injury away from the AI."
- **LO2 (data quality):** "I assessed all my datasets with the ISO/IEC 5259-2 data quality model: a model per ML task, 15
  measures with targets, and a first check of the OpenPowerlifting data. It showed, for example, that the calorie
  data is clean but not credible, and that 12.7% of the powerlifting rows are the same lifter twice on one day."
- **LO3 (develop and validate AI):** "I measure the coach with 26 questions and a scoring rubric, and improved it
  from prompt v1 to v4. The learning model is online, Bayesian machine learning for time-series forecasting: a
  Kalman filter that learns per user. I validate it with a walk-forward test: a learning curve against four
  baselines and the coverage of its ranges." The AI terms are in
  [learning-model-explained.md](learning-model-explained.md).

## 5. Questions the teacher may ask

**"So does the AI learn now?"**
Not yet. The coach is a fixed language model. The learning model is planned, not built yet.

**"How do you know your evaluation scores are right?"**
The answers were scored with an AI judge using my rubric, and I scored a sample of 10 myself to see how often we
agree: the same score in 30–60% of cases, at most 1 point apart in 70–90%.

**"Is the injury feature a medical device?"**
It does not diagnose or advise treatment. The user marks an area, and the app only stops suggesting exercises for
it and tells them to see a doctor or physiotherapist. I want to check this with Mara.

**"Why OpenPowerlifting and not your own made-up users?"**
Made-up users follow the patterns I wrote myself, so a good score on them proves little; that was the problem with
the synthetic calorie data. OpenPowerlifting has real lifters' progress over years, so it shows whether the method
works on real progress. It does not show how well the app works: competitions are months apart, give a real 1RM
and are mostly done by experienced lifters. That part I check on my own training, which is one person, so a first
check and not proof.

**"But your users are not powerlifters?"**
Right, so I only take the general shape of progress from them (how fast gains slow down). Each user's own level and
weekly gain are learned from their own workouts. I also report the results for early-career lifters, for women and
men and for under and over 50 separately, and if the learned setting is not better than a simple default on
app-like data, the app uses the default.

**"Why a Kalman filter and not a neural network?"**
One user has maybe 20 sessions per exercise, which is far too little for a neural network. The Kalman filter
learns from very little data, gives a range, and can be explained with two numbers.

## 6. Questions to ask the teacher

- Is the TICT format right for the impact statement, and when is it due?
- Can I get access to ISO/IEC 5259-2 through the school? (It is a paid standard.)
