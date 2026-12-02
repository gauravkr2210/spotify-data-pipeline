
BEGIN;

CREATE TABLE IF NOT EXISTS
bronze.raw_musicbrainz_artists (

    ingestion_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    spotify_artist_id TEXT NOT NULL,

    artist_name TEXT,

    endpoint TEXT NOT NULL,

    request_params JSONB NOT NULL,

    response_status INTEGER NOT NULL,

    raw_data JSONB NOT NULL,

    batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    ingested_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (
        batch_id,
        spotify_artist_id,
        endpoint
    )

);


CREATE INDEX IF NOT EXISTS
idx_musicbrainz_spotify_artist

ON bronze.raw_musicbrainz_artists(
    spotify_artist_id
);


CREATE INDEX IF NOT EXISTS
idx_musicbrainz_batch

ON bronze.raw_musicbrainz_artists(
    batch_id
);

COMMIT;
python -m src.api.musicbrainz_client