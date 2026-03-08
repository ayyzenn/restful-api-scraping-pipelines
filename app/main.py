"""
FastAPI REST API - Main application.
Demonstrates: RESTful design, CRUD, external services, scraping integration.
"""
import requests
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from db.postgres import get_db
from db.mongodb import get_mongo_db
from app.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ScrapeRequest,
    ExternalPost,
)
from app.crud import (
    get_product,
    get_products,
    create_product,
    update_product,
    delete_product,
    mongo_insert_scrape_result,
    mongo_get_scrape_logs,
)
from scrapers.beautifulsoup_scraper import scrape_with_beautifulsoup
from scrapers.selenium_scraper import scrape_with_selenium, SELENIUM_AVAILABLE
from scrapers.demo_scraper import scrape_books_demo

app = FastAPI(
    title="Data Aggregator API",
    description="RESTful API with web scraping, PostgreSQL, MongoDB, and external service integration",
    version="1.0.0",
)


# ============ Root ============

@app.get("/")
def root():
    """Welcome page with API links."""
    return {
        "message": "Data Aggregator API",
        "docs": "/docs",
        "health": "/health",
        "products": "/products",
        "scrape": "POST /scrape",
    }


# ============ Health Check ============

@app.get("/health")
def health_check():
    """Simple health endpoint for monitoring."""
    return {"status": "healthy", "service": "FastAPI"}


# ============ PostgreSQL CRUD Endpoints ============

@app.get("/products", response_model=list[ProductResponse])
def list_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all products with pagination."""
    return get_products(db, skip=skip, limit=limit)


@app.get("/products/{product_id}", response_model=ProductResponse)
def read_product(product_id: int, db: Session = Depends(get_db)):
    """Get single product by ID."""
    product = get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/products", response_model=ProductResponse)
def create_product_endpoint(product: ProductCreate, db: Session = Depends(get_db)):
    """Create a new product."""
    return create_product(db, product)


@app.put("/products/{product_id}", response_model=ProductResponse)
def update_product_endpoint(product_id: int, product: ProductUpdate, db: Session = Depends(get_db)):
    """Update existing product."""
    updated = update_product(db, product_id, product)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated


@app.delete("/products/{product_id}")
def delete_product_endpoint(product_id: int, db: Session = Depends(get_db)):
    """Delete product by ID."""
    if not delete_product(db, product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted"}


# ============ Web Scraping Pipeline ============

@app.post("/scrape")
def trigger_scrape(request: ScrapeRequest = None, db: Session = Depends(get_db)):
    """
    Trigger web scraping pipeline.
    - If url provided: scrapes that URL (BeautifulSoup or Selenium)
    - If no url: uses demo scraper (books.toscrape.com)
    - Stores in PostgreSQL (structured) and MongoDB (raw logs)
    """
    request = request or ScrapeRequest()

    try:
        if request.url:
            if request.use_selenium and SELENIUM_AVAILABLE:
                scraped = scrape_with_selenium(request.url)
            else:
                scraped = scrape_with_beautifulsoup(request.url)
        else:
            scraped = scrape_books_demo()

        # Store in PostgreSQL
        created = []
        for item in scraped:
            product = create_product(db, ProductCreate(
                title=item.title,
                price=item.price,
                description=item.description,
                source_url=item.source_url,
            ))
            created.append({"id": product.id, "title": product.title})

        # Store raw log in MongoDB
        mongo_db = get_mongo_db()
        mongo_insert_scrape_result(mongo_db, {
            "source": request.url or "demo",
            "count": len(scraped),
            "products": [{"title": p.title, "price": p.price} for p in scraped],
        })

        return {"scraped_count": len(scraped), "created_products": created}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ External Service Integration ============

EXTERNAL_API = "https://jsonplaceholder.typicode.com"


@app.get("/external/posts", response_model=list[ExternalPost])
def fetch_external_posts(limit: int = 10):
    """Fetch posts from JSONPlaceholder API - demonstrates external service integration."""
    try:
        response = requests.get(f"{EXTERNAL_API}/posts", timeout=5)
        response.raise_for_status()
        data = response.json()
        return data[:limit]
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"External API error: {e}")


@app.get("/external/posts/{post_id}", response_model=ExternalPost)
def fetch_external_post(post_id: int):
    """Fetch single post from external API."""
    try:
        response = requests.get(f"{EXTERNAL_API}/posts/{post_id}", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"External API error: {e}")


# ============ MongoDB Endpoints ============

@app.get("/scrape-logs")
def get_scrape_logs(limit: int = 20):
    """Get recent scrape logs from MongoDB (flexible document storage)."""
    mongo_db = get_mongo_db()
    logs = mongo_get_scrape_logs(mongo_db, limit=limit)
    for log in logs:
        log["_id"] = str(log["_id"])
    return logs
