
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


# Database configuration
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)


# Create SQLAlchemy engine
engine = create_engine(
    database_url,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True
)


# Return database engine
def get_engine():
    return engine


# Test database connectivity
def test_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database()")
        )

        database_name = result.scalar()

        print("Database connected successfully!")
        print(f"Database name: {database_name}")


# Execute only when this file is run directly
if __name__ == "__main__":
    test_connection()
