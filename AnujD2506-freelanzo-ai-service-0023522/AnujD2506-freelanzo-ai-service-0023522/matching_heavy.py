
from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model():
    """Load the model once and reuse it."""
    return SentenceTransformer(MODEL_NAME)


def build_project_text(project: dict) -> str:
    skills = ", ".join(project.get("required_skills", []))

    return (
        f"Project title: {project['title']}. "
        f"Description: {project['description']}. "
        f"Required skills: {skills}."
    )


def build_freelancer_text(freelancer: dict) -> str:
    skills = ", ".join(freelancer.get("skills", []))
    portfolio = freelancer.get("portfolio", [])
    experience = freelancer.get("experience", [])

    portfolio_text = " ".join(
        item if isinstance(item, str)
        else str(item.get("description", ""))
        for item in portfolio
    )

    experience_text = " ".join(
        item if isinstance(item, str)
        else str(item.get("description", ""))
        for item in experience
    )

    return (
        f"Bio: {freelancer.get('bio', '')}. "
        f"Skills: {skills}. "
        f"Portfolio: {portfolio_text}. "
        f"Experience: {experience_text}."
    )


def rank_freelancers(
    project: dict,
    freelancers: list[dict],
    top_k: int = 10,
) -> list[dict]:
    if not freelancers:
        return []

    model = get_model()

    project_text = build_project_text(project)
    freelancer_texts = [
        build_freelancer_text(freelancer)
        for freelancer in freelancers
    ]

    # Normalized embeddings allow dot product to represent
    # cosine similarity.
    embeddings = model.encode(
        [project_text] + freelancer_texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )

    project_embedding = embeddings[0]
    freelancer_embeddings = embeddings[1:]

    similarities = np.dot(
        freelancer_embeddings,
        project_embedding,
    )

    results = []

    for freelancer, similarity in zip(
        freelancers, similarities
    ):
        # Convert cosine similarity from [-1, 1] to [0, 100].
        # This is a relative semantic score, not a probability.
        skill_score = float(
            np.clip((similarity + 1) * 50, 0, 100)
        )

        rating = freelancer.get("average_rating")
        if rating is None:
            rating_score = 50.0
        else:
            rating_score = float(
                np.clip(float(rating) / 5 * 100, 0, 100)
            )

        years = float(
            freelancer.get("years_of_experience") or 0
        )
        experience_score = float(
            np.clip(years / 10 * 100, 0, 100)
        )

        final_score = (
            0.70 * skill_score
            + 0.20 * rating_score
            + 0.10 * experience_score
        )

        results.append({
            "freelancerId": freelancer["id"],
            "matchScore": round(final_score, 2),
            "skillScore": round(skill_score, 2),
            "ratingScore": round(rating_score, 2),
            "experienceScore": round(experience_score, 2),
            "reason": (
                "Ranked using semantic similarity, "
                "available rating, and experience."
            ),
        })

    results.sort(
        key=lambda item: item["matchScore"],
        reverse=True,
    )

    return results[:top_k]
