
import json

from sqlalchemy import text


# =========================================
# STORE RAW API RESPONSE
# =========================================

def save_raw_response(
    connection,
    spotify_artist_id,
    artist_name,
    endpoint,
    request_params,
    response,
    batch_id,
    response_status=200
):

    query = text("""

        INSERT INTO bronze.raw_musicbrainz_artists (

            spotify_artist_id,
            artist_name,
            endpoint,
            request_params,
            response_status,
            raw_data,
            batch_id

        )

        VALUES (

            :spotify_artist_id,
            :artist_name,
            :endpoint,
            CAST(:request_params AS JSONB),
            :response_status,
            CAST(:raw_data AS JSONB),
            :batch_id

        )

        ON CONFLICT (
            batch_id,
            spotify_artist_id,
            endpoint
        )

        DO NOTHING

    """)

    connection.execute(

        query,

        {

            "spotify_artist_id": spotify_artist_id,

            "artist_name": artist_name,

            "endpoint": endpoint,

            "request_params": json.dumps(
                request_params
            ),

            "response_status": response_status,

            "raw_data": json.dumps(
                response,
                ensure_ascii=False
            ),

            "batch_id": batch_id

        }

    )


# =========================================
# UPSERT ARTIST ENRICHMENT
# =========================================

def upsert_artist(connection, record):

    record = dict(record)

    for column in [
        "aliases",
        "tags",
        "external_urls"
    ]:

        record[column] = json.dumps(
            record[column],
            ensure_ascii=False
        )

    query = text("""

        INSERT INTO silver.artist_musicbrainz (

            spotify_artist_id,
            musicbrainz_id,
            artist_name,
            sort_name,
            artist_type,
            country_code,
            gender,
            disambiguation,
            begin_date,
            end_date,
            ended,
            aliases,
            tags,
            external_urls,
            match_method,
            source_batch_id

        )

        VALUES (

            :spotify_artist_id,
            :musicbrainz_id,
            :artist_name,
            :sort_name,
            :artist_type,
            :country_code,
            :gender,
            :disambiguation,
            :begin_date,
            :end_date,
            :ended,
            CAST(:aliases AS JSONB),
            CAST(:tags AS JSONB),
            CAST(:external_urls AS JSONB),
            :match_method,
            :source_batch_id

        )

        ON CONFLICT (spotify_artist_id)

        DO UPDATE SET

            musicbrainz_id =
                EXCLUDED.musicbrainz_id,

            artist_name =
                EXCLUDED.artist_name,

            sort_name =
                EXCLUDED.sort_name,

            artist_type =
                EXCLUDED.artist_type,

            country_code =
                EXCLUDED.country_code,

            gender =
                EXCLUDED.gender,

            disambiguation =
                EXCLUDED.disambiguation,

            begin_date =
                EXCLUDED.begin_date,

            end_date =
                EXCLUDED.end_date,

            ended =
                EXCLUDED.ended,

            aliases =
                EXCLUDED.aliases,

            tags =
                EXCLUDED.tags,

            external_urls =
                EXCLUDED.external_urls,

            match_method =
                EXCLUDED.match_method,

            source_batch_id =
                EXCLUDED.source_batch_id,

            updated_at =
                CURRENT_TIMESTAMP

    """)

    connection.execute(query, record)


# =========================================
# UPDATE INGESTION CHECKPOINT
# =========================================


# =========================================
# UPDATE INGESTION CHECKPOINT
# =========================================

def save_checkpoint(
    connection,
    spotify_artist_id,
    artist_name,
    status,
    batch_id,
    error=None
):

    query = text("""

        INSERT INTO audit.musicbrainz_checkpoints (

            spotify_artist_id,
            artist_name,
            status,
            attempts,
            last_attempt_at,
            next_retry_at,
            last_error,
            batch_id

        )

        VALUES (

            :spotify_artist_id,
            :artist_name,
            CAST(:status AS VARCHAR(20)),
            1,
            CURRENT_TIMESTAMP,

            CASE
                WHEN CAST(:status AS VARCHAR(20)) = 'FAILED'
                THEN CURRENT_TIMESTAMP
                     + INTERVAL '1 hour'
                ELSE NULL
            END,

            :error,
            :batch_id

        )

        ON CONFLICT (spotify_artist_id)

        DO UPDATE SET

            artist_name =
                EXCLUDED.artist_name,

            status =
                EXCLUDED.status,

            attempts =
                audit.musicbrainz_checkpoints.attempts + 1,

            last_attempt_at =
                CURRENT_TIMESTAMP,

            next_retry_at =
                EXCLUDED.next_retry_at,

            last_error =
                EXCLUDED.last_error,

            batch_id =
                EXCLUDED.batch_id

    """)

    connection.execute(

        query,

        {

            "spotify_artist_id": spotify_artist_id,

            "artist_name": artist_name,

            "status": status,

            "batch_id": batch_id,

            "error": error

        }

    )

