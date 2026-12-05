
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

from config.settings import (
    DB_HOST,
    DB_NAME,
    DB_PASSWORD,
    DB_PORT,
    DB_USER,
)

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD or None,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)

engine = create_engine(database_url, pool_pre_ping=True, echo=False)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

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
