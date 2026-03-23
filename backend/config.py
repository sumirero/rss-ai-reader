"""Configuration management for RSS AI Reader."""

import os
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # Database
    database_url: str = "sqlite:///./data/rss_reader.db"

    # Discord
    discord_webhook_url: str = ""
    discord_trigger_emoji: str = "📖"
    discord_bot_token: str = ""

    # MiniMax AI
    minimax_api_key: str = ""
    minimax_model: str = "abab6.5s-chat"

    # Fetching
    fetch_concurrency: int = 3
    fetch_timeout: int = 30
    max_retries: int = 3
    max_content_tokens: int = 2000

    # Scheduler
    scheduler_enabled: bool = True

    # App
    app_name: str = "RSS AI Reader"
    debug: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


def get_data_dir() -> Path:
    """Get data directory path."""
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    return data_dir


def get_db_path() -> str:
    """Get SQLite database path."""
    db_path = get_data_dir() / "rss_reader.db"
    return f"sqlite:///{db_path}"
