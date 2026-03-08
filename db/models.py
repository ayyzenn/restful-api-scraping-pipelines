"""PostgreSQL SQLAlchemy models - structured data storage."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text

from db.postgres import Base


class Product(Base):
    """
    Structured product data - ideal for PostgreSQL's relational model.
    Used for scraped products with consistent schema.
    """

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    price = Column(Float, nullable=True)
    source_url = Column(String(1000), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
