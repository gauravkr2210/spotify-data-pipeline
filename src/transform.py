
from src.cleaning import (
    clean_text,
    safe_int,
    safe_float,
    parse_list,
    parse_dict,
    unique_strings,
    clean_genres,
    clean_markets,
    clean_release_date
)


# ==========================================
# 1. TRANSFORM ARTISTS
# ==========================================

def transform_artist(raw, batch_id):

    return {

        "artist_id": clean_text(raw.get("id")),

        "artist_name": clean_text(raw.get("name")),

        "artist_type": clean_text(raw.get("type")),

        "followers": safe_int(
            raw.get("followers"),
            minimum=0
        ),

        "artist_popularity": safe_int(
            raw.get("artist_popularity"),
            minimum=0,
            maximum=100
        ),

        "is_placeholder": False,

        "source_batch_id": batch_id

    }


# ==========================================
# 2. TRANSFORM ARTIST GENRES
# ==========================================

def transform_artist_genres(raw):

    artist_id = clean_text(raw.get("id"))

    genres = clean_genres(raw.get("genres"))

    return [

        {
            "artist_id": artist_id,
            "genre_name": genre
        }

        for genre in genres

    ]


# ==========================================
# 3. CREATE PLACEHOLDER ARTIST
# ==========================================

def create_placeholder_artist(artist_id, batch_id):

    return {

        "artist_id": artist_id,

        "artist_name": None,

        "artist_type": None,

        "followers": None,

        "artist_popularity": None,

        "is_placeholder": True,

        "source_batch_id": batch_id

    }


# ==========================================
# 4. TRANSFORM ALBUMS
# ==========================================

def transform_album(raw, batch_id):

    release_date, precision = clean_release_date(
        raw.get("release_date"),
        raw.get("release_date_precision")
    )

    external_urls = parse_dict(
        raw.get("external_urls")
    )

    return {

        "album_id": clean_text(raw.get("id")),

        "album_name": clean_text(raw.get("name")),

        "album_type": clean_text(raw.get("album_type")),

        "entity_type": clean_text(raw.get("type")),

        "release_date": release_date,

        "release_date_precision": precision,

        "total_tracks": safe_int(
            raw.get("total_tracks"),
            minimum=0
        ),

        "spotify_uri": clean_text(raw.get("uri")),

        "spotify_href": clean_text(raw.get("href")),

        "spotify_url": clean_text(
            external_urls.get("spotify")
        ),

        "source_batch_id": batch_id

    }


# ==========================================
# 5. TRANSFORM ALBUM ARTISTS
# ==========================================

def transform_album_artists(raw):

    album_id = clean_text(raw.get("id"))

    artist_id = clean_text(raw.get("artist_id"))

    if artist_id is None:
        return []

    return [

        {
            "album_id": album_id,
            "artist_id": artist_id
        }

    ]


# ==========================================
# 6. TRANSFORM ALBUM MARKETS
# ==========================================

def transform_album_markets(raw):

    album_id = clean_text(raw.get("id"))

    markets = clean_markets(
        raw.get("available_markets")
    )

    return [

        {
            "album_id": album_id,
            "market_code": market
        }

        for market in markets

    ]


# ==========================================
# 7. TRANSFORM ALBUM IMAGES
# ==========================================

def transform_album_images(raw):

    album_id = clean_text(raw.get("id"))

    images = parse_list(raw.get("images"))

    result = []
    seen_urls = set()

    for image in images:

        if not isinstance(image, dict):
            raise ValueError("Invalid album image")

        image_url = clean_text(image.get("url"))

        if image_url is None:
            raise ValueError("Missing image URL")

        if image_url in seen_urls:
            continue

        seen_urls.add(image_url)

        result.append({

            "album_id": album_id,

            "image_url": image_url,

            "image_height": safe_int(
                image.get("height"),
                minimum=1
            ),

            "image_width": safe_int(
                image.get("width"),
                minimum=1
            )

        })

    return result


# ==========================================
# 8. TRANSFORM TRACKS
# ==========================================

def transform_track(raw, batch_id):

    result = {

        "track_id": clean_text(raw.get("id")),

        "album_id": clean_text(raw.get("album_id")),

        "track_name": clean_text(raw.get("name")),

        "track_type": clean_text(raw.get("type")),

        "popularity": safe_int(
            raw.get("popularity"), 0, 100
        ),

        "duration_ms": safe_int(
            raw.get("duration_ms"), 0
        ),

        "disc_number": safe_int(
            raw.get("disc_number"), 1
        ),

        "track_number": safe_int(
            raw.get("track_number"), 1
        ),

        "musical_key": safe_int(
            raw.get("key"), -1, 11
        ),

        "mode": safe_int(
            raw.get("mode"), 0, 1
        ),

        "time_signature": safe_int(
            raw.get("time_signature"), 0
        ),

        "tempo": safe_float(
            raw.get("tempo"), 0
        ),

        "loudness": safe_float(
            raw.get("loudness")
        ),

        "country": clean_text(raw.get("country")),

        "playlist_name": clean_text(
            raw.get("playlist")
        ),

        "lyrics": clean_text(raw.get("lyrics")),

        "spotify_uri": clean_text(raw.get("uri")),

        "spotify_href": clean_text(raw.get("href")),

        "track_href": clean_text(
            raw.get("track_href")
        ),

        "preview_url": clean_text(
            raw.get("preview_url")
        ),

        "analysis_url": clean_text(
            raw.get("analysis_url")
        ),

        "source_batch_id": batch_id

    }

    normalized_features = [

        "danceability",
        "energy",
        "speechiness",
        "acousticness",
        "instrumentalness",
        "liveness",
        "valence"

    ]

    for feature in normalized_features:

        result[feature] = safe_float(
            raw.get(feature),
            minimum=0,
            maximum=1
        )

    return result


# ==========================================
# 9. TRANSFORM TRACK ARTISTS
# ==========================================

def transform_track_artists(raw):

    track_id = clean_text(raw.get("id"))

    artist_ids = unique_strings(
        parse_list(raw.get("artists_id"))
    )

    return [

        {

            "track_id": track_id,

            "artist_id": artist_id,

            "artist_position": position

        }

        for position, artist_id in enumerate(
            artist_ids,
            start=1
        )

    ]


# ==========================================
# 10. TRANSFORM TRACK MARKETS
# ==========================================

def transform_track_markets(raw):

    track_id = clean_text(raw.get("id"))

    markets = clean_markets(
        raw.get("available_markets")
    )

    return [

        {
            "track_id": track_id,
            "market_code": market
        }

        for market in markets

    ]


# ==========================================
# 11. TRANSFORM LOW-LEVEL AUDIO FEATURES
# ==========================================

def transform_audio_features(raw, batch_id):

    result = {

        "track_id": clean_text(raw.get("track_id")),

        "source_batch_id": batch_id

    }

    scalar_features = {

        "ZCR": "zcr",

        "entropy_energy": "entropy_energy",

        "spectral_bandwith": "spectral_bandwidth",

        "spectral_centroid": "spectral_centroid",

        "spectral_rollOff_max": "spectral_rolloff_max",

        "spectral_rollOff_min": "spectral_rolloff_min"

    }

    for source, destination in scalar_features.items():

        result[destination] = safe_float(
            raw.get(source)
        )

    feature_groups = [

        ("MEL", "mel", 128),

        ("MFCC", "mfcc", 48),

        ("Chroma", "chroma", 12),

        ("Tonnetz", "tonnetz", 6),

        ("Spectral_contrast", "spectral_contrast", 7)

    ]

    for source_prefix, target_prefix, count in feature_groups:

        for index in range(1, count + 1):

            source_column = f"{source_prefix}_{index}"

            target_column = f"{target_prefix}_{index}"

            result[target_column] = safe_float(
                raw.get(source_column)
            )

    return result


# ==========================================
# 12. TRANSFORM LYRICS FEATURES
# ==========================================

def transform_lyrics_features(raw, batch_id):

    return {

        "track_id": clean_text(raw.get("track_id")),

        "n_words": safe_int(
            raw.get("n_words"), 0
        ),

        "n_sentences": safe_int(
            raw.get("n_sentences"), 0
        ),

        "vocabulary_wealth": safe_float(
            raw.get("vocabulary_wealth")
        ),

        "mean_syllables_word": safe_float(
            raw.get("mean_syllables_word")
        ),

        "mean_words_sentence": safe_float(
            raw.get("mean_words_sentence")
        ),

        "sentence_similarity": safe_float(
            raw.get("sentence_similarity")
        ),

        "source_batch_id": batch_id

    }
