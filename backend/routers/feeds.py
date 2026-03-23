"""Feeds API router."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime
import xml.etree.ElementTree as ET

from database import get_db
from models import Feed, Article


router = APIRouter(prefix="/api/feeds", tags=["feeds"])


class FeedCreate(BaseModel):
    """Schema for creating a feed."""

    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    fetch_interval: int = 60


class FeedUpdate(BaseModel):
    """Schema for updating a feed."""

    title: Optional[str] = None
    description: Optional[str] = None
    fetch_interval: Optional[int] = None
    enabled: Optional[bool] = None


class FeedResponse(BaseModel):
    """Schema for feed response."""

    id: int
    title: str
    url: str
    description: Optional[str]
    fetch_interval: int
    enabled: bool
    created_at: datetime
    updated_at: datetime
    article_count: Optional[int] = 0

    class Config:
        from_attributes = True


class FeedPreview(BaseModel):
    """Schema for feed preview."""

    title: str
    url: str
    description: Optional[str]
    recent_articles: List[dict]


@router.get("", response_model=List[FeedResponse])
def list_feeds(db: Session = Depends(get_db)):
    """List all feeds with article counts."""
    feeds = db.query(Feed).all()
    result = []
    for feed in feeds:
        feed_dict = {
            "id": feed.id,
            "title": feed.title,
            "url": feed.url,
            "description": feed.description,
            "fetch_interval": feed.fetch_interval,
            "enabled": feed.enabled,
            "created_at": feed.created_at,
            "updated_at": feed.updated_at,
            "article_count": len(feed.articles),
        }
        result.append(FeedResponse(**feed_dict))
    return result


@router.post("", response_model=FeedResponse)
def create_feed(feed_data: FeedCreate, db: Session = Depends(get_db)):
    """Create a new feed."""
    # Check if feed already exists
    existing = db.query(Feed).filter(Feed.url == feed_data.url).first()
    if existing:
        raise HTTPException(status_code=400, detail="Feed already exists")

    feed = Feed(
        url=feed_data.url,
        title=feed_data.title or feed_data.url,
        description=feed_data.description,
        fetch_interval=feed_data.fetch_interval,
    )
    db.add(feed)
    db.commit()
    db.refresh(feed)

    return FeedResponse(
        id=feed.id,
        title=feed.title,
        url=feed.url,
        description=feed.description,
        fetch_interval=feed.fetch_interval,
        enabled=feed.enabled,
        created_at=feed.created_at,
        updated_at=feed.updated_at,
        article_count=0,
    )


@router.get("/{feed_id}", response_model=FeedResponse)
def get_feed(feed_id: int, db: Session = Depends(get_db)):
    """Get a single feed by ID."""
    feed = db.query(Feed).filter(Feed.id == feed_id).first()
    if not feed:
        raise HTTPException(status_code=404, detail="Feed not found")

    return FeedResponse(
        id=feed.id,
        title=feed.title,
        url=feed.url,
        description=feed.description,
        fetch_interval=feed.fetch_interval,
        enabled=feed.enabled,
        created_at=feed.created_at,
        updated_at=feed.updated_at,
        article_count=len(feed.articles),
    )


@router.put("/{feed_id}", response_model=FeedResponse)
def update_feed(feed_id: int, feed_data: FeedUpdate, db: Session = Depends(get_db)):
    """Update a feed."""
    feed = db.query(Feed).filter(Feed.id == feed_id).first()
    if not feed:
        raise HTTPException(status_code=404, detail="Feed not found")

    update_data = feed_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(feed, key, value)

    db.commit()
    db.refresh(feed)

    return FeedResponse(
        id=feed.id,
        title=feed.title,
        url=feed.url,
        description=feed.description,
        fetch_interval=feed.fetch_interval,
        enabled=feed.enabled,
        created_at=feed.created_at,
        updated_at=feed.updated_at,
        article_count=len(feed.articles),
    )


@router.delete("/{feed_id}")
def delete_feed(feed_id: int, db: Session = Depends(get_db)):
    """Delete a feed and all its articles."""
    feed = db.query(Feed).filter(Feed.id == feed_id).first()
    if not feed:
        raise HTTPException(status_code=404, detail="Feed not found")

    db.delete(feed)
    db.commit()
    return {"message": "Feed deleted successfully"}


@router.post("/{feed_id}/fetch")
def fetch_feed(feed_id: int, db: Session = Depends(get_db)):
    """Manually trigger a feed fetch."""
    from services.fetcher import fetch_single_feed

    feed = db.query(Feed).filter(Feed.id == feed_id).first()
    if not feed:
        raise HTTPException(status_code=404, detail="Feed not found")

    result = fetch_single_feed(feed, db)
    return {"message": "Fetch completed", "new_articles": result}


@router.post("/preview")
def preview_feed(url: str, db: Session = Depends(get_db)):
    """Preview a feed URL without saving."""
    import feedparser

    try:
        parsed = feedparser.parse(url)
        if not parsed.feed:
            raise HTTPException(status_code=400, detail="Invalid RSS feed URL")

        recent = []
        for entry in parsed.entries[:3]:
            recent.append(
                {
                    "title": entry.get("title", "Untitled"),
                    "url": entry.get("link", ""),
                    "published": str(entry.get("published", "")),
                }
            )

        return FeedPreview(
            title=parsed.feed.get("title", "Unknown"),
            url=url,
            description=parsed.feed.get("description", ""),
            recent_articles=recent,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse feed: {str(e)}")


@router.post("/import-opml")
async def import_opml(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Import feeds from an OPML file."""
    if not file.filename.endswith(".opml"):
        raise HTTPException(status_code=400, detail="Only OPML files are supported")

    content = await file.read()

    try:
        root = ET.fromstring(content)
        # Handle namespace
        ns = {"opml": "http://outline.ws/rss/1.0"}

        imported = []
        skipped = 0

        for outline in root.findall(".//outline[@xmlUrl]"):
            url = outline.get("xmlUrl")
            title = outline.get("title", outline.get("text", url))

            # Check if already exists
            existing = db.query(Feed).filter(Feed.url == url).first()
            if existing:
                skipped += 1
                continue

            feed = Feed(url=url, title=title)
            db.add(feed)
            imported.append(title)

        db.commit()

        return {
            "message": f"Imported {len(imported)} feeds",
            "imported": imported,
            "skipped": skipped,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse OPML: {str(e)}")
