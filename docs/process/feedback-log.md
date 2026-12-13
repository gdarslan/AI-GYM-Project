# Teacher feedback and project revisions

I recorded feedback from FeedPulse and Canvas alongside the changes I made and the evidence for each revision. Entries follow the order in which I received them. The [decision log](decisions.md) gives the technical rationale.

> **Draft.** Claude made this table at my request from my FeedPulse checkpoints, the decision log and the
> commit history, and filled in the personal parts from my answers; I checked it. Feedback on the group project (Achtse
> Barrier, poster) is in the group portfolio, not here.

## Feedback on the project

| Date | From | Feedback | What I did | Evidence | Status |
|---|---|---|---|---|---|
| 2026-09-18 | Martijn | My first idea (a voice remote for my grandmother) had no suitable dataset to train on | Switched to a gym tracker, where data is available and I am a user myself | FeedPulse checkpoint 1; [data README](../../data/README.md) | Done |
| 2026-09-18 | (my own plan) | First ideas: calories, muscle growth, recovery time, badges | Calories: MET formula, model tested and rejected. Muscle growth: progress page and body map. Recovery: 48-hour guideline, labelled as a heuristic. Badges: not built, because they are not AI and the priority became the coach and its testing | [Model card: calories](../ai-models/model-card-calories.md); `recovery_status` in `src/progress.py` | Partly |
| 2026-09-25 | Niek | Be more specific in feedback notes: how does the hourglass method help my topic? Tell him when a checkpoint is done, so he can validate it | I did not use the hourglass method; I made my notes concrete with STARR instead. Checkpoint 6 is validated (smiley in FeedPulse) | FeedPulse checkpoints 3 to 7 | Done |
| 2026-11-06 | Hans | Writing feedback in STARR form is a good idea | Used STARR for the next checkpoints | FeedPulse checkpoints 4 and 5 | Done |
| 2026-11-13 | Hans | Is AI really needed for something a formula can calculate (calories)? | The AI coach became the main AI feature: the code calculates, the AI explains. Calories use the MET formula | [Decision log](decisions.md) (2026-11-13); [feasibility notebook](../../notebooks/coach_feasibility.ipynb) | Done |
| 2026-11-13 | Hans | A personal coach is privacy sensitive: check the idea with the legal consultants | Privacy by design (explicit consent, a separate AI consent, local model, no name or e-mail); GDPR assessment with 5 questions for Mara | [GDPR assessment](../security-privacy/gdpr.md); [security](../security-privacy/security.md) | **Open: meeting with Mara not held yet** |
| 2026-11-24 | Niek | Communicate progress and make finished work visible, not only do the technical work | Project guide with status and open items; decision log; this feedback log | [Project guide](../README.md); [decision log](decisions.md) | Done, ongoing |
| 2026-12-08 | Hans (demo) | Positive on logging, progress, body map, strength tracking, privacy. Long discussion on how the AI learns | I had said "the AI learns from every workout"; that was not true. Corrected it, and planned a model that really learns from each user's workouts | [Decision log](decisions.md) (2026-12-09); [learning model plan](../ai-models/learning-model/README.md) | Planned, not built yet |
| 2026-12-08 | Hans (demo) | Add an injury selection | Injured areas field: left out of suggestions, targets and coach advice; never sent to the AI; no diagnosis | [Decision log](decisions.md) (2026-12-09); `INJURY_AREAS` in `src/progress.py`; `tests/test_api.py` | Done |
| 2026-12-08 | Hans (demo) | Discuss the legal and privacy aspects with Mara | The same open point as 2026-11-13: questions prepared | [GDPR assessment](../security-privacy/gdpr.md) section 10 | **Open** |
| 2026-12-08 | Hans (demo) | Next steps: LO1 societal impact, privacy, sustainability; LO2 data quality with ISO/IEC 5259-2; LO3 finish the coach validation and look into learning from workout data | LO1: impact statement written (11 sections), GDPR and security assessments. LO2: data quality assessment per ISO characteristic. LO3: coach evaluation up to prompt v4, agreement check started, learning model planned | [Impact statement](reports/Impact_Statement_AI_Gym_Coach.docx); [data quality](../data-quality/data-quality.md); [coach evaluation](../../evaluation/README.md) | In progress |
| 2026-12-09 | Hans | Nice front end, but the AI model in the back matters most technically: test it and be able to explain it | No new screens. Priority on the learning model and its test on real data (OpenPowerlifting), and on explaining it | [Learning model plan](../ai-models/learning-model/README.md); [proposed architecture](../ai-models/learning-model/architecture.svg) | In progress |

## Feedback on the portfolio

Niek gave the same main point three times (2026-10-05, 2026-11-12 and in the comments):

| What he asked | What it means | Where I do it | Status |
|---|---|---|---|
| Add teachers' feedback to support my self-assessment | Gather feedback, then quote it per LO | Gathered: 5 checkpoints with teacher feedback after his first remark (2026-11-06, 11-13 twice, 11-24, 12-08), 4 of them after his second. Placed per LO: this log and the [Phase 3 record](reflection-phase3.md) | Gathered; placing per LO in progress |
| Show how I processed the feedback to improve | Feedback → what I changed → evidence | The "What I did" column above | Started |
| Explain why each document is evidence for that LO | One or two sentences per document: "this shows ... because ..." | Evidence sections of the [Phase 3 record](reflection-phase3.md) | Started: the LO texts say what the work shows; one sentence per document still to add |
| Link the evidence in the self-assessment and give an argued level per LO, using the rubric | A level per LO with a reason from the rubric | "My levels" table in the [Phase 3 record](reflection-phase3.md) | Done (rubric still to check) |
| Add client or peer feedback | People other than teachers | User test with family members and school friends (planned) | Open |
