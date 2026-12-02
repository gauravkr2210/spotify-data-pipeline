    
# Spotify Data Engineering & Analytics Pipeline

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-025E8C?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-FF6C37?style=for-the-badge&logo=postman&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)

## Project Overview

An end-to-end data engineering and analytics platform designed to process, transform, validate, store and serve large-scale historical music datasets.

The project implements a PostgreSQL-based Medallion Architecture consisting of Bronze, Silver and Gold layers, enabling structured data ingestion, data quality management, relational modelling, dimensional modelling and analytical reporting.

It integrates the MusicBrainz REST API for external artist metadata enrichment and exposes analytical data through authenticated FastAPI endpoints. The API application is containerized using Docker and managed through Docker Compose.

The project demonstrates practical data engineering, database management, backend development, API integration and application deployment concepts.

---

## Project Objectives

- Develop an end-to-end ETL pipeline using Python and SQL.
- Process and transform structured music datasets.
- Implement Bronze, Silver and Gold data architecture.
- Design normalized relational database schemas.
- Build an analytical data warehouse using dimensional modelling.
- Implement data quality validation and audit logging.
- Enrich artist metadata using an external REST API.
- Develop authenticated REST APIs for data consumption.
- Test API endpoints using Postman.
- Containerize and manage the backend application using Docker.
- Enable downstream business intelligence and analytical reporting.

---

## Project Highlights

| Metric | Value |
|---|---:|
| Source dataset size | Approximately 738 MB |
| Source records per ingestion batch | 430,442 |
| Music tracks | 101,939 |
| Source artists | 56,129 |
| Albums | 75,511 |
| Audio feature records | 101,909 |
| Lyrics feature records | 94,954 |
| Silver layer tables | 13 |
| Gold layer tables | 10 |
| Core SQL analytics views | 8 |
| Track-artist relationships | 139,878 |
| Placeholder artist records | 456 |

---

## System Architecture

```mermaid
flowchart TD

    A[Kaggle Music Dataset] --> B[Python Data Extraction]
    B --> C[Data Profiling and Validation]
    C --> D[Bronze Layer - Raw Data]

    D --> E[Data Cleaning and Transformation]
    E --> F[Silver Layer - Normalized Data]

    F --> G[Dimensional Modelling]
    G --> H[Gold Layer - Data Warehouse]

    M[MusicBrainz REST API] --> N[API Ingestion and Validation]
    N --> O[Raw API Responses]
    O --> P[Artist Metadata Enrichment]

    H --> Q[SQL Analytics Views]
    P --> Q

    Q --> R[FastAPI REST API]
    R --> S[API Key Authentication]
    S --> T[Postman Testing]
    R --> U[Docker and Docker Compose]

    D --> V[Audit and Pipeline Monitoring]
    F --> V
    H --> V
    N --> V
    V --> R

    H -. Future Integration .-> W[Power BI Dashboard]
```

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, SQL |
| Database | PostgreSQL |
| Database Management | pgAdmin 4 |
| Data Processing | Pandas, NumPy |
| Database Connectivity | SQLAlchemy, Psycopg |
| Data Architecture | Medallion Architecture |
| Data Modelling | Relational Modelling, Star Schema |
| Data Integration | REST APIs, JSON, Requests |
| External API | MusicBrainz API |
| Backend Development | FastAPI, Uvicorn, Pydantic |
| API Authentication | API Key Authentication |
| API Testing | Postman |
| Automated Testing | Pytest |
| Containerization | Docker |
| Container Management | Docker Compose |
| Configuration Management | Python-dotenv |
| Version Control | Git, GitHub |
| Development Environment | VS Code, Windows PowerShell |

---

## Data Sources

### 1. SpotGen Music Dataset

The primary data source is the SpotGen Music Dataset available on Kaggle.

Dataset:

https://www.kaggle.com/datasets/saurabhshahane/spotgen-music-dataset

The dataset contains historical music metadata, artist information, album information, audio features and lyrics-derived features.

| Dataset | Records |
|---|---:|
| spotify_artists.csv | 56,129 |
| spotify_albums.csv | 75,511 |
| spotify_tracks.csv | 101,939 |
| low_level_audio_features.csv | 101,909 |
| lyrics_features.csv | 94,954 |
| Total | 430,442 |

### 2. MusicBrainz API

MusicBrainz is an open music metadata platform used for external artist metadata enrichment.

API documentation:

https://musicbrainz.org/doc/MusicBrainz_API

Base URL:

```
https://musicbrainz.org/ws/2
```

The integration supports:

- Artist metadata retrieval
- MusicBrainz identifiers
- Artist country information
- Artist aliases
- Artist tags
- External URL relationships
- Spotify artist identifier matching
- Rate-limited API requests
- Retry handling
- Enrichment checkpoints
- Entity resolution

The initial API ingestion was implemented as a pilot batch of 20 artists.

This project uses a historical Spotify-related dataset and the MusicBrainz API. It does not depend on the official Spotify Web API.

---

## Medallion Architecture

The data platform is organized into three primary layers and a separate audit schema.

### Bronze Layer - Raw Data Ingestion

The Bronze layer stores raw source records with minimal transformation.

Source data is extracted from CSV files in configurable chunks and loaded into PostgreSQL using JSONB storage.

Key features:

- Chunk-based CSV extraction
- Raw data preservation
- JSONB storage
- Batch identifiers
- Source file tracking
- Ingestion timestamps
- Pipeline execution logging
- Source record validation

Core tables:

| Table | Description |
|---|---|
| bronze.raw_artists | Raw artist records |
| bronze.raw_albums | Raw album records |
| bronze.raw_tracks | Raw track records |
| bronze.raw_audio_features | Raw audio features |
| bronze.raw_lyrics_features | Raw lyrics-derived features |
| bronze.raw_musicbrainz_artists | Raw MusicBrainz API responses |

### Silver Layer - Data Transformation

The Silver layer converts raw source data into cleaned, structured and normalized relational tables.

Transformation operations include:

- Data type conversion
- Missing value handling
- Duplicate validation
- JSON parsing
- List and array normalization
- Primary key validation
- Foreign key validation
- Referential integrity management
- Data quality issue tracking
- Artist, album and track relationship mapping

Core tables:

| Table | Description |
|---|---|
| silver.artists | Cleaned artist information |
| silver.albums | Cleaned album information |
| silver.tracks | Cleaned track information |
| silver.genres | Unique music genres |
| silver.markets | Market identifiers |
| silver.artist_genres | Artist-genre relationships |
| silver.album_artists | Album-artist relationships |
| silver.track_artists | Track-artist relationships |
| silver.album_markets | Album-market relationships |
| silver.track_markets | Track-market relationships |
| silver.album_images | Album image metadata |
| silver.audio_features | Structured audio features |
| silver.lyrics_features | Structured lyrics-derived features |

Missing artist references are handled through explicitly flagged placeholder records rather than fabricated artist metadata.

### Gold Layer - Analytical Data Warehouse

The Gold layer provides an analytics-ready dimensional model designed for reporting, analytical queries and API consumption.

It uses fact tables, dimension tables and bridge tables to represent music-related analytical data.

#### Fact Table

| Table | Description |
|---|---|
| gold.fact_tracks | Track-level analytical metrics and features |

#### Dimension Tables

| Table | Description |
|---|---|
| gold.dim_track | Track metadata |
| gold.dim_artist | Artist metadata |
| gold.dim_album | Album metadata |
| gold.dim_genre | Music genres |
| gold.dim_market | Available markets |
| gold.dim_release_date | Release date attributes |

#### Bridge Tables

| Table | Description |
|---|---|
| gold.bridge_track_artist | Track-artist relationships |
| gold.bridge_track_genre | Track-genre relationships |
| gold.bridge_track_market | Track-market relationships |

Bridge tables support many-to-many relationships without unnecessarily duplicating track-level facts.

---

## Data Warehouse Model

```mermaid
erDiagram

    DIM_TRACK ||--|| FACT_TRACKS : describes
    DIM_ALBUM ||--o{ FACT_TRACKS : contains
    DIM_RELEASE_DATE o|--o{ FACT_TRACKS : released_on

    DIM_TRACK ||--o{ BRIDGE_TRACK_ARTIST : maps
    DIM_ARTIST ||--o{ BRIDGE_TRACK_ARTIST : maps

    DIM_TRACK ||--o{ BRIDGE_TRACK_GENRE : maps
    DIM_GENRE ||--o{ BRIDGE_TRACK_GENRE : maps

    DIM_TRACK ||--o{ BRIDGE_TRACK_MARKET : maps
    DIM_MARKET ||--o{ BRIDGE_TRACK_MARKET : maps

    DIM_TRACK {
        bigint track_key PK
        text track_id
        text track_name
        text track_type
    }

    FACT_TRACKS {
        bigint track_key PK
        bigint album_key FK
        int date_key FK
        float popularity
        float duration_minutes
        float danceability
        float energy
        float tempo
        float valence
    }

    DIM_ARTIST {
        bigint artist_key PK
        text artist_id
        text artist_name
        bigint followers
        boolean is_placeholder
    }

    DIM_ALBUM {
        bigint album_key PK
        text album_id
        text album_name
        text album_type
        date release_date
    }

    DIM_RELEASE_DATE {
        int date_key PK
        date full_date
        int release_year
        int release_month
    }

    DIM_GENRE {
        bigint genre_key PK
        text genre_name
    }

    DIM_MARKET {
        bigint market_key PK
        text market_code
    }

    BRIDGE_TRACK_ARTIST {
        bigint track_key FK
        bigint artist_key FK
    }

    BRIDGE_TRACK_GENRE {
        bigint track_key FK
        bigint genre_key FK
    }

    BRIDGE_TRACK_MARKET {
        bigint track_key FK
        bigint market_key FK
    }
```

The diagram represents the core logical relationships and selected columns rather than the complete physical database schema.

---

## ETL Pipeline

### Extract

- Read music datasets from CSV files.
- Process source records in configurable chunks.
- Preserve source identifiers.
- Retrieve external metadata from MusicBrainz.
- Validate source dataset structure.

### Transform

- Clean and standardize source records.
- Convert data types.
- Normalize nested and list-based attributes.
- Validate primary and foreign keys.
- Resolve missing references.
- Create relational mappings.
- Generate dimensional models.
- Calculate analytical attributes.

### Load

- Load raw data into the Bronze layer.
- Load normalized records into the Silver layer.
- Populate fact and dimension tables in the Gold layer.
- Use PostgreSQL transactions for controlled data loading.
- Implement bulk loading operations.
- Record pipeline execution results.

---

## Data Quality and Validation

The project implements data quality checks across different stages of the ETL pipeline.

### Validation Checks

- Primary key uniqueness
- Missing primary key detection
- Duplicate record detection
- Foreign key validation
- Referential integrity validation
- Data type conversion validation
- Missing feature identification
- Source-to-target record reconciliation
- Track-artist relationship validation
- Gold layer consistency checks

### Data Quality Findings

| Quality Metric | Result |
|---|---:|
| Invalid source album-artist references | 520 |
| Distinct missing artist identifiers | 456 |
| Placeholder artists created | 456 |
| Invalid album-track references | 9 |
| Invalid artist-track references | 3 |
| Tracks missing audio features | 30 |
| Tracks missing lyrics features | 6,985 |
| Tracks containing both feature sets | 94,924 |

The pipeline preserves all valid track records while explicitly identifying missing or incomplete metadata.

---

## Pipeline Monitoring and Audit Logging

A dedicated audit schema is used to track pipeline executions and data quality issues.

Core audit tables include:

- audit.pipeline_runs
- audit.data_quality_issues
- audit.musicbrainz_checkpoints

Pipeline monitoring captures:

- Unique batch identifiers
- Pipeline names
- Execution start timestamps
- Execution completion timestamps
- Execution status
- Records processed
- Error messages
- Source batch lineage
- Data quality issues
- API enrichment checkpoints

Pipeline execution statuses include:

```
RUNNING
SUCCESS
FAILED
```

This provides traceability across ingestion, transformation, warehouse loading and external API integration.

---

## MusicBrainz API Integration

The project integrates MusicBrainz to enrich existing artist metadata.

### API Workflow

```mermaid
flowchart LR
    A[Spotify Artist Metadata] --> B[MusicBrainz API Request]
    B --> C[JSON Response]
    C --> D[Raw Response Storage]
    D --> E[Entity Resolution]
    E --> F[Artist Metadata Enrichment]
    F --> G[Analytics and API Consumption]
```

### Implementation Features

- HTTP request management using Requests
- JSON response processing
- Configurable request timeout
- API rate limiting
- Retry handling
- Transient error management
- Request checkpointing
- Raw response preservation
- External identifier matching
- Metadata transformation

Entity resolution distinguishes verified identifier matches from name-based candidates and ambiguous results.

Name similarity alone is not treated as a verified artist identity.

---

## SQL Analytics

The Gold layer includes reusable analytical views for reporting and data consumption.

| Analytics View | Purpose |
|---|---|
| gold.vw_music_overview | Overall music dataset KPIs |
| gold.vw_artist_performance | Artist-level analytics |
| gold.vw_genre_analytics | Genre-level analytics |
| gold.vw_release_trends | Historical release trends |
| gold.vw_market_analytics | Market availability analysis |
| gold.vw_popularity_segments | Track popularity segmentation |
| gold.vw_audio_correlations | Audio feature relationships |
| gold.vw_data_quality | Data completeness and quality metrics |

### Analytical Capabilities

- Track popularity analysis
- Artist performance analysis
- Album distribution analysis
- Genre distribution analysis
- Historical release trends
- Audio feature analysis
- Danceability and energy analysis
- Tempo and valence analysis
- Market availability analysis
- Data completeness monitoring

### Sample SQL Query

```sql
SELECT
    COUNT(*) AS total_tracks,
    ROUND(AVG(popularity)::numeric, 2) AS avg_popularity,
    ROUND(AVG(duration_minutes)::numeric, 2) AS avg_duration,
    ROUND(AVG(danceability)::numeric, 3) AS avg_danceability,
    ROUND(AVG(energy)::numeric, 3) AS avg_energy
FROM gold.fact_tracks;
```

### Sample Analytical Results

| KPI | Value |
|---|---:|
| Total tracks | 101,939 |
| Albums represented by tracks | 75,503 |
| Average popularity score | 39.78 |
| Average track duration | 4.11 minutes |
| Average danceability | 0.586 |
| Average energy | 0.586 |
| Average valence | 0.483 |
| Average tempo | 118.36 BPM |

These results describe the historical source dataset and are not live Spotify statistics.

---

## FastAPI Backend

The backend provides REST API access to music metadata, analytical insights and pipeline monitoring information.

### Backend Features

- RESTful API architecture
- Modular API routers
- PostgreSQL integration
- SQLAlchemy database connectivity
- Request validation
- Pagination
- Search and filtering
- Structured error handling
- API key authentication
- Health monitoring
- Interactive Swagger documentation

### API Endpoints

#### System and Health

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /health | Application and database health |

#### Tracks

| Method | Endpoint | Description |
|---|---|---|
| GET | /tracks | Retrieve music tracks |
| GET | /tracks/{track_id} | Retrieve individual track details |

Example:

```
GET /tracks?search=love&limit=5
```

#### Artists

| Method | Endpoint | Description |
|---|---|---|
| GET | /artists | Retrieve artist records |
| GET | /artists/{artist_id} | Retrieve individual artist details |

Example:

```
GET /artists?enriched_only=true&limit=5
```

#### Analytics

| Method | Endpoint | Description |
|---|---|---|
| GET | /analytics/overview | Overall music KPIs |
| GET | /analytics/genres | Genre analytics |
| GET | /analytics/markets | Market analytics |
| GET | /analytics/releases | Release trends |
| GET | /analytics/data-quality | Data quality metrics |
| GET | /analytics/artist-countries | Artist country analytics |

#### Pipeline Monitoring

| Method | Endpoint | Description |
|---|---|---|
| GET | /pipeline/status | Pipeline execution status |
| GET | /pipeline/history | Historical pipeline executions |
| GET | /pipeline/enrichment-status | API enrichment status |

---

## API Authentication

Protected endpoints require an API key supplied through the HTTP request header.

```
X-API-Key: YOUR_API_KEY
```

The API key is stored in an environment variable and is not hardcoded into the application.

The root and health endpoints are available without authentication.

Generate a secure API key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Example authenticated request:

```bash
curl -H "X-API-Key: YOUR_API_KEY" \
http://localhost:8001/analytics/overview
```

---

## API Testing with Postman

Postman is used to validate API functionality and database connectivity.

Testing scenarios include:

- Successful API responses
- Database health verification
- Track search and filtering
- Pagination validation
- Artist metadata retrieval
- Analytics endpoint validation
- Pipeline monitoring
- Invalid request handling
- Missing API key validation
- Incorrect API key validation

### HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Successful request |
| 401 | Missing or invalid authentication |
| 404 | Requested resource not found |
| 422 | Request validation error |
| 500 | Internal server error |
| 503 | Service or database unavailable |

---

## Docker and Containerization

The FastAPI backend is containerized using Docker to provide a consistent and reproducible application environment.

### Docker Implementation

- Python-based Docker image
- Dedicated dependency configuration
- Environment variable injection
- Non-root application user
- Container health checks
- Port mapping
- Automatic container restart
- Docker Compose service management

### Deployment Architecture

```mermaid
flowchart LR

    A[Client or Postman] --> B[Host Port 8001]

    subgraph Docker
        B --> C[FastAPI Container]
        C --> D[Application Port 8000]
    end

    C --> E[host.docker.internal]
    E --> F[PostgreSQL on Host]
    F --> G[Spotify Data Warehouse]
```

PostgreSQL runs on the host machine, while the FastAPI application runs inside a Docker container.

---

## Project Structure

```text
spotify-data-pipeline/
│
├── backend/
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── analytics.py
│   │   ├── artists.py
│   │   ├── monitoring.py
│   │   └── tracks.py
│   ├── __init__.py
│   ├── dependencies.py
│   ├── main.py
│   ├── schemas.py
│   └── security.py
│
├── data/                         # Local data, excluded from Git
│   ├── raw/
│   └── processed/
│
├── docs/                         # Project documentation
│
├── logs/                         # Local logs, excluded from Git
│
├── sql/
│   ├── analytics.sql
│   ├── bronze_schema.sql
│   ├── silver_schema.sql
│   ├── gold_schema.sql
│   ├── gold_load.sql
│   ├── musicbrainz_schema.sql
│   ├── musicbrainz_enrichment.sql
│   └── musicbrainz_analytics.sql
│
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── musicbrainz_client.py
│   │   ├── musicbrainz_ingestion.py
│   │   ├── musicbrainz_loader.py
│   │   └── musicbrainz_transform.py
│   ├── __init__.py
│   ├── bronze_reader.py
│   ├── cleaning.py
│   ├── data_profiler.py
│   ├── data_quality.py
│   ├── database.py
│   ├── extract.py
│   ├── gold_pipeline.py
│   ├── inspect_bronze.py
│   ├── load.py
│   ├── load_silver.py
│   ├── main.py
│   ├── quality_audit.py
│   ├── silver_pipeline.py
│   ├── test_transformations.py
│   ├── transform.py
│   ├── utils.py
│   ├── validate_gold.py
│   ├── validate_relationships.py
│   └── validate_silver.py
│
├── tests/
│   ├── test_api.py
│   └── test_cleaning.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── compose.yaml
├── Dockerfile
├── requirements.txt
├── requirements-docker.txt
└── README.md
```

---

## Installation and Setup

### Prerequisites

- Python 3.13
- PostgreSQL
- pgAdmin 4 or another PostgreSQL client
- Git
- Docker Desktop
- Postman (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/gauravkr2210/spotify-data-pipeline.git
cd spotify-data-pipeline
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

Update the `.env` file with the appropriate configuration.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=spotify_db
DB_USER=postgres
DB_PASSWORD=your_database_password

CHUNK_SIZE=1000
PIPELINE_NAME=spotify_bronze_ingestion

MUSICBRAINZ_BASE_URL=https://musicbrainz.org/ws/2
MUSICBRAINZ_USER_AGENT="SpotifyDataPipeline/1.0 (your-email@example.com)"
MUSICBRAINZ_REQUEST_INTERVAL=1.1
MUSICBRAINZ_TIMEOUT=30
MUSICBRAINZ_MAX_RETRIES=3
MUSICBRAINZ_BATCH_SIZE=20

API_KEY=your_generated_api_key
```

Use a valid contact email for the MusicBrainz user agent and generate a secure API key.

Never commit the actual `.env` file to version control.

### 5. Download the Dataset

Download the SpotGen Music Dataset from Kaggle and extract the files into the following directory structure.

```text
data/raw/
└── SpotGenTrack/
    ├── Data Sources/
    │   ├── spotify_artists.csv
    │   ├── spotify_albums.csv
    │   └── spotify_tracks.csv
    │
    └── Features Extracted/
        ├── low_level_audio_features.csv
        └── lyrics_features.csv
```

The original dataset is not included in this repository.

### 6. Create the PostgreSQL Database

Execute using PostgreSQL or pgAdmin:

```sql
CREATE DATABASE spotify_db;
```

Connect to the newly created database.

Execute the schema scripts in the following order:

```text
1. sql/bronze_schema.sql
2. sql/silver_schema.sql
3. sql/gold_schema.sql
4. sql/musicbrainz_schema.sql
```

The analytics and enrichment SQL scripts should be executed after their required tables and data are available.

### 7. Verify Database Connectivity

```bash
python -m src.database
```

### 8. Perform Data Profiling and Validation

```bash
python -m src.data_profiler
python -m src.data_quality
python -m src.validate_relationships
```

### 9. Execute the Bronze Pipeline

```bash
python -m src.main
```

### 10. Execute the Silver Pipeline

```bash
python -m src.silver_pipeline
```

Validate the Silver layer:

```bash
python -m src.validate_silver
```

### 11. Execute the Gold Pipeline

```bash
python -m src.gold_pipeline
```

Validate the Gold layer:

```bash
python -m src.validate_gold
```

The Gold pipeline executes the warehouse loading SQL internally.

### 12. Create Analytics Views

Execute the following file in pgAdmin Query Tool:

```text
sql/analytics.sql
```

### 13. Execute MusicBrainz Enrichment

Run the external API ingestion pipeline:

```bash
python -m src.api.musicbrainz_ingestion
```

Run the metadata transformation module:

```bash
python -m src.api.musicbrainz_transform
```

The MusicBrainz enrichment and analytics SQL files provide the supporting database objects:

```text
sql/musicbrainz_enrichment.sql
sql/musicbrainz_analytics.sql
```

Apply these scripts in accordance with their schema and transformation dependencies.

### 14. Start the FastAPI Application

```bash
python -m uvicorn backend.main:app --reload
```

Application:

http://localhost:8000

Swagger API documentation:

http://localhost:8000/docs

ReDoc documentation:

http://localhost:8000/redoc

---

## Run Using Docker

Ensure Docker Desktop is running and the PostgreSQL database is accessible from Docker.

### Build the Docker Image

```bash
docker build -t spotify-analytics-api:1.0 .
```

### Start the Application Using Docker Compose

```bash
docker compose up -d --build
```

### Check Running Services

```bash
docker compose ps
```

### View Application Logs

```bash
docker compose logs -f api
```

### Verify Database Connectivity

```bash
docker compose exec api python -m src.database
```

### Check Application Health

```bash
curl http://localhost:8001/health
```

On Windows PowerShell:

```powershell
Invoke-RestMethod -Uri "http://localhost:8001/health"
```

Dockerized API:

http://localhost:8001

Swagger documentation:

http://localhost:8001/docs

### Stop the Application

```bash
docker compose down
```

Stopping the API container does not delete the PostgreSQL database running on the host.

---

## Automated Testing

The project includes automated tests for data cleaning and API functionality.

Run tests using:

```bash
python -m pytest tests/ -v
```

Run data cleaning tests:

```bash
python -m pytest tests/test_cleaning.py -v
```

Run API tests:

```bash
python -m pytest tests/test_api.py -v
```

API integration tests may require an active database connection and valid environment configuration.

---

## Performance and Reliability

The project incorporates several engineering practices to improve pipeline reliability and maintainability.

- Chunk-based data extraction
- PostgreSQL bulk loading using COPY
- SQLAlchemy connection pooling
- Transaction-based data loading
- Database indexing
- Primary and foreign key constraints
- Pipeline execution logging
- Batch-level data lineage
- Data quality validation
- API rate limiting
- Retry mechanisms
- Checkpoint-based API ingestion
- Container health checks
- Environment-based configuration

The Bronze layer retains ingestion batches for traceability.

The Silver and Gold layers use controlled full-refresh loading. They should not be treated as incremental or real-time pipelines.

---

## Challenges and Solutions

| Challenge | Implemented Solution |
|---|---|
| Large source datasets | Chunk-based extraction and bulk loading |
| Inconsistent data types | Data cleaning and type conversion |
| Missing artist references | Flagged placeholder artist records |
| Nested and list-based attributes | Parsing and relational normalization |
| Many-to-many relationships | Bridge tables |
| Missing audio and lyrics features | Nullable features and completeness tracking |
| API rate limits | Request throttling and retry handling |
| External artist identity matching | Identifier-based entity resolution |
| Pipeline failures | Audit logging and transaction management |
| Sensitive credentials | Environment variables and Git exclusions |
| Application environment consistency | Docker containerization |

---

## Security Practices

- API key-based endpoint authentication
- Environment-based credential management
- Exclusion of sensitive configuration files from Git
- Non-root Docker application user
- Localhost-bound API port
- Request validation using FastAPI and Pydantic
- Database access through SQLAlchemy

The project is intended for local development and portfolio demonstration. Additional security controls would be required for public production deployment.

---

## Key Learnings

Through this project, I gained practical experience in:

- End-to-end data engineering pipeline development
- ETL design and implementation
- PostgreSQL database architecture
- Advanced SQL and analytical queries
- Data cleaning and transformation
- Data quality and referential integrity management
- Relational and dimensional data modelling
- Medallion Architecture
- Data warehouse development
- REST API integration
- Backend API development
- API authentication and testing
- Pipeline monitoring and audit logging
- Docker containerization
- Git and GitHub version control

---

## Current Project Status

- [x] Dataset collection and profiling
- [x] Source data validation
- [x] PostgreSQL database design
- [x] Bronze layer ingestion
- [x] Silver layer transformation
- [x] Gold layer data warehouse
- [x] SQL analytics views
- [x] Data quality and audit logging
- [x] MusicBrainz API integration
- [x] FastAPI backend
- [x] API key authentication
- [x] Postman API testing
- [x] Docker containerization
- [x] Docker Compose deployment
- [ ] Power BI analytics dashboard

---

## Future Enhancements

- Interactive Power BI dashboard
- Music and audio feature visualization
- Pipeline monitoring dashboard
- Automated workflow orchestration using Apache Airflow
- Incremental data processing
- Expanded MusicBrainz metadata enrichment
- Cloud-based data warehouse deployment
- CI/CD automation using GitHub Actions

---

## Project Limitations

- The dataset contains historical music metadata rather than live Spotify data.
- Track popularity scores do not represent actual stream counts.
- Market availability does not represent listener locations.
- Track genres are inferred through associated artist genres.
- The project does not calculate Spotify revenue or royalty payments.
- The initial MusicBrainz enrichment covers a limited artist batch.
- The pipeline currently operates as a local batch-processing platform.

---

## Data Attribution

The historical music dataset is obtained from:

- [SpotGen Music Dataset - Kaggle](https://www.kaggle.com/datasets/saurabhshahane/spotgen-music-dataset)
- [MusicBrainz](https://musicbrainz.org/)

All third-party data remains subject to its respective licensing and usage terms.

Raw datasets and database credentials are not distributed through this repository.

This is an independent educational and portfolio project and is not affiliated with or endorsed by Spotify.

---

## Author

**Gaurav Kumar**

B.Tech - Instrumentation and Control Engineering  
Netaji Subhas University of Technology (NSUT), Delhi

Areas of Interest:

Data Engineering | Data Analytics | SQL | Python | APIs | Data Infrastructure

GitHub:

https://github.com/gauravkr2210

---

If you find this project useful, consider giving the repository a star.
