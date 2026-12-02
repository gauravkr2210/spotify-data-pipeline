
from pathlib import Path
import pandas as pd

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Raw data directory
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

# Find all CSV files recursively
csv_files = sorted(RAW_DATA_DIR.rglob("*.csv"))

print("=" * 70)
print("MUSIC DATA PIPELINE - DATASET INSPECTION")
print("=" * 70)

print(f"\nTotal CSV files found: {len(csv_files)}")

# Inspect each CSV file
for file in csv_files:

    print("\n" + "=" * 70)
    print(f"FILE: {file.name}")
    print("=" * 70)

    # Calculate file size
    size_mb = file.stat().st_size / (1024 ** 2)

    print(f"File size: {size_mb:.2f} MB")

    # Read only the first 5 rows
    df = pd.read_csv(file, nrows=5)

    print(f"Total columns: {len(df.columns)}")

    print("\nCOLUMN NAMES:")

    for index, column in enumerate(df.columns, start=1):
        print(f"{index}. {column}")

    print("\nSAMPLE DATA TYPES:")
    print(df.dtypes)

    print("\nFIRST 2 ROWS:")
    print(df.head(2).to_string(index=False))

print("\nDataset inspection completed!")
