
BEGIN;

-- =========================================
-- 1. OVERALL MUSIC KPIs
-- =========================================

CREATE OR REPLACE VIEW gold.vw_music_overview AS
SELECT
    COUNT(*) AS total_tracks,

    COUNT(DISTINCT album_key) AS total_albums,

    ROUND(AVG(popularity)::NUMERIC, 2)
        AS average_popularity,

    ROUND(AVG(duration_minutes)::NUMERIC, 2)
        AS average_duration_minutes,

    ROUND(AVG(danceability)::NUMERIC, 3)
        AS average_danceability,

    ROUND(AVG(energy)::NUMERIC, 3)
        AS average_energy,

    ROUND(AVG(valence)::NUMERIC, 3)
        AS average_valence,

    ROUND(AVG(tempo)::NUMERIC, 2)
        AS average_tempo,

    ROUND(AVG(market_count)::NUMERIC, 2)
        AS average_market_count,

    COUNT(*) FILTER (WHERE has_audio_features)
        AS tracks_with_audio_features,

    COUNT(*) FILTER (WHERE has_lyrics_features)
        AS tracks_with_lyrics_features

FROM gold.fact_tracks;


-- =========================================
-- 2. ARTIST PERFORMANCE
-- =========================================

CREATE OR REPLACE VIEW gold.vw_artist_performance AS

SELECT
    a.artist_key,
    a.artist_id,
    a.artist_name,
    a.followers,
    a.artist_popularity,

    COUNT(*) AS total_tracks,

    COUNT(DISTINCT f.album_key)
        AS total_albums,

    ROUND(AVG(f.popularity)::NUMERIC, 2)
        AS average_track_popularity,

    MAX(f.popularity)
        AS highest_track_popularity,

    ROUND(AVG(f.energy)::NUMERIC, 3)
        AS average_energy,

    ROUND(AVG(f.danceability)::NUMERIC, 3)
        AS average_danceability,

    ROUND(AVG(f.market_count)::NUMERIC, 2)
        AS average_market_coverage

FROM gold.dim_artist a

JOIN gold.bridge_track_artist b
    ON a.artist_key = b.artist_key

JOIN gold.fact_tracks f
    ON b.track_key = f.track_key

WHERE a.is_placeholder = FALSE

GROUP BY
    a.artist_key,
    a.artist_id,
    a.artist_name,
    a.followers,
    a.artist_popularity;


-- =========================================
-- 3. GENRE ANALYTICS
-- =========================================

CREATE OR REPLACE VIEW gold.vw_genre_analytics AS

SELECT
    g.genre_key,
    g.genre_name,

    COUNT(*) AS total_tracks,

    ROUND(AVG(f.popularity)::NUMERIC, 2)
        AS average_popularity,

    ROUND(AVG(f.danceability)::NUMERIC, 3)
        AS average_danceability,

    ROUND(AVG(f.energy)::NUMERIC, 3)
        AS average_energy,

    ROUND(AVG(f.valence)::NUMERIC, 3)
        AS average_valence,

    ROUND(AVG(f.tempo)::NUMERIC, 2)
        AS average_tempo,

    ROUND(AVG(f.acousticness)::NUMERIC, 3)
        AS average_acousticness

FROM gold.dim_genre g

JOIN gold.bridge_track_genre b
    ON g.genre_key = b.genre_key

JOIN gold.fact_tracks f
    ON b.track_key = f.track_key

GROUP BY
    g.genre_key,
    g.genre_name;


-- =========================================
-- 4. YEARLY RELEASE TRENDS
-- =========================================

CREATE OR REPLACE VIEW gold.vw_release_trends AS

SELECT
    d.release_year,
    d.decade,

    COUNT(*) AS total_tracks,

    COUNT(DISTINCT f.album_key)
        AS total_albums,

    ROUND(AVG(f.popularity)::NUMERIC, 2)
        AS average_popularity,

    ROUND(AVG(f.duration_minutes)::NUMERIC, 2)
        AS average_duration,

    ROUND(AVG(f.energy)::NUMERIC, 3)
        AS average_energy,

    ROUND(AVG(f.danceability)::NUMERIC, 3)
        AS average_danceability

FROM gold.fact_tracks f

JOIN gold.dim_release_date d
    ON f.date_key = d.date_key

GROUP BY
    d.release_year,
    d.decade;


-- =========================================
-- 5. MARKET ANALYTICS
-- =========================================

CREATE OR REPLACE VIEW gold.vw_market_analytics AS

SELECT
    m.market_code,

    COUNT(*) AS available_tracks,

    COUNT(DISTINCT f.album_key)
        AS available_albums,

    ROUND(AVG(f.popularity)::NUMERIC, 2)
        AS average_track_popularity,

    ROUND(AVG(f.energy)::NUMERIC, 3)
        AS average_energy

FROM gold.dim_market m

JOIN gold.bridge_track_market b
    ON m.market_key = b.market_key

JOIN gold.fact_tracks f
    ON b.track_key = f.track_key

GROUP BY m.market_code;


-- =========================================
-- 6. POPULARITY SEGMENTATION
-- =========================================

CREATE OR REPLACE VIEW gold.vw_popularity_segments AS

WITH segmented_tracks AS (

    SELECT
        track_key,
        popularity,
        energy,
        danceability,

        CASE
            WHEN popularity IS NULL THEN 'Unknown'
            WHEN popularity >= 80 THEN 'Very High'
            WHEN popularity >= 60 THEN 'High'
            WHEN popularity >= 40 THEN 'Medium'
            WHEN popularity >= 20 THEN 'Low'
            ELSE 'Very Low'
        END AS popularity_segment

    FROM gold.fact_tracks

)

SELECT
    popularity_segment,

    COUNT(*) AS total_tracks,

    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (),
        2
    ) AS percentage_of_tracks,

    ROUND(AVG(energy)::NUMERIC, 3)
        AS average_energy,

    ROUND(AVG(danceability)::NUMERIC, 3)
        AS average_danceability

FROM segmented_tracks

GROUP BY popularity_segment;


-- =========================================
-- 7. AUDIO FEATURE CORRELATIONS
-- =========================================

CREATE OR REPLACE VIEW gold.vw_audio_correlations AS

SELECT
    CORR(popularity, danceability)
        AS popularity_danceability,

    CORR(popularity, energy)
        AS popularity_energy,

    CORR(popularity, tempo)
        AS popularity_tempo,

    CORR(popularity, valence)
        AS popularity_valence,

    CORR(popularity, acousticness)
        AS popularity_acousticness,

    CORR(popularity, loudness)
        AS popularity_loudness,

    CORR(popularity, duration_minutes)
        AS popularity_duration

FROM gold.fact_tracks;


-- =========================================
-- 8. DATA QUALITY KPIs
-- =========================================

CREATE OR REPLACE VIEW gold.vw_data_quality AS

SELECT
    COUNT(*) AS total_tracks,

    COUNT(*) FILTER (
        WHERE has_audio_features
    ) AS tracks_with_audio,

    COUNT(*) FILTER (
        WHERE NOT has_audio_features
    ) AS tracks_without_audio,

    COUNT(*) FILTER (
        WHERE has_lyrics_features
    ) AS tracks_with_lyrics,

    COUNT(*) FILTER (
        WHERE NOT has_lyrics_features
    ) AS tracks_without_lyrics,

    ROUND(
        COUNT(*) FILTER (
            WHERE has_audio_features
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS audio_coverage_percentage,

    ROUND(
        COUNT(*) FILTER (
            WHERE has_lyrics_features
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS lyrics_coverage_percentage

FROM gold.fact_tracks;

COMMIT;
