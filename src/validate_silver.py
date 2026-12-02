
from sqlalchemy import text

from src.database import get_engine

from src.utils import setup_logger


logger = setup_logger()


EXPECTED_COUNTS = {

    "artists": 56585,

    "albums": 75511,

    "tracks": 101939,

    "track_artists": 139878,

    "audio_features": 101909,

    "lyrics_features": 94954

}


ALL_TABLES = [

    "artists",
    "albums",
    "tracks",
    "genres",
    "markets",
    "artist_genres",
    "album_artists",
    "track_artists",
    "album_markets",
    "track_markets",
    "album_images",
    "audio_features",
    "lyrics_features"

]


def validate_silver(connection):

    logger.info("=" * 65)

    logger.info("SILVER DATA VALIDATION")

    counts = {}

    for table in ALL_TABLES:

        count = connection.execute(

            text(
                f"SELECT COUNT(*) FROM silver.{table}"
            )

        ).scalar_one()

        counts[table] = count

        logger.info(
            f"{table}: {count:,}"
        )

        expected = EXPECTED_COUNTS.get(table)

        if expected is not None:

            if count != expected:

                raise ValueError(

                    f"Count mismatch for {table}. "

                    f"Expected: {expected}, "

                    f"Actual: {count}"

                )

    # Validate placeholder artists

    placeholders = connection.execute(

        text("""
            SELECT COUNT(*)
            FROM silver.artists
            WHERE is_placeholder = TRUE
        """)

    ).scalar_one()

    if placeholders != 456:

        raise ValueError(

            f"Expected 456 placeholder artists, "

            f"found {placeholders}"

        )

    # Validate missing audio features

    missing_audio = connection.execute(

        text("""
            SELECT COUNT(*)
            FROM silver.tracks t
            LEFT JOIN silver.audio_features a
                ON t.track_id = a.track_id
            WHERE a.track_id IS NULL
        """)

    ).scalar_one()

    if missing_audio != 30:

        raise ValueError(
            f"Unexpected missing audio: {missing_audio}"
        )

    # Validate missing lyrics features

    missing_lyrics = connection.execute(

        text("""
            SELECT COUNT(*)
            FROM silver.tracks t
            LEFT JOIN silver.lyrics_features l
                ON t.track_id = l.track_id
            WHERE l.track_id IS NULL
        """)

    ).scalar_one()

    if missing_lyrics != 6985:

        raise ValueError(
            f"Unexpected missing lyrics: {missing_lyrics}"
        )

    logger.info(
        f"Placeholder artists: {placeholders:,}"
    )

    logger.info(
        f"Tracks without audio: {missing_audio:,}"
    )

    logger.info(
        f"Tracks without lyrics: {missing_lyrics:,}"
    )

    logger.info(
        f"Total Silver records: {sum(counts.values()):,}"
    )

    logger.info("SILVER VALIDATION PASSED")

    return counts


if __name__ == "__main__":

    engine = get_engine()

    with engine.connect() as connection:

        validate_silver(connection)
