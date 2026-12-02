
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from src.utils import setup_logger


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

DATA_DIR = (
    BASE_DIR / "data" / "raw" / "SpotGenTrack"
)

SOURCE_DIR = DATA_DIR / "Data Sources"

FEATURE_DIR = DATA_DIR / "Features Extracted"


# Pipeline configuration
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))

logger = setup_logger()


# Dataset configuration
DATASETS = {

    "raw_artists": {
        "path": SOURCE_DIR / "spotify_artists.csv",
        "key": "id",
        "expected_rows": 56129
    },

    "raw_albums": {
        "path": SOURCE_DIR / "spotify_albums.csv",
        "key": "id",
        "expected_rows": 75511
    },

    "raw_tracks": {
        "path": SOURCE_DIR / "spotify_tracks.csv",
        "key": "id",
        "expected_rows": 101939
    },

    "raw_audio_features": {
        "path": FEATURE_DIR / "low_level_audio_features.csv",
        "key": "track_id",
        "expected_rows": 101909
    },

    "raw_lyrics_features": {
        "path": FEATURE_DIR / "lyrics_features.csv",
        "key": "track_id",
        "expected_rows": 94954
    }

}


# Extract CSV data in chunks
def extract_data(file_path, chunk_size=CHUNK_SIZE):

    if not file_path.exists():

        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    logger.info(f"Extracting: {file_path.name}")

    for chunk in pd.read_csv(
        file_path,
        chunksize=chunk_size,
        dtype=str,
        keep_default_na=False,
        na_filter=False
    ):

        yield chunk


# Test extraction
if __name__ == "__main__":

    for table_name, config in DATASETS.items():

        logger.info(f"Testing dataset: {table_name}")

        chunks = extract_data(config["path"])

        try:

            first_chunk = next(chunks)

            logger.info(
                f"Rows in first chunk: {len(first_chunk)}"
            )

            logger.info(
                f"Total columns: {len(first_chunk.columns)}"
            )

        finally:

            chunks.close()

    logger.info("Extraction test completed successfully")
