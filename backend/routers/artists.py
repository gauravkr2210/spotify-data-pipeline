
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy import text
from sqlalchemy.engine import Connection

from backend.dependencies import get_db
from backend.schemas import PaginatedResponse


router = APIRouter(
    prefix="/artists",
    tags=["Artists"]
)


@router.get(
    "",
    response_model=PaginatedResponse
)

def get_artists(

    search: str | None = Query(
        default=None,
        max_length=100
    ),

    enriched_only: bool = False,

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    ),

    db: Connection = Depends(get_db)

):

    params = {

        "search": f"%{search or ''}%",

        "enriched_only": enriched_only,

        "limit": limit,

        "offset": offset

    }

    count_query = text("""

        SELECT COUNT(*)

        FROM gold.vw_enriched_artist_performance

        WHERE artist_name ILIKE :search

          AND (

              NOT CAST(:enriched_only AS BOOLEAN)

              OR is_enriched = TRUE

          )

    """)

    total = db.execute(

        count_query,

        params

    ).scalar_one()

    query = text("""

        SELECT *

        FROM gold.vw_enriched_artist_performance

        WHERE artist_name ILIKE :search

          AND (

              NOT CAST(:enriched_only AS BOOLEAN)

              OR is_enriched = TRUE

          )

        ORDER BY

            followers DESC NULLS LAST,

            artist_id

        LIMIT :limit

        OFFSET :offset

    """)

    rows = db.execute(

        query,

        params

    ).mappings().all()

    return {

        "total": total,

        "limit": limit,

        "offset": offset,

        "has_more": offset + len(rows) < total,

        "data": [
            dict(row) for row in rows
        ]

    }


@router.get("/{artist_id}")

def get_artist(

    artist_id: str,

    db: Connection = Depends(get_db)

):

    query = text("""

        SELECT *

        FROM gold.vw_enriched_artist_performance

        WHERE artist_id = :artist_id

    """)

    row = db.execute(

        query,

        {"artist_id": artist_id}

    ).mappings().first()

    if row is None:

        raise HTTPException(

            status_code=404,

            detail="Artist not found"

        )

    return dict(row)
