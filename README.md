# RESTful Services & Web Scraping Pipelines

A backend API project demonstrating **FastAPI**, **Flask**, **PostgreSQL**, **MongoDB**, **BeautifulSoup**, and **Selenium** for data retrieval, processing, and integration with external services.

## Features

- **RESTful APIs** — FastAPI (main) and Flask (microservice) with full CRUD
- **Web Scraping** — BeautifulSoup for static HTML, Selenium for dynamic pages
- **Dual Database** — PostgreSQL for structured data, MongoDB for flexible logs
- **External Integration** — JSONPlaceholder API demo with error handling
- **Docker** — PostgreSQL and MongoDB via Docker Compose

## Tech Stack

| Component    | Technology   |
| ----------- | ------------ |
| REST APIs   | FastAPI, Flask |
| Web Scraping | BeautifulSoup, Selenium |
| Databases   | PostgreSQL, MongoDB |
| ORM / Driver | SQLAlchemy, PyMongo, psycopg |

## Prerequisites

- Python 3.11+
- Docker & Docker Compose

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/backend.git
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Start databases
docker-compose up -d

# Initialize PostgreSQL tables
python -m db.init_db
```

## Usage

**Start FastAPI (main API):**

```bash
uvicorn app.main:app --reload --port 8000
```

**Start Flask (optional microservice):**

```bash
python flask_service/app.py
```

- **FastAPI:** http://localhost:8000 | **Docs:** http://localhost:8000/docs  
- **Flask:** http://localhost:5000

## API Endpoints

### FastAPI

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/` | Welcome |
| GET | `/health` | Health check |
| GET | `/products` | List products |
| GET | `/products/{id}` | Get product |
| POST | `/products` | Create product |
| PUT | `/products/{id}` | Update product |
| DELETE | `/products/{id}` | Delete product |
| POST | `/scrape` | Trigger scraping pipeline |
| GET | `/external/posts` | Fetch from JSONPlaceholder |
| GET | `/scrape-logs` | MongoDB scrape logs |

### Flask

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/` | Welcome |
| GET | `/health` | Health check |
| POST | `/process/text` | Process text (word count, etc.) |
| GET | `/proxy/products` | Proxy to FastAPI products |
| GET | `/proxy/external-posts` | Proxy to external posts |

## Example Requests

```bash
# Create a product
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Product","price":29.99}'

# Trigger demo scrape (books.toscrape.com)
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{}'

# List products
curl http://localhost:8000/products
```

## Project Structure

```
├── app/                 # FastAPI application
│   ├── main.py          # REST endpoints
│   ├── schemas.py       # Pydantic models
│   └── crud.py          # CRUD operations
├── flask_service/       # Flask microservice
│   └── app.py
├── scrapers/            # Web scraping
│   ├── beautifulsoup_scraper.py
│   ├── selenium_scraper.py
│   └── demo_scraper.py
├── db/                  # Database layer
│   ├── postgres.py
│   ├── mongodb.py
│   ├── models.py
│   └── init_db.py
├── config.py
├── docker-compose.yml
└── requirements.txt
```

## Configuration

Copy `.env.example` to `.env` to override defaults:

```bash
cp .env.example .env
```

## Notes

- **Demo scraper** — `POST /scrape` with empty body uses books.toscrape.com (no Chrome needed)
- **Selenium** — For custom URLs with JS rendering, set `use_selenium: true` and ensure Chrome/chromedriver are installed

## License

MIT License — see [LICENSE](LICENSE) for details.
