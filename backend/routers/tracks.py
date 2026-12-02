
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
    prefix="/tracks",
    tags=["Tracks"]
)


# =========================================
# LIST AND SEARCH TRACKS
# =========================================

@router.get(
    "",
    response_model=PaginatedResponse
)

def get_tracks(

    search: str | None = Query(
        default=None,
        max_length=100
    ),

    min_popularity: int = Query(
        default=0,
        ge=0,
        le=100
    ),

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

        "min_popularity": min_popularity,

        "limit": limit,

        "offset": offset

    }

    count_query = text("""

        SELECT COUNT(*)

        FROM gold.fact_tracks f

        JOIN gold.dim_track t

            ON f.track_key = t.track_key

        WHERE t.track_name ILIKE :search

          AND f.popularity >= :min_popularity

    """)

    total = db.execute(
        count_query,
        params
    ).scalar_one()

    data_query = text("""

        SELECT

            t.track_id,

            t.track_name,

            a.album_name,

            f.popularity,

            f.duration_minutes,

            f.danceability,

            f.energy,

            f.tempo,

            f.market_count

        FROM gold.fact_tracks f

        JOIN gold.dim_track t

            ON f.track_key = t.track_key

        JOIN gold.dim_album a

            ON f.album_key = a.album_key

        WHERE t.track_name ILIKE :search

          AND f.popularity >= :min_popularity

        ORDER BY

            f.popularity DESC NULLS LAST,

            t.track_id

        LIMIT :limit

        OFFSET :offset

    """)

    rows = db.execute(
        data_query,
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


# =========================================
# GET INDIVIDUAL TRACK DETAILS
# =========================================

@router.get("/{track_id}")

def get_track(

    track_id: str,

    db: Connection = Depends(get_db)

):

    query = text("""

        SELECT

            t.track_id,

            t.track_name,

            a.album_name,

            a.release_date,

            f.popularity,

            f.duration_minutes,

            f.danceability,

            f.energy,

            f.loudness,

            f.speechiness,

            f.acousticness,

            f.instrumentalness,

            f.liveness,

            f.valence,

            f.tempo,

            f.artist_count,

            f.genre_count,

            f.market_count,

            f.has_audio_features,

            f.has_lyrics_features

        FROM gold.fact_tracks f

        JOIN gold.dim_track t

            ON f.track_key = t.track_key

        JOIN gold.dim_album a

            ON f.album_key = a.album_key

        WHERE t.track_id = :track_id

    """)

    row = db.execute(

        query,

        {"track_id": track_id}

    ).mappings().first()

    if row is None:

        raise HTTPException(

            status_code=404,

            detail="Track not found"

        )

    return dict(row)
