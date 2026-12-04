
from src.database.connection import Base, engine
from src.database import models


def create_tables():
    """Create all registered FinSight database tables."""

    print("Creating FinSight database tables...")

    Base.metadata.create_all(bind=engine)

    print("\nTables created successfully!")

    print("\nRegistered tables:")
    for table_name in Base.metadata.tables.keys():
        print(f"- {table_name}")

    print("\nFinSight database schema initialized.")


if __name__ == "__main__":
    create_tables()
