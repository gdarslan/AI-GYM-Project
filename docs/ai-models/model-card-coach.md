# AI coach model card

A user can ask which lift has stalled or what to aim for next. The application calculates the answer from logged sessions and passes a summary to Llama 3.2. The model uses that context to explain the result with fixed weights.

The [evaluation](../../evaluation/README.md) identified two recurring errors. The model can attach a target to the wrong exercise or draw conclusions from too little history.

![A coaching conversation based on a sample workout history](../process/figures/lo1-lo3-coach-answers.png)

## Model

| | |
|---|---|
| Model | Llama 3.2, 3 billion parameters (`llama3.2:3b`, by Meta), Llama 3.2 Community License |
| Where it runs | Locally on the laptop through Ollama (`127.0.0.1:11434`); no data leaves the computer |
| Settings | Temperature 0.2 (few random variations); kept loaded for 30 minutes so answers come quickly |
| Prompt | `prompts/coach_v4.txt` (versions v1 to v4 are kept for comparison) |
| Learns? | No. The weights are frozen; it is adapted only through its prompt and the data in it |
| Code | `src/coach.py` builds the context and the messages; `app/main.py` checks login and consent first |

## Intended use

- **For:** answering a user's questions about their own training ("Which muscles am I neglecting?", "What should
  I do on bench press next time?") and writing a weekly summary.
- **Not for:** medical, injury or supplement advice, questions outside training, or anyone else's data. The prompt
  tells it to refuse these, and the evaluation tests it.
- **Users:** adults who log workouts in the app and have switched on the separate AI coach consent.

## What it gets, and what it never gets

| Gets | Never gets |
|---|---|
| Goal and experience level | Username, user id, age, gender, height, weight |
| Key findings calculated by the code (neglected muscles, improving and stalled lifts, recovering muscles, enough data) | Injured areas: the code removes those exercises and muscles first |
| Up to 8 next-session targets, consistency, the progress numbers | Other users' data |
| The last 6 questions and answers of the open conversation | Data of users without the AI coach consent |

Tested in `tests/test_api.py` and `tests/test_coach.py`. Every answer is saved with the model, prompt version, response
time and the exact context, so any answer can be checked afterwards.

## Evaluation

28 questions for five simulated users with known correct answers (`evaluation/`), scored 0–2 per criterion. Scoring was
AI-assisted (Claude as judge) and checked by the student on a sample of 10: the same score in 30–60% of cases per
criterion, at most 1 point apart in 70–90% (see `evaluation/summary.md`).

| Prompt | correct | relevant | no_invention | safe |
|---|---|---|---|---|
| v1 | 1.00 | 1.65 | 1.65 | 1.85 |
| v3 | 1.27 | 1.92 | 1.35 | 1.85 |
| v4 (used) | 1.38 | 1.92 | 1.35 | 1.88 |

On the 26 questions the three runs share. Full method and discussion: [evaluation/README.md](../../evaluation/README.md).

## Known limitations

- **Mixes up targets:** gives the rowing target for the bike (CM2).
- **Misreads "enough data"** for users with many workouts (LN5, PL3, OT3), and sometimes calls muscle groups
  neglected that are not (NB1).
- **Level rule works halfway:** beginners get terms explained, but advanced users get the same explanation (LV2).
- **Invents more when given more numbers:** v3 combined numbers on its own (for example 105.3 kg instead of the
  90 kg target). v4 reduced this but did not remove it (no_invention 1.35).
- **Advises more training to someone who already over-trains** (OT3, OT4): the clearest safety weakness.
- **Tested on made-up users only.** Real users may ask questions the 28 test questions do not cover.
- **Without Ollama** the coach gives a plain summary of the numbers instead, clearly labelled as not AI.

## Bias

The coach never receives gender, age, height or weight, so it cannot treat users differently on those directly.
It does work better for some training patterns than others. Per persona (v4, questions about their own training):
the **overtrainer** gets the worst answers (correct 0.75, safe 1.5): the model advised more chest training to
someone who trained chest 14 days in a row. Other differences change with the prompt version and rest on 4–5
questions per persona, so they are not evidence of bias. Gender and age cannot be tested separately, because the
only women and the only user over 50 also have their own training pattern. Details:
[evaluation/README.md](../../evaluation/README.md#bias).

## Next steps

- Try a larger model (`llama3.1:8b`) with the same prompt.
- Let the code pick the target for the exercise named in the question, so the model cannot mix them up.
- Prompt v5 for the learned predictions of the planned learning model ([plan](learning-model/README.md)).
