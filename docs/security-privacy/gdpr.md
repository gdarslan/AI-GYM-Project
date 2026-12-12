# GDPR assessment

**Status:** draft, 2026-12-09. Checked against the code on that date (`app/`, `src/`). This is a student's
assessment, not legal advice; the open questions at the end are for the meeting with Mara.

**In short:** the app processes workout and body data, which can count as health data, so it relies on explicit
consent (GDPR art. 9(2)(a)). Everything runs on one laptop: no data goes to another company or outside the EU. The
users' rights (access, correction, erasure, portability) are built in and tested. Four gaps found in this
assessment were fixed on 2026-12-09 (section 9). Still open: an unencrypted database file and no data-breach
procedure, both needed only before a real launch.

## 1. Roles

| Role | Who |
|---|---|
| Controller | The student, as developer and operator of the prototype. In a real launch: whoever runs the app |
| Processors | None. The language model (Llama 3.2 by Meta) runs locally through Ollama; Meta receives no data |
| Transfers outside the EU | None |
| Data subjects | Users who create an account. There are no real users yet: only test and demo accounts |

## 2. What personal data is processed

![Where personal data goes: stored in the local database, only a calculated summary to the AI coach, nothing to other companies](data-flow.svg)

The picture shows where the data goes; the table lists each kind of data. Editable version:
[data-flow.drawio](data-flow.drawio).


| Data | Kind | Why | Legal basis | Stored | Kept until | Who sees it |
|---|---|---|---|---|---|---|
| Username, password hash, role, sign-up and last-login time, failed logins | Account data | Logging in, security | Consent (art. 6(1)(a)); security part: legitimate interest (art. 6(1)(f)) | `users` table | Account deleted | User; admins see username, role, dates, number of workouts, locked or not |
| Age, weight, goal, experience, weekly target; gender and height only if the user fills them in (optional since 2026-12-09) | Profile; can be health data | Progress, suggestions (age and experience), bodyweight load and calories (weight) | Explicit consent (art. 9(2)(a)) | `users` table | Account deleted | User only |
| Injured areas (optional) | **Health data** | Leave exercises out of suggestions and targets | Explicit consent (art. 9(2)(a)) | `users.injured_areas` | User removes them, or account deleted | User only; never sent to the AI |
| Workouts and sets | Can be health data | Progress, targets, coach | Explicit consent (art. 9(2)(a)) | `workouts`, `workout_sets` | User deletes them, or account deleted | User only |
| Consent records (time, version, AI coach on/off) | Account data | Proof of consent | Legal obligation to prove consent (art. 6(1)(c) with art. 7(1)) | `users` table | Account deleted | User |
| Coach conversations, the context the model saw, ratings | Can be health data | Read back, rate answers, check the AI | Separate, explicit consent for the AI coach (art. 9(2)(a)) | `coach_*` tables | User deletes the conversation, or account deleted | User; admins see only totals |
| Login sessions | Technical | Staying logged in | Consent (part of using the app) | `sessions`: only a hash of the token | Valid 8 hours; expired rows removed at the next login | Nobody |
| Audit log (username, action, time) | Account data | Security and accountability | Legitimate interest (art. 6(1)(f)) | `audit_log` | While the account exists; on deletion the username is replaced by "deleted account" | Admins; the user's own entries are in their export |
| API log (`logs/api.log`) | Technical: address 127.0.0.1, requested paths | Finding errors | Legitimate interest (art. 6(1)(f)) | Local file | Overwritten at every start | Whoever uses the laptop |

**Not personal data of users:**
- Demo accounts: made-up training, deleted at logout, and also deleted when the session expires.
- The five evaluation personas: made up (`src/personas.py`). Only their answers were scored with an AI judge.
- The calorie datasets from Kaggle: no names, only a `User_ID` that is used for joining.

**Planned (see [learning model plan](../ai-models/learning-model/README.md)):**
- **Learning model:** its numbers are calculated from the workouts and not stored separately. It gets its own
  consent, off by default.
- **OpenPowerlifting:** public competition results of real people. Names are dropped on loading.

## 3. The GDPR principles (art. 5)

| Principle | How the app meets it | Gap |
|---|---|---|
| Lawfulness, fairness, transparency | Privacy notice shown at sign-up and on the Privacy page, with a version number; users must agree again when it changes (now v1.2) | — |
| Purpose limitation | Data is used only for the user's own progress and coach. No advertising, no sharing, no training of the language model | — |
| Data minimisation | No name or e-mail. The AI coach gets only goal, experience and calculated numbers (tested). Injured areas never reach the AI | Fixed: gender and height were required but no calculation uses them; now optional |
| Accuracy | Impossible values are refused (`app/schemas.py`); users can correct their profile and delete workouts | — |
| Storage limitation | Everything goes with the account; demo accounts are deleted at logout; sessions end after 8 hours | Fixed: the audit log kept usernames after deletion; now the username is replaced |
| Integrity and confidentiality | See section 6 | — |
| Accountability | This document, the audit log, consent version and time per user, tests that check the privacy rules | — |

## 4. Consent

- **Required consent** for storing training data: a checkbox at sign-up. Without it there is no account, because the
  app cannot work without storing workouts.
- **Separate, optional consent** for the AI coach. It can be switched off at any time on the Privacy page. When it is
  off, no data reaches the model.
- **Not pre-ticked:** the AI coach checkbox was ticked by default until 2026-12-09. A pre-ticked box is not valid
  consent (recital 32; CJEU *Planet49*, C-673/17), so it now starts empty.
- **Withdrawing consent:** for the AI coach, one switch. For training data, by deleting the account (art. 7(3): as
  easy as giving it).
- **Age:** sign-up requires age 16 or older. In the Netherlands 16 is the age of digital consent (GDPR art. 8; UAVG art. 5).
- **Proof:** time and privacy-notice version are stored per user, and changes are recorded in the audit log.

## 5. Rights of the user

| Right | In the app | Where |
|---|---|---|
| Access (art. 15) | Download all data as a file | Privacy page, `GET /me/export` |
| Rectification (art. 16) | Edit the profile, delete workouts | Profile page |
| Erasure (art. 17) | Delete the account and everything in it, confirmed with the password | Privacy page, `POST /me/delete` |
| Portability (art. 20) | The export is JSON, a common machine-readable format | `GET /me/export` |
| Withdraw consent (art. 7(3)) | AI coach switch; account deletion | Privacy page |
| Automated decisions (art. 22) | Not applicable: exercise suggestions by level and age (50+) have no legal or similarly significant effect, and every exercise can still be found by search | `suggested_levels` in `src/progress.py` |

The export also contains the user's own audit log entries (`security_log`), which are personal data too (art. 15).
It says whether the user or "an admin" did something, without the admin's username.

## 6. Security (art. 32) and privacy by design (art. 25)

The technical measures (passwords, sessions, access rules, local-only services, the tests that check them and the
known weaknesses) are in the [security document](security.md). The privacy-by-design choices in short:

- **Local only:** the app, the API and the language model run on the laptop; nothing is sent to another company.
- **Least privilege:** users reach only their own data. Admins manage accounts but cannot see workouts, body data or
  conversations. No one can become admin through the website.
- **Minimal data for the AI:** the coach never gets the username, age, gender, height, weight or injured areas
  (tested in `tests/test_api.py`).
- **Privacy by default:** the AI coach and the planned learning model are off until the user switches them on.
- **Kept out of git:** the database and the logs are never committed (`.gitignore`).

## 7. Data protection impact assessment (art. 35)

A DPIA is required when processing is likely to be high-risk. The app has two of the risk criteria the EDPB lists:
sensitive (health) data and an innovative technology (a language model). For a **real launch a full DPIA would
therefore be needed**. For this prototype, which runs on one laptop without real users, this section is a light
version.

| Risk | Likelihood | Impact | Measures | Remaining risk |
|---|---|---|---|---|
| Someone else reads a user's health data | Low | High | Login, hashed passwords, lockout, local only, admins without access | Low |
| The AI coach gives harmful advice | Medium | Medium | Medical questions referred to a doctor (tested); injuries never sent; safety score 1.88 of 2 | Medium: a 3B model still makes mistakes |
| Data used for something else | Low | Medium | Local model, no processors, no sharing | Low |
| Data kept longer than needed | Medium | Low | Deletion of account, workouts and conversations; username removed from the audit log | Low |
| Laptop lost or stolen | Low | High | Passwords hashed | **Medium: the database file is not encrypted** |
| Unfair treatment by age (50+ rule) | Low | Low | Only suggestions change; search finds every exercise; stated in the privacy notice | Low; discussed in the impact statement |

## 8. AI Act (short)

- **Transparency (art. 50):** the AI coach is a chatbot, so users must know they are talking to an AI. The Coach
  page says "The app calculates; the AI explains", and the privacy notice explains it. Without the language model,
  the fallback answer is labelled as not AI.
- **Not high-risk:** the app does not diagnose or treat (it is not a medical device) and is not in the high-risk
  list (Annex III).
- The full analysis is in the impact statement.

## 9. Gaps and actions

| # | Gap | Action | Status |
|---|---|---|---|
| 1 | AI coach consent pre-ticked at sign-up | Checkbox starts empty (`app/streamlit_app.py`) | **Fixed 2026-12-09** |
| 2 | Gender and height collected but not used | Made optional ("prefer not to say", empty height) | **Fixed 2026-12-09** |
| 3 | Audit log kept without a limit, also after deletion. The privacy notice says data is kept "until you delete your account", which is then not fully true | The username is replaced by "deleted account" on deletion, and the privacy notice (v1.2) says so | **Fixed 2026-12-09** |
| 4 | Export does not include the user's audit entries | Added to `GET /me/export` as `security_log` | **Fixed 2026-12-09** |
| 5 | Database file not encrypted | Acceptable for a local prototype; for a launch: disk or database encryption | Open, before a launch |
| 6 | No procedure for a data breach (art. 33: report within 72 hours) | A short procedure: who checks, who reports to the Dutch DPA (Autoriteit Persoonsgegevens), how users are told | Open, before a launch |
| 7 | `logs/coach_log.jsonl` from the 2026-11-13 tests still holds coach contexts | File deleted; the app no longer writes it | **Fixed 2026-12-09** |
| 8 | Learning model and OpenPowerlifting (planned) | Separate consent off by default; names dropped; check the legal basis for reusing public data | Planned |

## 10. Questions for Mara

1. Is workout data (sets, weights) health data under art. 9, or only the injured areas and body data?
2. Is consent the right legal basis, or would a contract (art. 6(1)(b)) fit better for the basic app?
3. Is the 50+ rule direct discrimination by age, or justified as a cautious default?
4. Which legal basis allows reusing OpenPowerlifting's public data of real lifters to train a model (art. 6(1)(f),
   or research under art. 89)?
5. The audit log keeps usernames while an account exists and anonymises them on deletion. Is that enough, or does it
   also need a fixed retention period?
