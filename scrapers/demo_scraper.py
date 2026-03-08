"""
Demo scraper - uses books.toscrape.com (a practice site for web scraping).
Works reliably for demos and interviews - no Selenium/Chrome needed.
"""
import requests
from bs4 import BeautifulSoup

from scrapers.base import ScrapedProduct

DEMO_URL = "https://books.toscrape.com/"


def scrape_books_demo() -> list[ScrapedProduct]:
    """
    Scrape book products from books.toscrape.com.
    Perfect for demos - reliable, no auth, static HTML.
    """
    try:
        response = requests.get(DEMO_URL, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
    except requests.RequestException as e:
        raise ValueError(f"Failed to fetch: {e}")

    soup = BeautifulSoup(response.text, "html.parser")
    products = []

    for article in soup.select("article.product_pod"):
        title_elem = article.select_one("h3 a")
        price_elem = article.select_one(".price_color")
        if not title_elem:
            continue

        title = title_elem.get("title", title_elem.get_text(strip=True))
        price_text = price_elem.get_text(strip=True) if price_elem else ""
        price = _parse_price(price_text) if price_text else None

        products.append(
            ScrapedProduct(
                title=title,
                price=price,
                description=None,
                source_url=DEMO_URL,
            )
        )

    return products


def _parse_price(text: str):
    """Extract float from price string like '£51.77'."""
    import re
    match = re.search(r"[\d.]+", text.replace(",", ""))
    return float(match.group()) if match else None
