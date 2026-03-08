"""Base types for scraped data."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class ScrapedProduct:
    """Unified structure for scraped product data."""

    title: str
    price: Optional[float]
    description: Optional[str]
    source_url: Optional[str] = None
