"""
BeautifulSoup scraper - for static HTML pages.
Best for: Simple sites, fast scraping, no JavaScript rendering needed.
"""
import re
import requests
from bs4 import BeautifulSoup
from typing import Optional

from scrapers.base import ScrapedProduct


def scrape_with_beautifulsoup(url: str) -> list[ScrapedProduct]:
    """
    Scrape product-like data from a URL using BeautifulSoup.
    Uses requests + BeautifulSoup for static HTML parsing.
    """
    try:
        response = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
    except requests.RequestException as e:
        raise ValueError(f"Failed to fetch URL: {e}")

    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    # Try common product container selectors
    for item in soup.find_all(["article", "div"], class_=re.compile(r"product|item|card", re.I)):
        title_elem = item.find(["h1", "h2", "h3", "a"], class_=re.compile(r"title|name|product", re.I))
        price_elem = item.find(class_=re.compile(r"price|cost", re.I))
        desc_elem = item.find(["p", "span"], class_=re.compile(r"desc|summary", re.I))

        title = title_elem.get_text(strip=True) if title_elem else None
        price_text = price_elem.get_text(strip=True) if price_elem else ""
        price = _parse_price(price_text)
        description = desc_elem.get_text(strip=True) if desc_elem else None

        if title:
            products.append(
                ScrapedProduct(
                    title=title,
                    price=price,
                    description=description,
                    source_url=url,
                )
            )

    # Fallback: extract basic structure from page
    if not products:
        title_tag = soup.find("title") or soup.find("h1")
        if title_tag:
            products.append(
                ScrapedProduct(
                    title=title_tag.get_text(strip=True),
                    price=None,
                    description=None,
                    source_url=url,
                )
            )

    return products


def _parse_price(text: str) -> Optional[float]:
    """Extract numeric price from text like '$19.99' or '19.99 USD'."""
    match = re.search(r"[\d,]+\.?\d*", text.replace(",", ""))
    return float(match.group()) if match else None
