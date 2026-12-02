
from pathlib import Path
import pandas as pd
import ast

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "raw" / "SpotGenTrack"

SOURCE_DIR = DATA_DIR / "Data Sources"
FEATURE_DIR = DATA_DIR / "Features Extracted"

# Load only the required columns
artists = pd.read_csv(
    SOURCE_DIR / "spotify_artists.csv",
    usecols=["id", "track_id"],
    dtype="string"
)

albums = pd.read_csv(
    SOURCE_DIR / "spotify_albums.csv",
    usecols=["id", "artist_id", "track_id"],
    dtype="string"
)

tracks = pd.read_csv(
    SOURCE_DIR / "spotify_tracks.csv",
    usecols=["id", "album_id", "artists_id"],
    dtype="string"
)

audio = pd.read_csv(
    FEATURE_DIR / "low_level_audio_features.csv",
    usecols=["track_id"],
    dtype="string"
)

lyrics = pd.read_csv(
    FEATURE_DIR / "lyrics_features.csv",
    usecols=["track_id"],
    dtype="string"
)

# Create sets of valid primary keys
artist_ids = set(artists["id"].dropna())
album_ids = set(albums["id"].dropna())
track_ids = set(tracks["id"].dropna())


# Foreign key validation function
def validate_fk(name, foreign_keys, primary_keys):

    keys = pd.Series(foreign_keys, dtype="string")
    keys = keys.str.strip().replace("", pd.NA)

    missing = int(keys.isna().sum())

    invalid = keys[
        keys.notna() & ~keys.isin(primary_keys)
    ]

    print("\n" + "=" * 65)
    print(name)
    print("=" * 65)

    print(f"Total references: {len(keys):,}")
    print(f"Missing references: {missing:,}")
    print(f"Invalid references: {len(invalid):,}")
    print(f"Unique invalid IDs: {invalid.nunique():,}")

    if missing == 0 and invalid.empty:
        print("Validation: PASSED")
    else:
        print("Validation: FAILED")
        print("Sample invalid IDs:")
        print(invalid.drop_duplicates().head(5).tolist())


# 1. Tracks -> Albums
validate_fk(
    "TRACKS -> ALBUMS",
    tracks["album_id"],
    album_ids
)

# 2. Albums -> Artists
validate_fk(
    "ALBUMS -> ARTISTS",
    albums["artist_id"],
    artist_ids
)

# 3. Albums -> Tracks (source references)
validate_fk(
    "ALBUMS -> TRACKS",
    albums["track_id"],
    track_ids
)

# 4. Artists -> Tracks (source references)
validate_fk(
    "ARTISTS -> TRACKS",
    artists["track_id"],
    track_ids
)

# 5. Tracks -> Artists (many-to-many)
track_artist_pairs = []
parse_errors = 0
empty_artist_lists = 0

for track_id, raw_artists in zip(
    tracks["id"],
    tracks["artists_id"]
):

    try:
        parsed = ast.literal_eval(str(raw_artists))

        if not isinstance(parsed, list):
            raise ValueError("Expected a list")

        if not parsed:
            empty_artist_lists += 1

        for artist_id in parsed:
            track_artist_pairs.append(
                (track_id, artist_id)
            )

    except (ValueError, SyntaxError, TypeError):
        parse_errors += 1

track_artists = pd.DataFrame(
    track_artist_pairs,
    columns=["track_id", "artist_id"]
)

validate_fk(
    "TRACK_ARTISTS -> ARTISTS",
    track_artists["artist_id"],
    artist_ids
)

print(f"Artist list parsing errors: {parse_errors:,}")
print(f"Empty artist lists: {empty_artist_lists:,}")
print(f"Total track-artist pairs: {len(track_artists):,}")

print(
    "Duplicate track-artist pairs:",
    track_artists.duplicated().sum()
)

# 6. Audio features -> Tracks
validate_fk(
    "AUDIO FEATURES -> TRACKS",
    audio["track_id"],
    track_ids
)

# 7. Lyrics features -> Tracks
validate_fk(
    "LYRICS FEATURES -> TRACKS",
    lyrics["track_id"],
    track_ids
)

# Feature coverage analysis
audio_ids = set(audio["track_id"].dropna())
lyrics_ids = set(lyrics["track_id"].dropna())

print("\n" + "=" * 65)
print("FEATURE COVERAGE ANALYSIS")
print("=" * 65)

print(
    f"Tracks without audio features: "
    f"{len(track_ids - audio_ids):,}"
)

print(
    f"Tracks without lyrics features: "
    f"{len(track_ids - lyrics_ids):,}"
)

print(
    f"Tracks with both features: "
    f"{len(track_ids & audio_ids & lyrics_ids):,}"
)

print(
    f"Audio feature coverage: "
    f"{len(track_ids & audio_ids) / len(track_ids) * 100:.2f}%"
)

print(
    f"Lyrics feature coverage: "
    f"{len(track_ids & lyrics_ids) / len(track_ids) * 100:.2f}%"
)

print("\nRelationship validation completed!")
