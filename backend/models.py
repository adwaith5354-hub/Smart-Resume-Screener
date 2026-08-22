from sqlalchemy import Column, Integer, String, Float, Text
from database import Base

class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description_text = Column(Text)

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    resume_text = Column(Text)
    extracted_skills = Column(Text) # Stored as JSON string

class MatchScore(Base):
    __tablename__ = "match_scores"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, index=True)
    job_id = Column(Integer, index=True)
    score = Column(Float)
    justification = Column(Text)
