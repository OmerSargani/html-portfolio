from __future__ import annotations

from contextlib import contextmanager
from typing import Generator

from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = "sqlite:////workspace/backend/app.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False}, echo=False)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


@contextmanager
def session_scope() -> Generator[Session, None, None]:
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_session() -> Generator[Session, None, None]:
    with session_scope() as session:
        yield session