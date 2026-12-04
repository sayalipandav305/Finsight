
import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

# PostgreSQL configuration
DB_USER = os.getenv("FINSIGHT_DB_USER", "sayalipandav")
DB_PASSWORD = os.getenv("FINSIGHT_DB_PASSWORD", "")
DB_HOST = os.getenv("FINSIGHT_DB_HOST", "localhost")
DB_PORT = int(os.getenv("FINSIGHT_DB_PORT", "5432"))
DB_NAME = os.getenv("FINSIGHT_DB_NAME", "finsight")

# Build database URL safely
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD or None,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)

# Create SQLAlchemy engine
engine = create_engine(
    database_url,
    pool_pre_ping=True,
    echo=False
)

# Create database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# Base class for database models
Base = declarative_base()


def test_connection():
    """Verify PostgreSQL connectivity."""
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database(), version()")
            )
            database, version = result.fetchone()

            print("Database connection successful!")
            print(f"Database: {database}")
            print(f"PostgreSQL: {version.split(',')[0]}")

    except Exception as error:
        print("Database connection failed!")
        print(f"Error: {error}")
        raise


if __name__ == "__main__":
    test_connection()
