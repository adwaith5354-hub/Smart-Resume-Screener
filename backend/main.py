from fastapi import FastAPI, File, UploadFile, Depends, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
import uvicorn
import os

from backend.models import Base, Job, Candidate
from backend.services.pdf_parser import extract_text_from_pdf
from backend.services.llm_service import evaluate_resume
from backend.services.pdf_highlighter import highlight_keywords_in_pdf
from fastapi.responses import StreamingResponse
import io

# Database setup
DATABASE_URL = "sqlite:///./screener.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Resume Screener API")

# CORS setup for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, change to specific frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic models for API
class JobCreate(BaseModel):
    title: str
    description: str

class JobResponse(BaseModel):
    id: int
    title: str
    description: str

class CandidateResponse(BaseModel):
    id: int
    name: str
    email: str
    job_id: int
    match_score: float
    skills: list[str]
    justification: str

class CandidateDetailResponse(BaseModel):
    id: int
    name: str
    email: str
    job_id: int
    match_score: float
    skills: list[str]
    justification: str
    resume_text: str

@app.post("/jobs", response_model=JobResponse)
def create_job(job: JobCreate, db: Session = Depends(get_db)):
    db_job = Job(title=job.title, description=job.description)
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

@app.get("/jobs", response_model=list[JobResponse])
def list_jobs(db: Session = Depends(get_db)):
    return db.query(Job).all()

@app.post("/resumes/upload", response_model=CandidateResponse)
async def upload_resume(
    job_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Check if job exists
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Extract text
    file_bytes = await file.read()
    resume_text = extract_text_from_pdf(file_bytes)
    
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    # Evaluate
    evaluation = evaluate_resume(resume_text, job.description)
    
    # Save candidate
    skills_str = ",".join(evaluation.get("skills", []))
    db_candidate = Candidate(
        name=evaluation.get("name", "Unknown"),
        email=evaluation.get("email", "unknown"),
        resume_text=resume_text,
        resume_pdf=file_bytes,
        job_id=job_id,
        match_score=evaluation.get("match_score", 0),
        skills=skills_str,
        justification=evaluation.get("justification", "")
    )
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)

    return {
        "id": db_candidate.id,
        "name": db_candidate.name,
        "email": db_candidate.email,
        "job_id": db_candidate.job_id,
        "match_score": db_candidate.match_score,
        "skills": evaluation.get("skills", []),
        "justification": db_candidate.justification
    }

@app.get("/candidates", response_model=list[CandidateResponse])
def list_candidates(job_id: int = None, db: Session = Depends(get_db)):
    query = db.query(Candidate)
    if job_id:
        query = query.filter(Candidate.job_id == job_id)
    candidates = query.all()
    
    # format skills string back to list
    res = []
    for c in candidates:
        res.append({
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "job_id": c.job_id,
            "match_score": c.match_score,
            "skills": [s.strip() for s in c.skills.split(",") if s.strip()],
            "justification": c.justification
        })
    return res

@app.get("/candidates/{candidate_id}", response_model=CandidateDetailResponse)
def get_candidate_detail(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    return {
        "id": candidate.id,
        "name": candidate.name,
        "email": candidate.email,
        "job_id": candidate.job_id,
        "match_score": candidate.match_score,
        "skills": [s.strip() for s in candidate.skills.split(",") if s.strip()],
        "justification": candidate.justification,
        "resume_text": candidate.resume_text
    }

@app.get("/candidates/{candidate_id}/highlighted-pdf")
def get_highlighted_pdf(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    if not candidate.resume_pdf:
        raise HTTPException(status_code=404, detail="Original PDF not available")
    
    skills = [s.strip() for s in candidate.skills.split(",") if s.strip()]
    if not skills:
        # Return original PDF if no skills to highlight
        return StreamingResponse(
            io.BytesIO(candidate.resume_pdf),
            media_type="application/pdf",
            headers={"Content-Disposition": f"inline; filename=resume_{candidate_id}.pdf"}
        )
    
    highlighted_pdf = highlight_keywords_in_pdf(candidate.resume_pdf, skills)
    
    return StreamingResponse(
        io.BytesIO(highlighted_pdf),
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename=resume_{candidate_id}_highlighted.pdf"}
    )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
