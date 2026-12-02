
import os
import json

from sqlalchemy import text

from src.database import get_engine
from src.utils import setup_logger


engine = get_engine()

logger = setup_logger()

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))


BRONZE_TABLES = {
    "raw_artists",
    "raw_albums",
    "raw_tracks",
    "raw_audio_features",
    "raw_lyrics_features"
}


# ==========================================
# GET LATEST SUCCESSFUL BRONZE BATCH
# ==========================================

def get_latest_bronze_batch():

    query = text("""
        SELECT batch_id
        FROM audit.pipeline_runs
        WHERE status = 'SUCCESS'
          AND pipeline_name = :pipeline_name
        ORDER BY completed_at DESC, batch_id DESC
        LIMIT 1
    """)

    with engine.connect() as connection:

        batch_id = connection.execute(
            query,
            {
                "pipeline_name": os.getenv(
                    "PIPELINE_NAME",
                    "spotify_bronze_ingestion"
                )
            }
        ).scalar()

    if batch_id is None:

        raise RuntimeError(
            "No successful Bronze batch found"
        )

    return batch_id


# ==========================================
# READ BRONZE DATA IN CHUNKS
# ==========================================

def read_bronze_chunks(
    table_name,
    batch_id,
    chunk_size=CHUNK_SIZE
):

    if table_name not in BRONZE_TABLES:

        raise ValueError(
            f"Invalid Bronze table: {table_name}"
        )

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    query = text(f"""
        SELECT
            source_id,
            raw_data
        FROM bronze.{table_name}
        WHERE batch_id = :batch_id
        ORDER BY ingestion_id
    """)

    logger.info(
        f"Reading bronze.{table_name}"
    )

    with engine.connect() as connection:

        result = connection.execution_options(
            stream_results=True
        ).execute(
            query,
            {"batch_id": batch_id}
        )

        try:

            for partition in result.partitions(chunk_size):

                records = []

                for row in partition:

                    raw_data = row.raw_data

                    if isinstance(raw_data, str):
                        raw_data = json.loads(raw_data)

                    records.append({
                        "source_id": row.source_id,
                        "raw_data": raw_data
                    })

                yield records

        finally:

            result.close()


# ==========================================
# TEST BRONZE READER
# ==========================================

if __name__ == "__main__":

    batch_id = get_latest_bronze_batch()

    logger.info(f"Selected batch: {batch_id}")

    for table_name in sorted(BRONZE_TABLES):

        chunks = read_bronze_chunks(
            table_name,
            batch_id
        )

        try:

            first_chunk = next(chunks)

            logger.info(
                f"{table_name} | "
                f"Rows: {len(first_chunk)}"
            )

        finally:

            chunks.close()

    logger.info("Bronze reader test completed")
