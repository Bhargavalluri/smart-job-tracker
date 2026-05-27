from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class StatusEnum(str, Enum):
    applied = "applied"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"
    withdrawn = "withdrawn"


class JobCreate(BaseModel):
    company: str
    role: str
    job_url: Optional[str] = None
    job_description: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "company": "Stripe",
                "role": "Senior Backend Engineer",
                "job_url": "https://stripe.com/jobs/123",
                "job_description": "We are looking for a backend engineer with 5+ years Java/Python experience, AWS, Kafka, distributed systems...",
            }
        }


class JobUpdate(BaseModel):
    status: Optional[StatusEnum] = None
    notes: Optional[str] = None
    job_description: Optional[str] = None


class JobResponse(BaseModel):
    id: int
    company: str
    role: str
    job_url: Optional[str]
    status: str
    fit_score: Optional[float]
    key_requirements: Optional[str]
    notes: Optional[str]
    applied_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AnalyzeRequest(BaseModel):
    job_description: str = Field(..., min_length=50)
    resume_text: Optional[str] = None


class AnalyzeResponse(BaseModel):
    fit_score: float
    key_requirements: List[str]
    matching_skills: List[str]
    missing_skills: List[str]
    recommendation: str
    summary: str


class ResumeSetRequest(BaseModel):
    resume_text: str = Field(..., min_length=100)


class StatsResponse(BaseModel):
    total: int
    by_status: dict
    avg_fit_score: Optional[float]
    top_companies: List[str]
