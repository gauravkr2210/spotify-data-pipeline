
-- Transaction is managed by Python.

-- =====================================================
-- RESET GOLD SNAPSHOT
-- =====================================================

TRUNCATE TABLE

    gold.fact_tracks,

    gold.bridge_track_artist,

    gold.bridge_track_genre,

    gold.bridge_track_market,

    gold.dim_track,

    gold.dim_artist,

    gold.dim_album,

    gold.dim_genre,

    gold.dim_market,

    gold.dim_release_date

RESTART IDENTITY;


-- =====================================================
-- 1. LOAD TRACK DIMENSION
-- =====================================================

INSERT INTO gold.dim_track (

    track_id,
    track_name,
    track_type,
    musical_key,
    musical_mode,
    time_signature,
    disc_number,
    track_number,
    spotify_uri,
    country,
    playlist_name

)

SELECT

    track_id,
    track_name,
    track_type,
    musical_key,
    mode,
    time_signature,
    disc_number,
    track_number,
    spotify_uri,
    country,
    playlist_name

FROM silver.tracks

ORDER BY track_id;


-- =====================================================
-- 2. LOAD ARTIST DIMENSION
-- =====================================================

INSERT INTO gold.dim_artist (

    artist_id,
    artist_name,
    artist_type,
    followers,
    artist_popularity,
    is_placeholder

)

SELECT

    artist_id,
    artist_name,
    artist_type,
    followers,
    artist_popularity,
    is_placeholder

FROM silver.artists

ORDER BY artist_id;


-- =====================================================
-- 3. LOAD ALBUM DIMENSION
-- =====================================================

INSERT INTO gold.dim_album (

    album_id,
    album_name,
    album_type,
    release_date,
    release_date_precision,
    total_tracks,
    spotify_url

)

SELECT

    album_id,
    album_name,
    album_type,
    release_date,
    release_date_precision,
    total_tracks,
    spotify_url

FROM silver.albums

ORDER BY album_id;


-- =====================================================
-- 4. LOAD GENRE DIMENSION
-- =====================================================

INSERT INTO gold.dim_genre (genre_name)

SELECT genre_name

FROM silver.genres

ORDER BY genre_name;


-- =====================================================
-- 5. LOAD MARKET DIMENSION
-- =====================================================

INSERT INTO gold.dim_market (market_code)

SELECT market_code

FROM silver.markets

ORDER BY market_code;


-- =====================================================
-- 6. LOAD RELEASE DATE DIMENSION
-- =====================================================

INSERT INTO gold.dim_release_date (

    date_key,
    full_date,
    release_year,
    release_quarter,
    release_month,
    month_name,
    release_day,
    decade

)

SELECT DISTINCT

    TO_CHAR(release_date, 'YYYYMMDD')::INTEGER,

    release_date,

    EXTRACT(YEAR FROM release_date)::INTEGER,

    EXTRACT(QUARTER FROM release_date)::SMALLINT,

    EXTRACT(MONTH FROM release_date)::SMALLINT,

    TO_CHAR(release_date, 'FMMonth'),

    EXTRACT(DAY FROM release_date)::SMALLINT,

    (
        EXTRACT(YEAR FROM release_date)::INTEGER / 10
    ) * 10

FROM silver.albums

WHERE release_date IS NOT NULL;


-- =====================================================
-- 7. LOAD TRACK-ARTIST BRIDGE
-- =====================================================

INSERT INTO gold.bridge_track_artist (

    track_key,
    artist_key,
    artist_position

)

SELECT

    dt.track_key,
    da.artist_key,
    ta.artist_position

FROM silver.track_artists ta

JOIN gold.dim_track dt
    ON ta.track_id = dt.track_id

JOIN gold.dim_artist da
    ON ta.artist_id = da.artist_id;


-- =====================================================
-- 8. LOAD TRACK-GENRE BRIDGE
-- Genres are inferred from associated artists.
-- =====================================================

INSERT INTO gold.bridge_track_genre (

    track_key,
    genre_key

)

SELECT DISTINCT

    dt.track_key,
    dg.genre_key

FROM silver.track_artists ta

JOIN silver.artist_genres ag
    ON ta.artist_id = ag.artist_id

JOIN silver.genres sg
    ON ag.genre_id = sg.genre_id

JOIN gold.dim_genre dg
    ON sg.genre_name = dg.genre_name

JOIN gold.dim_track dt
    ON ta.track_id = dt.track_id;


-- =====================================================
-- 9. LOAD TRACK-MARKET BRIDGE
-- =====================================================

INSERT INTO gold.bridge_track_market (

    track_key,
    market_key

)

SELECT

    dt.track_key,
    dm.market_key

FROM silver.track_markets tm

JOIN gold.dim_track dt
    ON tm.track_id = dt.track_id

JOIN gold.dim_market dm
    ON tm.market_code = dm.market_code;


-- =====================================================
-- 10. LOAD CENTRAL FACT TABLE
-- =====================================================

WITH artist_counts AS (

    SELECT

        track_key,
        COUNT(*) AS artist_count

    FROM gold.bridge_track_artist

    GROUP BY track_key

),

genre_counts AS (

    SELECT

        track_key,
        COUNT(*) AS genre_count

    FROM gold.bridge_track_genre

    GROUP BY track_key

),

market_counts AS (

    SELECT

        track_key,
        COUNT(*) AS market_count

    FROM gold.bridge_track_market

    GROUP BY track_key

)

INSERT INTO gold.fact_tracks (

    track_key,
    album_key,
    date_key,
    popularity,
    duration_ms,
    duration_minutes,
    danceability,
    energy,
    loudness,
    speechiness,
    acousticness,
    instrumentalness,
    liveness,
    valence,
    tempo,
    zcr,
    spectral_centroid,
    spectral_bandwidth,
    entropy_energy,
    spectral_rolloff_max,
    spectral_rolloff_min,
    n_words,
    n_sentences,
    vocabulary_wealth,
    mean_syllables_word,
    mean_words_sentence,
    sentence_similarity,
    artist_count,
    genre_count,
    market_count,
    has_audio_features,
    has_lyrics_features,
    source_batch_id

)

SELECT

    dt.track_key,

    da.album_key,

    dd.date_key,

    t.popularity,

    t.duration_ms,

    t.duration_ms / 60000.0,

    t.danceability,

    t.energy,

    t.loudness,

    t.speechiness,

    t.acousticness,

    t.instrumentalness,

    t.liveness,

    t.valence,

    t.tempo,

    af.zcr,

    af.spectral_centroid,

    af.spectral_bandwidth,

    af.entropy_energy,

    af.spectral_rolloff_max,

    af.spectral_rolloff_min,

    lf.n_words,

    lf.n_sentences,

    lf.vocabulary_wealth,

    lf.mean_syllables_word,

    lf.mean_words_sentence,

    lf.sentence_similarity,

    COALESCE(ac.artist_count, 0),

    COALESCE(gc.genre_count, 0),

    COALESCE(mc.market_count, 0),

    af.track_id IS NOT NULL,

    lf.track_id IS NOT NULL,

    t.source_batch_id

FROM silver.tracks t

JOIN gold.dim_track dt
    ON t.track_id = dt.track_id

JOIN gold.dim_album da
    ON t.album_id = da.album_id

LEFT JOIN gold.dim_release_date dd
    ON da.release_date = dd.full_date

LEFT JOIN silver.audio_features af
    ON t.track_id = af.track_id

LEFT JOIN silver.lyrics_features lf
    ON t.track_id = lf.track_id

LEFT JOIN artist_counts ac
    ON dt.track_key = ac.track_key

LEFT JOIN genre_counts gc
    ON dt.track_key = gc.track_key

LEFT JOIN market_counts mc
    ON dt.track_key = mc.track_key;
