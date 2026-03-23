"""Settings API router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict
import json
from pathlib import Path

from database import get_db


router = APIRouter(prefix="/api/settings", tags=["settings"])


class SettingsUpdate(BaseModel):
    """Schema for updating settings."""

    discord_webhook_url: Optional[str] = None
    discord_trigger_emoji: Optional[str] = None
    minimax_api_key: Optional[str] = None
    minimax_model: Optional[str] = None
    fetch_concurrency: Optional[int] = None
    fetch_timeout: Optional[int] = None


class SettingsResponse(BaseModel):
    """Schema for settings response."""

    discord_webhook_url: str
    discord_trigger_emoji: str
    minimax_api_key: str
    minimax_model: str
    fetch_concurrency: int
    fetch_timeout: int


class StatsResponse(BaseModel):
    """Schema for stats response."""

    feed_count: int
    article_count: int
    summary_count: int
    articles_this_week: int


def get_settings_file() -> Path:
    """Get settings file path."""
    from config import get_data_dir

    return get_data_dir() / "settings.json"


def load_settings() -> Dict:
    """Load settings from file."""
    settings_file = get_settings_file()
    if settings_file.exists():
        return json.loads(settings_file.read_text())
    return {}


def save_settings(settings: Dict):
    """Save settings to file."""
    settings_file = get_settings_file()
    settings_file.write_text(json.dumps(settings, indent=2))


@router.get("", response_model=SettingsResponse)
def get_settings():
    """Get current settings."""
    settings = load_settings()
    return SettingsResponse(
        discord_webhook_url=settings.get("discord_webhook_url", ""),
        discord_trigger_emoji=settings.get("discord_trigger_emoji", "📖"),
        minimax_api_key=settings.get("minimax_api_key", ""),
        minimax_model=settings.get("minimax_model", "abab6.5s-chat"),
        fetch_concurrency=settings.get("fetch_concurrency", 3),
        fetch_timeout=settings.get("fetch_timeout", 30),
    )


@router.put("", response_model=SettingsResponse)
def update_settings(settings_data: SettingsUpdate):
    """Update settings."""
    settings = load_settings()

    update_data = settings_data.model_dump(exclude_unset=True)
    settings.update(update_data)

    save_settings(settings)

    return SettingsResponse(
        discord_webhook_url=settings.get("discord_webhook_url", ""),
        discord_trigger_emoji=settings.get("discord_trigger_emoji", "📖"),
        minimax_api_key=settings.get("minimax_api_key", ""),
        minimax_model=settings.get("minimax_model", "abab6.5s-chat"),
        fetch_concurrency=settings.get("fetch_concurrency", 3),
        fetch_timeout=settings.get("fetch_timeout", 30),
    )


@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)):
    """Get overall statistics."""
    from models import Feed, Article, Summary
    from datetime import datetime, timedelta

    feed_count = db.query(Feed).count()
    article_count = db.query(Article).count()
    summary_count = db.query(Summary).count()

    week_ago = datetime.utcnow() - timedelta(days=7)
    articles_this_week = (
        db.query(Article).filter(Article.created_at >= week_ago).count()
    )

    return StatsResponse(
        feed_count=feed_count,
        article_count=article_count,
        summary_count=summary_count,
        articles_this_week=articles_this_week,
    )


@router.post("/test-webhook")
def test_webhook(webhook_url: str):
    """Send a test message to Discord webhook."""
    import httpx
    from config import get_settings

    if not webhook_url:
        raise HTTPException(status_code=400, detail="Webhook URL is required")

    payload = {
        "content": None,
        "embeds": [
            {
                "title": "🧪 Test Message",
                "description": "This is a test message from RSS AI Reader. If you see this, your webhook is configured correctly!",
                "color": 5814783,  # Green
                "footer": {"text": "RSS AI Reader"},
            }
        ],
    }

    try:
        response = httpx.post(webhook_url, json=payload, timeout=10)
        if response.status_code == 204:
            return {"success": True, "message": "Test message sent successfully"}
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Webhook returned status {response.status_code}",
            )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Failed to send test message: {str(e)}"
        )


@router.get("/export")
def export_data(format: str = "json", db: Session = Depends(get_db)):
    """Export all data."""
    from models import Feed, Article, Summary
    from datetime import datetime

    if format == "json":
        feeds = db.query(Feed).all()
        articles = db.query(Article).all()
        summaries = db.query(Summary).all()

        data = {
            "exported_at": datetime.utcnow().isoformat(),
            "feeds": [
                {
                    "id": f.id,
                    "title": f.title,
                    "url": f.url,
                    "description": f.description,
                    "fetch_interval": f.fetch_interval,
                    "enabled": f.enabled,
                }
                for f in feeds
            ],
            "articles": [
                {
                    "id": a.id,
                    "feed_id": a.feed_id,
                    "title": a.title,
                    "url": a.url,
                    "author": a.author,
                    "published_at": a.published_at.isoformat()
                    if a.published_at
                    else None,
                    "summary_level": a.summary_level.value,
                    "needs_summarize": a.needs_summarize,
                }
                for a in articles
            ],
        }

        return data
    else:
        raise HTTPException(status_code=400, detail="Only JSON export is supported")
