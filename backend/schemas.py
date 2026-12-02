
from typing import Any

from pydantic import BaseModel


class PaginatedResponse(BaseModel):

    total: int

    limit: int

    offset: int

    has_more: bool

    data: list[dict[str, Any]]


class HealthResponse(BaseModel):

    status: str

    database: str


class ApplicationResponse(BaseModel):

    application: str

    version: str

    status: str
