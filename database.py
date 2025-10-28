from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

from settings import settings


def get_engine():
    return create_engine(settings.database_url, echo=True)


def get_session(engine=Depends(get_engine)):
    with Session(engine) as session:
        yield session


def create_db_and_tables():
    SQLModel.metadata.create_all(get_engine())
