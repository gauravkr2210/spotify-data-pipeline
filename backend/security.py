import os
import secrets

from pathlib import Path
from dotenv import load_dotenv
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

EXPECTED_API_KEY = os.getenv("API_KEY")

if not EXPECTED_API_KEY:
    raise RuntimeError("API_KEY is missing")

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def verify_api_key(
    api_key: str | None = Security(api_key_header)
):

    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key is required"
        )

    if not secrets.compare_digest(
        api_key.encode("utf-8"),
        EXPECTED_API_KEY.encode("utf-8")
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    return api_key