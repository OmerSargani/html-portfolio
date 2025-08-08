from __future__ import annotations

from typing import Optional, List

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db import get_session
from app.models import Exercise

router = APIRouter(prefix="/exercises", tags=["exercises"])


@router.get("/")
def list_exercises(
    q: Optional[str] = None,
    muscle: Optional[str] = None,
    equipment: Optional[str] = None,
    session: Session = Depends(get_session),
) -> List[Exercise]:
    query = select(Exercise)
    if q:
        query = query.where(Exercise.name.ilike(f"%{q}%"))
    if muscle:
        query = query.where(
            (Exercise.primary_muscle.ilike(f"%{muscle}%"))
        )
    if equipment:
        query = query.where(Exercise.equipment.ilike(f"%{equipment}%"))
    return list(session.exec(query).all())