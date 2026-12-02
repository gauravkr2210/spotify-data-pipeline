
import json

from sqlalchemy import text

from src.database import get_engine


engine = get_engine()


TABLES = [
    "raw_artists",
    "raw_albums",
    "raw_tracks",
    "raw_audio_features",
    "raw_lyrics_features"
]


def inspect_bronze():

    with engine.connect() as connection:

        # Identify latest successful Bronze batch
        batch_id = connection.execute(
            text("""
                SELECT batch_id
                FROM audit.pipeline_runs
                WHERE status = 'SUCCESS'
                  AND pipeline_name =
                      'spotify_bronze_ingestion'
                ORDER BY completed_at DESC
                LIMIT 1
            """)
        ).scalar()

        if batch_id is None:
            raise ValueError(
                "No successful Bronze batch found."
            )

        print("=" * 70)
        print("BRONZE DATA INSPECTION")
        print("=" * 70)

        print(f"Selected Batch ID: {batch_id}")

        for table_name in TABLES:

            print("\n" + "=" * 70)
            print(f"TABLE: bronze.{table_name}")
            print("=" * 70)

            # Count records
            count = connection.execute(
                text(f"""
                    SELECT COUNT(*)
                    FROM bronze.{table_name}
                    WHERE batch_id = :batch_id
                """),
                {"batch_id": batch_id}
            ).scalar()

            print(f"Total records: {count:,}")

            # Retrieve one sample JSONB record
            sample = connection.execute(
                text(f"""
                    SELECT raw_data
                    FROM bronze.{table_name}
                    WHERE batch_id = :batch_id
                    LIMIT 1
                """),
                {"batch_id": batch_id}
            ).scalar()

            if sample is None:
                print("No records found.")
                continue

            if isinstance(sample, str):
                sample = json.loads(sample)

            print(f"Total fields: {len(sample)}")

            print("\nFIELD NAMES AND SAMPLE VALUES:\n")

            for index, (key, value) in enumerate(
                sample.items(),
                start=1
            ):

                sample_value = str(value)

                # Prevent very long output
                if len(sample_value) > 150:
                    sample_value = (
                        sample_value[:150] + "..."
                    )

                print(
                    f"{index:3}. "
                    f"{key:40} | "
                    f"{type(value).__name__:10} | "
                    f"{sample_value}"
                )

        print("\n" + "=" * 70)
        print("BRONZE INSPECTION COMPLETED")
        print("=" * 70)


if __name__ == "__main__":

    inspect_bronze()
