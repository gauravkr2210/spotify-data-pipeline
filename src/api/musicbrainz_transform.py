
from uuid import UUID


# =========================================
# EXTRACT ARTIST IDS FROM URL RELATIONSHIPS
# =========================================

def extract_artist_mbids(response):

    artist_ids = set()

    for relation in response.get("relations", []):

        artist = relation.get("artist")

        if not isinstance(artist, dict):
            continue

        mbid = artist.get("id")

        if mbid:

            artist_ids.add(
                str(UUID(mbid))
            )

    return sorted(artist_ids)


# =========================================
# TRANSFORM VERIFIED ARTIST METADATA
# =========================================

def transform_artist_metadata(
    spotify_artist_id,
    raw_data,
    batch_id
):

    life_span = raw_data.get("life-span") or {}

    external_urls = []

    for relation in raw_data.get("relations", []):

        url = relation.get("url")

        if isinstance(url, dict):

            resource = url.get("resource")

            if resource:

                external_urls.append({

                    "type": relation.get("type"),

                    "url": resource

                })

    country = raw_data.get("country")

    if not isinstance(country, str) or len(country) != 2:

        country = None

    return {

        "spotify_artist_id": spotify_artist_id,

        "musicbrainz_id": str(
            UUID(raw_data["id"])
        ),

        "artist_name": raw_data.get("name"),

        "sort_name": raw_data.get("sort-name"),

        "artist_type": raw_data.get("type"),

        "country_code": country,

        "gender": raw_data.get("gender"),

        "disambiguation": raw_data.get(
            "disambiguation"
        ),

        "begin_date": life_span.get("begin"),

        "end_date": life_span.get("end"),

        "ended": life_span.get("ended"),

        "aliases": raw_data.get("aliases") or [],

        "tags": raw_data.get("tags") or [],

        "external_urls": external_urls,

        "match_method": "SPOTIFY_URL_RELATIONSHIP",

        "source_batch_id": batch_id

    }
