"""SQLAlchemy data models for RSS AI Reader."""

from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
)
from sqlalchemy.orm import relationship
import enum

from database import Base


class SummaryLevel(str, enum.Enum):
    """Article summary level."""

    TITLE_ONLY = "title_only"
    BRIEF = "brief"
    DETAILED = "detailed"


class Feed(Base):
    """RSS feed subscription."""

    __tablename__ = "feeds"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    url = Column(String(2000), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    fetch_interval = Column(Integer, default=60)  # minutes
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    articles = relationship(
        "Article", back_populates="feed", cascade="all, delete-orphan"
    )


class Article(Base):
    """RSS article entry."""

    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    feed_id = Column(
        Integer, ForeignKey("feeds.id", ondelete="CASCADE"), nullable=False
    )
    title = Column(String(1000), nullable=False)
    url = Column(String(2000), nullable=False)
    author = Column(String(500), nullable=True)
    published_at = Column(DateTime, nullable=True)
    content = Column(Text, nullable=True)
    summary_level = Column(SQLEnum(SummaryLevel), default=SummaryLevel.TITLE_ONLY)
    needs_summarize = Column(Boolean, default=True)
    summarized_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    feed = relationship("Feed", back_populates="articles")
    summary = relationship(
        "Summary", back_populates="article", uselist=False, cascade="all, delete-orphan"
    )
    discord_card = relationship(
        "DiscordCard",
        back_populates="article",
        uselist=False,
        cascade="all, delete-orphan",
    )


class Summary(Base):
    """AI-generated article summary."""

    __tablename__ = "summaries"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(
        Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False
    )
    summary_text = Column(Text, nullable=False)
    key_points = Column(Text, nullable=True)  # JSON string
    model = Column(String(100), nullable=False)
    tokens_used = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    article = relationship("Article", back_populates="summary")


class DiscordCard(Base):
    """Discord message record."""

    __tablename__ = "discord_cards"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(
        Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False
    )
    message_id = Column(String(100), nullable=False)
    reaction_triggered = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    article = relationship("Article", back_populates="discord_card")
