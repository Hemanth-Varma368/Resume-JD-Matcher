from sqlmodel import SQLModel, Field, create_engine, Session
from typing import Optional
from datetime import datetime
import uuid

DATABASE_URL = "sqlite:///./resumes.db"
engine = create_engine(DATABASE_URL, echo=False)

class Resume(SQLModel, table=True):
    resume_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    student_id: Optional[str]
    name: Optional[str]
    email: Optional[str]
    canonical_json: Optional[str]
    raw_text: Optional[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Job(SQLModel, table=True):
    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    role_title: Optional[str]
    jd_json: Optional[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Match(SQLModel, table=True):
    result_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    resume_id: str
    job_id: str
    final_score: int
    sub_scores: Optional[str]
    matched_skills: Optional[str]
    missing_skills: Optional[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    return Session(engine)
