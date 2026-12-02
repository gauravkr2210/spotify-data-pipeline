
import time

from sqlalchemy import text

from src.database import get_engine

from src.utils import (
    setup_logger,
    generate_batch_id
)

from src.bronze_reader import (
    get_latest_bronze_batch,
    read_bronze_chunks
)

from src.cleaning import clean_text

from src.transform import (
    transform_artist,
    transform_artist_genres,
    create_placeholder_artist,
    transform_album,
    transform_album_artists,
    transform_album_markets,
    transform_album_images,
    transform_track,
    transform_track_artists,
    transform_track_markets,
    transform_audio_features,
    transform_lyrics_features
)

from src.load_silver import (
    bulk_insert,
    reset_silver,
    ensure_genres,
    ensure_markets,
    log_quality_issues
)

from src.quality_audit import (
    make_issue,
    audit_conversions
)

from src.validate_silver import validate_silver


engine = get_engine()

logger = setup_logger()

PIPELINE_NAME = "spotify_silver_transformation"


# ==========================================
# 1. START PIPELINE AUDIT
# ==========================================

def start_run(run_id, source_batch_id):

    with engine.begin() as connection:

        connection.execute(

            text("""
                INSERT INTO audit.pipeline_runs (

                    batch_id,
                    pipeline_name,
                    source_batch_id,
                    status

                )

                VALUES (

                    :run_id,
                    :pipeline_name,
                    :source_batch_id,
                    'RUNNING'

                )
            """),

            {

                "run_id": run_id,

                "pipeline_name": PIPELINE_NAME,

                "source_batch_id": source_batch_id

            }

        )


# ==========================================
# 2. FINISH PIPELINE AUDIT
# ==========================================

def finish_run(

    connection,
    run_id,
    status,
    records_processed,
    error_message=None

):

    connection.execute(

        text("""
            UPDATE audit.pipeline_runs

            SET

                status = :status,

                completed_at = CURRENT_TIMESTAMP,

                records_processed = :records,

                error_message = :error

            WHERE batch_id = :run_id
        """),

        {

            "run_id": run_id,

            "status": status,

            "records": records_processed,

            "error": error_message

        }

    )


# ==========================================
# 3. PROCESS ARTISTS
# ==========================================

def process_artists(

    connection,
    source_batch_id,
    run_id,
    artist_ids,
    genre_cache

):

    logger.info("Processing artists")

    processed = 0

    for chunk in read_bronze_chunks(

        "raw_artists",
        source_batch_id

    ):

        artists = []

        relationships = []

        issues = []

        for record in chunk:

            raw = record["raw_data"]

            artist = transform_artist(
                raw,
                source_batch_id
            )

            artists.append(artist)

            artist_ids.add(
                artist["artist_id"]
            )

            relationships.extend(
                transform_artist_genres(raw)
            )

            issues.extend(

                audit_conversions(

                    raw,
                    artist,
                    run_id,
                    "raw_artists",
                    record["source_id"]

                )

            )

            if artist["artist_name"] is None:

                issues.append(

                    make_issue(

                        run_id,
                        "raw_artists",
                        record["source_id"],
                        "name",
                        "MISSING_VALUE",
                        "Artist name is missing"

                    )

                )

        bulk_insert(
            connection, "artists", artists
        )

        ensure_genres(

            connection,

            [
                row["genre_name"]
                for row in relationships
            ],

            genre_cache

        )

        genre_rows = [

            {

                "artist_id": row["artist_id"],

                "genre_id":
                    genre_cache[row["genre_name"]]

            }

            for row in relationships

        ]

        bulk_insert(

            connection,
            "artist_genres",
            genre_rows

        )

        log_quality_issues(connection, issues)

        processed += len(chunk)

    logger.info(
        f"Artists processed: {processed:,}"
    )

    return processed


# ==========================================
# 4. PROCESS ALBUMS
# ==========================================

def process_albums(

    connection,
    source_batch_id,
    run_id,
    artist_ids,
    market_cache

):

    logger.info("Processing albums")

    processed = 0

    for chunk in read_bronze_chunks(

        "raw_albums",
        source_batch_id

    ):

        albums = []

        album_artists = []

        album_markets = []

        album_images = []

        placeholders = []

        issues = []

        for record in chunk:

            raw = record["raw_data"]

            album = transform_album(
                raw,
                source_batch_id
            )

            albums.append(album)

            issues.extend(

                audit_conversions(

                    raw,
                    album,
                    run_id,
                    "raw_albums",
                    record["source_id"]

                )

            )

            relationships = transform_album_artists(
                raw
            )

            for relationship in relationships:

                artist_id = relationship["artist_id"]

                if artist_id not in artist_ids:

                    placeholders.append(

                        create_placeholder_artist(

                            artist_id,
                            source_batch_id

                        )

                    )

                    artist_ids.add(artist_id)

                    issues.append(

                        make_issue(

                            run_id,
                            "raw_albums",
                            record["source_id"],
                            "artist_id",
                            "MISSING_REFERENCE",
                            "Placeholder artist created",
                            artist_id

                        )

                    )

                album_artists.append(relationship)

            album_markets.extend(

                transform_album_markets(raw)

            )

            album_images.extend(

                transform_album_images(raw)

            )

        bulk_insert(

            connection,
            "artists",
            placeholders

        )

        bulk_insert(

            connection,
            "albums",
            albums

        )

        ensure_markets(

            connection,

            [
                row["market_code"]
                for row in album_markets
            ],

            market_cache

        )

        bulk_insert(

            connection,
            "album_artists",
            album_artists

        )

        bulk_insert(

            connection,
            "album_markets",
            album_markets

        )

        bulk_insert(

            connection,
            "album_images",
            album_images

        )

        log_quality_issues(connection, issues)

        processed += len(chunk)

    logger.info(
        f"Albums processed: {processed:,}"
    )

    return processed


# ==========================================
# 5. PROCESS TRACKS
# ==========================================

def process_tracks(

    connection,
    source_batch_id,
    run_id,
    artist_ids,
    market_cache

):

    logger.info("Processing tracks")

    processed = 0

    for chunk in read_bronze_chunks(

        "raw_tracks",
        source_batch_id

    ):

        tracks = []

        track_artists = []

        track_markets = []

        placeholders = []

        issues = []

        for record in chunk:

            raw = record["raw_data"]

            track = transform_track(
                raw,
                source_batch_id
            )

            tracks.append(track)

            issues.extend(

                audit_conversions(

                    raw,
                    track,
                    run_id,
                    "raw_tracks",
                    record["source_id"]

                )

            )

            relationships = transform_track_artists(
                raw
            )

            for relationship in relationships:

                artist_id = relationship["artist_id"]

                if artist_id not in artist_ids:

                    placeholders.append(

                        create_placeholder_artist(

                            artist_id,
                            source_batch_id

                        )

                    )

                    artist_ids.add(artist_id)

                    issues.append(

                        make_issue(

                            run_id,
                            "raw_tracks",
                            record["source_id"],
                            "artists_id",
                            "MISSING_REFERENCE",
                            "Placeholder artist created",
                            artist_id

                        )

                    )

                track_artists.append(relationship)

            track_markets.extend(

                transform_track_markets(raw)

            )

        bulk_insert(

            connection,
            "artists",
            placeholders

        )

        bulk_insert(

            connection,
            "tracks",
            tracks

        )

        ensure_markets(

            connection,

            [
                row["market_code"]
                for row in track_markets
            ],

            market_cache

        )

        bulk_insert(

            connection,
            "track_artists",
            track_artists

        )

        bulk_insert(

            connection,
            "track_markets",
            track_markets

        )

        log_quality_issues(connection, issues)

        processed += len(chunk)

        if processed % 10000 == 0:

            logger.info(
                f"Tracks processed: {processed:,}"
            )

    logger.info(
        f"Tracks completed: {processed:,}"
    )

    return processed


# ==========================================
# 6. PROCESS AUDIO AND LYRICS FEATURES
# ==========================================

def process_features(

    connection,
    source_batch_id,
    run_id,
    source_table,
    destination_table,
    transform_function

):

    logger.info(
        f"Processing {source_table}"
    )

    processed = 0

    for chunk in read_bronze_chunks(

        source_table,
        source_batch_id

    ):

        transformed_records = []

        issues = []

        for record in chunk:

            raw = record["raw_data"]

            transformed = transform_function(

                raw,
                source_batch_id

            )

            transformed_records.append(
                transformed
            )

            issues.extend(

                audit_conversions(

                    raw,
                    transformed,
                    run_id,
                    source_table,
                    record["source_id"]

                )

            )

        bulk_insert(

            connection,
            destination_table,
            transformed_records

        )

        log_quality_issues(connection, issues)

        processed += len(chunk)

        if processed % 10000 == 0:

            logger.info(

                f"{destination_table}: "
                f"{processed:,} processed"

            )

    logger.info(

        f"{destination_table} completed: "
        f"{processed:,}"

    )

    return processed


# ==========================================
# 7. AUDIT UNUSED SOURCE REFERENCES
# ==========================================

def audit_source_references(

    connection,
    source_batch_id,
    run_id

):

    for table in ["raw_artists", "raw_albums"]:

        query = text(f"""
            INSERT INTO audit.data_quality_issues (

                batch_id,
                source_table,
                source_id,
                column_name,
                issue_type,
                issue_description,
                original_value

            )

            SELECT

                :run_id,

                :source_table,

                b.source_id,

                'track_id',

                'INVALID_REFERENCE',

                'Source track reference not found',

                b.raw_data ->> 'track_id'

            FROM bronze.{table} b

            LEFT JOIN silver.tracks t

                ON b.raw_data ->> 'track_id'
                   = t.track_id

            WHERE b.batch_id = :source_batch_id

              AND NULLIF(
                  TRIM(b.raw_data ->> 'track_id'),
                  ''
              ) IS NOT NULL

              AND t.track_id IS NULL
        """)

        connection.execute(

            query,

            {

                "run_id": run_id,

                "source_table": table,

                "source_batch_id": source_batch_id

            }

        )

    # Record all album references to missing artists,
    # including repeated references to one placeholder.

    connection.execute(

        text("""
            INSERT INTO audit.data_quality_issues (

                batch_id,
                source_table,
                source_id,
                column_name,
                issue_type,
                issue_description,
                original_value

            )

            SELECT

                :run_id,

                'raw_albums',

                aa.album_id,

                'artist_id',

                'PLACEHOLDER_REFERENCE',

                'Album references a placeholder artist',

                aa.artist_id

            FROM silver.album_artists aa

            JOIN silver.artists a
                ON aa.artist_id = a.artist_id

            WHERE a.is_placeholder = TRUE
        """),

        {"run_id": run_id}

    )


# ==========================================
# 8. MAIN PIPELINE ORCHESTRATOR
# ==========================================

def run_pipeline():

    start_time = time.perf_counter()

    source_batch_id = get_latest_bronze_batch()

    run_id = generate_batch_id()

    artist_ids = set()

    genre_cache = {}

    market_cache = set()

    total_processed = 0

    logger.info("=" * 65)

    logger.info("SPOTIFY SILVER ETL PIPELINE")

    logger.info("=" * 65)

    logger.info(
        f"Silver run ID: {run_id}"
    )

    logger.info(
        f"Source Bronze batch: {source_batch_id}"
    )

    start_run(run_id, source_batch_id)

    try:

        with engine.begin() as connection:

            # Prevent simultaneous Silver refreshes

            connection.execute(

                text("""
                    SELECT pg_advisory_xact_lock(
                        84261027
                    )
                """)

            )

            logger.info(
                "Resetting Silver snapshot"
            )

            reset_silver(connection)

            total_processed += process_artists(

                connection,
                source_batch_id,
                run_id,
                artist_ids,
                genre_cache

            )

            total_processed += process_albums(

                connection,
                source_batch_id,
                run_id,
                artist_ids,
                market_cache

            )

            total_processed += process_tracks(

                connection,
                source_batch_id,
                run_id,
                artist_ids,
                market_cache

            )

            total_processed += process_features(

                connection,
                source_batch_id,
                run_id,
                "raw_audio_features",
                "audio_features",
                transform_audio_features

            )

            total_processed += process_features(

                connection,
                source_batch_id,
                run_id,
                "raw_lyrics_features",
                "lyrics_features",
                transform_lyrics_features

            )

            audit_source_references(

                connection,
                source_batch_id,
                run_id

            )

            counts = validate_silver(connection)

            if total_processed != 430442:

                raise ValueError(

                    f"Unexpected source count: "
                    f"{total_processed}"

                )

            # Update audit status in the same
            # transaction as the Silver snapshot.

            finish_run(

                connection,
                run_id,
                "SUCCESS",
                total_processed

            )

        elapsed = time.perf_counter() - start_time

        logger.info("=" * 65)

        logger.info(
            "SILVER PIPELINE COMPLETED SUCCESSFULLY"
        )

        logger.info(
            f"Source records: {total_processed:,}"
        )

        logger.info(
            f"Silver records: {sum(counts.values()):,}"
        )

        logger.info(
            f"Execution time: {elapsed:.2f} seconds"
        )

        logger.info("=" * 65)

    except Exception as error:

        logger.exception(
            "Silver pipeline failed. "
            "Transaction rolled back."
        )

        with engine.begin() as connection:

            finish_run(

                connection,
                run_id,
                "FAILED",
                0,
                str(error)

            )

        raise


if __name__ == "__main__":

    run_pipeline()
