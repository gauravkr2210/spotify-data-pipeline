
from sqlalchemy import text

from src.database import get_engine
from src.utils import setup_logger


logger = setup_logger()


EXPECTED_COUNTS = {

    "dim_track": 101939,

    "dim_artist": 56585,

    "dim_album": 75511,

    "fact_tracks": 101939,

    "bridge_track_artist": 139878

}


ALL_TABLES = [

    "dim_track",

    "dim_artist",

    "dim_album",

    "dim_genre",

    "dim_market",

    "dim_release_date",

    "fact_tracks",

    "bridge_track_artist",

    "bridge_track_genre",

    "bridge_track_market"

]


def validate_gold(connection):

    logger.info("=" * 65)

    logger.info("GOLD DATA WAREHOUSE VALIDATION")

    counts = {}

    for table in ALL_TABLES:

        count = connection.execute(

            text(
                f"SELECT COUNT(*) FROM gold.{table}"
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

                    f"{table}: Expected {expected}, "
                    f"found {count}"

                )

    # Validate fact table grain

    unique_tracks = connection.execute(

        text("""
            SELECT COUNT(DISTINCT track_key)
            FROM gold.fact_tracks
        """)

    ).scalar_one()

    if unique_tracks != counts["fact_tracks"]:

        raise ValueError(
            "Duplicate track facts detected"
        )

    # Validate feature coverage

    coverage = connection.execute(

        text("""
            SELECT

                COUNT(*) FILTER (
                    WHERE has_audio_features
                ) AS audio_count,

                COUNT(*) FILTER (
                    WHERE has_lyrics_features
                ) AS lyrics_count,

                COUNT(*) FILTER (
                    WHERE has_audio_features
                      AND has_lyrics_features
                ) AS both_count

            FROM gold.fact_tracks
        """)

    ).mappings().one()

    expected_coverage = {

        "audio_count": 101909,

        "lyrics_count": 94954,

        "both_count": 94924

    }

    for key, expected in expected_coverage.items():

        if coverage[key] != expected:

            raise ValueError(

                f"{key}: Expected {expected}, "
                f"found {coverage[key]}"

            )

    # Validate market relationship preservation

    silver_market_count = connection.execute(

        text("""
            SELECT COUNT(*)
            FROM silver.track_markets
        """)

    ).scalar_one()

    if (
        counts["bridge_track_market"]
        != silver_market_count
    ):

        raise ValueError(
            "Market relationship count mismatch"
        )

    # Validate fact-level relationship counts

    relationship_checks = {

        "artist_count": "bridge_track_artist",

        "genre_count": "bridge_track_genre",

        "market_count": "bridge_track_market"

    }

    for column, table in relationship_checks.items():

        total = connection.execute(

            text(f"""
                SELECT COALESCE(SUM({column}), 0)
                FROM gold.fact_tracks
            """)

        ).scalar_one()

        if total != counts[table]:

            raise ValueError(
                f"Relationship mismatch: {column}"
            )

    logger.info(
        f"Tracks with audio: {coverage['audio_count']:,}"
    )

    logger.info(
        f"Tracks with lyrics: {coverage['lyrics_count']:,}"
    )

    logger.info(
        f"Tracks with both: {coverage['both_count']:,}"
    )

    logger.info("GOLD VALIDATION PASSED")

    return counts


if __name__ == "__main__":

    engine = get_engine()

    with engine.connect() as connection:

        validate_gold(connection)
