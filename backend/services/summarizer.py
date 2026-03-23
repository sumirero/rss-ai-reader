"""AI summarization service using MiniMax API."""

import httpx
import json
import logging
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session

from models import Article, Summary, SummaryLevel
from routers.settings import load_settings


logger = logging.getLogger(__name__)


MINIMAX_API_URL = "https://api.minimax.chat/v1/text/chatcompletion_pro"


def summarize_article(article: Article, db: Session) -> Optional[Summary]:
    """Generate AI summary for an article."""
    settings = load_settings()

    api_key = settings.get("minimax_api_key", "")
    model = settings.get("minimax_model", "abab6.5s-chat")
    max_tokens = settings.get("max_content_tokens", 2000)

    if not api_key:
        logger.error("MiniMax API key not configured")
        return None

    if not article.content:
        logger.error(f"Article {article.id} has no content")
        return None

    # Truncate content if too long
    content = article.content
    if len(content) > max_tokens * 4:  # Approximate chars per token
        content = content[: max_tokens * 4]

    # Build prompt
    prompt = f"""请阅读以下文章内容，然后：
1. 用 2-3 句话总结文章主旨
2. 列出 3-5 个关键要点

文章标题：{article.title}
文章内容：
{content}

请用中文回答，格式如下：
摘要：[2-3句话总结]
关键要点：
- [要点1]
- [要点2]
- [要点3]
（根据文章内容可能有4-5个要点）"""

    try:
        response = call_minimax_api(api_key, model, prompt)

        if response:
            summary_text, key_points, tokens = parse_summary_response(response)

            # Save summary
            summary = Summary(
                article_id=article.id,
                summary_text=summary_text,
                key_points=json.dumps(key_points, ensure_ascii=False),
                model=model,
                tokens_used=tokens,
            )
            db.add(summary)

            # Update article
            article.needs_summarize = False
            article.summary_level = SummaryLevel.DETAILED
            article.summarized_at = datetime.utcnow()
            db.commit()
            db.refresh(summary)

            # Send to Discord if configured
            send_summary_to_discord(article, summary, db)

            return summary

    except Exception as e:
        logger.error(f"Summarization failed for article {article.id}: {e}")
        db.rollback()

    return None


def call_minimax_api(api_key: str, model: str, prompt: str) -> Optional[dict]:
    """Call MiniMax chat API."""
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 1000,
    }

    try:
        response = httpx.post(
            MINIMAX_API_URL, headers=headers, json=payload, timeout=60
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        logger.error(f"MiniMax API error: {e.response.status_code} - {e.response.text}")
    except Exception as e:
        logger.error(f"MiniMax API request failed: {e}")

    return None


def parse_summary_response(response: dict) -> tuple:
    """Parse MiniMax API response."""
    try:
        choices = response.get("choices", [])
        if not choices:
            return "", [], 0

        content = choices[0].get("message", {}).get("content", "")
        usage = response.get("usage", {})
        tokens = usage.get("total_tokens", 0)

        # Parse structured response
        summary_text = ""
        key_points = []

        lines = content.split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("摘要：") or line.startswith("摘要:"):
                summary_text = line.split("：", 1)[-1].split(":", 1)[-1].strip()
            elif line.startswith("关键要点：") or line.startswith("关键要点:"):
                continue
            elif line.startswith("-"):
                point = line[1:].strip()
                if point:
                    key_points.append(point)

        # Fallback if parsing fails
        if not summary_text and content:
            summary_text = content.split("\n")[0][:200]

        return summary_text, key_points, tokens

    except Exception as e:
        logger.error(f"Failed to parse summary response: {e}")
        return "", [], 0


def send_summary_to_discord(article: Article, summary: Summary, db: Session):
    """Send summary card to Discord."""
    from routers.settings import load_settings
    import httpx

    settings = load_settings()
    webhook_url = settings.get("discord_webhook_url", "")

    if not webhook_url:
        return

    # Parse key points
    try:
        key_points = json.loads(summary.key_points) if summary.key_points else []
    except:
        key_points = []

    # Format published date
    published = ""
    if article.published_at:
        published = article.published_at.strftime("%Y-%m-%d %H:%M")

    # Build embed
    key_points_text = "\n".join([f"• {point}" for point in key_points[:5]])

    embed = {
        "title": f"📰 {article.title}",
        "url": article.url,
        "color": 7506394,  # Blue-ish
        "fields": [
            {
                "name": "📝 摘要",
                "value": summary.summary_text[:500] if summary.summary_text else "无",
                "inline": False,
            },
            {
                "name": "🔑 关键要点",
                "value": key_points_text if key_points_text else "无",
                "inline": False,
            },
        ],
        "footer": {
            "text": f"来源: {article.feed.title if article.feed else 'Unknown'} | {published}"
        },
    }

    payload = {"embeds": [embed]}

    try:
        response = httpx.post(webhook_url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info(f"Summary sent to Discord for article {article.id}")
    except Exception as e:
        logger.error(f"Failed to send summary to Discord: {e}")
