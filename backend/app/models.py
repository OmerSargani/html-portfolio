from __future__ import annotations

from datetime import datetime, date
from enum import Enum
from typing import Optional

from sqlmodel import SQLModel, Field
from sqlalchemy import Column
from sqlalchemy.dialects.sqlite import JSON


class GoalEnum(str, Enum):
    strength = "strength"
    hypertrophy = "hypertrophy"
    endurance = "endurance"
    power = "power"


class SyncStateEnum(str, Enum):
    pending = "pending"
    synced = "synced"
    failed = "failed"


class GroupTypeEnum(str, Enum):
    superset = "superset"
    circuit = "circuit"


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True)
    password_hash: Optional[str] = None
    auth_provider: Optional[str] = None
    settings: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)


class Exercise(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    primary_muscle: Optional[str] = Field(default=None, index=True)
    secondary_muscles: Optional[list] = Field(default=None, sa_column=Column(JSON))
    equipment: Optional[str] = Field(default=None, index=True)
    difficulty: Optional[str] = Field(default=None)
    video_url: Optional[str] = Field(default=None)
    tips: Optional[list] = Field(default=None, sa_column=Column(JSON))
    created_by: Optional[int] = Field(default=None, foreign_key="user.id")


class Template(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    name: str
    goal: Optional[GoalEnum] = Field(default=None)
    notes: Optional[str] = Field(default=None)
    is_public: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TemplateExercise(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    template_id: int = Field(foreign_key="template.id", index=True)
    exercise_id: int = Field(foreign_key="exercise.id")
    order_index: int = Field(default=0, index=True)
    group_id: Optional[str] = Field(default=None, index=True)
    group_type: Optional[GroupTypeEnum] = Field(default=None)

    prescription: Optional[dict] = Field(default=None, sa_column=Column(JSON))


class WorkoutSession(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    template_id: Optional[int] = Field(default=None, foreign_key="template.id")
    started_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    completed_at: Optional[datetime] = Field(default=None, index=True)
    notes: Optional[str] = Field(default=None)
    device_origin: Optional[str] = Field(default=None)
    is_offline: bool = Field(default=False)
    sync_state: Optional[SyncStateEnum] = Field(default=None)


class WorkoutSet(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="workoutsession.id", index=True)
    exercise_id: int = Field(foreign_key="exercise.id", index=True)
    order_index: int = Field(default=0, index=True)
    group_id: Optional[str] = Field(default=None, index=True)
    is_warmup: bool = Field(default=False)

    target: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    actual: Optional[dict] = Field(default=None, sa_column=Column(JSON))


class ProgressMetric(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    exercise_id: int = Field(foreign_key="exercise.id", index=True)
    metric_date: date = Field(index=True)
    one_rm_est: Optional[float] = Field(default=None)
    total_volume: float = Field(default=0)
    best_set_weight: Optional[float] = Field(default=None)
    best_reps: Optional[int] = Field(default=None)


class AutoProgressScheme(str, Enum):
    percent_inc = "%inc"
    double_progression = "double-progression"
    step = "step"


class AutoProgressRule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    exercise_id: Optional[int] = Field(default=None, foreign_key="exercise.id")
    scheme: AutoProgressScheme
    params: Optional[dict] = Field(default=None, sa_column=Column(JSON))