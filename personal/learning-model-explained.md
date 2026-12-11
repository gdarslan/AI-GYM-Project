# The learning model, explained

How the planned learning model works, in plain words with small examples, so I can explain it without notes.
The technical plan is in [docs/ai-models/learning-model/README.md](../docs/ai-models/learning-model/README.md).

## Two different AI parts

The app will have two AI parts. Only one of them learns.

| | Learning model (new) | AI coach (already built) |
|---|---|---|
| **What it is** | A Kalman filter: a small statistical model, a Bayesian time-series model | A large language model: **Llama 3.2, 3 billion parameters** (made by Meta) |
| **Where it comes from** | Written by us in Python with NumPy (`src/learning.py`); no downloaded model | Downloaded once, runs through **Ollama** on the laptop |
| **Learns?** | **Yes**: from each user's own workouts, updated after every workout | **No**: pre-trained and frozen; we only change its instructions (the prompt) |
| **What it does** | Learns the current level and weekly gain per exercise; predicts the 1RM in 4 weeks with a range | Explains the numbers in plain words and answers questions |
| **Size** | Two numbers per exercise (plus their uncertainty) | About 2 GB |
| **Needs a GPU?** | No, milliseconds on any computer | Uses the laptop's GPU to answer quickly |

So "which model does it learn with?" has a short answer: **with the Kalman filter itself**. There is no other model
behind it; the filter's two numbers per exercise *are* what it has learned. The language model never learns: it
gets the learned numbers and puts them into words.

## What kind of machine learning is it? (the AI terms)

| Term | The learning model (Kalman filter) | The AI coach (Llama 3.2 3B) |
|---|---|---|
| **Field** | Classic statistical machine learning | Deep learning, generative AI |
| **Model family** | State-space model (a *local linear trend* model); the Kalman filter is the algorithm that updates it | Transformer neural network (a large language model) |
| **Task** | Time-series forecasting (a regression: it predicts a number, the 1RM in 4 weeks) | Text generation |
| **Learning paradigm** | Supervised, in the time-series sense: each new workout's real 1RM is the "answer" it checks its prediction against and learns from | Pre-trained by Meta, self-supervised (predicting the next word in huge amounts of text), then tuned to follow instructions |
| **How it learns** | **Online** (incremental): updated after every single workout, no separate training run | Not at all in our app: the weights are frozen |
| **Bayesian?** | Yes: starts from a prior (a guess by experience level) and updates it with data; gives an uncertainty range | No |
| **Personalised?** | Yes: one model per user and exercise, learning only from that user's data | No: the same model for everyone; personal only through the data in its prompt |
| **How we train it** | One shared setting, how fast progress may change (*Q*), is learned by maximum likelihood on real lifters' histories (OpenPowerlifting). The other two (how noisy a gym session is, the starting guess) are assumptions I check | Prompt engineering: we change its instructions (prompt v1 → v4) and give it the calculated numbers |
| **How we validate it** | Walk-forward test on real lifters it was never trained on, plus my own training: learning curve against 5 baselines (one is a classic ML model), coverage of the 80% range | 26 test questions scored with a rubric (correct, relevant, no invention, safe) |

**Is it really machine learning, or just a formula?** It is machine learning, in two ways:

1. **Trained once:** how fast progress may change over time (*Q*) is not chosen by me but learned from real data
   (maximum likelihood on thousands of lifters' histories): the value that makes the real histories most probable
   wins.
2. **Learns online, per user:** its two numbers per exercise (level and weekly gain, technically the model's
   *state*) are estimated from that user's workouts and change with every new one.

Its predictions get better with more data, which the learning curve shows. A fixed formula, like the Epley 1RM or
the "+2.5 kg a week" rule, never changes, whatever the user does.

**Training, validation, test, in this model:**

- **Training:** *Q*, the same for everyone, is learned on about 70% of the OpenPowerlifting lifters. The other two
  shared settings cannot be learned there (competitions measure a real 1RM, and there is no experience level), so
  they are assumptions that the test checks.
- **Online learning:** per user, live: every workout updates that user's level and gain.
- **Test:** the walk-forward evaluation on the other 30% of the lifters (people it has never seen): does the
  method work on real progress? Then my own logged training: does it work on app data? (One person, so a first
  check, not proof.)

## The question it answers

"How fast am I getting stronger on this exercise, and where will I be in four weeks?"

## Step 1: one number per workout

A set of 80 kg × 8 reps does not tell me my maximum directly. The Epley formula estimates the heaviest weight I
could lift once (the 1-rep max, 1RM):

> 80 × (1 + 8 / 30) ≈ **101 kg**

So every workout gives one number per exercise: the best estimated 1RM of that session. The model learns from
this row of numbers over time.

## Step 2: my first idea, a straight line (linear progression)

"Linear progression" means the same gain every week: +2 kg, +2 kg, +2 kg… Beginners often progress like that, so
the first idea was to draw the best straight line through my sessions and extend it four weeks.

**Where it goes wrong.** Say my bench press went like this:

| Week | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Estimated 1RM (kg) | 90 | 92 | 94 | 96 | 98 | 100 | 100 | 100 | 100 | 100 |

First +2 kg a week, then five weeks stuck at 100 kg (a plateau). The best straight line through all ten weeks
still says **+1.15 kg a week**, and predicts about **107 kg** in four weeks. That is wrong: I have been stuck for
five weeks. The straight line keeps believing the old fast weeks. It also contradicts the app, whose progress page
correctly says "stalled".

Real strength gains slow down: fast at the start, slower later, with plateaus and lighter weeks in between. A
straight line cannot follow that.

## Step 3: the better idea, a Kalman filter

A Kalman filter works like a GPS in a car. The GPS knows where you were and how fast you were going, guesses
where you are now, then corrects that guess with the new satellite signal. The model does the same with strength.

It keeps **two numbers** per exercise:

- **level:** how strong I am now (kg)
- **gain:** how much stronger I get per week (kg per week)

After every workout it does two things:

1. **Predict:** "Last time you were at 100 kg and gaining 1 kg a week. It has been a week, so I expect 101 kg."
2. **Correct:** "You actually did 100 kg. So you are a bit weaker than I thought, and probably gaining less." It
   moves both numbers towards what really happened.

**How far it moves** depends on how sure it is (the "Kalman gain"; not the same thing as the weekly gain):

- **Early on** (few workouts) it is unsure, so one workout moves its numbers a lot.
- **Later** (many workouts) it is surer, so one bad day hardly changes anything. One great day does not either.
- **After a long break** it becomes unsure again, so it listens more to the next workout.

In the bench press example, after a few weeks at 100 kg the gain drops towards 0 kg a week, and the prediction
becomes about 100 kg: it has noticed the plateau. That is the learning: it changes its own numbers based on what
I actually do.

## Step 4: where it starts (the prior)

With zero workouts there is nothing to learn from yet, so it starts with a sensible guess based on my experience
level: a beginner gains about 1% a week, intermediate 0.5%, advanced 0.25%. (These are my assumptions; I still need
a source or data for them.) Every workout pulls the guess towards my own real numbers. After enough workouts, my
data counts much more than the starting guess. Starting from a guess and updating it with data is what makes it
*Bayesian*.

## Step 5: a range, not just one number

The model also knows how unsure it is, so it gives a range: "**about 104 kg, probably between 101 and 107**". With
more workouts the range gets narrower. After a long break it gets wider. That is more honest than one exact
number.

**How the 80% range is made:**

1. The model looks four weeks ahead: level + 4 × gain gives the expected 1RM, for example 104 kg.
2. It also adds up how unsure it is: unsure about my level and gain now, more unsure the further ahead it looks,
   plus how much one workout can differ from the next (a good or bad day). Together that gives a spread, the
   *standard deviation*, for example 2.3 kg.
3. With a normal (bell-shaped) distribution, 80% of outcomes fall within 1.28 standard deviations of the middle:
   104 ± 1.28 × 2.3 ≈ 104 ± 3, so **101 to 107 kg**.

**Why 80% and not 95%?** A 95% range would be about 104 ± 4.5 kg here, and with less data much wider, so it tells a
user little. 80% is a common choice for forecasts shown to people. And I don't just trust the 80%: I measure it
(Step 6).

## Step 6: how I prove it learns

I replay strength histories one session at a time, and after each one the model predicts the next result. Two
kinds of histories:

- **Real lifters** from OpenPowerlifting (public competition results) that the model was not trained on. This
  shows whether the method works on real progress. It does not show how it works in the app: competitions are
  months apart and give a real 1RM.
- **My own training** logged in the app, with weekly sessions and estimated 1RMs, predicting four weeks ahead.

Then I check:

- **Learning curve:** does the error get smaller as it sees more workouts? And is it smaller than four simple
  methods that do not learn: "no change", "+2.5 kg a week for everyone", "the starting guess only", and my first
  idea, the straight line?
- **Honest ranges:** when it says "80% sure it's between 101 and 107", is the real value inside that range about
  80% of the time?

## Why not something else

- **Train the language model on my data?** Impossible on a laptop, and my data could never be taken out again
  (GDPR right to be forgotten).
- **A neural network?** One person has maybe 20 sessions of an exercise: far too little.
- **One model for all users together?** It would mix people's health data, and the app has few users. (The shared
  settings are trained on public OpenPowerlifting data, never on other app users; my level and gain come only from
  my own workouts.)

## The one-minute version

Until the model is built, say "I will use" instead of "I use".

"Every workout gives an estimated 1-rep max. I first planned a straight line through those numbers, but strength
gains slow down, so a straight line keeps predicting progress during a plateau. Instead I use a Kalman filter: it
keeps two numbers per exercise, my current level and my weekly gain, and after every workout it predicts, compares
with what I really lifted, and corrects itself. It starts from a guess based on my experience level and trusts my
own data more with every workout. How fast progress may change is learned from real lifters' histories
(OpenPowerlifting). It predicts four weeks ahead with a range. I test it with a learning curve against four methods
that don't learn: on real lifters it has never seen, and on my own training in the app. The language model doesn't learn; it only explains these numbers."
