# Smart Job Application Tracker

An AI-powered job application tracker that **parses job descriptions**, **scores your resume fit**, and helps you stay organized throughout your job search. Built with FastAPI + SQLite + OpenAI (with a free keyword-based fallback).

## Features

- 🤖 **AI fit scoring** — paste a JD, get a 0–100 match score against your resume
- 📋 **Requirement extraction** — automatically pulls key skills from job descriptions
- 📊 **Dashboard stats** — track applications by status, avg fit score, and more
- 🔄 **Status tracking** — applied → interview → offer / rejected
- ⚡ **Works offline** — keyword-based fallback when no OpenAI key is set
- 🐳 **Docker-ready**

## Tech Stack

| Layer | Technology |
|-------|-----------|
| API | FastAPI + Uvicorn |
| Database | SQLite via SQLAlchemy |
| AI Analysis | OpenAI GPT-4o-mini (optional) |
| Fallback | Keyword extraction (no API key needed) |
| Containerization | Docker |

## Quick Start

### With Docker
```bash
# Optional: add your OpenAI key for AI-powered analysis
echo "OPENAI_API_KEY=sk-..." > .env
docker-compose up --build
```

### Local
```bash
pip install -r requirements.txt
OPENAI_API_KEY=sk-... uvicorn app.main:app --port 8002 --reload
```

> **No OpenAI key?** The app works with keyword-based analysis — no API key required.

API docs: `http://localhost:8002/docs`

## Usage

### 1. Store your resume
```bash
curl -X POST http://localhost:8002/resume \
  -H "Content-Type: application/json" \
  -d '{"resume_text": "Bhargav Alluri — Software Engineer. Skills: Java, Spring Boot, Kafka, Redis, AWS, PostgreSQL, Kubernetes, Docker, Python..."}'
```

### 2. Add a job application
```bash
curl -X POST http://localhost:8002/applications \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Stripe",
    "role": "Senior Backend Engineer",
    "job_url": "https://stripe.com/jobs/123",
    "job_description": "We need 5+ years Java/Python, Kafka, distributed systems, AWS, PostgreSQL..."
  }'
```
```json
{
  "id": 1,
  "company": "Stripe",
  "role": "Senior Backend Engineer",
  "status": "applied",
  "fit_score": 87.5,
  "key_requirements": "[\"java\", \"kafka\", \"distributed systems\", \"aws\", \"postgresql\"]",
  ...
}
```

### 3. Analyze a JD without saving
```bash
curl -X POST http://localhost:8002/analyze \
  -H "Content-Type: application/json" \
  -d '{"job_description": "Looking for backend engineer with Java, Kafka, Redis..."}'
```
```json
{
  "fit_score": 82.0,
  "key_requirements": ["java", "kafka", "redis", "microservices"],
  "matching_skills": ["java", "kafka", "redis"],
  "missing_skills": ["microservices"],
  "recommendation": "Strong match — apply!",
  "summary": "Senior backend role focused on event-driven systems. You match 3 of 4 key requirements."
}
```

### 4. Update status
```bash
curl -X PATCH http://localhost:8002/applications/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "interview", "notes": "Phone screen scheduled for Monday"}'
```

### 5. Dashboard stats
```bash
curl http://localhost:8002/stats
```
```json
{
  "total": 12,
  "by_status": {"applied": 8, "interview": 3, "offer": 1},
  "avg_fit_score": 74.2,
  "top_companies": ["Stripe", "Databricks", "Cloudflare"]
}
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/resume` | Store resume text |
| POST | `/applications` | Add + auto-analyze a job |
| GET | `/applications` | List all (filter by status) |
| PATCH | `/applications/{id}` | Update status / notes |
| DELETE | `/applications/{id}` | Remove an application |
| POST | `/analyze` | Analyze JD without saving |
| GET | `/stats` | Dashboard statistics |

## Running Tests
```bash
pytest tests/ -v
```

## Author
**Bhargav Alluri** — [LinkedIn](www.linkedin.com/in/bhargav-alluri-engineer) · [GitHub](https://github.com/bhargavalluri)
