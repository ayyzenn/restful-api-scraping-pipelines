"""CRUD operations for PostgreSQL and MongoDB."""
from typing import Optional

from sqlalchemy.orm import Session

from db.models import Product
from app.schemas import ProductCreate, ProductUpdate


# ============ PostgreSQL CRUD ============

def get_product(db: Session, product_id: int) -> Optional[Product]:
    """Read single product by ID."""
    return db.query(Product).filter(Product.id == product_id).first()


def get_products(db: Session, skip: int = 0, limit: int = 100):
    """Read all products with pagination."""
    return db.query(Product).offset(skip).limit(limit).all()


def create_product(db: Session, product: ProductCreate) -> Product:
    """Create new product."""
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def update_product(db: Session, product_id: int, product: ProductUpdate) -> Optional[Product]:
    """Update existing product."""
    db_product = get_product(db, product_id)
    if not db_product:
        return None
    update_data = product.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product


def delete_product(db: Session, product_id: int) -> bool:
    """Delete product by ID."""
    db_product = get_product(db, product_id)
    if not db_product:
        return False
    db.delete(db_product)
    db.commit()
    return True


# ============ MongoDB CRUD ============

def mongo_insert_scrape_result(db, data: dict) -> str:
    """Insert raw scrape result into MongoDB. Returns inserted ID."""
    result = db.scrape_logs.insert_one(data)
    return str(result.inserted_id)


def mongo_get_scrape_logs(db, limit: int = 20):
    """Get recent scrape logs from MongoDB."""
    return list(db.scrape_logs.find().sort("_id", -1).limit(limit))
