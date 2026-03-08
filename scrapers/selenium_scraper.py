"""
Selenium scraper - for dynamic JavaScript-rendered pages.
Best for: SPAs, content loaded via AJAX, sites that need browser interaction.
"""
from typing import Optional

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

from scrapers.base import ScrapedProduct


def _get_driver():
    """Create headless Chrome driver."""
    if not SELENIUM_AVAILABLE:
        raise RuntimeError("Selenium not installed. Run: pip install selenium")
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(options=options)


def scrape_with_selenium(url: str, wait_seconds: int = 3) -> list[ScrapedProduct]:
    """
    Scrape dynamic content using Selenium.
    Waits for JavaScript to render before extracting data.
    """
    driver = _get_driver()
    products = []

    try:
        driver.get(url)
        WebDriverWait(driver, wait_seconds).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        # Extract common product elements
        for elem in driver.find_elements(By.CSS_SELECTOR, "[class*='product'], [class*='item'], [class*='card']"):
            try:
                title_el = elem.find_elements(By.CSS_SELECTOR, "h1, h2, h3, [class*='title'], [class*='name']")
                price_el = elem.find_elements(By.CSS_SELECTOR, "[class*='price'], [class*='cost']")
                title = title_el[0].text.strip() if title_el else None
                price_text = price_el[0].text.strip() if price_el else ""
                price = _parse_price(price_text) if price_text else None

                if title:
                    products.append(
                        ScrapedProduct(
                            title=title,
                            price=price,
                            description=None,
                            source_url=url,
                        )
                    )
            except Exception:
                continue

        if not products:
            title_el = driver.find_elements(By.TAG_NAME, "h1")
            if title_el:
                products.append(
                    ScrapedProduct(
                        title=title_el[0].text.strip(),
                        price=None,
                        description=None,
                        source_url=url,
                    )
                )
    finally:
        driver.quit()

    return products


def _parse_price(text: str) -> Optional[float]:
    """Extract numeric price from text."""
    import re
    match = re.search(r"[\d,]+\.?\d*", text.replace(",", ""))
    return float(match.group()) if match else None
