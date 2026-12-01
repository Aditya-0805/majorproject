
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from auth import require_api_key
from matching import rank_freelancers


class Project(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    required_skills: list[str] = Field(default_factory=list, max_length=50)
    budget: float | None = Field(default=None, ge=0)


class Freelancer(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    bio: str = Field(default="", max_length=5000)
    skills: list[str] = Field(default_factory=list, max_length=100)
    portfolio: list[str] = Field(default_factory=list, max_length=30)
    experience: list[str] = Field(default_factory=list, max_length=30)
    years_of_experience: float = Field(default=0, ge=0, le=80)
    average_rating: float | None = Field(default=None, ge=0, le=5)


class MatchRequest(BaseModel):
    project: Project
    freelancers: list[Freelancer] = Field(max_length=300)
    top_k: int = Field(default=10, ge=1, le=50)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the AI model when the first ranking request arrives.
    yield


app = FastAPI(
    title="FREELANZO AI Service",
    description="AI-powered freelancer matching and ranking API.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "freelanzo-ai-service",
        "version": "1.0.0",
    }


@app.post("/rank-freelancers")
def get_rankings(
    request: MatchRequest,
    _: str = Depends(require_api_key),
):
    freelancer_ids = [f.id for f in request.freelancers]

    if len(freelancer_ids) != len(set(freelancer_ids)):
        raise HTTPException(
            status_code=422,
            detail="Freelancer IDs must be unique.",
        )

    try:
        project = request.project.model_dump()
        freelancers = [
            freelancer.model_dump()
            for freelancer in request.freelancers
        ]

        recommendations = rank_freelancers(
            project=project,
            freelancers=freelancers,
            top_k=request.top_k,
        )

        return {
            "projectId": request.project.id,
            "recommendations": recommendations,
            "modelVersion": "minilm-v1",
            "count": len(recommendations),
        }

    except Exception:
        # Avoid exposing internal errors to API clients.
        # Add server-side logging before production deployment.
        raise HTTPException(
            status_code=500,
            detail="Unable to generate freelancer rankings.",
        )
