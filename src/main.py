
import os
import time

from sqlalchemy import text

from src.database import get_engine
from src.extract import DATASETS, extract_data
from src.load import load_chunk
from src.utils import setup_logger, generate_batch_id


logger = setup_logger()

engine = get_engine()

PIPELINE_NAME = os.getenv(
    "PIPELINE_NAME",
    "spotify_bronze_ingestion"
)


# Register pipeline execution
def start_pipeline_run(batch_id):

    with engine.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO audit.pipeline_runs
                (
                    batch_id,
                    pipeline_name,
                    status
                )
                VALUES
                (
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


# Update pipeline execution status
def finish_pipeline_run(
    batch_id,
    status,
    records_processed,
    error_message=None
):

    with engine.begin() as connection:

        connection.execute(
            text("""
                UPDATE audit.pipeline_runs
                SET
                    status = :status,
                    completed_at = CURRENT_TIMESTAMP,
                    records_processed = :records_processed,
                    error_message = :error_message
                WHERE batch_id = :batch_id
            """),
            {
                "batch_id": batch_id,
                "status": status,
                "records_processed": records_processed,
                "error_message": error_message
            }
        )


# Main pipeline function
def run_pipeline():

    batch_id = generate_batch_id()

    start_time = time.perf_counter()

    total_records = 0

    logger.info("=" * 65)
    logger.info("SPOTIFY BRONZE INGESTION PIPELINE")
    logger.info("=" * 65)

    logger.info(f"Batch ID: {batch_id}")

    start_pipeline_run(batch_id)

    try:

        # One transaction for all five datasets
        with engine.begin() as connection:

            for table_name, config in DATASETS.items():

                file_path = config["path"]

                key_column = config["key"]

                expected_rows = config["expected_rows"]

                dataset_records = 0

                chunk_number = 0

                logger.info("-" * 65)

                logger.info(
                    f"Processing dataset: {file_path.name}"
                )

                logger.info(
                    f"Destination: bronze.{table_name}"
                )

                # Extract and load each chunk
                for chunk in extract_data(file_path):

                    chunk_number += 1

                    inserted = load_chunk(
                        connection=connection,
                        table_name=table_name,
                        chunk=chunk,
                        key_column=key_column,
                        source_file=file_path.name,
                        batch_id=batch_id
                    )

                    dataset_records += inserted

                    # Log progress every 10 chunks
                    if chunk_number % 10 == 0:

                        logger.info(
                            f"Chunk {chunk_number} | "
                            f"Rows processed: "
                            f"{dataset_records:,}"
                        )

                # Validate record count
                if dataset_records != expected_rows:

                    raise ValueError(
                        f"Row count mismatch for "
                        f"{table_name}. "
                        f"Expected: {expected_rows}, "
                        f"Actual: {dataset_records}"
                    )

                total_records += dataset_records

                logger.info(
                    f"Dataset completed: {table_name}"
                )

                logger.info(
                    f"Rows processed: {dataset_records:,}"
                )

        # Transaction committed successfully
        finish_pipeline_run(
            batch_id=batch_id,
            status="SUCCESS",
            records_processed=total_records
        )

    except Exception as error:

        logger.exception("Pipeline execution failed")

        finish_pipeline_run(
            batch_id=batch_id,
            status="FAILED",
            records_processed=0,
            error_message=str(error)
        )

        raise

    elapsed_time = time.perf_counter() - start_time

    logger.info("=" * 65)
    logger.info("PIPELINE COMPLETED SUCCESSFULLY")

    logger.info(f"Batch ID: {batch_id}")

    logger.info(
        f"Total records inserted: {total_records:,}"
    )

    logger.info(
        f"Execution time: {elapsed_time:.2f} seconds"
    )

    logger.info("=" * 65)


if __name__ == "__main__":

    run_pipeline()
