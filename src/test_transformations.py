
from pprint import pprint

from src.bronze_reader import (
    get_latest_bronze_batch,
    read_bronze_chunks
)

from src.transform import (
    transform_artist,
    transform_artist_genres,
    transform_album,
    transform_album_artists,
    transform_album_markets,
    transform_album_images,
    transform_track,
    transform_track_artists,
    transform_track_markets,
    transform_audio_features,
    transform_lyrics_features
)


def get_sample(table_name, batch_id):

    chunks = read_bronze_chunks(
        table_name,
        batch_id,
        chunk_size=1
    )

    try:

        return next(chunks)[0]["raw_data"]

    finally:

        chunks.close()


def main():

    batch_id = get_latest_bronze_batch()

    print("=" * 65)
    print("SILVER TRANSFORMATION TEST")
    print("=" * 65)

    print(f"Source batch: {batch_id}")


    # ARTISTS

    artist = get_sample(
        "raw_artists", batch_id
    )

    print("\nTRANSFORMED ARTIST:")

    pprint(
        transform_artist(artist, batch_id)
    )

    print("\nARTIST GENRES:")

    pprint(
        transform_artist_genres(artist)
    )


    # ALBUMS

    album = get_sample(
        "raw_albums", batch_id
    )

    print("\nTRANSFORMED ALBUM:")

    pprint(
        transform_album(album, batch_id)
    )

    print("\nALBUM ARTISTS:")

    pprint(
        transform_album_artists(album)
    )

    print("\nALBUM MARKET COUNT:")

    print(
        len(transform_album_markets(album))
    )

    print("\nALBUM IMAGES:")

    pprint(
        transform_album_images(album)
    )


    # TRACKS

    track = get_sample(
        "raw_tracks", batch_id
    )

    print("\nTRANSFORMED TRACK:")

    transformed_track = transform_track(
        track, batch_id
    )

    # Avoid printing raw lyrics in test logs
    printable_track = {
        key: value
        for key, value in transformed_track.items()
        if key != "lyrics"
    }

    pprint(printable_track)

    print("\nTRACK ARTISTS:")

    pprint(
        transform_track_artists(track)
    )

    print("\nTRACK MARKET COUNT:")

    print(
        len(transform_track_markets(track))
    )


    # AUDIO FEATURES

    audio = get_sample(
        "raw_audio_features", batch_id
    )

    transformed_audio = transform_audio_features(
        audio, batch_id
    )

    print("\nAUDIO FEATURES:")

    print(
        "Total transformed fields:",
        len(transformed_audio)
    )

    print(
        "Numerical feature count:",
        len(transformed_audio) - 2
    )

    print(
        "MEL 1:",
        transformed_audio["mel_1"]
    )

    print(
        "MFCC 1:",
        transformed_audio["mfcc_1"]
    )

    print(
        "Spectral bandwidth:",
        transformed_audio["spectral_bandwidth"]
    )


    # LYRICS FEATURES

    lyrics = get_sample(
        "raw_lyrics_features", batch_id
    )

    print("\nLYRICS FEATURES:")

    pprint(
        transform_lyrics_features(
            lyrics, batch_id
        )
    )

    print("\n" + "=" * 65)
    print("TRANSFORMATION TEST COMPLETED")
    print("=" * 65)


if __name__ == "__main__":

    main()
