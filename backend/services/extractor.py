"""Article content extraction service."""

import httpx
import logging
from bs4 import BeautifulSoup
from typing import Optional


logger = logging.getLogger(__name__)


def extract_article_content(url: str) -> Optional[str]:
    """Extract article content from URL."""
    # Try newspaper3k first
    try:
        from newspaper import Article as NewspaperArticle

        article = NewspaperArticle(url)
        article.download()
        article.parse()

        if article.text and len(article.text) > 100:
            return clean_content(article.text)
    except Exception as e:
        logger.debug(f"Newspaper extraction failed for {url}: {e}")

    # Fallback to BeautifulSoup
    try:
        return extract_with_bs4(url)
    except Exception as e:
        logger.error(f"BS4 extraction failed for {url}: {e}")

    return None


def extract_with_bs4(url: str) -> Optional[str]:
    """Extract content using BeautifulSoup."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }

    with httpx.Client(timeout=30) as client:
        response = client.get(url, headers=headers)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")

        # Remove noise
        for tag in soup.find_all(
            ["script", "style", "nav", "header", "footer", "aside"]
        ):
            tag.decompose()

        # Try common article containers
        for selector in [
            "article",
            "[role='main']",
            ".post-content",
            ".article-content",
            ".entry-content",
            ".content",
            "main",
            "#content",
        ]:
            content = soup.select_one(selector)
            if content and len(content.get_text()) > 200:
                return clean_content(content.get_text())

        # Fallback to body
        body = soup.find("body")
        if body:
            return clean_content(body.get_text())

    return None


def clean_content(text: str) -> str:
    """Clean extracted content."""
    import re

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)

    # Remove very short lines
    lines = text.split(". ")
    lines = [l.strip() for l in lines if len(l.strip()) > 20]

    return ". ".join(lines)[:10000]  # Limit to 10000 chars
