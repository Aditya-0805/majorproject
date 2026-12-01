
import hmac
import os

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
)


def require_api_key(
    api_key: str | None = Security(api_key_header),
) -> str:
    expected_key = os.getenv("AI_API_KEY")

    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="AI service API key is not configured.",
        )

    if not api_key or not hmac.compare_digest(
        api_key, expected_key
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key.",
        )

    return api_key
