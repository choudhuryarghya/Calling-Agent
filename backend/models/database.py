"""
SQLite database models via SQLAlchemy.
Tables: calls, leads, callbacks, outbound_queue
"""

import os
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    create_engine,
)
from sqlalchemy.orm import sessionmaker, declarative_base

from config import DATABASE_URL

# Handle SQLite relative path
if DATABASE_URL.startswith("sqlite:///./"):
    db_path = DATABASE_URL.replace("sqlite:///./", "")
    abs_path = os.path.join(os.path.dirname(__file__), "..", db_path)
    DATABASE_URL = f"sqlite:///{os.path.abspath(abs_path)}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def utcnow():
    return datetime.now(timezone.utc)


class Call(Base):
    __tablename__ = "calls"

    id = Column(Integer, primary_key=True, index=True)
    vapi_call_id = Column(String, unique=True, index=True)
    direction = Column(String)  # inbound | outbound
    caller_number = Column(String)
    status = Column(String, default="active")  # active | completed | missed
    duration_seconds = Column(Float, nullable=True)
    transcript_json = Column(Text, nullable=True)
    outcome = Column(String, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(String, nullable=True)
    name = Column(String, nullable=True)
    company = Column(String, nullable=True)
    email = Column(String, nullable=True)
    requirement = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class Callback(Base):
    __tablename__ = "callbacks"

    id = Column(Integer, primary_key=True, index=True)
    caller_number = Column(String)
    missed_at = Column(DateTime, default=utcnow)
    callback_time = Column(String, nullable=True)
    status = Column(String, default="pending")  # pending | calling | resolved
    created_at = Column(DateTime, default=utcnow)


class OutboundQueue(Base):
    __tablename__ = "outbound_queue"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String)
    notes = Column(Text, nullable=True)
    status = Column(String, default="pending")  # pending | calling | completed | no-answer
    scheduled_at = Column(DateTime, nullable=True)
    called_at = Column(DateTime, nullable=True)
    outcome = Column(String, nullable=True)


def create_tables():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency: yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
