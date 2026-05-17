"""
News article scraper using newspaper3k with robust error handling.
"""

import re
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

import requests
from newspaper import Article, Config

# Shared newspaper config: timeouts and realistic user agent
_NEWSPAPER_CONFIG = Config()
_NEWSPAPER_CONFIG.browser_user_agent = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
_NEWSPAPER_CONFIG.request_timeout = 15
_NEWSPAPER_CONFIG.fetch_images = False
_NEWSPAPER_CONFIG.memoize_articles = False

URL_PATTERN = re.compile(
    r"^https?://"
    r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"
    r"localhost|"
    r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
    r"(?::\d+)?"
    r"(?:/?|[/?]\S+)$",
    re.IGNORECASE,
)


class ScraperError(Exception):
    """Raised when article scraping fails."""

    pass


def validate_url(url: str) -> str:
    """Validate and normalize a news article URL."""
    if not url or not isinstance(url, str):
        raise ScraperError("URL is required and must be a string.")

    url = url.strip()
    if not url.startswith(("http://", "https://")):
        raise ScraperError("URL must start with http:// or https://")

    parsed = urlparse(url)
    if not parsed.netloc:
        raise ScraperError("Invalid URL: missing domain.")

    if not URL_PATTERN.match(url):
        raise ScraperError("Invalid URL format.")

    return url


def _format_publish_date(article: Article) -> str | None:
    """Convert newspaper publish_date to ISO string."""
    if article.publish_date:
        if isinstance(article.publish_date, datetime):
            return article.publish_date.isoformat()
        return str(article.publish_date)
    return None


def extract_article(url: str) -> dict[str, Any]:
    """
    Scrape a news article and return structured content.

    Returns:
        dict with keys: title, text, summary, publish_date, url
    """
    url = validate_url(url)

    article = Article(url, config=_NEWSPAPER_CONFIG)

    try:
        article.download()
    except requests.exceptions.Timeout as exc:
        raise ScraperError("Request timed out while fetching the article.") from exc
    except requests.exceptions.RequestException as exc:
        raise ScraperError(f"Network error while fetching article: {exc}") from exc
    except Exception as exc:
        raise ScraperError(f"Failed to download article: {exc}") from exc

    try:
        article.parse()
    except Exception as exc:
        raise ScraperError(f"Failed to parse article content: {exc}") from exc

    title = (article.title or "").strip()
    text = (article.text or "").strip()
    summary = (article.summary or "").strip()

    # Fallback summary from first sentences if newspaper did not extract one
    if not summary and text:
        sentences = text.replace("\n", " ").split(". ")
        summary = ". ".join(sentences[:3]).strip()
        if summary and not summary.endswith("."):
            summary += "."

    if not text and not title:
        raise ScraperError(
            "Could not extract article content. The page may block scrapers "
            "or use a non-standard layout."
        )

    if not text:
        text = summary or title

    return {
        "title": title or "Untitled Article",
        "text": text,
        "summary": summary or "No summary available.",
        "publish_date": _format_publish_date(article),
        "url": url,
    }
