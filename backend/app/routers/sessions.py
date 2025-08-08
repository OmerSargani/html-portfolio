from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from app.db import get_session
from app.models import WorkoutSession, WorkoutSet
from app.security import get_current_user_id

router = APIRouter(prefix="/sessions", tags=["sessions"])


class TargetSchema(BaseModel):
    reps: Optional[str] = None
    weight: Optional[float] = None
    rest_sec: Optional[int] = None
    rpe: Optional[float] = None


class ActualSchema(BaseModel):
    reps: Optional[int] = None
    weight: Optional[float] = None
    rpe: Optional[float] = None
    completed_at: Optional[datetime] = None


class SetIn(BaseModel):
    exercise_id: int
    order_index: int
    group_id: Optional[str] = None
    is_warmup: bool = False
    target: Optional[TargetSchema] = None
    actual: Optional[ActualSchema] = None


class SessionCreate(BaseModel):
    template_id: Optional[int] = None
    notes: Optional[str] = None


class SessionUpdate(BaseModel):
    notes: Optional[str] = None
    completed_at: Optional[datetime] = None
    sets: Optional[List[SetIn]] = None


@router.post("/", response_model=WorkoutSession)
def start_session(
    payload: SessionCreate,
    user_id: int = Depends(get_current_user_id),
    session: Session = Depends(get_session),
):
    ws = WorkoutSession(user_id=user_id, template_id=payload.template_id, notes=payload.notes)
    session.add(ws)
    session.commit()
    session.refresh(ws)
    return ws


@router.patch("/{session_id}", response_model=WorkoutSession)
def update_session(
    session_id: int,
    payload: SessionUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_session),
):
    ws = db.get(WorkoutSession, session_id)
    if not ws or ws.user_id != user_id:
        raise HTTPException(status_code=404, detail="Session not found")

    if payload.notes is not None:
        ws.notes = payload.notes
    if payload.completed_at is not None:
        ws.completed_at = payload.completed_at

    if payload.sets is not None:
        existing_sets = db.exec(select(WorkoutSet).where(WorkoutSet.session_id == ws.id)).all()
        for s in existing_sets:
            db.delete(s)
        db.commit()
        for s in payload.sets:
            ws_set = WorkoutSet(
                session_id=ws.id,  # type: ignore
                exercise_id=s.exercise_id,
                order_index=s.order_index,
                group_id=s.group_id,
                is_warmup=s.is_warmup,
                target=s.target.model_dump() if s.target else None,
                actual=s.actual.model_dump() if s.actual else None,
            )
            db.add(ws_set)

    db.add(ws)
    db.commit()
    db.refresh(ws)
    return ws


@router.get("/", response_model=List[WorkoutSession])
def list_sessions(
    from_: Optional[str] = None,
    to: Optional[str] = None,
    user_id: int = Depends(get_current_user_id),
    session: Session = Depends(get_session),
):
    query = select(WorkoutSession).where(WorkoutSession.user_id == user_id)
    # For simplicity, not applying date filters here
    return list(session.exec(query).all())