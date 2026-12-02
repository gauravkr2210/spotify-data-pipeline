
from psycopg import sql
from sqlalchemy import text


SILVER_TABLES = {

    "artists",
    "albums",
    "tracks",
    "genres",
    "markets",
    "artist_genres",
    "album_artists",
    "track_artists",
    "album_markets",
    "track_markets",
    "album_images",
    "audio_features",
    "lyrics_features"

}


# ==========================================
# 1. BULK LOAD USING POSTGRESQL COPY
# ==========================================

def bulk_insert(connection, table_name, records):

    if table_name not in SILVER_TABLES:

        raise ValueError(
            f"Invalid Silver table: {table_name}"
        )

    if not records:
        return 0

    columns = list(records[0].keys())

    copy_query = sql.SQL(
        "COPY {}.{} ({}) FROM STDIN"
    ).format(

        sql.Identifier("silver"),

        sql.Identifier(table_name),

        sql.SQL(", ").join(
            sql.Identifier(column)
            for column in columns
        )

    )

    driver_connection = (
        connection.connection.driver_connection
    )

    with driver_connection.cursor() as cursor:

        with cursor.copy(copy_query) as copy:

            for record in records:

                if set(record) != set(columns):

                    raise ValueError(
                        "Inconsistent record columns"
                    )

                copy.write_row(
                    tuple(
                        record[column]
                        for column in columns
                    )
                )

    return len(records)


# ==========================================
# 2. RESET SILVER SNAPSHOT
# ==========================================

def reset_silver(connection):

    tables = ", ".join(
        f"silver.{table}"
        for table in sorted(SILVER_TABLES)
    )

    connection.execute(
        text(
            f"TRUNCATE TABLE {tables} "
            "RESTART IDENTITY"
        )
    )


# ==========================================
# 3. LOAD GENRES AND RETURN GENERATED IDS
# ==========================================

def ensure_genres(connection, genre_names, cache):

    new_genres = sorted(
        set(genre_names) - set(cache)
    )

    if not new_genres:
        return

    query = text("""
        INSERT INTO silver.genres (genre_name)
        SELECT unnest(CAST(:names AS TEXT[]))
        ON CONFLICT (genre_name) DO NOTHING
    """)

    connection.execute(
        query,
        {"names": new_genres}
    )

    result = connection.execute(

        text("""
            SELECT genre_id, genre_name
            FROM silver.genres
            WHERE genre_name = ANY(
                CAST(:names AS TEXT[])
            )
        """),

        {"names": new_genres}

    )

    for row in result:

        cache[row.genre_name] = row.genre_id


# ==========================================
# 4. LOAD MARKET MASTER DATA
# ==========================================

def ensure_markets(connection, market_codes, cache):

    new_markets = sorted(
        set(market_codes) - cache
    )

    if not new_markets:
        return

    records = [

        {"market_code": code}

        for code in new_markets

    ]

    bulk_insert(
        connection,
        "markets",
        records
    )

    cache.update(new_markets)


# ==========================================
# 5. INSERT DATA QUALITY ISSUES
# ==========================================

def log_quality_issues(connection, issues):

    if not issues:
        return 0

    query = text("""
        INSERT INTO audit.data_quality_issues (

            batch_id,
            source_table,
            source_id,
            column_name,
            issue_type,
            issue_description,
            original_value

        )

        VALUES (

            :batch_id,
            :source_table,
            :source_id,
            :column_name,
            :issue_type,
            :issue_description,
            :original_value

        )
    """)

    connection.execute(query, issues)

    return len(issues)
