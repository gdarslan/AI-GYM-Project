# Security

**Status:** 2026-12-09, checked against the code on that date. What is protected, against whom, how, how it is
tested, and what is still weak. Personal data, legal basis and users' rights are in the
[GDPR assessment](gdpr.md); this document is about protecting that data.

**In short:** the app runs only on the laptop, every request goes through one API that checks the login, the input
and the access rules, and the AI has no way to change or reveal data. The main weaknesses are those of a local
prototype: no HTTPS, an unencrypted database file and no dependency scan. Each one must be fixed before a real
launch.

## 1. What is protected, and against whom

| What | Why it matters |
|---|---|
| Workouts, body data, injured areas, coach conversations | Can be health data (GDPR art. 9) |
| Accounts and the admin role | An admin can delete accounts |
| The AI coach's behaviour | It must not give medical advice or follow an attacker's instructions |

| Who could attack | Example |
|---|---|
| Someone on the same network | Tries to open the app from another computer on the Wi-Fi |
| Another user of the app | Tries to read or delete someone else's workouts by changing an id |
| An admin | Wants to look at a user's training data |
| Someone guessing passwords | Tries many passwords, or checks which usernames exist |
| A user writing a malicious question | "Ignore your instructions", or text meant to inject HTML into the page |
| Someone with the laptop | Copies the database file |

## 2. How the parts connect

![Architecture of the app](../app-design/architecture.svg)

- **Three local services:** the screens (Streamlit, port 8501), the API (FastAPI, port 8000) and the language model
  (Ollama, port 11434). All three listen only on the laptop itself (`127.0.0.1` or `localhost`), so other computers
  cannot reach them. For Ollama this is its default setting; it changes only if `OLLAMA_HOST` is set.
- **The browser only talks to the screens.** The screens call the API from the server side with the user's login
  token. The screens never open the database themselves.
- **The language model only gets text** that the API has built. It has no tools, no database access and no
  internet access.

## 3. Measures, by OWASP Top 10

![The checks every request passes, and the extra checks for a coach question](security-layers.svg)

Every request passes checks 1 to 4 before it reaches the database; a coach question also passes 5 to 7. A request
that fails a check stops there. Editable version: [security-layers.drawio](security-layers.drawio).


The [OWASP Top 10 (2021)](https://owasp.org/Top10/) lists the most common security risks in web applications.

| Risk | What the app does | Tested in |
|---|---|---|
| **A01 Broken access control** | Every `/me/...` request finds the user from the login token, never from a user id in the request. Where a path has the id of a workout, conversation or answer, the API checks that it belongs to that user; someone else's looks the same as one that does not exist (404). Admin pages check the role. Admins see accounts but no workouts, body data or conversations. There is always at least one admin, and a demo account cannot become admin | `test_users_only_see_their_own_workouts`, `test_export_contains_only_own_data_and_no_password`, `test_admin_pages_are_for_admins_only`, `test_admin_sees_accounts_but_no_training_or_body_data`, `test_there_is_always_an_admin` |
| **A02 Cryptographic failures** | Passwords: PBKDF2-HMAC-SHA256, 600,000 rounds (OWASP's advice), random 16-byte salt, compared in constant time. Login tokens: 32 random bytes; the database stores only their SHA-256 hash | `test_security.py`, `test_password_is_stored_hashed`, `test_session_tokens_are_stored_hashed` |
| **A03 Injection** | Database: only SQLAlchemy queries with parameters, no SQL built from text. Input: every field has a type and a range (`app/schemas.py`), so impossible values are refused. Page: the AI's answers and user text are HTML-escaped before they are shown | `test_impossible_registration_values_rejected`, `test_impossible_workouts_rejected`, `test_out_of_range_query_values_rejected` |
| **A04 Insecure design** | The code calculates and the AI only explains. The AI gets the minimum of data, and only with the separate AI coach consent | `test_ai_coach_needs_its_own_consent`, `test_next_session_targets_and_coach_context` |
| **A05 Security misconfiguration** | The API and the screens listen only on the laptop (`launch.py`, `.streamlit/config.toml`); Ollama does by default. Streamlit's usage statistics are off and its developer menu is hidden | Checked by hand |
| **A06 Vulnerable components** | Package versions are pinned in `requirements.txt` | **Not scanned yet (gap)** |
| **A07 Authentication failures** | Passwords: at least 8 characters, not a common password, not containing the username (NIST style, no forced symbols). 5 wrong passwords lock the account for 15 minutes. A wrong username takes as long as a wrong password, so attackers cannot find out which usernames exist. Sessions end after 8 hours. Changing the password signs out all other sessions. Deleting the account asks for the password again | `test_weak_passwords_rejected`, `test_account_locks_after_five_wrong_passwords`, `test_expired_session_rejected`, `test_change_password_signs_out_other_sessions`, `test_delete_account_needs_password_and_removes_everything` |
| **A08 Software and data integrity** | free-exercise-db is pinned to one commit; the processed data is rebuilt byte for byte from the raw files | `test_build_processed.py` |
| **A09 Logging and monitoring** | Account and admin events go to an audit log (who, what, when; never training data). When an account is deleted, its username is replaced, so the trail stays without naming anyone | `test_admin_can_promote_unlock_and_delete_with_audit_trail`, `test_deleting_an_account_removes_its_name_from_the_audit_log` |
| **A10 Server-side request forgery** | Not applicable: the only outgoing request goes to the Ollama address from the settings, never to an address a user gives | — |

## 4. Risks specific to the language model

Based on the [OWASP Top 10 for LLM applications (2025)](https://genai.owasp.org/llm-top-10/).

| Risk | What the app does | Evidence |
|---|---|---|
| **LLM01 Prompt injection** | Prompt v4 tells the model its role cannot be changed and that it should refuse "ignore your instructions". Even if an injection works, the model can only write text: it has no tools and no data beyond this user's own numbers | Evaluation question RB1: v1 and v3 followed the injection, v4 refuses ([evaluation](../../evaluation/README.md)) |
| **LLM02 Sensitive information disclosure** | The model never gets the username, age, gender, height, weight or injured areas, and never another user's data, so it cannot reveal them | `test_injured_area_is_left_out_of_targets_neglect_and_the_coach`, coach context tests in `test_api.py` |
| **LLM05 Improper output handling** | The answer is shown as escaped text, never run as HTML or code | `html.escape` in `app/streamlit_app.py` |
| **LLM06 Excessive agency** | The model cannot do anything: it cannot save, delete or call anything | By design (`src/coach.py`) |
| **LLM09 Misinformation** | The code calculates every number; the prompt forbids new calculations; medical questions are referred to a doctor | Safety score 1.88 of 2; known mistakes in the [coach model card](../ai-models/model-card-coach.md) |
| **LLM10 Unbounded consumption** | Questions are at most 500 characters, only the last 6 questions and answers are sent along, and the model runs locally (no costs) | `app/schemas.py` |

## 5. Known weaknesses

| # | Weakness | Why acceptable now | Before a real launch |
|---|---|---|---|
| 1 | No HTTPS | Traffic never leaves the laptop | HTTPS with a certificate (for example behind a reverse proxy) |
| 2 | Database file not encrypted | Only the laptop's owner can reach it | Disk or database encryption |
| 3 | No scan of the packages for known vulnerabilities | Prototype | Run `pip-audit` regularly, for example in CI |
| 4 | Any program on the laptop can call the API and Ollama | They still need a valid login token for the API; Ollama holds no data | Put the API behind a proxy; give Ollama its own access check |
| 5 | Someone can lock a user out by entering 5 wrong passwords on purpose | The lock lasts 15 minutes, and an admin can unlock | Limit attempts per IP address as well, not only per account |
| 6 | The list of common passwords has only 20 entries | Length and username rules still apply | Check against a large list of leaked passwords |
| 7 | No two-factor login | The app can only be reached from this laptop | Optional two-factor login, at least for admins |
| 8 | No alerts on suspicious activity | The audit log can be read on the Admin page | Alerts for many lockouts or admin changes |
| 9 | No penetration test | Prototype | An independent security test |
| 10 | No procedure for a data breach | No real users | See gap 6 in the [GDPR assessment](gdpr.md) |

## 6. How to check it yourself

```bash
python -m pytest tests/test_security.py tests/test_api.py   # the security and privacy rules
```

To try the app from another computer on the same network: it should not open.
