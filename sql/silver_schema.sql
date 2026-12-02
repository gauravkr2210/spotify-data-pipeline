
BEGIN;

CREATE SCHEMA IF NOT EXISTS silver;


-- =====================================================
-- 1. ARTISTS MASTER TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.artists (

    artist_id TEXT PRIMARY KEY,

    artist_name TEXT,

    artist_type TEXT,

    followers BIGINT
        CHECK (followers >= 0),

    artist_popularity SMALLINT
        CHECK (artist_popularity BETWEEN 0 AND 100),

    is_placeholder BOOLEAN NOT NULL DEFAULT FALSE,

    source_batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);


-- =====================================================
-- 2. ALBUMS MASTER TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.albums (

    album_id TEXT PRIMARY KEY,

    album_name TEXT,

    album_type TEXT,

    entity_type TEXT,

    release_date DATE,

    release_date_precision TEXT
        CHECK (
            release_date_precision IN (
                'year', 'month', 'day'
            )
        ),

    total_tracks INTEGER
        CHECK (total_tracks >= 0),

    spotify_uri TEXT,

    spotify_href TEXT,

    spotify_url TEXT,

    source_batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);


-- =====================================================
-- 3. TRACKS MASTER TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.tracks (

    track_id TEXT PRIMARY KEY,

    album_id TEXT NOT NULL
        REFERENCES silver.albums(album_id),

    track_name TEXT,

    track_type TEXT,

    popularity SMALLINT
        CHECK (popularity BETWEEN 0 AND 100),

    duration_ms BIGINT
        CHECK (duration_ms >= 0),

    disc_number INTEGER,

    track_number INTEGER,

    musical_key SMALLINT
        CHECK (musical_key BETWEEN -1 AND 11),

    mode SMALLINT
        CHECK (mode IN (0, 1)),

    time_signature SMALLINT,

    tempo DOUBLE PRECISION
        CHECK (tempo >= 0),

    loudness DOUBLE PRECISION,

    danceability DOUBLE PRECISION
        CHECK (danceability BETWEEN 0 AND 1),

    energy DOUBLE PRECISION
        CHECK (energy BETWEEN 0 AND 1),

    speechiness DOUBLE PRECISION
        CHECK (speechiness BETWEEN 0 AND 1),

    acousticness DOUBLE PRECISION
        CHECK (acousticness BETWEEN 0 AND 1),

    instrumentalness DOUBLE PRECISION
        CHECK (instrumentalness BETWEEN 0 AND 1),

    liveness DOUBLE PRECISION
        CHECK (liveness BETWEEN 0 AND 1),

    valence DOUBLE PRECISION
        CHECK (valence BETWEEN 0 AND 1),

    country TEXT,

    playlist_name TEXT,

    lyrics TEXT,

    spotify_uri TEXT,

    spotify_href TEXT,

    track_href TEXT,

    preview_url TEXT,

    analysis_url TEXT,

    source_batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);


-- =====================================================
-- 4. GENRES MASTER TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.genres (

    genre_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    genre_name TEXT NOT NULL UNIQUE

);


-- =====================================================
-- 5. MARKETS MASTER TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.markets (

    market_code VARCHAR(2) PRIMARY KEY,

    CHECK (market_code ~ '^[A-Z]{2}$')

);


-- =====================================================
-- 6. TRACK-ARTIST BRIDGE TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.track_artists (

    track_id TEXT NOT NULL
        REFERENCES silver.tracks(track_id),

    artist_id TEXT NOT NULL
        REFERENCES silver.artists(artist_id),

    artist_position INTEGER
        CHECK (artist_position >= 1),

    PRIMARY KEY (track_id, artist_id)

);


-- =====================================================
-- 7. ALBUM-ARTIST BRIDGE TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.album_artists (

    album_id TEXT NOT NULL
        REFERENCES silver.albums(album_id),

    artist_id TEXT NOT NULL
        REFERENCES silver.artists(artist_id),

    PRIMARY KEY (album_id, artist_id)

);


-- =====================================================
-- 8. ARTIST-GENRE BRIDGE TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.artist_genres (

    artist_id TEXT NOT NULL
        REFERENCES silver.artists(artist_id),

    genre_id BIGINT NOT NULL
        REFERENCES silver.genres(genre_id),

    PRIMARY KEY (artist_id, genre_id)

);


-- =====================================================
-- 9. ALBUM-MARKET BRIDGE TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.album_markets (

    album_id TEXT NOT NULL
        REFERENCES silver.albums(album_id),

    market_code VARCHAR(2) NOT NULL
        REFERENCES silver.markets(market_code),

    PRIMARY KEY (album_id, market_code)

);


-- =====================================================
-- 10. TRACK-MARKET BRIDGE TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.track_markets (

    track_id TEXT NOT NULL
        REFERENCES silver.tracks(track_id),

    market_code VARCHAR(2) NOT NULL
        REFERENCES silver.markets(market_code),

    PRIMARY KEY (track_id, market_code)

);


-- =====================================================
-- 11. ALBUM IMAGES TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.album_images (

    image_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    album_id TEXT NOT NULL
        REFERENCES silver.albums(album_id),

    image_url TEXT NOT NULL,

    image_height INTEGER
        CHECK (image_height > 0),

    image_width INTEGER
        CHECK (image_width > 0),

    UNIQUE (album_id, image_url)

);


-- =====================================================
-- 12. LOW-LEVEL AUDIO FEATURES TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.audio_features (

    track_id TEXT PRIMARY KEY
        REFERENCES silver.tracks(track_id),

    zcr DOUBLE PRECISION,

    entropy_energy DOUBLE PRECISION,

    spectral_bandwidth DOUBLE PRECISION,

    spectral_centroid DOUBLE PRECISION,

    spectral_rolloff_max DOUBLE PRECISION,

    spectral_rolloff_min DOUBLE PRECISION,

    source_batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);


-- Generate remaining audio feature columns dynamically

DO $$

DECLARE

    i INTEGER;

BEGIN

    -- 128 MEL features

    FOR i IN 1..128 LOOP

        EXECUTE format(
            'ALTER TABLE silver.audio_features
             ADD COLUMN IF NOT EXISTS %I
             DOUBLE PRECISION',
            'mel_' || i
        );

    END LOOP;


    -- 48 MFCC features

    FOR i IN 1..48 LOOP

        EXECUTE format(
            'ALTER TABLE silver.audio_features
             ADD COLUMN IF NOT EXISTS %I
             DOUBLE PRECISION',
            'mfcc_' || i
        );

    END LOOP;


    -- 12 Chroma features

    FOR i IN 1..12 LOOP

        EXECUTE format(
            'ALTER TABLE silver.audio_features
             ADD COLUMN IF NOT EXISTS %I
             DOUBLE PRECISION',
            'chroma_' || i
        );

    END LOOP;


    -- 6 Tonnetz features

    FOR i IN 1..6 LOOP

        EXECUTE format(
            'ALTER TABLE silver.audio_features
             ADD COLUMN IF NOT EXISTS %I
             DOUBLE PRECISION',
            'tonnetz_' || i
        );

    END LOOP;


    -- 7 Spectral Contrast features

    FOR i IN 1..7 LOOP

        EXECUTE format(
            'ALTER TABLE silver.audio_features
             ADD COLUMN IF NOT EXISTS %I
             DOUBLE PRECISION',
            'spectral_contrast_' || i
        );

    END LOOP;

END $$;


-- =====================================================
-- 13. LYRICS FEATURES TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS silver.lyrics_features (

    track_id TEXT PRIMARY KEY
        REFERENCES silver.tracks(track_id),

    n_words INTEGER
        CHECK (n_words >= 0),

    n_sentences INTEGER
        CHECK (n_sentences >= 0),

    vocabulary_wealth DOUBLE PRECISION,

    mean_syllables_word DOUBLE PRECISION,

    mean_words_sentence DOUBLE PRECISION,

    sentence_similarity DOUBLE PRECISION,

    source_batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);


-- =====================================================
-- INDEXES
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_tracks_album_id
    ON silver.tracks(album_id);

CREATE INDEX IF NOT EXISTS idx_tracks_popularity
    ON silver.tracks(popularity);

CREATE INDEX IF NOT EXISTS idx_tracks_name
    ON silver.tracks(track_name);

CREATE INDEX IF NOT EXISTS idx_artists_name
    ON silver.artists(artist_name);

CREATE INDEX IF NOT EXISTS idx_artists_popularity
    ON silver.artists(artist_popularity);

CREATE INDEX IF NOT EXISTS idx_albums_release_date
    ON silver.albums(release_date);

CREATE INDEX IF NOT EXISTS idx_track_artists_artist
    ON silver.track_artists(artist_id);

CREATE INDEX IF NOT EXISTS idx_album_artists_artist
    ON silver.album_artists(artist_id);

CREATE INDEX IF NOT EXISTS idx_artist_genres_genre
    ON silver.artist_genres(genre_id);

CREATE INDEX IF NOT EXISTS idx_album_markets_market
    ON silver.album_markets(market_code);

CREATE INDEX IF NOT EXISTS idx_track_markets_market
    ON silver.track_markets(market_code);

COMMIT;
