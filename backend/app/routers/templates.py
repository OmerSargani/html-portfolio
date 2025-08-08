from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select, col

from app.db import get_session
from app.models import Template, TemplateExercise, Exercise
from app.security import get_current_user_id

router = APIRouter(prefix="/templates", tags=["templates"])


class Prescription(BaseModel):
    sets: int
    reps: Optional[str] = None
    rest_sec: Optional[int] = None
    target_weight: Optional[float] = None
    rpe: Optional[float] = None
    notes: Optional[str] = None


class TemplateExerciseIn(BaseModel):
    exercise_id: int
    order_index: int
    group_id: Optional[str] = None
    group_type: Optional[str] = None
    prescription: Optional[Prescription] = None


class TemplateCreate(BaseModel):
    name: str
    goal: Optional[str] = None
    notes: Optional[str] = None
    is_public: bool = False
    exercises: List[TemplateExerciseIn] = []


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    goal: Optional[str] = None
    notes: Optional[str] = None
    is_public: Optional[bool] = None
    exercises: Optional[List[TemplateExerciseIn]] = None


@router.post("/", response_model=Template)
def create_template(
    payload: TemplateCreate,
    user_id: int = Depends(get_current_user_id),
    session: Session = Depends(get_session),
):
    template = Template(
        user_id=user_id,
        name=payload.name,
        goal=payload.goal,  # type: ignore
        notes=payload.notes,
        is_public=payload.is_public,
    )
    session.add(template)
    session.commit()
    session.refresh(template)

    for ex in payload.exercises:
        te = TemplateExercise(
            template_id=template.id,  # type: ignore
            exercise_id=ex.exercise_id,
            order_index=ex.order_index,
            group_id=ex.group_id,
            group_type=ex.group_type,  # type: ignore
            prescription=ex.prescription.model_dump() if ex.prescription else None,
        )
        session.add(te)
    session.commit()
    session.refresh(template)
    return template


@router.get("/{template_id}", response_model=Template)
def get_template(template_id: int, user_id: int = Depends(get_current_user_id), session: Session = Depends(get_session)):
    template = session.get(Template, template_id)
    if not template or template.user_id != user_id:
        raise HTTPException(status_code=404, detail="Template not found")
    # Eager load exercises
    template.exercises  # noqa: F841
    return template


@router.patch("/{template_id}", response_model=Template)
def update_template(
    template_id: int,
    payload: TemplateUpdate,
    user_id: int = Depends(get_current_user_id),
    session: Session = Depends(get_session),
):
    template = session.get(Template, template_id)
    if not template or template.user_id != user_id:
        raise HTTPException(status_code=404, detail="Template not found")

    if payload.name is not None:
        template.name = payload.name
    if payload.goal is not None:
        template.goal = payload.goal  # type: ignore
    if payload.notes is not None:
        template.notes = payload.notes
    if payload.is_public is not None:
        template.is_public = payload.is_public

    template.updated_at = datetime.utcnow()
    session.add(template)

    if payload.exercises is not None:
        # Replace all exercises
        existing = session.exec(select(TemplateExercise).where(TemplateExercise.template_id == template.id)).all()
        for e in existing:
            session.delete(e)
        session.commit()
        for ex in payload.exercises:
            te = TemplateExercise(
                template_id=template.id,  # type: ignore
                exercise_id=ex.exercise_id,
                order_index=ex.order_index,
                group_id=ex.group_id,
                group_type=ex.group_type,  # type: ignore
                prescription=ex.prescription.model_dump() if ex.prescription else None,
            )
            session.add(te)

    session.commit()
    session.refresh(template)
    template.exercises  # noqa: F841
    return template


@router.delete("/{template_id}")
def delete_template(template_id: int, user_id: int = Depends(get_current_user_id), session: Session = Depends(get_session)):
    template = session.get(Template, template_id)
    if not template or template.user_id != user_id:
        raise HTTPException(status_code=404, detail="Template not found")
    session.delete(template)
    session.commit()
    return {"ok": True}