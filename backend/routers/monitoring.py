
from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy import text
from sqlalchemy.engine import Connection

from backend.dependencies import get_db


router = APIRouter(

    prefix="/pipeline",

    tags=["Pipeline Monitoring"]

)


@router.get("/status")

def pipeline_status(

    db: Connection = Depends(get_db)

):

    rows = db.execute(

        text("""

            SELECT DISTINCT ON (pipeline_name)

                pipeline_name,

                batch_id,

                status,

                records_processed,

                started_at,

                completed_at,

                EXTRACT(

                    EPOCH FROM (

                        completed_at - started_at

                    )

                ) AS duration_seconds

            FROM audit.pipeline_runs

            ORDER BY

                pipeline_name,

                started_at DESC,

                batch_id DESC

        """)

    ).mappings().all()

    return [dict(row) for row in rows]


@router.get("/history")

def pipeline_history(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    db: Connection = Depends(get_db)

):

    rows = db.execute(

        text("""

            SELECT

                batch_id,

                pipeline_name,

                status,

                records_processed,

                started_at,

                completed_at

            FROM audit.pipeline_runs

            ORDER BY

                started_at DESC,

                batch_id DESC

            LIMIT :limit

        """),

        {"limit": limit}

    ).mappings().all()

    return [dict(row) for row in rows]


@router.get("/enrichment-status")

def enrichment_status(

    db: Connection = Depends(get_db)

):

    rows = db.execute(

        text("""

            SELECT

                status,

                COUNT(*) AS total_artists

            FROM audit.musicbrainz_checkpoints

            GROUP BY status

            ORDER BY total_artists DESC

        """)

    ).mappings().all()

    return [dict(row) for row in rows]
