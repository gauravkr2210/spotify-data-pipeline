
import time

from pathlib import Path

from sqlalchemy import text

from src.database import get_engine

from src.utils import (
    setup_logger,
    generate_batch_id
)

from src.validate_gold import validate_gold


engine = get_engine()

logger = setup_logger()

BASE_DIR = Path(__file__).resolve().parent.parent

SQL_FILE = BASE_DIR / "sql" / "gold_load.sql"

PIPELINE_NAME = "spotify_gold_warehouse"


# ==========================================
# GET LATEST SUCCESSFUL SILVER RUN
# ==========================================

def get_latest_silver_run(connection):

    run_id = connection.execute(

        text("""
            SELECT batch_id

            FROM audit.pipeline_runs

            WHERE pipeline_name =
                'spotify_silver_transformation'

              AND status = 'SUCCESS'

            ORDER BY completed_at DESC,
                     batch_id DESC

            LIMIT 1
        """)

    ).scalar()

    if run_id is None:

        raise RuntimeError(
            "No successful Silver run found"
        )

    return run_id


# ==========================================
# EXECUTE GOLD SQL
# ==========================================

def execute_gold_sql(connection):

    if not SQL_FILE.exists():

        raise FileNotFoundError(SQL_FILE)

    script = SQL_FILE.read_text(
        encoding="utf-8"
    )

    driver_connection = (
        connection.connection.driver_connection
    )

    logger.info(
        "Executing Gold transformation SQL"
    )

    with driver_connection.cursor() as cursor:

        cursor.execute(script)

        while cursor.nextset():

            pass

    logger.info(
        "Gold transformation SQL completed"
    )


# ==========================================
# MAIN GOLD PIPELINE
# ==========================================

def run_pipeline():

    start_time = time.perf_counter()

    run_id = generate_batch_id()

    logger.info("=" * 65)

    logger.info("SPOTIFY GOLD DATA WAREHOUSE")

    logger.info("=" * 65)

    logger.info(f"Gold run ID: {run_id}")

    with engine.begin() as connection:

        connection.execute(

            text("""
                INSERT INTO audit.pipeline_runs (

                    batch_id,
                    pipeline_name,
                    status

                )

                VALUES (

                    :run_id,
                    :pipeline_name,
                    'RUNNING'

                )
            """),

            {

                "run_id": run_id,

                "pipeline_name": PIPELINE_NAME

            }

        )

    try:

        with engine.begin() as connection:

            # Same lock used by Silver pipeline.
            # Prevents concurrent Silver refresh.

            connection.execute(

                text("""
                    SELECT pg_advisory_xact_lock(
                        84261027
                    )
                """)

            )

            silver_run_id = get_latest_silver_run(
                connection
            )

            logger.info(
                f"Source Silver run: {silver_run_id}"
            )

            connection.execute(

                text("""
                    UPDATE audit.pipeline_runs

                    SET source_batch_id = :source_id

                    WHERE batch_id = :run_id
                """),

                {

                    "source_id": silver_run_id,

                    "run_id": run_id

                }

            )

            execute_gold_sql(connection)

            counts = validate_gold(connection)

            connection.execute(

                text("""
                    UPDATE audit.pipeline_runs

                    SET

                        status = 'SUCCESS',

                        completed_at =
                            CURRENT_TIMESTAMP,

                        records_processed = :records

                    WHERE batch_id = :run_id
                """),

                {

                    "records": counts["fact_tracks"],

                    "run_id": run_id

                }

            )

        elapsed = (
            time.perf_counter() - start_time
        )

        logger.info("=" * 65)

        logger.info(
            "GOLD PIPELINE COMPLETED SUCCESSFULLY"
        )

        logger.info(
            f"Fact records: {counts['fact_tracks']:,}"
        )

        logger.info(
            f"Total Gold records: {sum(counts.values()):,}"
        )

        logger.info(
            f"Execution time: {elapsed:.2f} seconds"
        )

        logger.info("=" * 65)

    except Exception as error:

        logger.exception(
            "Gold pipeline failed. "
            "Transaction rolled back."
        )

        with engine.begin() as connection:

            connection.execute(

                text("""
                    UPDATE audit.pipeline_runs

                    SET

                        status = 'FAILED',

                        completed_at =
                            CURRENT_TIMESTAMP,

                        error_message = :error

                    WHERE batch_id = :run_id
                """),

                {

                    "run_id": run_id,

                    "error": str(error)

                }

            )

        raise


if __name__ == "__main__":

    run_pipeline()
