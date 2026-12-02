
import os
import time

import requests

from sqlalchemy import text

from src.database import get_engine

from src.utils import (
    setup_logger,
    generate_batch_id
)

from src.api.musicbrainz_client import (
    MusicBrainzClient
)

from src.api.musicbrainz_transform import (
    extract_artist_mbids,
    transform_artist_metadata
)

from src.api.musicbrainz_loader import (
    save_raw_response,
    upsert_artist,
    save_checkpoint
)


engine = get_engine()

logger = setup_logger()

PIPELINE_NAME = "musicbrainz_artist_ingestion"

BATCH_SIZE = int(
    os.getenv("MUSICBRAINZ_BATCH_SIZE", "20")
)


# =========================================
# 1. SELECT UNPROCESSED ARTISTS
# =========================================

def select_artists():

    query = text("""

        SELECT

            a.artist_id,

            a.artist_name,

            a.followers

        FROM silver.artists a

        LEFT JOIN audit.musicbrainz_checkpoints c

            ON a.artist_id = c.spotify_artist_id

        WHERE a.is_placeholder = FALSE

          AND a.artist_name IS NOT NULL

          AND TRIM(a.artist_name) <> ''

          AND (

              c.spotify_artist_id IS NULL

              OR (

                  c.status = 'FAILED'

                  AND c.attempts < 3

                  AND c.next_retry_at
                      <= CURRENT_TIMESTAMP

              )

          )

        ORDER BY

            a.followers DESC NULLS LAST,

            a.artist_id

        LIMIT :batch_size

    """)

    with engine.connect() as connection:

        return connection.execute(

            query,

            {"batch_size": BATCH_SIZE}

        ).mappings().all()


# =========================================
# 2. START AUDIT RUN
# =========================================

def start_run(batch_id):

    with engine.begin() as connection:

        connection.execute(

            text("""

                INSERT INTO audit.pipeline_runs (

                    batch_id,

                    pipeline_name,

                    status

                )

                VALUES (

                    :batch_id,

                    :pipeline_name,

                    'RUNNING'

                )

            """),

            {

                "batch_id": batch_id,

                "pipeline_name": PIPELINE_NAME

            }

        )


# =========================================
# 3. FINISH AUDIT RUN
# =========================================

def finish_run(
    batch_id,
    status,
    processed,
    error=None
):

    with engine.begin() as connection:

        connection.execute(

            text("""

                UPDATE audit.pipeline_runs

                SET

                    status = :status,

                    records_processed = :processed,

                    completed_at = CURRENT_TIMESTAMP,

                    error_message = :error

                WHERE batch_id = :batch_id

            """),

            {

                "batch_id": batch_id,

                "status": status,

                "processed": processed,

                "error": error

            }

        )


# =========================================
# 4. PROCESS ONE ARTIST
# =========================================

def process_artist(client, artist, batch_id):

    spotify_id = artist["artist_id"]

    artist_name = artist["artist_name"]

    spotify_url = (
        "https://open.spotify.com/artist/"
        f"{spotify_id}"
    )

    raw_responses = []

    enrichment = None

    # -------------------------------------
    # STEP A: LOOKUP USING SPOTIFY URL
    # -------------------------------------

    try:

        lookup = client.lookup_spotify_artist(
            spotify_id
        )

        lookup_status = 200

    except requests.exceptions.HTTPError as error:

        if (

            error.response is not None

            and error.response.status_code == 404

        ):

            lookup_status = 404

            try:

                lookup = error.response.json()

            except ValueError:

                lookup = {
                    "response_text": error.response.text
                }

        else:

            raise

    raw_responses.append({

        "endpoint": "url",

        "request_params": {

            "resource": spotify_url,

            "inc": "artist-rels",

            "fmt": "json"

        },

        "response": lookup,

        "response_status": lookup_status

    })

    mbids = (

        extract_artist_mbids(lookup)

        if lookup_status == 200

        else []

    )

    # -------------------------------------
    # STEP B: VERIFIED ARTIST MATCH
    # -------------------------------------

    if len(mbids) == 1:

        mbid = mbids[0]

        metadata = client.get_artist(mbid)

        if metadata.get("id") != mbid:

            raise ValueError(
                "Unexpected MusicBrainz artist ID"
            )

        raw_responses.append({

            "endpoint": f"artist/{mbid}",

            "request_params": {

                "inc": "aliases+url-rels+tags",

                "fmt": "json"

            },

            "response": metadata,

            "response_status": 200

        })

        enrichment = transform_artist_metadata(

            spotify_id,

            metadata,

            batch_id

        )

        status = "VERIFIED"

    # -------------------------------------
    # STEP C: MULTIPLE URL MATCHES
    # -------------------------------------

    elif len(mbids) > 1:

        status = "AMBIGUOUS"

    # -------------------------------------
    # STEP D: FALLBACK NAME SEARCH
    # -------------------------------------

    else:

        search = client.search_artist(

            artist_name,

            limit=5

        )

        escaped_name = (

            artist_name

            .replace("\\", "\\\\")

            .replace('"', '\\"')

        )

        raw_responses.append({

            "endpoint": "artist",

            "request_params": {

                "query": f'artist:"{escaped_name}"',

                "limit": 5,

                "offset": 0,

                "fmt": "json"

            },

            "response": search,

            "response_status": 200

        })

        candidates = search.get("artists", [])

        total_matches = search.get(
            "count",
            len(candidates)
        )

        if not candidates:

            status = "NOT_FOUND"

        elif total_matches == 1:

            status = "CANDIDATE"

        else:

            status = "AMBIGUOUS"

    # -------------------------------------
    # STEP E: ATOMIC DATABASE WRITE
    # -------------------------------------

    with engine.begin() as connection:

        for raw in raw_responses:

            save_raw_response(

                connection,

                spotify_id,

                artist_name,

                raw["endpoint"],

                raw["request_params"],

                raw["response"],

                batch_id,

                raw["response_status"]

            )

        if enrichment is not None:

            upsert_artist(

                connection,

                enrichment

            )

        save_checkpoint(

            connection,

            spotify_id,

            artist_name,

            status,

            batch_id

        )

    return status


# =========================================
# 5. MAIN INGESTION PIPELINE
# =========================================

def run_pipeline():

    start_time = time.perf_counter()

    batch_id = generate_batch_id()

    processed = 0

    stats = {

        "VERIFIED": 0,

        "CANDIDATE": 0,

        "AMBIGUOUS": 0,

        "NOT_FOUND": 0,

        "FAILED": 0

    }

    client = MusicBrainzClient()

    try:

        # Prevent two instances of this API
        # pipeline from running simultaneously.

        with engine.connect() as lock_connection:

            acquired = lock_connection.execute(

                text("""

                    SELECT pg_try_advisory_lock(
                        84261028
                    )

                """)

            ).scalar_one()

            lock_connection.commit()

            if not acquired:

                logger.warning(
                    "API pipeline is already running"
                )

                return

            try:

                start_run(batch_id)

                try:

                    artists = select_artists()

                    total = len(artists)

                    logger.info("=" * 65)

                    logger.info(
                        "MUSICBRAINZ API INGESTION"
                    )

                    logger.info(
                        f"Batch ID: {batch_id}"
                    )

                    logger.info(
                        f"Selected artists: {total}"
                    )

                    for index, artist in enumerate(
                        artists,
                        start=1
                    ):

                        logger.info(

                            f"[{index}/{total}] "

                            f"{artist['artist_name']}"

                        )

                        try:

                            status = process_artist(

                                client,

                                artist,

                                batch_id

                            )

                        except requests.exceptions.RequestException as error:

                            logger.warning(

                                f"API request failed: {error}"

                            )

                            with engine.begin() as connection:

                                save_checkpoint(

                                    connection,

                                    artist["artist_id"],

                                    artist["artist_name"],

                                    "FAILED",

                                    batch_id,

                                    str(error)

                                )

                            status = "FAILED"

                        stats[status] += 1

                        processed += 1

                        logger.info(
                            f"Match status: {status}"
                        )

                        # Avoid repeatedly contacting
                        # an unavailable API.

                        if stats["FAILED"] >= 3:

                            raise RuntimeError(

                                "Stopping batch after "

                                "three API failures"

                            )

                    if stats["FAILED"]:

                        finish_run(

                            batch_id,

                            "FAILED",

                            processed,

                            f"{stats['FAILED']} artist requests failed"

                        )

                    else:

                        finish_run(

                            batch_id,

                            "SUCCESS",

                            processed

                        )

                    logger.info("=" * 65)

                    logger.info(
                        "API INGESTION SUMMARY"
                    )

                    for status, count in stats.items():

                        logger.info(
                            f"{status}: {count}"
                        )

                    elapsed = (
                        time.perf_counter() - start_time
                    )

                    logger.info(
                        f"Execution time: {elapsed:.2f}s"
                    )

                except BaseException as error:

                    finish_run(

                        batch_id,

                        "FAILED",

                        processed,

                        str(error)

                    )

                    raise

            finally:

                lock_connection.execute(

                    text("""

                        SELECT pg_advisory_unlock(
                            84261028
                        )

                    """)

                )

                lock_connection.commit()

    finally:

        client.close()


if __name__ == "__main__":

    run_pipeline()
