am by# The learning model, explained

How the planned learning model works, in plain words with small examples, so I can explain it without notes.
The technical plan is in [docs/learning-model/README.md](../docs/learning-model/README.md).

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
| **How we adapt it** | Its settings (how noisy a session is, how fast the gain may change, the prior) are tuned on made-up training histories, then tested on other data | Prompt engineering: we change its instructions (prompt v1 → v4) and give it the calculated numbers |
| **How we validate it** | Walk-forward test, learning curve against 4 baselines, coverage of the 80% range | 26 test questions scored with a rubric (correct, relevant, no invention, safe) |

**Is it really machine learning, or just a formula?** It is machine learning: its parameters (level and weekly
gain) are not set by me but *estimated from data*, they change as new data arrives, and its predictions get better
with more data, which the learning curve shows. A fixed formula, like the Epley 1RM or the "+2.5 kg a week" rule,
never changes, whatever the user does.

**Training, validation, test, in this model:**

- **Training** happens per user, live: every workout updates that user's model.
- **Tuning (validation):** the few settings that are the same for everyone (noise levels, the prior) are chosen on
  made-up histories.
- **Test:** the walk-forward evaluation on other histories and on my own real training, which the settings were
  never tuned on.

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

**How far it moves** depends on how sure it is (the "Kalman gain"):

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

I replay workout histories one session at a time, and after each session the model predicts four weeks ahead.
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
- **One model for all users together?** It would mix people's health data, and the app has few users.

## The one-minute version

"Every workout gives an estimated 1-rep max. I first planned a straight line through those numbers, but strength
gains slow down, so a straight line keeps predicting progress during a plateau. Instead I use a Kalman filter: it
keeps two numbers per exercise, my current level and my weekly gain, and after every workout it predicts, compares
with what I really lifted, and corrects itself. It starts from a guess based on my experience level and trusts my
own data more with every workout. It predicts four weeks ahead with a range. I prove it learns with a learning
curve against four methods that don't learn. The language model doesn't learn; it only explains these numbers."
