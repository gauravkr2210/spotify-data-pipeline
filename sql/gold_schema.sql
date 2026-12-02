
BEGIN;

CREATE SCHEMA IF NOT EXISTS gold;


-- =====================================================
-- 1. TRACK DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.dim_track (

    track_key BIGINT
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    track_id TEXT NOT NULL UNIQUE,

    track_name TEXT,

    track_type TEXT,

    musical_key SMALLINT,

    musical_mode SMALLINT,

    time_signature SMALLINT,

    disc_number INTEGER,

    track_number INTEGER,

    spotify_uri TEXT,

    country TEXT,

    playlist_name TEXT

);


-- =====================================================
-- 2. ARTIST DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.dim_artist (

    artist_key BIGINT
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    artist_id TEXT NOT NULL UNIQUE,

    artist_name TEXT,

    artist_type TEXT,

    followers BIGINT,

    artist_popularity SMALLINT,

    is_placeholder BOOLEAN NOT NULL

);


-- =====================================================
-- 3. ALBUM DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.dim_album (

    album_key BIGINT
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    album_id TEXT NOT NULL UNIQUE,

    album_name TEXT,

    album_type TEXT,

    release_date DATE,

    release_date_precision TEXT,

    total_tracks INTEGER,

    spotify_url TEXT

);


-- =====================================================
-- 4. GENRE DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.dim_genre (

    genre_key BIGINT
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    genre_name TEXT NOT NULL UNIQUE

);


-- =====================================================
-- 5. MARKET DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.dim_market (

    market_key INTEGER
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    market_code VARCHAR(2) NOT NULL UNIQUE

);


-- =====================================================
-- 6. RELEASE DATE DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.dim_release_date (

    date_key INTEGER PRIMARY KEY,

    full_date DATE NOT NULL UNIQUE,

    release_year INTEGER NOT NULL,

    release_quarter SMALLINT NOT NULL,

    release_month SMALLINT NOT NULL,

    month_name TEXT NOT NULL,

    release_day SMALLINT NOT NULL,

    decade INTEGER NOT NULL

);


-- =====================================================
-- 7. TRACK FACT TABLE
-- Grain: One row per unique track
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.fact_tracks (

    track_key BIGINT PRIMARY KEY
        REFERENCES gold.dim_track(track_key),

    album_key BIGINT NOT NULL
        REFERENCES gold.dim_album(album_key),

    date_key INTEGER
        REFERENCES gold.dim_release_date(date_key),

    popularity SMALLINT
        CHECK (popularity BETWEEN 0 AND 100),

    duration_ms BIGINT,

    duration_minutes DOUBLE PRECISION,

    danceability DOUBLE PRECISION,

    energy DOUBLE PRECISION,

    loudness DOUBLE PRECISION,

    speechiness DOUBLE PRECISION,

    acousticness DOUBLE PRECISION,

    instrumentalness DOUBLE PRECISION,

    liveness DOUBLE PRECISION,

    valence DOUBLE PRECISION,

    tempo DOUBLE PRECISION,

    zcr DOUBLE PRECISION,

    spectral_centroid DOUBLE PRECISION,

    spectral_bandwidth DOUBLE PRECISION,

    entropy_energy DOUBLE PRECISION,

    spectral_rolloff_max DOUBLE PRECISION,

    spectral_rolloff_min DOUBLE PRECISION,

    n_words INTEGER,

    n_sentences INTEGER,

    vocabulary_wealth DOUBLE PRECISION,

    mean_syllables_word DOUBLE PRECISION,

    mean_words_sentence DOUBLE PRECISION,

    sentence_similarity DOUBLE PRECISION,

    artist_count INTEGER NOT NULL DEFAULT 0,

    genre_count INTEGER NOT NULL DEFAULT 0,

    market_count INTEGER NOT NULL DEFAULT 0,

    has_audio_features BOOLEAN NOT NULL,

    has_lyrics_features BOOLEAN NOT NULL,

    source_batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    updated_at TIMESTAMPTZ
        DEFAULT CURRENT_TIMESTAMP

);


-- =====================================================
-- 8. TRACK-ARTIST BRIDGE
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.bridge_track_artist (

    track_key BIGINT NOT NULL
        REFERENCES gold.dim_track(track_key),

    artist_key BIGINT NOT NULL
        REFERENCES gold.dim_artist(artist_key),

    artist_position INTEGER,

    PRIMARY KEY (track_key, artist_key)

);


-- =====================================================
-- 9. TRACK-GENRE BRIDGE
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.bridge_track_genre (

    track_key BIGINT NOT NULL
        REFERENCES gold.dim_track(track_key),

    genre_key BIGINT NOT NULL
        REFERENCES gold.dim_genre(genre_key),

    PRIMARY KEY (track_key, genre_key)

);


-- =====================================================
-- 10. TRACK-MARKET BRIDGE
-- =====================================================

CREATE TABLE IF NOT EXISTS gold.bridge_track_market (

    track_key BIGINT NOT NULL
        REFERENCES gold.dim_track(track_key),

    market_key INTEGER NOT NULL
        REFERENCES gold.dim_market(market_key),

    PRIMARY KEY (track_key, market_key)

);


-- =====================================================
-- ANALYTICAL INDEXES
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_fact_tracks_album
    ON gold.fact_tracks(album_key);

CREATE INDEX IF NOT EXISTS idx_fact_tracks_date
    ON gold.fact_tracks(date_key);

CREATE INDEX IF NOT EXISTS idx_fact_tracks_popularity
    ON gold.fact_tracks(popularity);

CREATE INDEX IF NOT EXISTS idx_bridge_artist_key
    ON gold.bridge_track_artist(artist_key);

CREATE INDEX IF NOT EXISTS idx_bridge_genre_key
    ON gold.bridge_track_genre(genre_key);

CREATE INDEX IF NOT EXISTS idx_bridge_market_key
    ON gold.bridge_track_market(market_key);

CREATE INDEX IF NOT EXISTS idx_dim_artist_name
    ON gold.dim_artist(artist_name);

CREATE INDEX IF NOT EXISTS idx_dim_track_name
    ON gold.dim_track(track_name);

COMMIT;
