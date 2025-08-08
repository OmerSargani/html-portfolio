from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db import get_session
from app.models import WorkoutSession, WorkoutSet, ProgressMetric
from app.security import get_current_user_id

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/progress")
def progress(exercise_id: int, user_id: int = Depends(get_current_user_id), session: Session = Depends(get_session)) -> List[ProgressMetric]:
    sessions = session.exec(select(WorkoutSession).where(WorkoutSession.user_id == user_id)).all()
    if not sessions:
        return []
    session_ids = [s.id for s in sessions]
    sets = session.exec(select(WorkoutSet).where(WorkoutSet.session_id.in_(session_ids))).all()  # type: ignore

    by_date = defaultdict(list)
    for s in sets:
        if s.exercise_id != exercise_id:
            continue
        # Determine date
        completed_at = None
        if s.actual and s.actual.get("completed_at"):
            try:
                completed_at = datetime.fromisoformat(s.actual["completed_at"]).date()
            except Exception:
                completed_at = None
        day = completed_at or datetime.utcnow().date()
        by_date[day].append(s)

    metrics: List[ProgressMetric] = []
    for d, items in sorted(by_date.items()):
        total_volume = 0.0
        best_weight = None
        best_reps = None
        one_rm_est = None
        for it in items:
            reps = None
            weight = None
            if it.actual:
                reps = it.actual.get("reps")
                weight = it.actual.get("weight")
            if reps and weight:
                total_volume += float(reps) * float(weight)
                if best_weight is None or float(weight) > best_weight:
                    best_weight = float(weight)
                    best_reps = int(reps)
        if best_weight and best_reps:
            # Epley e1RM: w * (1 + reps/30)
            one_rm_est = best_weight * (1 + best_reps / 30.0)
        metrics.append(
            ProgressMetric(
                user_id=user_id,
                exercise_id=exercise_id,
                metric_date=d,
                one_rm_est=one_rm_est,
                total_volume=total_volume,
                best_set_weight=best_weight,
                best_reps=best_reps,
            )
        )
    return metrics