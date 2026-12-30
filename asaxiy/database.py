from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import Settings


class Base(DeclarativeBase):
    pass


def make_engine(url: str | None = None):
    database_url = url or Settings().database_url
    if not database_url:
        raise RuntimeError("DATABASE_URL .env yoki muhitda berilmagan")
    return create_engine(database_url, pool_pre_ping=True)


def make_session(engine):
    return Session(engine, expire_on_commit=False)


engine = make_engine()
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)