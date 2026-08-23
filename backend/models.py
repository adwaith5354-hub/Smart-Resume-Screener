from sqlalchemy import Column, Integer, String, Float, Text, LargeBinary
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)

class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, index=True)
    resume_text = Column(Text)
    resume_pdf = Column(LargeBinary)  # Store original PDF bytes
    job_id = Column(Integer)
    match_score = Column(Float)
    skills = Column(String) # Stored as comma separated
    justification = Column(Text)
