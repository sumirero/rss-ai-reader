"""Summarize API router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import Article, Summary


router = APIRouter(prefix="/api/summarize", tags=["summarize"])


class SummarizeRequest(BaseModel):
    """Request to summarize an article."""

    article_id: int


class SummarizeResponse(BaseModel):
    """Response after summarization."""

    success: bool
    summary_id: int
    summary_text: str
    key_points: list
    tokens_used: int


@router.post("")
def summarize(request: SummarizeRequest, db: Session = Depends(get_db)):
    """Summarize an article by ID."""
    from services.summarizer import summarize_article as do_summarize

    article = db.query(Article).filter(Article.id == request.article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    if not article.content:
        raise HTTPException(
            status_code=400, detail="Article has no content to summarize"
        )

    # Check if already summarized
    if article.summary:
        return SummarizeResponse(
            success=True,
            summary_id=article.summary.id,
            summary_text=article.summary.summary_text,
            key_points=article.summary.key_points,
            tokens_used=article.summary.tokens_used,
        )

    result = do_summarize(article, db)

    if result:
        return SummarizeResponse(
            success=True,
            summary_id=result.id,
            summary_text=result.summary_text,
            key_points=result.key_points,
            tokens_used=result.tokens_used,
        )
    else:
        raise HTTPException(status_code=500, detail="Summarization failed")


@router.get("/{article_id}")
def get_summary(article_id: int, db: Session = Depends(get_db)):
    """Get existing summary for an article."""
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    if not article.summary:
        return {"exists": False, "summary": None}

    return {
        "exists": True,
        "summary": {
            "id": article.summary.id,
            "summary_text": article.summary.summary_text,
            "key_points": article.summary.key_points,
            "model": article.summary.model,
            "tokens_used": article.summary.tokens_used,
            "created_at": article.summary.created_at,
        },
    }
