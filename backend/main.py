from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
import json

import models
from database import engine, get_db
from pdf_parser import extract_text_from_pdf
from llm_service import extract_skills_and_score

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Resume Screener")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow nextjs frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/jobs/")
def create_job(title: str = Form(...), description: str = Form(...), db: Session = Depends(get_db)):
    job = models.JobDescription(title=title, description_text=description)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

@app.get("/jobs/")
def list_jobs(db: Session = Depends(get_db)):
    return db.query(models.JobDescription).all()

@app.post("/upload-resume/")
async def upload_resume(
    job_id: int = Form(...),
    candidate_name: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    job = db.query(models.JobDescription).filter(models.JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    content = await file.read()
    if file.filename.endswith(".pdf"):
        resume_text = extract_text_from_pdf(content)
    else:
        resume_text = content.decode("utf-8")

    # LLM extraction
    llm_result = extract_skills_and_score(resume_text, job.description_text)
    
    candidate = models.Candidate(
        name=candidate_name,
        resume_text=resume_text,
        extracted_skills=json.dumps(llm_result["skills"])
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    match = models.MatchScore(
        candidate_id=candidate.id,
        job_id=job.id,
        score=llm_result["match_score"],
        justification=llm_result["justification"]
    )
    db.add(match)
    db.commit()

    return {"candidate_id": candidate.id, "match_score": match.score, "justification": match.justification}

@app.get("/matches/{job_id}")
def get_matches(job_id: int, db: Session = Depends(get_db)):
    matches = db.query(models.MatchScore, models.Candidate).join(
        models.Candidate, models.MatchScore.candidate_id == models.Candidate.id
    ).filter(models.MatchScore.job_id == job_id).order_by(models.MatchScore.score.desc()).all()
    
    results = []
    for match, candidate in matches:
        results.append({
            "candidate_name": candidate.name,
            "skills": json.loads(candidate.extracted_skills),
            "score": match.score,
            "justification": match.justification
        })
    return results
