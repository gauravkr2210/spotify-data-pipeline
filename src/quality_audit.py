
from src.cleaning import is_missing


def make_issue(

    batch_id,
    source_table,
    source_id,
    column_name,
    issue_type,
    description,
    original_value=None

):

    return {

        "batch_id": batch_id,

        "source_table": source_table,

        "source_id": source_id,

        "column_name": column_name,

        "issue_type": issue_type,

        "issue_description": description,

        "original_value": (

            str(original_value)[:1000]

            if original_value is not None

            else None

        )

    }


# ==========================================
# AUDIT INVALID NUMERICAL CONVERSIONS
# ==========================================

def audit_conversions(

    raw,
    transformed,
    batch_id,
    source_table,
    source_id

):

    issues = []

    aliases = {

        "musical_key": "key",

        "spectral_bandwidth":
            "spectral_bandwith",

        "spectral_rolloff_max":
            "spectral_rollOff_max",

        "spectral_rolloff_min":
            "spectral_rollOff_min"

    }

    raw_keys = {

        key.lower(): key

        for key in raw

    }

    excluded_fields = {

        "artist_id",
        "album_id",
        "track_id",
        "source_batch_id",
        "is_placeholder",
        "artist_name",
        "album_name",
        "track_name",
        "artist_type",
        "album_type",
        "entity_type",
        "track_type",
        "spotify_uri",
        "spotify_href",
        "spotify_url",
        "track_href",
        "preview_url",
        "analysis_url",
        "country",
        "playlist_name",
        "lyrics",
        "release_date_precision"

    }

    for column, value in transformed.items():

        if column in excluded_fields:
            continue

        source_column = aliases.get(

            column,

            raw_keys.get(column.lower(), column)

        )

        original = raw.get(source_column)

        if value is None and not is_missing(original):

            issues.append(

                make_issue(

                    batch_id,

                    source_table,

                    source_id,

                    source_column,

                    "INVALID_VALUE",

                    "Non-missing source value could "
                    "not be converted or validated",

                    original

                )

            )

    return issues
