
BEGIN;

CREATE OR REPLACE VIEW
gold.vw_enriched_artist_performance AS

SELECT
    a.artist_id,
    a.artist_name,
    a.followers,
    a.artist_popularity,
    a.total_tracks,
    a.total_albums,
    a.average_track_popularity,
    a.average_energy,
    a.average_danceability,

    m.musicbrainz_id,
    m.country_code,
    m.artist_type,
    m.begin_date,
    m.end_date,
    m.match_method,

    CASE
        WHEN m.spotify_artist_id IS NOT NULL
        THEN TRUE
        ELSE FALSE
    END AS is_enriched

FROM gold.vw_artist_performance a

LEFT JOIN silver.artist_musicbrainz m
    ON a.artist_id = m.spotify_artist_id;


CREATE OR REPLACE VIEW
gold.vw_artist_country_analytics AS

SELECT
    country_code,

    COUNT(*) AS total_artists,

    ROUND(
        AVG(followers)::NUMERIC,
        2
    ) AS average_followers,

    ROUND(
        AVG(average_track_popularity)::NUMERIC,
        2
    ) AS mean_artist_track_popularity

FROM gold.vw_enriched_artist_performance

WHERE is_enriched = TRUE
  AND country_code IS NOT NULL

GROUP BY country_code;

COMMIT;
