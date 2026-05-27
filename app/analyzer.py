import os
import json
import re
from typing import Dict, Any, Optional

try:
    from openai import OpenAI
    _openai_available = True
except ImportError:
    _openai_available = False

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")


def _fallback_analyze(job_description: str, resume_text: Optional[str]) -> Dict[str, Any]:
    """Keyword-based fallback when no API key is provided."""
    jd_lower = job_description.lower()
    tech_keywords = [
        "java", "python", "spring boot", "kafka", "redis", "aws", "azure",
        "kubernetes", "docker", "microservices", "postgresql", "mysql",
        "rest api", "distributed systems", "ci/cd", "jenkins", "terraform",
        "spark", "flink", "golang", "typescript", "react", "node.js",
        "machine learning", "llm", "fastapi", "mongodb", "elasticsearch",
    ]
    requirements = [kw for kw in tech_keywords if kw in jd_lower][:8]
    matching, missing = [], []
    if resume_text:
        resume_lower = resume_text.lower()
        for req in requirements:
            (matching if req in resume_lower else missing).append(req)
    else:
        matching, missing = requirements[:4], requirements[4:]

    fit_score = round((len(matching) / max(len(requirements), 1)) * 100, 1) if requirements else 50.0

    return {
        "fit_score": fit_score,
        "key_requirements": requirements,
        "matching_skills": matching,
        "missing_skills": missing,
        "recommendation": "Strong match — apply!" if fit_score >= 70 else ("Decent match — tailor your resume." if fit_score >= 40 else "Low match — consider skipping."),
        "summary": f"Keyword analysis found {len(requirements)} key requirements. You match {len(matching)} of them ({fit_score}% fit).",
    }


def analyze_job(job_description: str, resume_text: Optional[str] = None) -> Dict[str, Any]:
    """Analyze a job description and score fit against optional resume."""
    if not _openai_available or not OPENAI_API_KEY:
        return _fallback_analyze(job_description, resume_text)

    client = OpenAI(api_key=OPENAI_API_KEY)
    resume_section = f"\n\nCANDIDATE RESUME:\n{resume_text}" if resume_text else ""

    prompt = f"""Analyze this job description and return a JSON object with exactly these fields:
- fit_score: number 0-100 (how well the candidate fits, or 60 if no resume provided)
- key_requirements: list of 5-8 key technical skills/requirements extracted from JD
- matching_skills: list of skills from key_requirements found in resume (empty if no resume)
- missing_skills: list of skills from key_requirements NOT in resume (all if no resume)
- recommendation: one sentence recommendation
- summary: 2-sentence summary of the role and fit

JOB DESCRIPTION:
{job_description[:3000]}
{resume_section[:2000]}

Return ONLY valid JSON, no markdown."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=600,
    )
    raw = response.choices[0].message.content.strip()
    # Strip markdown code blocks if present
    raw = re.sub(r"^```(?:json)?\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw)
