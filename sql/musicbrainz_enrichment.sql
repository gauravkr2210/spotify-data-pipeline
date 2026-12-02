
BEGIN;

-- =========================================
-- 1. API INGESTION CHECKPOINT
-- =========================================

CREATE TABLE IF NOT EXISTS
audit.musicbrainz_checkpoints (

    spotify_artist_id TEXT PRIMARY KEY,

    artist_name TEXT,

    status VARCHAR(20) NOT NULL
        CHECK (
            status IN (
                'VERIFIED',
                'CANDIDATE',
                'AMBIGUOUS',
                'NOT_FOUND',
                'FAILED'
            )
        ),

    attempts INTEGER NOT NULL DEFAULT 1,

    last_attempt_at TIMESTAMPTZ
        DEFAULT CURRENT_TIMESTAMP,

    next_retry_at TIMESTAMPTZ,

    last_error TEXT,

    batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id)

);


-- =========================================
-- 2. SILVER ARTIST ENRICHMENT
-- =========================================

CREATE TABLE IF NOT EXISTS
silver.artist_musicbrainz (

    spotify_artist_id TEXT PRIMARY KEY,

    musicbrainz_id UUID NOT NULL,

    artist_name TEXT,

    sort_name TEXT,

    artist_type TEXT,

    country_code VARCHAR(2),

    gender TEXT,

    disambiguation TEXT,

    begin_date TEXT,

    end_date TEXT,

    ended BOOLEAN,

    aliases JSONB,

    tags JSONB,

    external_urls JSONB,

    match_method TEXT NOT NULL,

    source_batch_id UUID NOT NULL
        REFERENCES audit.pipeline_runs(batch_id),

    updated_at TIMESTAMPTZ
        DEFAULT CURRENT_TIMESTAMP

);


-- =========================================
-- 3. INDEXES
-- =========================================

CREATE INDEX IF NOT EXISTS
idx_musicbrainz_checkpoint_status

ON audit.musicbrainz_checkpoints(status);


CREATE INDEX IF NOT EXISTS
idx_musicbrainz_checkpoint_retry

ON audit.musicbrainz_checkpoints(next_retry_at);


CREATE INDEX IF NOT EXISTS
idx_artist_musicbrainz_mbid

ON silver.artist_musicbrainz(musicbrainz_id);


CREATE INDEX IF NOT EXISTS
idx_artist_musicbrainz_country

ON silver.artist_musicbrainz(country_code);

COMMIT;
