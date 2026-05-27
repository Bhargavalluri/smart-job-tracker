from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class JobApplication(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    job_url = Column(String, nullable=True)
    job_description = Column(Text, nullable=True)
    status = Column(String, default="applied")   # applied | interview | offer | rejected | withdrawn
    fit_score = Column(Float, nullable=True)      # 0–100 LLM-generated fit score
    key_requirements = Column(Text, nullable=True)  # JSON string of extracted requirements
    notes = Column(Text, nullable=True)
    applied_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
