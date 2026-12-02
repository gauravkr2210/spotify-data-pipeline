
-- =====================================================
-- SPOTIFY DATA ENGINEERING PIPELINE
-- BRONZE LAYER
-- =====================================================

CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS audit;


-- 1. Pipeline execution tracking

CREATE TABLE IF NOT EXISTS audit.pipeline_runs (

    batch_id UUID PRIMARY KEY,

    pipeline_name VARCHAR(100) NOT NULL,

    started_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    completed_at TIMESTAMPTZ,

    status VARCHAR(20) NOT NULL
        CHECK (
            status IN (
                'RUNNING',
                'SUCCESS',
                'FAILED'
            )
        ),

    records_processed BIGINT DEFAULT 0,

    error_message TEXT

);


-- 2. Raw artist data

CREATE TABLE IF NOT EXISTS bronze.raw_artists (

    ingestion_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    source_id TEXT NOT NULL,

    raw_data JSONB NOT NULL,

    source_file TEXT NOT NULL,

    batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    ingested_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (batch_id, source_id)

);


-- 3. Raw album data

CREATE TABLE IF NOT EXISTS bronze.raw_albums (
    LIKE bronze.raw_artists INCLUDING ALL
);


-- 4. Raw track data

CREATE TABLE IF NOT EXISTS bronze.raw_tracks (
    LIKE bronze.raw_artists INCLUDING ALL
);


-- 5. Raw audio features

CREATE TABLE IF NOT EXISTS bronze.raw_audio_features (
    LIKE bronze.raw_artists INCLUDING ALL
);


-- 6. Raw lyrics features

CREATE TABLE IF NOT EXISTS bronze.raw_lyrics_features (
    LIKE bronze.raw_artists INCLUDING ALL
);


-- Add foreign keys to copied tables
-- PostgreSQL LIKE does not copy foreign keys.

ALTER TABLE bronze.raw_albums
    DROP CONSTRAINT IF EXISTS fk_album_batch,
    ADD CONSTRAINT fk_album_batch
        FOREIGN KEY (batch_id)
        REFERENCES audit.pipeline_runs(batch_id);

ALTER TABLE bronze.raw_tracks
    DROP CONSTRAINT IF EXISTS fk_track_batch,
    ADD CONSTRAINT fk_track_batch
        FOREIGN KEY (batch_id)
        REFERENCES audit.pipeline_runs(batch_id);

ALTER TABLE bronze.raw_audio_features
    DROP CONSTRAINT IF EXISTS fk_audio_batch,
    ADD CONSTRAINT fk_audio_batch
        FOREIGN KEY (batch_id)
        REFERENCES audit.pipeline_runs(batch_id);

ALTER TABLE bronze.raw_lyrics_features
    DROP CONSTRAINT IF EXISTS fk_lyrics_batch,
    ADD CONSTRAINT fk_lyrics_batch
        FOREIGN KEY (batch_id)
        REFERENCES audit.pipeline_runs(batch_id);


-- 7. Data quality issues

CREATE TABLE IF NOT EXISTS audit.data_quality_issues (

    issue_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    source_table TEXT NOT NULL,

    source_id TEXT,

    column_name TEXT,

    issue_type TEXT NOT NULL,

    issue_description TEXT,

    original_value TEXT,

    detected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);
