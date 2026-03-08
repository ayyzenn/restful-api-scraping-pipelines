"""Initialize PostgreSQL tables."""
from db.postgres import engine, Base
from db.models import Product


def init_postgres():
    """Create all tables in PostgreSQL."""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_postgres()
    print("PostgreSQL tables created successfully!")
