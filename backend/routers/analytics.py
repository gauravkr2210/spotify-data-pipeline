
from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy import text
from sqlalchemy.engine import Connection

from backend.dependencies import get_db


router = APIRouter(

    prefix="/analytics",

    tags=["Analytics"]

)


@router.get("/overview")

def overview(
    db: Connection = Depends(get_db)
):

    row = db.execute(

        text("""
            SELECT *
            FROM gold.vw_music_overview
        """)

    ).mappings().one()

    return dict(row)


@router.get("/genres")

def genres(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    db: Connection = Depends(get_db)

):

    rows = db.execute(

        text("""

            SELECT *

            FROM gold.vw_genre_analytics

            ORDER BY

                total_tracks DESC,

                genre_name

            LIMIT :limit

        """),

        {"limit": limit}

    ).mappings().all()

    return [dict(row) for row in rows]


@router.get("/markets")

def markets(

    db: Connection = Depends(get_db)

):

    rows = db.execute(

        text("""

            SELECT *

            FROM gold.vw_market_analytics

            ORDER BY

                available_tracks DESC,

                market_code

        """)

    ).mappings().all()

    return [dict(row) for row in rows]


@router.get("/releases")

def releases(

    db: Connection = Depends(get_db)

):

    rows = db.execute(

        text("""

            SELECT *

            FROM gold.vw_release_trends

            ORDER BY release_year

        """)

    ).mappings().all()

    return [dict(row) for row in rows]


@router.get("/data-quality")

def data_quality(

    db: Connection = Depends(get_db)

):

    row = db.execute(

        text("""

            SELECT *

            FROM gold.vw_data_quality

        """)

    ).mappings().one()

    return dict(row)


@router.get("/artist-countries")

def artist_countries(

    db: Connection = Depends(get_db)

):

    rows = db.execute(

        text("""

            SELECT *

            FROM gold.vw_artist_country_analytics

            ORDER BY

                total_artists DESC,

                country_code

        """)

    ).mappings().all()

    return [dict(row) for row in rows]
