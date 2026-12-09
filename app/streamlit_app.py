"""AI Gym Coach – screens. Double-click start_app.bat (or run python launch.py), or start the parts by hand from the project root:

    python -m uvicorn app.main:app --reload
    python -m streamlit run app/streamlit_app.py
"""
import html
import json
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import altair as alt
import httpx
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import ui  # noqa: E402
from src.calories import estimate_kcal  # noqa: E402
from src.progress import (BODYWEIGHT_SHARE, CAREFUL_AGE, INJURY_AREAS, loads_resting_muscles,  # noqa: E402
                          neglected_muscles, resting_muscles, suggested_levels)

# 127.0.0.1, not "localhost": on Windows "localhost" tries IPv6 first and every new connection then waits ~2 s
API = os.environ.get("GYM_API_URL", "http://127.0.0.1:8000")
GOALS = ["build muscle", "get stronger", "lose fat", "general fitness"]
LEVELS = ["beginner", "intermediate", "advanced"]
GENDERS = ["male", "female", "other"]
NOT_SAID = "prefer not to say"      # gender and height are optional: no calculation uses them
SUGGESTED_QUESTIONS = ["Which muscles am I neglecting?", "Am I getting stronger?",
                       "What should I focus on next week?", "Which lift has stalled, and what can I change?"]

PRIVACY_NOTICE = """
**What is stored:** a username you choose, your password as a one-way hash (it cannot be read back), your training
profile (age, weight, goal, experience; gender and height only if you fill them in), any injured areas you mark
(optional) and the workouts you log. No name or e-mail address.

**Why:** to calculate your progress and coach you. Your experience level and age also decide which exercises are
suggested: from age 50 the hardest ones are left out (you can still search for them). Injured areas you mark
are left out of the suggestions, targets and coach advice; they are never given to the AI. Workout and body data can count as health data under the GDPR,
so the app only stores it with your explicit consent (GDPR art. 9(2)(a)).

**The AI coach (optional, separate consent):** only your goal, experience level and the progress numbers the app
calculated are given to a language model. The model runs on this computer, so nothing is sent to another company.
Your conversations with the coach are saved in your account, so you can read them again and rate
the answers; you can delete any conversation, and all of them go when you delete your account. Admins
only see totals (how many answers, how many rated helpful), never the conversations.

**Who can see your data:** only you. Admins see account details (username, role, dates, number of workouts), never
your workouts or body data.

**How long:** until you delete your account. Demo accounts are deleted when you log out. A security log records
account events (sign-up, lock-outs, consent changes, admin actions); when you delete your account, your username is
removed from it.

**Your rights:** download all your data (including the security log entries about your account), correct your profile, switch the AI coach off at any time, and delete your
account and everything in it. Withdrawing consent for your training data means deleting your account.

**Security:** passwords are hashed with PBKDF2 (600,000 rounds), sessions end after 8 hours, an account locks for
15 minutes after 5 wrong passwords, and the app can only be opened from this computer.
"""

st.set_page_config(page_title="AI Gym Coach", page_icon=":material/fitness_center:", layout="wide",
                   initial_sidebar_state="expanded" if "token" in st.session_state else "collapsed")
ui.apply_theme()


def log_out_locally(message: str | None = None):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    if message:
        st.session_state.flash = message


@st.cache_resource
def http_client() -> httpx.Client:
    """One connection to the API that stays open, shared by all reruns (a new connection costs ~250 ms)."""
    return httpx.Client(base_url=API, timeout=30)


def api(method: str, path: str, timeout: float = 30, **kwargs) -> Any:
    """Call the backend with the login token; show a readable error instead of a crash.

    Returns the JSON answer (a dict or a list), True for a success without a body, or None after an error
    (the error is already shown). Callers check for None with `if not result` or `... or []`."""
    if "token" in st.session_state:
        kwargs.setdefault("headers", {})["Authorization"] = f"Bearer {st.session_state.token}"
    try:
        r = http_client().request(method, path, timeout=timeout, **kwargs)
    except httpx.ConnectError:
        st.error(f"Cannot reach the API at {API}. Start the app with start_app.bat or python launch.py, "
                 "or run: `python -m uvicorn app.main:app --reload`")
        st.stop()
    except httpx.TimeoutException:
        st.error("The request took too long. If you were asking the coach, the model may still be loading; "
                 "try again in a moment.")
        return None
    if r.status_code == 401 and "token" in st.session_state:
        log_out_locally("Your session has ended. Please log in again.")
        st.rerun()
    if r.status_code >= 400:
        detail = r.json().get("detail", r.text) if r.headers.get("content-type", "").startswith("application/json") \
            else r.text
        if isinstance(detail, list):        # validation errors from FastAPI
            detail = "; ".join(f"{'.'.join(map(str, d['loc'][1:]))}: {d['msg']}" for d in detail)
        st.error(f"{detail}")
        return None
    return r.json() if r.content else True


def signed_in(result):
    st.session_state.token = result["token"]
    st.session_state.me = result["user"]
    st.rerun()


def red_bars(df: pd.DataFrame, x: str, y: str, color: str | None = None, height: int = 320):
    """A horizontal bar chart in the app's colours."""
    enc = {"x": alt.X(f"{x}:Q", title=None, axis=alt.Axis(grid=True, gridColor=ui.BORDER, labelColor=ui.MUTED)),
           "y": alt.Y(f"{y}:N", sort="-x", title=None, axis=alt.Axis(labelColor=ui.TEXT, labelFontSize=12)),
           "tooltip": [y, alt.Tooltip(f"{x}:Q", format=".1f")] + ([color] if color else [])}
    if color:
        enc["color"] = alt.Color(f"{color}:N", title=None, scale=alt.Scale(range=[ui.RED, "#52525B"]),
                                 legend=alt.Legend(orient="top", labelColor=ui.MUTED))
        enc["yOffset"] = alt.YOffset(f"{color}:N")
    else:
        enc["color"] = alt.value(ui.RED)
    chart = alt.Chart(df).mark_bar(cornerRadiusEnd=4, height=9 if color else 14).encode(**enc)
    st.altair_chart(chart.properties(height=height, background="transparent").configure_view(strokeWidth=0),
                    width="stretch")


# ---------------- login screen ----------------
def login_screen():
    st.markdown(ui.hero("TRAIN SMARTER.", "Log your workouts, see your progress,", "and ask an AI coach about your training."),
                unsafe_allow_html=True)
    st.write("")
    left, right = st.columns([5, 6], gap="large")
    with left:
        st.markdown(
            ui.feature("1", "Log every set", "876 exercises, your last session shown, personal bests celebrated.")
            + ui.feature("2", "See what you are missing", "A muscle map and warnings for muscle groups you skip.")
            + ui.feature("3", "Ask your coach", "An AI that explains your own numbers. It runs on this computer.")
            + ui.feature("4", "Your data stays yours", "No name or e-mail needed. Download or delete everything."),
            unsafe_allow_html=True)
    with right:
        if "flash" in st.session_state:
            st.info(st.session_state.pop("flash"))
        login_tab, register_tab, demo_tab = st.tabs(["Log in", "Create account", "Try the demo"])

        with login_tab:
            with st.form("login"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Log in", type="primary", width="stretch"):
                    result = api("POST", "/auth/login", json={"username": username, "password": password})
                    if result:
                        signed_in(result)

        with register_tab:
            with st.form("register"):
                username = st.text_input("Username", help="3–30 letters, digits, '.', '_' or '-'. "
                                                          "No real name needed.")
                a, b = st.columns(2)
                password = a.text_input("Password", type="password", help="At least 8 characters. "
                                                                          "A short sentence works well.")
                repeat = b.text_input("Repeat password", type="password")
                st.markdown("**Training profile**")
                a, b = st.columns(2)
                age = a.number_input("Age", 16, 100, 25)
                gender = b.selectbox("Gender (optional)", [NOT_SAID, *GENDERS])
                height = a.number_input("Height in cm (optional)", 100.0, 250.0, None, step=1.0, placeholder="optional")
                weight = b.number_input("Weight (kg)", 30.0, 300.0, 75.0, step=0.5)
                goal = a.selectbox("Goal", GOALS)
                level = b.selectbox("Experience", LEVELS)
                target = st.slider("Training days per week (your target)", 1, 7, 3)
                st.markdown("**Consent**")
                health = st.checkbox("I agree that the app stores and processes my training profile and workouts "
                                     "to show my progress (required).")
                coach = st.checkbox("I also want to use the AI coach, which reads my calculated progress "
                                    "(optional, can be switched off later).", value=False)  # GDPR: never pre-ticked
                if st.form_submit_button("Create account", type="primary", width="stretch"):
                    if password != repeat:
                        st.error("The passwords do not match.")
                    elif not health:
                        st.error("The app cannot store your training without this consent.")
                    else:
                        result = api("POST", "/auth/register", json={
                            "username": username, "password": password, "consent_health_data": health,
                            "consent_ai_coach": coach, "age": age, "gender": None if gender == NOT_SAID else gender, "height_cm": height,
                            "weight_kg": weight, "goal": goal, "experience": level, "weekly_target": target})
                        if result:
                            signed_in(result)

        with demo_tab:
            st.markdown('<div class="gc-panel">A temporary account with four weeks of made-up training: legs '
                        'skipped for the last two weeks, bench press going up, shoulder press stuck. Everything is '
                        'deleted when you log out.</div>', unsafe_allow_html=True)
            st.write("")
            if st.button("Start the demo", type="primary", width="stretch", icon=":material/play_arrow:"):
                result = api("POST", "/auth/demo")
                if result:
                    signed_in(result)

        with st.expander("Privacy notice"):
            st.markdown(PRIVACY_NOTICE)


if "token" not in st.session_state:
    login_screen()
    st.stop()

me = api("GET", "/me")
if not me:
    st.stop()
st.session_state.me = me

if not me.get("consent_current", True):
    # the privacy notice changed since this user agreed to it: ask again before using the app
    ui.page_header("The privacy notice has changed", "Please read it and agree again to keep using the app.")
    st.markdown(PRIVACY_NOTICE)
    if st.button("I agree", type="primary", icon=":material/check:"):
        if api("POST", "/me/consent/privacy-notice"):
            st.rerun()
    with st.expander("I don't agree", icon=":material/close:"):
        st.write("Then the app cannot keep your training data. You can download it first, then delete your account.")
        st.download_button("Download my data (JSON)", json.dumps(api("GET", "/me/export") or {}, indent=1),
                           file_name="my_gym_data.json", mime="application/json", icon=":material/download:")
        with st.form("delete_after_notice"):
            password = st.text_input("Type your password to delete your account", type="password")
            if st.form_submit_button("Delete my account and all my data"):
                if api("POST", "/me/delete", json={"password": password}):
                    log_out_locally("Your account and all your data have been deleted.")
                    st.rerun()
        if st.button("Log out without deciding", icon=":material/logout:"):
            api("POST", "/auth/logout")
            log_out_locally("You are logged out.")
            st.rerun()
    st.stop()


# ---------------- pages ----------------
TREND_LABEL = {"improving": "↑ Improving", "stalled": "→ Stalled",
               "not done recently": "· Not done recently", "too little data": "· Too little data"}


def latest_weekly_summary(convs: list) -> dict | None:
    """The newest saved weekly summary: its date and the coach's text."""
    conv = next((c for c in convs if c["title"].startswith("Weekly summary")), None)
    if not conv:
        return None
    answers = [m for m in api("GET", f"/me/conversations/{conv['id']}") or [] if m["role"] == "assistant"]
    return {"title": conv["title"], "text": answers[-1]["content"]} if answers else None


def weekly_summary_panel(p: dict):
    ui.section("Coach's weekly summary")
    if not me["consent_ai_coach"]:
        st.caption("Switch the AI coach on under Privacy & account to get a weekly summary.")
        return
    summary = latest_weekly_summary(api("GET", "/me/conversations") or [])
    if summary:
        # the text comes from the language model: escaped, so it can never inject HTML into the page
        text = html.escape(summary["text"]).replace("\n", "<br>")
        st.markdown(f'<div class="gc-panel"><div class="gc-muted" style="margin-bottom:6px;">'
                    f'{html.escape(summary["title"])}</div>{text}</div>', unsafe_allow_html=True)
    else:
        st.caption("No summary yet. The coach reads this page's numbers and writes three sentences about your week.")
    label = "Write a new summary" if summary else "Write my weekly summary"
    if st.button(label, icon=":material/auto_awesome:", disabled=not p.get("enough_data"),
                 help=None if p.get("enough_data") else "Needs at least 3 workouts."):
        with st.spinner("The coach is reading your week…"):
            if api("POST", "/me/coach/weekly-summary", timeout=300):
                st.rerun()
    st.caption("Saved under Coach as a conversation, so you can rate it there.")


def progress_page():
    ui.page_header("Your progress", f"Welcome back, {me['username']}. Goal: {me['goal']}.")
    weeks = st.segmented_control("Period", [4, 8, 12], default=4, format_func=lambda w: f"Last {w} weeks",
                                 label_visibility="collapsed") or 4
    p = api("GET", "/me/progress", params={"weeks": weeks})
    if not p or p["workouts"] == 0:
        st.info("No workouts in this period yet. Log your first one to see your progress here.")
        return
    days = p["days_since_last_trained"]
    gaps = neglected_muscles(p)          # muscle groups resting because of an injury are not counted
    if p.get("resting_muscles"):
        st.caption(f"Resting because of your injured area: {', '.join(p['resting_muscles'])}. These are not "
                   "called neglected and get no targets. If it hurts, see a doctor or physiotherapist.")
    trends = p["strength_trends"]
    c = p.get("consistency", {})
    target = c.get("weekly_target", 3)
    ui.cards([("Workouts", p["workouts"], f"in the last {weeks} weeks", False),
              ("This week", f"{c.get('this_week', 0)}/{target}", "training days vs your target",
               c.get("this_week", 0) >= target),
              ("Week streak", c.get("week_streak", 0), f"weeks in a row with {target}+ sessions",
               c.get("week_streak", 0) > 0),
              ("Cardio", f"{p.get('cardio_minutes', 0)} min",
               f"{p.get('cardio_sessions', 0)} sessions · {p.get('class_minutes', 0)} min of classes", False),
              ("Muscles to train", len(gaps), "not trained for 10+ days", bool(gaps))])
    if not p.get("enough_data"):
        st.info(f"You have logged {p['workouts']} workout{'s' if p['workouts'] != 1 else ''}. Trends, neglected "
                "muscles and the coach's advice become reliable after 3 workouts over about 10 days.",
                icon=":material/hourglass_top:")
    if gaps:
        ui.alert("<b>Not trained for 10+ days:</b> " + ", ".join(
            f"{m} ({days[m]} days)" if days[m] is not None else f"{m} (not in this period)" for m in gaps))

    weekly_summary_panel(p)

    left, right = st.columns([5, 4], gap="large")
    with left:
        ui.section("Muscle map")
        recent = st.toggle("Last 2 weeks only", value=True)
        share = p["volume_share_pct_last_2_weeks"] if recent else p["volume_share_pct"]
        st.markdown(ui.body_map(share, days), unsafe_allow_html=True)
        st.caption("Volume = reps × weight. The main muscle of an exercise counts fully, helper muscles half. "
                   "Hover a muscle for its numbers.")
    with right:
        ui.section("Recovery")
        rec = p["recovery_guideline"]
        ready = sorted(m for m, s in rec.items() if s == "ready")
        recovering = sorted(m for m, s in rec.items() if s == "recovering")
        st.markdown("".join(f'<span class="gc-chip red">{m}</span>' for m in recovering)
                    + ("<br><br>" if recovering else "")
                    + "".join(f'<span class="gc-chip">{m}</span>' for m in ready), unsafe_allow_html=True)
        st.caption("Red: trained less than 48 hours ago, still recovering. Grey: ready. A general guideline, "
                   "not a prediction.")
        ui.section("Training calendar")
        workouts: list[dict] = api("GET", "/me/workouts") or []
        trained = {}
        for w in workouts:
            d = date.fromisoformat(w["date"])
            trained[d] = ", ".join(filter(None, [trained.get(d), w.get("focus") or "workout"]))
        today = date.today()
        prev = today.replace(day=1) - timedelta(days=1)   # a day in last month
        cal_a, cal_b = st.columns(2)
        cal_a.markdown(ui.month_calendar(prev.year, prev.month, trained, today), unsafe_allow_html=True)
        cal_b.markdown(ui.month_calendar(today.year, today.month, trained, today), unsafe_allow_html=True)

    ui.section("Next session")
    targets = api("GET", "/me/next-session") or []
    if targets:
        st.dataframe(pd.DataFrame(targets)[["exercise", "last", "target", "reason"]],
                     width="stretch", hide_index=True, column_config={
                         "exercise": "Exercise", "last": "Last time", "target": "Next time",
                         "reason": st.column_config.TextColumn("Why", width="large")})
        st.caption(f"Weights: double progression for your goal ({me['goal']}): add a rep each session; at the top of "
                   "the rep range, add weight. Holds: +5 seconds. Cardio: +5 minutes, or one level harder from 45 "
                   "minutes. These targets are filled in when you add the exercise on Log workout.")
    else:
        st.caption("No exercises done in the last 10 days.")

    ui.section("Volume per muscle group")
    vol = pd.DataFrame([{"muscle": m, "share": v, "period": f"Last {weeks} weeks"}
                        for m, v in p["volume_share_pct"].items()]
                       + [{"muscle": m, "share": v, "period": "Last 2 weeks"}
                          for m, v in p["volume_share_pct_last_2_weeks"].items()])
    red_bars(vol.loc[vol["share"] > 0], "share", "muscle", color="period", height=330)

    ui.section("Strength per exercise")
    table = pd.DataFrame(trends).T
    if not table.empty:
        table = table.assign(trend=table["trend"].map(TREND_LABEL))
        st.dataframe(table, width="stretch", column_config={
            "est_1rm_first_week_kg": st.column_config.NumberColumn("First (kg)", format="%.1f"),
            "est_1rm_last_week_kg": st.column_config.NumberColumn("Latest (kg)", format="%.1f"),
            "change_pct": st.column_config.NumberColumn("Change", format="%.1f%%"),
            "last_done_days_ago": st.column_config.NumberColumn("Last done", format="%d days ago"),
            "trend": "Trend"})
        ids = {s["exercise"]: s["exercise_id"] for w in workouts for s in w["sets"]}
        exercise = st.selectbox("Progress over time", list(table.index))
        history = api("GET", f"/me/exercise-history/{ids[exercise]}") or []
        if history:
            df = pd.DataFrame(history)
            line = alt.Chart(df).mark_line(color=ui.RED, strokeWidth=3, point=alt.OverlayMarkDef(
                color=ui.RED, size=70, filled=True)).encode(
                x=alt.X("date:T", title=None, axis=alt.Axis(labelColor=ui.MUTED, gridColor=ui.BORDER, format="%d %b")),
                y=alt.Y("best_est_1rm_kg:Q", title="Estimated 1-rep max (kg)", scale=alt.Scale(zero=False),
                        axis=alt.Axis(labelColor=ui.MUTED, titleColor=ui.MUTED, gridColor=ui.BORDER)),
                tooltip=["date:T", alt.Tooltip("best_est_1rm_kg:Q", title="kg")])
            st.altair_chart(line.properties(height=260, background="transparent").configure_view(strokeWidth=0),
                            width="stretch")


FOCUS_OPTIONS = ["chest", "back", "shoulders", "arms", "legs", "core", "cardio", "mobility", "full body"]
MAX_PICKS = 15          # exercises added in one go
MAX_SETS = 100          # the API accepts at most 100 sets per workout

# One table per way of logging; each exercise goes to the table of its kind (worked out from the dataset).
TABLES = {
    "strength": {"title": "Weights and bodyweight", "kinds": ("weighted", "bodyweight"),
                 "columns": {"exercise": "object", "sets": "int64", "reps": "int64", "weight_kg": "float64"}},
    "holds": {"title": "Holds and stretches", "kinds": ("timed",),
              "columns": {"exercise": "object", "sets": "int64", "seconds": "int64"}},
    "cardio": {"title": "Cardio", "kinds": ("cardio",),
               "columns": {"exercise": "object", "minutes": "int64", "level": "int64"}},
    "classes": {"title": "Classes (yoga, Pilates, aerobics)", "kinds": ("activity",),
                "columns": {"exercise": "object", "minutes": "int64"}},
}
LOGGED_AS = {"weighted": "sets × reps × kg", "bodyweight": "sets × reps (0 kg = bodyweight)",
             "timed": "sets × seconds", "cardio": "minutes at a level (1–10)",
             "activity": "minutes (a class with its own MET)"}


def table_for(kind: str) -> str:
    return next(t for t, spec in TABLES.items() if kind in spec["kinds"])


def empty_table(t: str) -> pd.DataFrame:
    return pd.DataFrame({c: pd.Series(dtype=d) for c, d in TABLES[t]["columns"].items()})


def exercise_library() -> dict:
    """The whole library (free-exercise-db plus the classes) by name, fetched once per session."""
    if "library" not in st.session_state:
        st.session_state.library = {e["name"]: e for e in api("GET", "/exercises", params={"limit": 1000}) or []}
    return st.session_state.library


def current_table(t: str) -> pd.DataFrame:
    """A workout table including the edits the user made in it since it was last rebuilt."""
    df = st.session_state.get(f"plan_{t}", empty_table(t)).copy().reset_index(drop=True)
    changes = st.session_state.get(f"editor_{t}") or {}
    for i, cols in changes.get("edited_rows", {}).items():
        for col, value in cols.items():
            df.loc[int(i), col] = value
    df = df.drop(index=[i for i in changes.get("deleted_rows", []) if i in df.index])
    added = pd.DataFrame(changes.get("added_rows", []), columns=list(TABLES[t]["columns"]))
    return pd.concat([df, added], ignore_index=True) if not added.empty else df.reset_index(drop=True)


def set_tables(new_rows: dict[str, list[dict]]):
    """Append rows to the tables and rebuild them."""
    for t in TABLES:
        current = current_table(t)
        if new_rows.get(t):
            current = pd.concat([current, pd.DataFrame(new_rows[t])], ignore_index=True)
        st.session_state[f"plan_{t}"] = current
        st.session_state.pop(f"editor_{t}", None)


def clear_tables():
    for t in TABLES:
        st.session_state[f"plan_{t}"] = empty_table(t)
        st.session_state.pop(f"editor_{t}", None)


def new_row(name: str, kind: str, target: dict) -> dict:
    """A row for today's list, filled in with the next-session target when there is one."""
    if kind == "cardio":
        return {"exercise": name, "minutes": int(target.get("minutes") or 20), "level": int(target.get("level") or 5)}
    if kind == "activity":
        return {"exercise": name, "minutes": int(target.get("minutes") or 60)}
    if kind == "timed":
        return {"exercise": name, "sets": int(target.get("sets") or 3), "seconds": int(target.get("seconds") or 30)}
    return {"exercise": name, "sets": int(target.get("sets") or 3),
            "reps": int(target.get("reps") or (10 if kind == "bodyweight" else 8)),
            "weight_kg": float(target.get("weight_kg") or 0.0)}


def add_to_plan(names: list[str], targets: dict, library: dict):
    rows: dict[str, list] = {}
    for n in names:
        kind = library[n]["kind"]
        rows.setdefault(table_for(kind), []).append(new_row(n, kind, targets.get(n, {})))
    set_tables(rows)
    st.session_state.add_round = st.session_state.get("add_round", 0) + 1     # empties the pick lists
    st.rerun()


def describe_sets(sets: list[dict], kind: str | None = None) -> str:
    """'3 × 8 @ 77.5 kg', '3 × 15 (bodyweight)', '3 × 45 s', '30 min @ level 6' or '60 min' (a class)."""
    if not sets:
        return ""
    kind = kind or sets[0].get("kind")
    if kind == "activity":
        return f"{round(sum(s.get('duration_s') or 0 for s in sets) / 60)} min"
    if kind == "cardio" or any(s.get("level") for s in sets):
        minutes = round(sum(s.get("duration_s") or 0 for s in sets) / 60)
        return f"{minutes} min @ level {sets[0].get('level') or '?'}"
    if any(s.get("duration_s") for s in sets):
        return f"{len(sets)} × {min(s.get('duration_s') or 0 for s in sets)} s"
    top = max(s["weight_kg"] for s in sets)
    reps = min(s["reps"] for s in sets if s["weight_kg"] == top)
    return f"{len(sets)} × {reps} " + (f"@ {top:g} kg" if top else "(bodyweight)")


def last_session_text(exercise_id, kind: str | None = None):
    history = api("GET", f"/me/exercise-history/{exercise_id}") or []
    if not history:
        return "First time logging this exercise."
    last = history[-1]
    return f"Last time ({last['date']}): {describe_sets(last['sets'], kind)}"


def log_workout_page():
    ui.page_header("Log a workout", "Build today's list of exercises, then save the whole session at once.")
    saved = st.session_state.pop("last_saved", None)
    if saved:
        kcal = f" · about {saved['estimated_kcal']} kcal" if saved["estimated_kcal"] else ""
        st.success(f"Workout saved: {len(saved['sets'])} sets, {saved['total_volume_kg']:,.0f} kg total "
                   f"volume{kcal}.", icon=":material/check_circle:")
        for ex in saved["new_records"]:
            st.success(f"New personal best: {ex}", icon=":material/emoji_events:")

    library = exercise_library()
    workouts: list[dict] = api("GET", "/me/workouts") or []
    targets = {t["exercise"]: t for t in api("GET", "/me/next-session") or []}
    times_done, last_sets = {}, {}
    for w in workouts:                                   # newest first
        for s in w["sets"]:
            times_done[s["exercise"]] = times_done.get(s["exercise"], 0) + 1
            if s["exercise"] not in last_sets:
                last_sets[s["exercise"]] = [x for x in w["sets"] if x["exercise"] == s["exercise"]]
    for name, sets in last_sets.items():                 # older exercises: start from what was done last time
        if name not in targets:
            s0 = sets[0]
            targets[name] = {"sets": len(sets), "reps": s0["reps"], "weight_kg": s0["weight_kg"],
                             "seconds": s0.get("duration_s"), "level": s0.get("level"),
                             "minutes": round((s0.get("duration_s") or 0) / 60) or None}

    # ---- the session ----
    ui.section("Session")
    a, b, c, d = st.columns([3, 2, 2, 3])
    day = a.date_input("Date", date.today(), max_value=date.today())
    start = b.time_input("Start time", datetime.now().time().replace(second=0, microsecond=0), step=300)
    duration = c.number_input("Duration (min)", 1, 300, 60)
    rpe = d.slider("How hard was it? (RPE 1–10)", 1, 10, 7)
    focus = st.pills("Focus of the day", FOCUS_OPTIONS, selection_mode="multi", key="focus") or []

    # ---- adding exercises ----
    ui.section("Add exercises")
    suggest_tab, search_tab, copy_tab = st.tabs(["Suggestions", f"Search all {len(library)}", "Copy a past workout"])
    with suggest_tab:
        muscles = {m for f in focus for m in ui.FOCUS_GROUPS.get(f, [])}
        if "full body" in focus:
            muscles = {m for group in ui.FOCUS_GROUPS.values() for m in group}
        if not muscles and "cardio" not in focus and "mobility" not in focus:
            st.caption("Pick the focus of the day above to see exercises for it.")
        else:
            def fits(e):
                if e["kind"] == "cardio":
                    return "cardio" in focus
                if e["kind"] == "activity":        # yoga and Pilates for mobility; aerobics, step and Zumba for cardio
                    cardio_class = (e.get("met") or 0) >= 5
                    return ("cardio" in focus) if cardio_class else ("mobility" in focus)
                if e["kind"] == "timed":
                    return "mobility" in focus
                return any(m in muscles for m in e["primary_muscles"].split("; "))
            # injured areas (Profile): no exercise that works them, as main or helper muscle
            resting = resting_muscles(me.get("injured_areas"))
            safe = lambda e: not loads_resting_muscles(e["primary_muscles"], e["secondary_muscles"], resting)
            if resting:
                st.caption(f"Leaving out exercises that work your injured area ({', '.join(me['injured_areas'])}). "
                           "Change this on the Profile page. If it hurts, see a doctor or physiotherapist.")
            yours = sorted((n for n in times_done if n in library and fits(library[n]) and safe(library[n])),
                           key=lambda n: -times_done[n])
            # exercise difficulty follows the experience level in the profile; advanced users also get
            # powerlifting and Olympic lifts, unless they are 50 or older (no expert exercises then)
            levels = suggested_levels(me.get("experience"), me.get("age"))
            if me.get("experience") == "advanced" and "expert" not in levels:
                st.caption(f"From age {CAREFUL_AGE} the suggestions leave out the hardest (expert) exercises, "
                           "to be careful. You can still find them under Search.")
            lifts = ("strength", "powerlifting", "olympic weightlifting") if "expert" in levels else ("strength",)
            common = [n for n, e in library.items() if fits(e) and safe(e) and n not in yours and (
                e["kind"] in ("cardio", "activity", "timed")
                or (e["category"] in lifts and e["level"] in levels
                    and e["equipment"] in ("barbell", "dumbbell", "cable", "machine", "body only")))]
            # whole classes first (yoga, Zumba), then cardio machines, then single exercises and stretches
            common.sort(key=lambda n: {"activity": 0, "cardio": 1}.get(library[n]["kind"], 2))
            picks = st.multiselect("Exercises for " + ", ".join(focus), yours + common,
                                   format_func=lambda n: f"★ {n}" if n in yours else (
                                       f"{n}  ·  {library[n]['level']}" if library[n].get("level") else n),
                                   placeholder=f"Choose one or more (★ = you did it before; suited to your "
                                               f"{me.get('experience') or 'intermediate'} level)",
                                   key=f"suggest_{st.session_state.get('add_round', 0)}")
            if len(picks) > MAX_PICKS:
                st.warning(f"That is {len(picks)} exercises. Add at most {MAX_PICKS} at a time.")
            if st.button("Add to workout", key="add_suggested", type="primary",
                         disabled=not picks or len(picks) > MAX_PICKS, icon=":material/playlist_add:"):
                add_to_plan(picks, targets, library)
    with search_tab:
        query = st.text_input("Search exercise or muscle", placeholder="e.g. bench, bike, plank, yoga, biceps")
        words = query.lower().split()
        hits = [n for n, e in library.items()
                if words and all(w in n or w in e["primary_muscles"] for w in words)][:60]
        injured = resting_muscles(me.get("injured_areas"))
        picks = st.multiselect("Results", hits, placeholder="Choose one or more",
                               format_func=lambda n: f"{n}  ·  {LOGGED_AS[library[n]['kind']]}" + (
                                   "  ·  ⚠ works your injured area" if loads_resting_muscles(
                                       library[n]["primary_muscles"], library[n]["secondary_muscles"], injured)
                                   else ""),
                               key=f"search_{st.session_state.get('add_round', 0)}") if words else []
        if len(picks) > MAX_PICKS:
            st.warning(f"That is {len(picks)} exercises. Add at most {MAX_PICKS} at a time.")
        if words and not hits:
            st.info("No exercise found. Try a shorter word.")
        if st.button("Add to workout", key="add_searched", type="primary",
                     disabled=not picks or len(picks) > MAX_PICKS, icon=":material/playlist_add:"):
            add_to_plan(picks, targets, library)
    with copy_tab:
        if not workouts:
            st.caption("No earlier workouts yet.")
        else:
            past = st.selectbox("Earlier workout", workouts, format_func=lambda w: (
                f"{w['date']}{' ' + w['start_time'][:5] if w.get('start_time') else ''} · "
                f"{w.get('focus') or 'no focus'} · {len({s['exercise'] for s in w['sets']})} exercises"))
            if past and st.button("Copy its exercises", icon=":material/content_copy:"):
                rows: dict[str, list] = {}
                for name in dict.fromkeys(s["exercise"] for s in past["sets"]):
                    sets = [s for s in past["sets"] if s["exercise"] == name]
                    kind = sets[0]["kind"]
                    copied = {"sets": len(sets), "reps": sets[0]["reps"],
                              "weight_kg": max(s["weight_kg"] for s in sets),
                              "seconds": min(s.get("duration_s") or 30 for s in sets), "level": sets[0].get("level"),
                              "minutes": round(sum(s.get("duration_s") or 0 for s in sets) / 60) or None}
                    rows.setdefault(table_for(kind), []).append(new_row(name, kind, copied))
                set_tables(rows)
                st.rerun()

    # ---- the lists ----
    ui.section("Today's workout")
    edited = {}
    for t, spec in TABLES.items():
        df = st.session_state.get(f"plan_{t}", empty_table(t))
        if t != "strength" and df.empty and not st.session_state.get(f"editor_{t}"):
            continue
        options = sorted(n for n, e in library.items() if e["kind"] in spec["kinds"])
        config = {"exercise": st.column_config.SelectboxColumn("Exercise", options=options, required=True,
                                                               width="large")}
        if t == "strength":
            config |= {"sets": st.column_config.NumberColumn("Sets", min_value=1, max_value=10, step=1, default=3,
                                                             required=True),
                       "reps": st.column_config.NumberColumn("Reps", min_value=1, max_value=100, step=1, default=8,
                                                             required=True),
                       "weight_kg": st.column_config.NumberColumn("kg (0 = bodyweight)", min_value=0.0,
                                                                  max_value=500.0, step=2.5, default=0.0,
                                                                  format="%.1f")}
        elif t == "holds":
            config |= {"sets": st.column_config.NumberColumn("Sets", min_value=1, max_value=10, step=1, default=3,
                                                             required=True),
                       "seconds": st.column_config.NumberColumn("Seconds per set", min_value=5, max_value=600,
                                                                step=5, default=30, required=True)}
        elif t == "cardio":
            config |= {"minutes": st.column_config.NumberColumn("Minutes", min_value=1, max_value=300, step=1,
                                                                default=20, required=True),
                       "level": st.column_config.NumberColumn("Level (1–10)", min_value=1, max_value=10, step=1,
                                                              default=5, required=True)}
        else:
            config |= {"minutes": st.column_config.NumberColumn("Minutes", min_value=1, max_value=300, step=1,
                                                                default=60, required=True)}
        st.markdown(f"**{spec['title']}** · <span class='gc-muted'>{' / '.join(LOGGED_AS[k] for k in spec['kinds'])}"
                    f"</span>", unsafe_allow_html=True)
        out = st.data_editor(df, key=f"editor_{t}", num_rows="dynamic", hide_index=True, width="stretch",
                             column_config=config)
        out = out.dropna(subset=["exercise"])
        edited[t] = out[out["exercise"].isin(options)]

    strength = edited.get("strength", empty_table("strength"))
    holds = edited.get("holds", empty_table("holds"))
    cardio = edited.get("cardio", empty_table("cardio"))
    classes = edited.get("classes", empty_table("classes"))
    names = list(dict.fromkeys([*strength["exercise"], *holds["exercise"], *cardio["exercise"],
                                *classes["exercise"]]))
    if not names:
        st.caption("Add exercises above, or click the empty row of the table to type one in. Cardio, holds and "
                   "classes such as yoga get their own table with minutes or seconds when you add them.")
        return

    n_sets = int(strength["sets"].fillna(0).sum() + holds["sets"].fillna(0).sum()) + len(cardio) + len(classes)
    bw_part = BODYWEIGHT_SHARE * (me["weight_kg"] or 0)
    volume = float(sum((r.sets or 0) * (r.reps or 0) * ((r.weight_kg or 0) + (
        bw_part if library[r.exercise]["kind"] == "bodyweight" else 0)) for r in strength.itertuples()))
    cardio_parts = [(float(r.minutes or 0), int(r.level or 5)) for r in cardio.itertuples()]
    class_parts = [(float(r.minutes or 0), float(library[r.exercise].get("met") or 2.3)) for r in classes.itertuples()]
    kcal = estimate_kcal(me["weight_kg"], duration, rpe, cardio_parts, class_parts, lifting=not strength.empty)
    timed_minutes = sum(m for m, _ in cardio_parts) + sum(m for m, _ in class_parts)
    ui.cards([("Exercises", len(names), ", ".join(focus) or "no focus chosen", False),
              ("Sets", n_sets, "in this workout", False),
              ("Cardio and classes", f"{timed_minutes:.0f} min", "minutes", False),
              ("Volume", f"{volume:,.0f} kg", "reps × weight (bodyweight ≈ 65%)", False),
              ("Calories", f"≈{kcal}" if kcal else "–", "MET-formula estimate", False)])

    with st.expander("About these exercises", expanded=True, icon=":material/info:"):
        cols = st.columns(2)
        for i, name in enumerate(names):
            e = library[name]
            cols[i % 2].markdown(ui.exercise_card(name, e["primary_muscles"], e["secondary_muscles"], e["equipment"],
                                                  e["level"], e["category"], last_session_text(e["id"], e["kind"]),
                                                  e.get("description"), LOGGED_AS[e["kind"]]),
                                 unsafe_allow_html=True)

    a, b = st.columns([1, 3])
    if a.button("Clear list", icon=":material/delete_sweep:", width="stretch"):
        clear_tables()
        st.rerun()
    if n_sets > MAX_SETS:
        st.error(f"A workout can hold at most {MAX_SETS} sets; this one has {n_sets}. Remove some rows or sets.")
    if b.button(f"Save workout · {n_sets} sets", type="primary", icon=":material/save:", width="stretch",
                disabled=n_sets > MAX_SETS):
        sets = ([{"exercise_id": library[r.exercise]["id"], "reps": int(r.reps), "weight_kg": float(r.weight_kg or 0)}
                 for r in strength.itertuples() for _ in range(int(r.sets))]
                + [{"exercise_id": library[r.exercise]["id"], "duration_s": int(r.seconds)}
                   for r in holds.itertuples() for _ in range(int(r.sets))]
                + [{"exercise_id": library[r.exercise]["id"], "duration_s": int(r.minutes) * 60, "level": int(r.level)}
                   for r in cardio.itertuples()]
                + [{"exercise_id": library[r.exercise]["id"], "duration_s": int(r.minutes) * 60}
                   for r in classes.itertuples()])
        result = api("POST", "/me/workouts", json={
            "date": str(day), "start_time": start.strftime("%H:%M"), "focus": ", ".join(focus) or None,
            "duration_min": duration, "rpe": rpe, "sets": sets})
        if result:
            clear_tables()
            st.session_state.last_saved = result
            st.rerun()


def history_page():
    ui.page_header("Workout history", "Every session you logged. Calories are MET-formula estimates.")
    workouts: list[dict] = api("GET", "/me/workouts") or []
    if not workouts:
        st.info("No workouts yet. Log your first one on the Log workout page.")
        return
    total_volume = sum(w["total_volume_kg"] for w in workouts)
    total_kcal = sum(w["estimated_kcal"] or 0 for w in workouts)
    cardio_min = sum((s.get("duration_s") or 0) for w in workouts for s in w["sets"] if s["kind"] == "cardio") / 60
    ui.cards([("Sessions", len(workouts), "logged in total", False),
              ("Total volume", f"{total_volume / 1000:,.1f} t", "reps × weight", False),
              ("Cardio", f"{cardio_min:,.0f} min", "in total", False),
              ("Calories", f"≈{total_kcal:,}", "estimated with the MET formula", False)])
    for w in workouts:
        names = list(dict.fromkeys(s["exercise"] for s in w["sets"]))
        summary = pd.DataFrame([{"exercise": n, "done": describe_sets([s for s in w["sets"] if s["exercise"] == n])}
                                for n in names])
        kcal = f" · ≈{w['estimated_kcal']} kcal" if w["estimated_kcal"] else ""
        when = f"{w['date']}{' ' + w['start_time'][:5] if w.get('start_time') else ''}"
        focus = f" · {w['focus']}" if w.get("focus") else ""
        title = (f"{when}{focus} · {len(names)} exercises · {w['total_volume_kg']:,.0f} kg · "
                 f"{w['duration_min'] or '?'} min · RPE {w['rpe'] or '?'}{kcal}")
        with st.expander(title, icon=":material/fitness_center:"):
            st.dataframe(summary, width="stretch", hide_index=True,
                         column_config={"exercise": "Exercise", "done": "What you did"})
            if st.button("Delete workout", key=f"del{w['id']}", icon=":material/delete:"):
                api("DELETE", f"/me/workouts/{w['id']}")
                st.rerun()


FEEDBACK_REASONS = ["wrong facts", "not relevant", "unsafe advice", "unclear", "other"]


def answer_feedback(m: dict):
    """Thumbs up or down under an answer; a thumbs down asks why. Stored with the answer."""
    fb = m.get("feedback")
    if fb:
        why = f" ({fb['reason']})" if fb.get("reason") else ""
        icon = ":material/thumb_up:" if fb["rating"] > 0 else ":material/thumb_down:"
        st.caption(f"{icon} You rated this answer {'helpful' if fb['rating'] > 0 else 'not helpful'}{why}. Thanks!")
        return
    vote = st.feedback("thumbs", key=f"vote_{m['id']}")
    if vote == 1:
        if api("PUT", f"/me/coach/messages/{m['id']}/feedback", json={"rating": 1}):
            st.rerun()
    elif vote == 0:
        with st.form(f"why_{m['id']}", border=False):
            a, b = st.columns([1, 2])
            reason = a.selectbox("What was wrong?", FEEDBACK_REASONS)
            comment = b.text_input("Comment (optional)", max_chars=500)
            if st.form_submit_button("Send feedback"):
                if api("PUT", f"/me/coach/messages/{m['id']}/feedback",
                       json={"rating": -1, "reason": reason, "comment": comment or None}):
                    st.rerun()


def coach_page():
    ui.page_header("Coach", "Ask about your own training. The app calculates; the AI explains.")
    if not me["consent_ai_coach"]:
        st.info("The AI coach is switched off for your account, so none of your data is given to the model.")
        if st.button("Switch the AI coach on", type="primary", icon=":material/smart_toy:"):
            if api("PUT", "/me/consent", json={"ai_coach": True}):
                st.rerun()
        return
    avatars = {"user": ":material/person:", "assistant": ":material/fitness_center:"}
    convs = api("GET", "/me/conversations") or []
    cid = st.session_state.get("conv_id")
    if cid not in {c["id"] for c in convs}:
        cid = st.session_state.conv_id = None

    side, main = st.columns([1, 3], gap="large")
    with side:
        if st.button("New conversation", icon=":material/add_comment:", width="stretch", type="primary"):
            st.session_state.conv_id = None
            st.rerun()
        if convs:
            ui.section("Your conversations")
        for c in convs[:15]:
            title = c["title"] if len(c["title"]) <= 32 else c["title"][:31] + "…"
            if st.button(title, key=f"conv_{c['id']}", width="stretch",
                         icon=":material/chat:" if c["id"] == cid else ":material/chat_bubble_outline:"):
                st.session_state.conv_id = c["id"]
                st.rerun()

    with main:
        messages = api("GET", f"/me/conversations/{cid}") if cid else []
        if not messages:
            st.markdown('<div class="gc-panel">Your coach reads the progress numbers the app calculated for you: '
                        'neglected muscles, strength trends and recovery. It runs on this computer and does not give '
                        'medical advice. Pick a question or type your own.</div>', unsafe_allow_html=True)
            st.write("")
            for row in (SUGGESTED_QUESTIONS[:2], SUGGESTED_QUESTIONS[2:]):
                for col, q in zip(st.columns(2), row):
                    if col.button(q, width="stretch", icon=":material/chat_bubble:"):
                        st.session_state.ask = q
                        st.rerun()
        for m in messages or []:
            with st.chat_message(m["role"], avatar=avatars[m["role"]]):
                st.markdown(m["content"])
                if m["role"] == "assistant":
                    seconds = f" · {m['latency_ms'] / 1000:.1f} s" if m.get("latency_ms") is not None else ""
                    if (m.get("model") or "").startswith("template"):
                        st.caption(":material/cloud_off: The AI coach was offline (is Ollama running?), so this is "
                                   "the app's own summary of your numbers, not an AI answer.")
                    else:
                        st.caption(f"{m.get('model') or '?'} · prompt {m.get('prompt_version') or '?'}{seconds}")
                    answer_feedback(m)
                    if m.get("context"):
                        with st.expander("What the coach saw", icon=":material/visibility:"):
                            st.caption("No username, age, height, weight or gender is sent to the model.")
                            st.json(m["context"], expanded=False)
        if cid and st.button("Delete this conversation", icon=":material/delete:"):
            if api("DELETE", f"/me/conversations/{cid}"):
                st.session_state.conv_id = None
                st.rerun()

        question = st.session_state.pop("ask", None)
        if question:
            with st.chat_message("user", avatar=avatars["user"]):
                st.markdown(question)
            with st.chat_message("assistant", avatar=avatars["assistant"]), \
                    st.spinner("Thinking… (the first answer can take a while)"):
                reply = api("POST", "/me/coach", timeout=300, json={"question": question, "conversation_id": cid})
            if reply:
                st.session_state.conv_id = reply["conversation_id"]
                st.rerun()
    st.caption("The coach can make mistakes. For pain or injuries, see a doctor or physiotherapist.")
    typed = st.chat_input("Ask your coach…")
    if typed:
        st.session_state.ask = typed
        st.rerun()


def profile_page():
    ui.page_header("Training profile", "Used for your calorie estimates; your goal and level also guide the coach.")
    with st.form("profile"):
        a, b = st.columns(2)
        age = a.number_input("Age", 16, 100, int(me["age"]))
        genders = [NOT_SAID, *GENDERS]
        gender = b.selectbox("Gender (optional)", genders, genders.index(me["gender"] or NOT_SAID))
        height = a.number_input("Height in cm (optional)", 100.0, 250.0,
                                float(me["height_cm"]) if me["height_cm"] else None, step=1.0, placeholder="optional")
        weight = b.number_input("Weight (kg)", 30.0, 300.0, float(me["weight_kg"]), step=0.5)
        goal = a.selectbox("Goal", GOALS, GOALS.index(me["goal"]))
        level = b.selectbox("Experience", LEVELS, LEVELS.index(me["experience"]))
        target = a.slider("Training days per week (your target)", 1, 7, int(me.get("weekly_target") or 3))
        if st.form_submit_button("Save", type="primary"):
            if api("PUT", "/me", json={"age": age, "gender": None if gender == NOT_SAID else gender,
                                       "height_cm": height, "weight_kg": weight,
                                       "goal": goal, "experience": level, "weekly_target": target}):
                st.success("Saved")

    ui.section("Injured or painful areas")
    st.caption("Mark an area and the app stops suggesting exercises that work it, and leaves it out of your targets "
               "and the coach's advice. The AI never sees what you mark here. This is not medical advice: if "
               "something hurts, see a doctor or physiotherapist.")
    current = me.get("injured_areas") or []
    areas = st.multiselect("Areas", list(INJURY_AREAS), default=current, placeholder="None")
    if st.button("Save areas", disabled=areas == current, icon=":material/healing:"):
        if api("PUT", "/me/injuries", json={"areas": areas}):
            st.rerun()


def privacy_page():
    ui.page_header("Privacy & account", "Your consent, your data and your password.")
    with st.expander("Privacy notice", icon=":material/policy:"):
        st.markdown(PRIVACY_NOTICE)

    if me["goal"]:
        ui.section("Consent")
        given = (me["consent_health_at"] or "")[:10]
        st.markdown(f'<div class="gc-panel">Training data: consent given on <b>{given}</b> (privacy notice version '
                    f'{me["consent_version"]}). To withdraw it, delete your account below.</div>',
                    unsafe_allow_html=True)
        st.write("")
        coach_on = st.toggle("Use the AI coach", value=me["consent_ai_coach"],
                             help="When off, the coach is disabled and none of your data is given to the model.")
        if coach_on != me["consent_ai_coach"]:
            if api("PUT", "/me/consent", json={"ai_coach": coach_on}):
                st.rerun()

    a, b = st.columns(2, gap="large")
    with a:
        ui.section("Your data")
        st.caption("Everything the app stores about you, as a JSON file (your right of access).")
        export = api("GET", "/me/export")
        if export:
            st.download_button("Download all my data", json.dumps(export, indent=2), icon=":material/download:",
                               file_name=f"gym_coach_{me['username']}.json", mime="application/json")
    with b:
        if not me["is_demo"]:
            ui.section("Change password")
            with st.form("password", clear_on_submit=True):
                current = st.text_input("Current password", type="password")
                new = st.text_input("New password", type="password")
                repeat = st.text_input("Repeat new password", type="password")
                if st.form_submit_button("Change password"):
                    if new != repeat:
                        st.error("The new passwords do not match.")
                    elif api("PUT", "/me/password", json={"current_password": current, "new_password": new}):
                        st.success("Password changed. Other devices have been signed out.")

    if not me["is_demo"]:
        ui.section("Delete account")
        with st.form("delete"):
            st.write("This permanently removes your account and every workout you logged. It cannot be undone.")
            password = st.text_input("Type your password to confirm", type="password")
            if st.form_submit_button("Delete my account", type="primary"):
                if api("POST", "/me/delete", json={"password": password}):
                    log_out_locally("Your account and all your data have been deleted.")
                    st.rerun()


def admin_page():
    ui.page_header("Admin", "Manage accounts. Admins cannot see anyone's workouts or body data.")
    stats = api("GET", "/admin/stats")
    if stats:
        ui.cards([(name.replace("_", " ").capitalize(), value, "", name == "active_sessions")
                  for name, value in stats.items()])

    users = api("GET", "/admin/users") or []
    ui.section("Accounts")
    st.dataframe(pd.DataFrame(users).set_index("id"), width="stretch")

    ui.section("Manage an account")
    others = [u for u in users if u["id"] != me["id"]]
    if not others:
        st.info("There are no other accounts yet.")
    else:
        target = st.selectbox("Account", others, format_func=lambda u: f"{u['username']} ({u['role']})")
        assert target is not None                    # the list is not empty, so something is always selected
        a, b, c = st.columns(3)
        new_role = "user" if target["role"] == "admin" else "admin"
        if a.button(f"Make {new_role}", width="stretch", icon=":material/manage_accounts:"):
            if api("PUT", f"/admin/users/{target['id']}/role", json={"role": new_role}):
                st.rerun()
        if b.button("Unlock", width="stretch", disabled=not target["locked"], icon=":material/lock_open:"):
            if api("POST", f"/admin/users/{target['id']}/unlock"):
                st.rerun()
        with c:
            confirm = st.checkbox(f"Yes, delete {target['username']}")
            if st.button("Delete account", width="stretch", disabled=not confirm, type="primary",
                         icon=":material/person_remove:"):
                if api("DELETE", f"/admin/users/{target['id']}"):
                    st.rerun()

    ui.section("Coach quality")
    st.caption("How users rate the coach's answers, per model and prompt version. Totals only: admins never see "
               "the questions, the answers or who asked them.")
    quality = api("GET", "/admin/coach-quality") or []
    if quality:
        q = pd.DataFrame(quality)
        q["helpful %"] = (q["helpful"] / q["rated"].where(q["rated"] > 0) * 100).round(0)
        q["reasons"] = q["reasons"].map(lambda r: ", ".join(f"{k}: {v}" for k, v in r.items())
                                        if isinstance(r, dict) and r else "–")
        st.dataframe(q[["model", "prompt_version", "answers", "rated", "helpful", "not_helpful", "helpful %",
                        "avg_latency_ms", "reasons"]], width="stretch", hide_index=True)
    else:
        st.info("No coach answers yet.")

    ui.section("Audit log")
    st.caption("Account events and admin actions. Contains usernames, never training data.")
    audit = api("GET", "/admin/audit") or []
    if audit:
        st.dataframe(pd.DataFrame(audit), width="stretch", hide_index=True)


# ---------------- navigation ----------------
st.logo(str(ROOT / "app" / "assets" / "logo.svg"), size="large")
training = [st.Page(progress_page, title="Progress", icon=":material/monitoring:", url_path="progress", default=True),
            st.Page(log_workout_page, title="Log workout", icon=":material/add_circle:", url_path="log"),
            st.Page(history_page, title="History", icon=":material/history:", url_path="history"),
            st.Page(coach_page, title="Coach", icon=":material/smart_toy:", url_path="coach")] if me["goal"] else []
account = ([st.Page(profile_page, title="Profile", icon=":material/person:", url_path="profile")] if me["goal"] else []) \
    + [st.Page(privacy_page, title="Privacy & account", icon=":material/shield_person:", url_path="privacy",
               default=not me["goal"])]
sections = {"Training": training, "Account": account} if training else {"Account": account}
if me["role"] == "admin":
    sections["Admin"] = [st.Page(admin_page, title="Admin", icon=":material/admin_panel_settings:", url_path="admin")]
page = st.navigation(sections)

with st.sidebar:
    ui.user_badge(me["username"], me["role"], me["is_demo"])
    if me["is_demo"]:
        st.caption("Demo account: deleted when you log out.")
    if st.button("Log out", width="stretch", icon=":material/logout:"):
        api("POST", "/auth/logout")
        log_out_locally("You are logged out.")
        st.rerun()

page.run()
