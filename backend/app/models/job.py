import datetime
import uuid

from sqlalchemy import Boolean, Column, DateTime, Integer, JSON, String, Text

from app.db.session import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    dedupe_key = Column(String(64), unique=True, nullable=False, index=True)
    source = Column(String, nullable=False)
    source_url = Column(String, nullable=False)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String, nullable=True)
    remote = Column(Boolean, default=False, nullable=False)
    employment_type = Column(String, nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    requirements = Column(JSON, nullable=True, default=list)
    posted_at = Column(DateTime, nullable=True)
    discovered_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)
