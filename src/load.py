
import json

from sqlalchemy import text

from src.extract import DATASETS
from src.utils import setup_logger


logger = setup_logger()


def load_chunk(
    connection,
    table_name,
    chunk,
    key_column,
    source_file,
    batch_id
):

    # Validate destination table
    if table_name not in DATASETS:
        raise ValueError(
            f"Invalid table name: {table_name}"
        )

    # Validate source key column
    if key_column not in chunk.columns:
        raise ValueError(
            f"Missing key column: {key_column}"
        )

    records = []

    # Convert DataFrame rows into dictionaries
    for row in chunk.to_dict(orient="records"):

        source_id = row[key_column]

        if not source_id.strip():
            raise ValueError(
                f"Missing source ID in {source_file}"
            )

        records.append({
            "source_id": source_id,
            "raw_data": json.dumps(
                row,
                ensure_ascii=False,
                allow_nan=False
            ),
            "source_file": source_file,
            "batch_id": batch_id
        })

    if not records:
        return 0

    # Prepare SQL statement
    query = text(f"""
        INSERT INTO bronze.{table_name}
        (
            source_id,
            raw_data,
            source_file,
            batch_id
        )
        VALUES
        (
            :source_id,
            CAST(:raw_data AS JSONB),
            :source_file,
            :batch_id
        )
    """)

    # Bulk insertion
    connection.execute(query, records)

    return len(records)
