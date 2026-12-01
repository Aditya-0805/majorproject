import re

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "in", "into", "is", "it", "of", "on", "or", "the", "to", "with",
    "using", "that", "this", "build", "built", "create", "develop",
    "developer", "experience", "project", "work", "working",
}

ALIASES = {
    "js": "javascript", "ts": "typescript", "reactjs": "react",
    "nodejs": "node", "node.js": "node", "nextjs": "next",
    "next.js": "next", "py": "python", "postgres": "postgresql",
    "mongo": "mongodb", "ml": "machine learning", "ai": "artificial intelligence",
}


def normalize(value: str) -> str:
    value = value.lower().strip()
    value = ALIASES.get(value, value)
    return re.sub(r"[^a-z0-9+#. ]+", " ", value)


def tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9+#.]+", normalize(value))
        if token not in STOP_WORDS and len(token) > 1
    }


def build_project_text(project: dict) -> str:
    skills = ", ".join(project.get("required_skills", []))
    return f"{project.get('title', '')}. {project.get('description', '')}. {skills}"


def build_freelancer_text(freelancer: dict) -> str:
    pieces = [freelancer.get("bio", ""), " ".join(freelancer.get("skills", []))]
    for field in ("portfolio", "experience"):
        for item in freelancer.get(field, []):
            pieces.append(item if isinstance(item, str) else str(item.get("description", "")))
    return " ".join(pieces)


def skill_match_score(project: dict, freelancer: dict) -> float:
    required = [normalize(skill) for skill in project.get("required_skills", [])]
    available = {normalize(skill) for skill in freelancer.get("skills", [])}
    if required:
        exact_matches = sum(1 for skill in required if skill in available)
        explicit_skill_score = 100.0 * exact_matches / len(required)
    else:
        explicit_skill_score = 50.0

    project_terms = tokens(build_project_text(project))
    freelancer_terms = tokens(build_freelancer_text(freelancer))
    overlap_score = (
        100.0 * len(project_terms & freelancer_terms) / len(project_terms)
        if project_terms else 50.0
    )
    return round(0.75 * explicit_skill_score + 0.25 * min(overlap_score, 100.0), 2)


def rank_freelancers(project: dict, freelancers: list[dict], top_k: int = 10) -> list[dict]:
    results = []
    for freelancer in freelancers:
        skill_score = skill_match_score(project, freelancer)
        rating = freelancer.get("average_rating")
        rating_score = 50.0 if rating is None else max(0.0, min(float(rating) / 5 * 100, 100.0))
        years = float(freelancer.get("years_of_experience") or 0)
        experience_score = max(0.0, min(years / 10 * 100, 100.0))
        final_score = 0.70 * skill_score + 0.20 * rating_score + 0.10 * experience_score
        results.append({
            "freelancerId": freelancer["id"],
            "matchScore": round(final_score, 2),
            "skillScore": round(skill_score, 2),
            "ratingScore": round(rating_score, 2),
            "experienceScore": round(experience_score, 2),
            "reason": (
                "Ranked using required-skill overlap, project/profile keywords, "
                "available rating, and experience. This lightweight score is "
                "not a semantic-model prediction or a probability."
            ),
        })
    results.sort(key=lambda item: item["matchScore"], reverse=True)
    return results[:top_k]
