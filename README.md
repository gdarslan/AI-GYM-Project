# AI-GYM-Project

> **Start here: [Project guide](docs/README.md)**: status and important documents. **[Personal notes](personal/README.md)**: what to tell the teacher, explanations in plain words.

A gym-tracking app with a personalised AI coach. Users log workouts; the app calculates their progress
(volume per muscle group, neglected muscles, strength trends), and the AI coach explains it in answer to their
questions. A separate experiment tests whether a trained model predicts calories better than the MET formula.

![Architecture of the app](docs/app-design/architecture.svg)

## Project structure

```
GYM Project Code/
├── start_app.bat, launch.py   Start everything with one double-click (AI model, API, screens)
├── README.md                  This file
├── requirements.txt           Python packages
│
├── app/                       THE WEB APP
│   ├── main.py                  API (FastAPI): every endpoint - login, workouts, progress, coach, admin
│   ├── db.py                    Database tables (SQLite) and loading the exercise library
│   ├── schemas.py               Input checks: impossible values are rejected
│   ├── security.py              Password hashing, password rules, login tokens
│   ├── create_admin.py          Command to create the first admin
│   ├── streamlit_app.py         The screens (Streamlit)
│   ├── ui.py, assets/           The look: theme, logo, muscle body map
│
├── src/                       THE LOGIC (plain Python, used by the app, tests and evaluation)
│   ├── progress.py              Progress calculations: volume, neglected muscles, strength, next-session targets
│   ├── calories.py              Calorie estimate with the MET formula
│   ├── coach.py                 The AI coach: builds the summary, calls Ollama
│   ├── personas.py              5 made-up test users with known training patterns
│   ├── data_prep.py             Cleaning functions for each dataset
│   ├── build_processed.py       Builds data/processed/ from data/raw/
│   └── download_free_exercise_db.py
│
├── prompts/                   The coach's instructions, one file per version (v4 is used)
├── evaluation/                How good is the AI coach: 28 questions, scores, summary (see its README)
├── tests/                     pytest tests (python -m pytest)
│
├── data/                      Datasets, the app's database and activities.csv (see data/README.md)
├── notebooks/                 Experiments: calorie model and coach feasibility test
│   └── results/                 Their output tables
├── docs/                      DOCUMENTATION
│   ├── README.md                Project guide: evidence per learning outcome, what is still open
│   ├── app-design/              How the app is built
│   │   ├── architecture.svg       Architecture diagram (editable: architecture.drawio)
│   │   ├── database-schema.md     All tables and columns
│   │   └── formulas.md            Every formula, with its source
│   ├── ai-models/               The AI parts
│   │   ├── model-card-coach.md    The AI coach: what it gets, scores, limitations
│   │   ├── model-card-calories.md The calorie experiment and why the app uses MET
│   │   └── learning-model/        Plan for the learning model (not built yet)
│   ├── data-quality/            The data
│   │   ├── data-quality.md        Data quality assessment, linked to ISO/IEC 5259-2
│   │   └── sprint-notes/          Phase 2 data notes (Word)
│   ├── security-privacy/        Protecting the data
│   │   ├── gdpr.md                GDPR assessment: data, legal basis, rights, open gaps
│   │   └── security.md            Security: threats, measures (OWASP), tests, known weaknesses
│   └── process/                 How the project went
│       ├── decisions.md           Decision log: main choices, when and why
│       ├── reflection-phase3.md   Phase 3 record: LO1 to LO6, AI-use log, reflection
│       └── reports/               Project reports (Word)
│
├── personal/                  My own notes for talking to the teacher
├── archive/                   Files no longer used, kept for reference
└── logs/                      Output of the running app (not committed)
```

More detail per file:

| Path | Contents |
|---|---|
| `src/progress.py` | Plain code, no AI. Exercises are logged by kind, worked out from free-exercise-db's category and equipment: weights (sets × reps × kg), bodyweight (sets × reps, ≈65% of body weight counts as load), holds and stretches (sets × seconds) and cardio (minutes at a level) |
| `prompts/` | v1 numbers only, v2 + key findings, v3 + next-session targets, consistency and a rule for users with little data, v4 + answers fitted to the experience level, targets copied exactly, refusal of "ignore your instructions" |
| `notebooks/calorie_model_starter.ipynb` | Data inspection, MET baseline (sourced and fitted), Linear Regression and Random Forest on three feature sets, Gym Members test, bias check; results in `notebooks/results/model_results.csv` |
| `notebooks/coach_feasibility.ipynb` | Feasibility test of the AI coach with a local model (Ollama); answers in `notebooks/results/feasibility_answers.csv` |
| `docs/app-design/formulas.md` | Sources: Compendium 2024, ACSM 2009, Epley, Ebben |

## Setup

Requires Python 3.11.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Data

The datasets are not in the repository. Download them and rebuild the processed files as described in
[data/README.md](data/README.md). In short:

```bash
python -m src.download_free_exercise_db   # the Kaggle datasets are downloaded by hand
python -m src.build_processed
```

All commands are run from the project root.

## Run the app

Needs `data/processed/free_exercise_db.csv` (see Data above). On Windows, double-click `start_app.bat`; on any
system, run `python launch.py`. One window starts everything and opens http://127.0.0.1:8501 when it is ready
(about 30 seconds):

1. **Ollama** with the AI model, if installed and not running yet. The model is loaded straight away, so the
   first coach answer does not wait. Without Ollama the coach gives template answers.
2. **The API** (FastAPI): logins, the database and every calculation. Docs at http://127.0.0.1:8000/docs.
3. **The screens** (Streamlit).

Close the window to stop all three. Their output is in `logs/api.log` and `logs/screens.log`. Restart the app
after changing code; `python launch.py --dev` restarts the API by itself on changes (not the screens).

The screens never touch the database directly: everything goes through the API, which checks the login,
validates the input and applies the privacy rules in one place, and which the tests in `tests/test_api.py` cover.

The app opens on a login screen: create an account, log in, or **Try the demo** (a made-up user with 4 weeks of
training, deleted at logout). The database is stored in `data/app.db` (not committed).

**Exercise suggestions** (*Log workout* page) follow the experience level in the profile: beginners get only easy
exercises, intermediate users easy and medium ones, advanced users all levels including powerlifting and Olympic
lifts (difficulty from free-exercise-db). From age 50 the hardest (expert) exercises are left out of the
suggestions, as a cautious default rather than a medical rule; the search still finds every exercise
(`suggested_levels` in `src/progress.py`).

**Injured areas** (*Profile* page, optional): a user can mark areas such as shoulder or knee. Exercises that work
those muscle groups (as main or helper muscle) are left out of the suggestions, the next-session targets and the
neglected muscles, and marked with ⚠ in the search. The AI never sees the injury: the code removes those parts
before the coach gets its data. It does not diagnose anything and tells the user to see a doctor or
physiotherapist if something hurts (`INJURY_AREAS` in `src/progress.py`).

**Admin:** there is no way to become admin through the website. Create the first admin on this computer with
`python -m app.create_admin` (it can also promote an existing account); admins can then promote others on the
Admin page. Admins manage accounts but cannot see anyone's workouts or body data.

**Privacy and security:** explicit consent for training data at sign-up and a separate, optional consent for the
AI coach; download and delete your data on the *Privacy & account* page; passwords hashed with PBKDF2-SHA256
(600,000 rounds); session tokens stored hashed and valid for 8 hours; 5 wrong passwords lock an account for
15 minutes; admin actions in an audit log; the app is only reachable from this computer (`.streamlit/config.toml`,
and the API listens on localhost).

The Coach page needs [Ollama](https://ollama.com) running with the model downloaded once:
`ollama pull llama3.2:3b`. Conversations are saved per account with the model, prompt version, response time and the
exact data the model was given, and users can rate each answer. Admins see only totals per model and prompt version
(*Coach quality* on the Admin page). Conversations are deleted with the account. When Ollama is not
running, the coach answers with a plain summary of the calculated numbers, clearly labelled as not AI.

## Tests

```bash
python -m pytest
```
