# AI Gym Coach

**Which muscles have I trained less often lately? What should I aim for on my next lift?**

AI Gym Coach turns a workout log into a weekly training review. Compare muscle groups, follow strength trends and ask a local language model to explain the numbers behind your next session.

![Training volume by muscle group over four weeks](docs/process/figures/lo2-volume-per-muscle.png)

*The red bars show the most recent two weeks. The grey bars cover all four weeks. This member logged leg exercises earlier in the month but none in the last two weeks.*

[Run locally](#setup) · [Explore the portfolio](docs/README.md) · [Review the evaluation](evaluation/README.md) · [Inspect the architecture](docs/app-design/architecture.svg)

## A workout review in three steps

1. **Log a session.** Choose from 876 exercises. Record sets, reps and load for lifts, time for holds and stretches, or duration and intensity for cardio.
2. **Compare sessions.** Check the muscle map and strength charts, then review each proposed target alongside the previous result and the reason for the change.
3. **Ask the coach.** Ask about a stalled lift or an undertrained muscle group. The coach receives a summary of your history and explains the relevant figures.

![Suggested targets and the reasoning behind them](docs/process/figures/lo3-next-session-targets.png)

## How personalisation works

Python calculates training volume, strength estimates and targets. Llama 3.2 runs locally through Ollama and explains those calculations. Logging another workout changes the summary the model reads. Its weights stay fixed.

The distinction matters when checking a recommendation. In the [28-question evaluation](evaluation/summary.md), prompt v4 averaged **1.36 out of 2 for correctness** with AI-assisted scoring. The coach sometimes assigned a target to the wrong lift. Check the target table before acting on a reply.

Two related experiments have different roles. The [calorie study](docs/ai-models/model-card-calories.md) found poor transfer to a second dataset, so the app uses the MET formula. The [strength forecasting model](docs/ai-models/learning-model/) remains a proposal.

## Setup

Use Python 3.11 and run the commands from the repository root.

```bash
python -m venv .venv
```

Activate the environment with `.venv\Scripts\activate.bat` in Windows Command Prompt or `source .venv/bin/activate` on macOS and Linux. Then install the dependencies.

```bash
python -m pip install -r requirements.txt
```

Download the **three Kaggle datasets** and extract them into the [specified folders](data/README.md#raw-datasets-dataraw). The build reads all three. The separate OpenPowerlifting snapshot is optional.

```bash
python -m src.download_free_exercise_db
python -m src.build_processed
```

For generated replies, install [Ollama](https://ollama.com) and run `ollama pull llama3.2:3b`. If Ollama is unavailable, the coach displays a labelled summary of the calculated metrics.

## Run the app

```bash
python launch.py
```

On Windows you can also double-click `start_app.bat`. The launcher starts the API and Streamlit, checks for Ollama and opens [the app](http://127.0.0.1:8501). Select **Try the demo** to explore four weeks of simulated workouts. Logging out removes the demo account.

[API documentation](http://127.0.0.1:8000/docs) is available while the app runs. Use `python launch.py --dev` for API reloads. Restart the launcher after changing the interface. Check `logs/api.log` and `logs/screens.log` for startup errors. Press Ctrl+C to stop the services the launcher started.

## Privacy and account controls

This local prototype stores accounts and training records in `data/app.db`. The SQLite file is unencrypted. Use simulated records when evaluating the prototype.

- **Consent and history.** Coaching requires separate consent. Saved conversations include the context sent to the model, prompt version, model, response time and optional ratings. Users can export their records or delete their account under *Privacy & account*.
- **Exercise suggestions.** Profile experience determines the difficulty range. The app excludes expert suggestions from age 50 as a design assumption. An optional injury setting filters affected exercises, targets and muscle alerts before the coach receives its summary. Search still shows flagged exercises. The filter cannot assess medical suitability.
- **Administration.** Run `python -m app.create_admin` to create or promote the first administrator. Administrators can manage accounts and see aggregate coaching metrics. The admin interface restricts access to individual workout logs and body measurements.

See the [security review](docs/security-privacy/security.md) and [privacy assessment](docs/security-privacy/gdpr.md) for authentication settings, tests and unresolved risks.

## Architecture and source code

![Application architecture](docs/app-design/architecture.svg)

| Area | Where to start |
|---|---|
| Interface and API | [Streamlit screens](app/streamlit_app.py), [FastAPI routes](app/main.py), [database schema](docs/app-design/database-schema.md) |
| Training metrics | [Progress calculations](src/progress.py), [calorie estimates](src/calories.py), [formulas and sources](docs/app-design/formulas.md) |
| Coaching | [Context builder](src/coach.py), [versioned prompts](prompts/), [coach model card](docs/ai-models/model-card-coach.md) |
| Experiments | [Calorie prediction](notebooks/calorie_model_starter.ipynb), [coach feasibility](notebooks/coach_feasibility.ipynb), [recorded results](notebooks/results/) |
| Project evidence | [Reports and learning outcomes](docs/README.md), [design decisions](docs/process/decisions.md), [feedback](docs/process/feedback-log.md) |

## Tests

Run the [automated tests](tests/) from the project root. The [coach evaluation](evaluation/README.md) separately measures the quality of generated replies.

```bash
python -m pytest
```
