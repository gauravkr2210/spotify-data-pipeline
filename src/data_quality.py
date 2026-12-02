
from pathlib import Path
from collections import Counter
import pandas as pd

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

# Number of rows processed at a time
CHUNK_SIZE = 10000

# Candidate primary keys
KEY_COLUMNS = {
    "spotify_artists.csv": "id",
    "spotify_albums.csv": "id",
    "spotify_tracks.csv": "id",
    "low_level_audio_features.csv": "track_id",
    "lyrics_features.csv": "track_id"
}

# Find all CSV files
csv_files = sorted(RAW_DATA_DIR.rglob("*.csv"))

for file in csv_files:

    print("\n" + "=" * 70)
    print(f"DATA QUALITY REPORT: {file.name}")
    print("=" * 70)

    total_rows = 0
    missing_values = Counter()
    key_counts = Counter()
    missing_keys = 0

    key_column = KEY_COLUMNS.get(file.name)

    # Read the dataset in chunks
    for chunk in pd.read_csv(
        file,
        chunksize=CHUNK_SIZE,
        dtype="string"
    ):

        # Count total records
        total_rows += len(chunk)

        # Count missing values
        missing_values.update(
            chunk.isnull().sum().to_dict()
        )

        # Analyse candidate primary key
        if key_column in chunk.columns:

            keys = chunk[key_column].str.strip()
            keys = keys.replace("", pd.NA)

            missing_keys += int(keys.isna().sum())

            key_counts.update(
                keys.dropna().tolist()
            )

    # Count unique keys
    unique_keys = len(key_counts)

    # Count repeated key occurrences
    duplicate_keys = sum(
        count - 1
        for count in key_counts.values()
        if count > 1
    )

    print(f"Total rows: {total_rows:,}")
    print(f"Candidate key: {key_column}")
    print(f"Unique keys: {unique_keys:,}")
    print(f"Missing keys: {missing_keys:,}")
    print(f"Duplicate key occurrences: {duplicate_keys:,}")

    # Check primary key eligibility
    if total_rows > 0 and missing_keys == 0 and duplicate_keys == 0 and unique_keys == total_rows:
        print("Primary key validation: PASSED")
    else:
        print("Primary key validation: FAILED")

    print("\nMISSING VALUES BY COLUMN:")

    for column, count in missing_values.most_common():

        if count > 0:

            percentage = (
                count / total_rows
            ) * 100

            print(
                f"{column}: "
                f"{count:,} ({percentage:.2f}%)"
            )

    if not any(missing_values.values()):
        print("No missing values found.")

print("\nData quality analysis completed!")
