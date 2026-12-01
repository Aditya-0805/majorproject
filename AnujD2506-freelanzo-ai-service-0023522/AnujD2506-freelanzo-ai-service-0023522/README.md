# FREELANZO AI Service

A lightweight FastAPI microservice that ranks freelancers against projects using structured skill overlap, text keywords, ratings, and experience. This version is designed for small-memory deployments.

## Features
- Lightweight freelancer ranking using Python's standard library
- Match, skill, rating, and experience scores
- FastAPI endpoints, input validation, and API-key authentication
- Interactive API documentation

## Run locally

```bash
python -m venv .venv
python -m pip install -r requirements.txt
```

Set `AI_API_KEY` before starting the server.

Windows PowerShell:
```powershell
$env:AI_API_KEY="replace-with-your-own-long-random-secret"
uvicorn main:app --reload
```

Git Bash / macOS / Linux:
```bash
export AI_API_KEY="replace-with-your-own-long-random-secret"
uvicorn main:app --reload
```

- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Endpoints

### GET /health
Public health check.

### POST /rank-freelancers
Requires `X-API-Key: YOUR_API_KEY`.

Example request body:
```json
{
  "project": {
    "id": "project-101",
    "title": "Build a React dashboard",
    "description": "Create a responsive dashboard with charts and REST API integration.",
    "required_skills": ["React", "JavaScript", "REST API"],
    "budget": 500
  },
  "freelancers": [
    {
      "id": "freelancer-101",
      "bio": "Full-stack developer who builds React applications.",
      "skills": ["React", "JavaScript", "Node.js"],
      "portfolio": ["Built an analytics dashboard"],
      "experience": ["Developed web applications"],
      "years_of_experience": 3,
      "average_rating": 4.6
    }
  ],
  "top_k": 10
}
```

## Scoring
- Project/skill relevance: 70%
- Freelancer rating: 20%
- Years of experience: 10%

The relevance component combines explicit required-skill overlap (75% of that component) with keyword overlap in project and profile text (25%). These are transparent heuristics, not embeddings, semantic AI predictions, or probabilities of successful completion. Evaluate against real outcomes before production use. The client retains the final hiring decision.

## FREELANZO integration
Configure these variables in the main application:

```env
AI_SERVICE_URL=https://freelanzo-ai-service.onrender.com
AI_API_KEY=your-shared-secret
```

Call the service from server-side code only. Never expose the secret in browser code or a `NEXT_PUBLIC_` variable.

## Security and privacy
- Keep API keys secret and rotate any key that has been exposed.
- Send only data needed for matching.
- Do not send passwords, authentication tokens, or private financial information.
- Review ranking outcomes for bias before production use.
