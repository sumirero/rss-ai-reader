"""RSS feed fetcher service."""

import feedparser
import hashlib
import logging
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from dateutil import parser as date_parser

from models import Feed, Article
from services.extractor import extract_article_content


logger = logging.getLogger(__name__)


def get_url_hash(url: str) -> str:
    """Generate a hash for URL deduplication."""
    return hashlib.md5(url.encode()).hexdigest()


def fetch_feed(url: str) -> Optional[dict]:
    """Fetch and parse an RSS feed."""
    try:
        parsed = feedparser.parse(url)
        if parsed.feed:
            return {
                "title": parsed.feed.get("title", ""),
                "description": parsed.feed.get("description", ""),
                "entries": parsed.entries,
            }
    except Exception as e:
        logger.error(f"Failed to fetch feed {url}: {e}")
    return None


def fetch_single_feed(feed: Feed, db: Session) -> int:
    """Fetch articles from a single feed."""
    from services.extractor import extract_article_content

    result = fetch_feed(feed.url)
    if not result:
        return 0

    # Update feed metadata
    if not feed.title or feed.title == feed.url:
        feed.title = result.get("title", feed.url)
    if not feed.description:
        feed.description = result.get("description", "")

    new_count = 0
    existing_urls = {a.url for a in feed.articles}

    for entry in result.get("entries", []):
        article_url = entry.get("link", "")
        if not article_url or article_url in existing_urls:
            continue

        # Parse published date
        published_at = None
        if entry.get("published"):
            try:
                published_at = date_parser.parse(entry["published"])
            except:
                pass

        # Extract author
        author = entry.get("author", "")
        if not author:
            author = entry.get("author_detail", {}).get("name", "")

        # Create article
        article = Article(
            feed_id=feed.id,
            title=entry.get("title", "Untitled"),
            url=article_url,
            author=author,
            published_at=published_at,
            content=entry.get("summary", entry.get("content", "")),
            summary_level="title_only",
            needs_summarize=True,
        )
        db.add(article)
        new_count += 1

    db.commit()

    # Extract full content for recent articles
    recent_articles = (
        db.query(Article)
        .filter(Article.feed_id == feed.id)
        .filter(Article.content.is_(None))
        .order_by(Article.created_at.desc())
        .limit(10)
        .all()
    )

    for article in recent_articles:
        content = extract_article_content(article.url)
        if content:
            article.content = content
            db.commit()

    return new_count


def fetch_all_feeds(db: Session, concurrency: int = 3) -> dict:
    """Fetch all enabled feeds."""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    feeds = db.query(Feed).filter(Feed.enabled == True).all()
    total_new = 0
    total_fetched = 0
    errors = []

    def fetch_task(feed):
        try:
            count = fetch_single_feed(feed, db)
            return feed.id, count, None
        except Exception as e:
            return feed.id, 0, str(e)

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = {executor.submit(fetch_task, feed): feed for feed in feeds}

        for future in as_completed(futures):
            feed_id, count, error = future.result()
            total_fetched += 1
            if error:
                errors.append({"feed_id": feed_id, "error": error})
            else:
                total_new += count

    return {"feeds_fetched": total_fetched, "new_articles": total_new, "errors": errors}


def schedule_feeds(db: Session, scheduler):
    """Schedule all feeds with APScheduler."""
    feeds = db.query(Feed).filter(Feed.enabled == True).all()

    for feed in feeds:
        job_id = f"fetch_feed_{feed.id}"

        # Remove existing job if any
        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)

        # Add new job
        scheduler.add_job(
            fetch_single_feed,
            "interval",
            minutes=feed.fetch_interval,
            args=[feed, db],
            id=job_id,
            replace_existing=True,
        )

    return len(feeds)
