"""Articles API router."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List
from datetime import datetime, timedelta
from pydantic import BaseModel

from database import get_db
from models import Article, Feed, Summary, SummaryLevel


router = APIRouter(prefix="/api/articles", tags=["articles"])


class ArticleResponse(BaseModel):
    """Schema for article response."""

    id: int
    feed_id: int
    feed_title: Optional[str] = None
    title: str
    url: str
    author: Optional[str]
    published_at: Optional[datetime]
    summary_level: str
    needs_summarize: bool
    has_summary: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ArticleDetailResponse(BaseModel):
    """Schema for article detail response."""

    id: int
    feed_id: int
    feed_title: str
    title: str
    url: str
    author: Optional[str]
    published_at: Optional[datetime]
    content: Optional[str]
    summary_level: str
    needs_summarize: bool
    summarized_at: Optional[datetime]
    created_at: datetime
    summary: Optional[dict] = None

    class Config:
        from_attributes = True


@router.get("", response_model=List[ArticleResponse])
def list_articles(
    feed_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),  # "unread" | "summarized" | "unsummarized"
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List articles with filtering and pagination."""
    query = db.query(Article)

    if feed_id:
        query = query.filter(Article.feed_id == feed_id)

    if status == "unsummarized":
        query = query.filter(Article.needs_summarize == True)
    elif status == "summarized":
        query = query.filter(Article.needs_summarize == False)

    if search:
        query = query.filter(Article.title.contains(search))

    articles = (
        query.order_by(desc(Article.created_at))
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    result = []
    for article in articles:
        feed = db.query(Feed).filter(Feed.id == article.feed_id).first()
        result.append(
            ArticleResponse(
                id=article.id,
                feed_id=article.feed_id,
                feed_title=feed.title if feed else None,
                title=article.title,
                url=article.url,
                author=article.author,
                published_at=article.published_at,
                summary_level=article.summary_level.value,
                needs_summarize=article.needs_summarize,
                has_summary=article.summary is not None,
                created_at=article.created_at,
            )
        )

    return result


@router.get("/recent")
def recent_articles(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    """Get recent articles."""
    articles = db.query(Article).order_by(desc(Article.created_at)).limit(limit).all()

    result = []
    for article in articles:
        feed = db.query(Feed).filter(Feed.id == article.feed_id).first()
        result.append(
            ArticleResponse(
                id=article.id,
                feed_id=article.feed_id,
                feed_title=feed.title if feed else None,
                title=article.title,
                url=article.url,
                author=article.author,
                published_at=article.published_at,
                summary_level=article.summary_level.value,
                needs_summarize=article.needs_summarize,
                has_summary=article.summary is not None,
                created_at=article.created_at,
            )
        )

    return result


@router.get("/{article_id}", response_model=ArticleDetailResponse)
def get_article(article_id: int, db: Session = Depends(get_db)):
    """Get article details with summary."""
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    feed = db.query(Feed).filter(Feed.id == article.feed_id).first()

    summary_data = None
    if article.summary:
        summary_data = {
            "id": article.summary.id,
            "summary_text": article.summary.summary_text,
            "key_points": article.summary.key_points,
            "model": article.summary.model,
            "tokens_used": article.summary.tokens_used,
            "created_at": article.summary.created_at,
        }

    return ArticleDetailResponse(
        id=article.id,
        feed_id=article.feed_id,
        feed_title=feed.title if feed else None,
        title=article.title,
        url=article.url,
        author=article.author,
        published_at=article.published_at,
        content=article.content[:2000]
        if article.content
        else None,  # Truncate for display
        summary_level=article.summary_level.value,
        needs_summarize=article.needs_summarize,
        summarized_at=article.summarized_at,
        created_at=article.created_at,
        summary=summary_data,
    )


@router.get("/{article_id}/content")
def get_article_content(article_id: int, db: Session = Depends(get_db)):
    """Get full article content."""
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    return {"content": article.content or ""}


@router.post("/{article_id}/summarize")
def summarize_article(article_id: int, db: Session = Depends(get_db)):
    """Manually trigger article summarization."""
    from services.summarizer import summarize_article as do_summarize

    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    if not article.content:
        raise HTTPException(
            status_code=400, detail="Article has no content to summarize"
        )

    result = do_summarize(article, db)

    if result:
        return {"message": "Summarization completed", "summary_id": result.id}
    else:
        raise HTTPException(status_code=500, detail="Summarization failed")
