"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ProductBase(BaseModel):
    title: str
    price: Optional[float] = None
    description: Optional[str] = None
    source_url: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    title: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    source_url: Optional[str] = None


class ProductResponse(ProductBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# External API response schemas
class ExternalPost(BaseModel):
    userId: int
    id: int
    title: str
    body: str


class ScrapeRequest(BaseModel):
    url: Optional[str] = None  # If None, uses demo scraper
    use_selenium: bool = False
