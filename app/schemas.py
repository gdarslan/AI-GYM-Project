"""Request and response shapes. Input checks live here, so impossible values never reach the database."""
import datetime as dt
from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

Gender = Literal["male", "female", "other"]
Goal = Literal["build muscle", "get stronger", "lose fat", "general fitness"]
Experience = Literal["beginner", "intermediate", "advanced"]
Role = Literal["user", "admin"]
# body areas the user can mark as injured (the same keys as INJURY_AREAS in src/progress.py, checked by a test)
InjuryArea = Literal["shoulder", "elbow / arm", "wrist / hand", "chest", "neck / upper back", "lower back", "hip",
                     "knee", "ankle / calf"]
USERNAME_PATTERN = r"^[A-Za-z0-9_.-]{3,30}$"
CONSENT_VERSION = "1.2"          # bump when the privacy notice changes, so users can be asked again
# 1.2: gender and height optional; usernames removed from the audit log on deletion; audit entries in the export


# ---------------- profile and accounts ----------------
class ProfileIn(BaseModel):
    age: int = Field(ge=16, le=100)
    # optional (data minimisation): no calculation uses gender or height, so the app does not require them
    gender: Gender | None = None
    height_cm: float | None = Field(default=None, ge=100, le=250)
    weight_kg: float = Field(ge=30, le=300)
    goal: Goal
    experience: Experience
    weekly_target: int = Field(default=3, ge=1, le=7)


class RegisterIn(ProfileIn):
    username: str = Field(pattern=USERNAME_PATTERN)
    password: str = Field(max_length=128)
    consent_health_data: bool          # required: must be true
    consent_ai_coach: bool = False     # optional


class LoginIn(BaseModel):
    username: str = Field(max_length=30)
    password: str = Field(max_length=128)


class PasswordChangeIn(BaseModel):
    current_password: str = Field(max_length=128)
    new_password: str = Field(max_length=128)


class PasswordConfirmIn(BaseModel):
    password: str = Field(max_length=128)


class ConsentIn(BaseModel):
    ai_coach: bool


class InjuriesIn(BaseModel):
    """Injured or painful body areas; an empty list clears them."""
    areas: list[InjuryArea] = Field(default_factory=list, max_length=9)


class MeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: Role
    is_demo: bool
    created_at: datetime | None
    consent_health_at: datetime | None
    consent_ai_coach: bool
    consent_version: str | None
    age: int | None
    gender: Gender | None
    height_cm: float | None
    weight_kg: float | None
    goal: Goal | None
    experience: Experience | None
    weekly_target: int | None = None
    injured_areas: list[str] = []

    @field_validator("injured_areas", mode="before")
    @classmethod
    def split_areas(cls, v):
        """Stored as one "; "-separated text; given back as a list."""
        if isinstance(v, str):
            return [a for a in v.split("; ") if a]
        return v or []

    @computed_field
    @property
    def consent_current(self) -> bool:
        """False if the user agreed to an older privacy notice: the app then asks again."""
        return self.consent_version == CONSENT_VERSION


class TokenOut(BaseModel):
    token: str
    expires_at: datetime
    user: MeOut


# ---------------- workouts ----------------
class SetIn(BaseModel):
    """One set. Which fields are needed depends on the exercise: reps for weights and bodyweight, duration_s
    for holds and cardio (plus a level for cardio). The API checks this per exercise."""
    exercise_id: str
    reps: int = Field(default=0, ge=0, le=100)
    weight_kg: float = Field(default=0, ge=0, le=500)      # extra weight on bodyweight exercises
    duration_s: int | None = Field(default=None, ge=1, le=6 * 3600)
    level: int | None = Field(default=None, ge=1, le=10)


class WorkoutIn(BaseModel):
    date: date
    start_time: time | None = None
    focus: str | None = Field(default=None, max_length=80)
    duration_min: int | None = Field(default=None, ge=1, le=300)
    rpe: int | None = Field(default=None, ge=1, le=10)
    sets: list[SetIn] = Field(min_length=1, max_length=100)

    @field_validator("date")
    @classmethod
    def not_in_future(cls, v: dt.date) -> dt.date:     # dt.date: inside this class, "date" is the field
        if v > dt.date.today():
            raise ValueError("workout date cannot be in the future")
        return v


class SetOut(BaseModel):
    exercise_id: str
    exercise: str
    kind: str
    set_number: int
    reps: int
    weight_kg: float
    duration_s: int | None = None
    level: int | None = None


class WorkoutOut(BaseModel):
    id: int
    date: date
    start_time: time | None = None
    focus: str | None = None
    duration_min: int | None
    rpe: int | None
    sets: list[SetOut]
    total_volume_kg: float
    estimated_kcal: int | None          # MET formula, see src/calories.py
    new_records: list[str] = []         # only filled when a workout is logged


class ExerciseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    primary_muscles: str
    secondary_muscles: str
    equipment: str
    level: str
    category: str
    kind: str                            # weighted, bodyweight, timed, cardio or activity
    description: str | None = None
    met: float | None = None             # classes only


# ---------------- coach ----------------
class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class CoachIn(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    conversation_id: int | None = None   # continue a saved conversation; empty = start a new one
    history: list[ChatTurn] = Field(default=[], max_length=20)     # only used without a conversation_id


class CoachOut(BaseModel):
    answer: str
    model: str
    prompt_version: str
    context: dict                        # exactly what the model was given
    conversation_id: int
    message_id: int
    latency_ms: int


FeedbackReason = Literal["wrong facts", "not relevant", "unsafe advice", "unclear", "other"]


class FeedbackIn(BaseModel):
    rating: Literal[1, -1]
    reason: FeedbackReason | None = None
    comment: str | None = Field(default=None, max_length=500)


class FeedbackOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    rating: int
    reason: str | None
    comment: str | None


class MessageOut(BaseModel):
    id: int
    time: datetime
    role: Literal["user", "assistant"]
    content: str
    model: str | None = None
    prompt_version: str | None = None
    latency_ms: int | None = None
    context: dict | None = None
    feedback: FeedbackOut | None = None


class ConversationOut(BaseModel):
    id: int
    started_at: datetime
    title: str
    messages: int


class CoachQualityOut(BaseModel):
    """Totals per model and prompt version; no questions, answers or users."""
    model: str
    prompt_version: str
    answers: int
    rated: int
    helpful: int
    not_helpful: int
    avg_latency_ms: int | None
    reasons: dict


# ---------------- admin ----------------
class AccountOut(BaseModel):
    """What an admin sees: account details only, never body or training data."""
    id: int
    username: str
    role: Role
    is_demo: bool
    created_at: datetime | None
    last_login_at: datetime | None
    locked: bool
    workouts: int


class RoleIn(BaseModel):
    role: Role


class AuditOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    time: datetime
    actor: str
    action: str
    target: str
