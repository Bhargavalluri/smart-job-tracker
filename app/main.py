from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import JobApplication
from app.schemas import (
    JobCreate, JobUpdate, JobResponse, AnalyzeRequest,
    AnalyzeResponse, ResumeSetRequest, StatsResponse,
)
from app.analyzer import analyze_job
import json, uvicorn

app = FastAPI(
    title="Smart Job Application Tracker",
    description="Track job applications, parse job descriptions, and score resume fit using AI",
    version="1.0.0",
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# In-memory resume store (persist to DB in production)
_resume_store: dict = {"text": None}


@app.get("/health")
def health():
    return {"status": "ok", "resume_loaded": _resume_store["text"] is not None}


# ── Resume ────────────────────────────────────────────────────────────────────

@app.post("/resume")
def set_resume(req: ResumeSetRequest):
    """Store your resume text to use for fit scoring."""
    _resume_store["text"] = req.resume_text
    return {"message": "Resume saved. It will be used for all future fit scoring."}


@app.get("/resume")
def get_resume():
    if not _resume_store["text"]:
        raise HTTPException(status_code=404, detail="No resume stored yet.")
    return {"resume_text": _resume_store["text"][:500] + "..."}


# ── Applications ──────────────────────────────────────────────────────────────

@app.post("/applications", response_model=JobResponse)
def create_application(job: JobCreate, db: Session = Depends(get_db)):
    """Add a new job application. Automatically analyzes JD if provided."""
    fit_score, key_requirements = None, None
    if job.job_description:
        analysis = analyze_job(job.job_description, _resume_store["text"])
        fit_score = analysis.get("fit_score")
        key_requirements = json.dumps(analysis.get("key_requirements", []))

    db_job = JobApplication(
        company=job.company,
        role=job.role,
        job_url=job.job_url,
        job_description=job.job_description,
        notes=job.notes,
        fit_score=fit_score,
        key_requirements=key_requirements,
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job


@app.get("/applications", response_model=list[JobResponse])
def list_applications(status: str = None, db: Session = Depends(get_db)):
    """List all applications, optionally filtered by status."""
    q = db.query(JobApplication)
    if status:
        q = q.filter(JobApplication.status == status)
    return q.order_by(JobApplication.applied_at.desc()).all()


@app.get("/applications/{app_id}", response_model=JobResponse)
def get_application(app_id: int, db: Session = Depends(get_db)):
    job = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Application not found.")
    return job


@app.patch("/applications/{app_id}", response_model=JobResponse)
def update_application(app_id: int, update: JobUpdate, db: Session = Depends(get_db)):
    """Update status, notes, or job description."""
    job = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Application not found.")
    for field, value in update.dict(exclude_none=True).items():
        setattr(job, field, value)
    if update.job_description:
        analysis = analyze_job(update.job_description, _resume_store["text"])
        job.fit_score = analysis.get("fit_score")
        job.key_requirements = json.dumps(analysis.get("key_requirements", []))
    db.commit()
    db.refresh(job)
    return job


@app.delete("/applications/{app_id}")
def delete_application(app_id: int, db: Session = Depends(get_db)):
    job = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Application not found.")
    db.delete(job)
    db.commit()
    return {"message": f"Application #{app_id} deleted."}


# ── Analyze (standalone) ──────────────────────────────────────────────────────

@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    """Analyze a job description without saving it."""
    resume = req.resume_text or _resume_store["text"]
    result = analyze_job(req.job_description, resume)
    return result


# ── Stats ─────────────────────────────────────────────────────────────────────

@app.get("/stats", response_model=StatsResponse)
def stats(db: Session = Depends(get_db)):
    """Dashboard stats — counts by status, avg fit score, top companies."""
    total = db.query(JobApplication).count()
    by_status = {
        row[0]: row[1]
        for row in db.query(JobApplication.status, func.count()).group_by(JobApplication.status).all()
    }
    avg_score = db.query(func.avg(JobApplication.fit_score)).scalar()
    top = [r[0] for r in db.query(JobApplication.company).limit(5).all()]
    return {
        "total": total,
        "by_status": by_status,
        "avg_fit_score": round(avg_score, 1) if avg_score else None,
        "top_companies": top,
    }


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8002, reload=True)
