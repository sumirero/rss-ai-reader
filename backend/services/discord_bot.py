"""Discord bot for reaction-based summarization."""

import logging
import json
import re
from typing import Optional

import discord
from discord import Reaction, Message
from sqlalchemy.orm import Session

from models import Article, DiscordCard, Summary
from routers.settings import load_settings


logger = logging.getLogger(__name__)


class DiscordReactionBot(discord.Client):
    """Discord bot that listens for reactions to trigger summarization."""

    def __init__(self, db_session_factory, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.db_session_factory = db_session_factory
        self.trigger_emoji = "📖"

    async def on_ready(self):
        """Bot is ready."""
        settings = load_settings()
        self.trigger_emoji = settings.get("discord_trigger_emoji", "📖")
        logger.info(f"Discord bot logged in as {self.user}")
        logger.info(f"Watching for {self.trigger_emoji} reactions")

    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        """Handle reaction add event."""
        if payload.emoji.name != self.trigger_emoji:
            return

        # Ignore bot reactions
        if payload.member.bot:
            return

        # Get message
        channel = self.get_channel(payload.channel_id)
        if not channel:
            return

        try:
            message = await channel.fetch_message(payload.message_id)
        except discord.NotFound:
            return

        # Find associated article
        db = self.db_session_factory()
        try:
            card = (
                db.query(DiscordCard)
                .filter(DiscordCard.message_id == str(message.id))
                .first()
            )

            if card and not card.reaction_triggered:
                await self.trigger_summarization(card, message, db)
        finally:
            db.close()

    async def trigger_summarization(
        self, card: DiscordCard, message: Message, db: Session
    ):
        """Trigger summarization and update Discord message."""
        from services.summarizer import summarize_article

        article = db.query(Article).filter(Article.id == card.article_id).first()
        if not article:
            logger.error(f"Article {card.article_id} not found")
            return

        # Check if already summarized
        if article.summary:
            await self.update_message_with_summary(message, article, db)
            card.reaction_triggered = True
            db.commit()
            return

        # Run summarization
        summary = summarize_article(article, db)

        if summary:
            await self.update_message_with_summary(message, article, db)
            card.reaction_triggered = True
            db.commit()
        else:
            await message.reply("❌ Summarization failed. Please check the logs.")

    async def update_message_with_summary(
        self, message: Message, article: Article, db: Session
    ):
        """Update Discord message with summary."""
        settings = load_settings()

        summary = article.summary
        if not summary:
            return

        try:
            key_points = json.loads(summary.key_points) if summary.key_points else []
        except:
            key_points = []

        key_points_text = "\n".join([f"• {point}" for point in key_points[:5]])

        embed = message.embeds[0] if message.embeds else discord.Embed()
        embed.clear_fields()
        embed.add_field(
            name="📝 摘要",
            value=summary.summary_text[:500] if summary.summary_text else "无",
            inline=False,
        )
        embed.add_field(
            name="🔑 关键要点",
            value=key_points_text if key_points_text else "无",
            inline=False,
        )
        embed.color = 7506394

        await message.edit(embed=embed)
        await message.reply("✅ 已生成 AI 总结！")


def run_bot():
    """Run the Discord bot."""
    from database import SessionLocal
    from config import get_settings

    settings = get_settings()

    if not settings.discord_bot_token:
        logger.error("Discord bot token not configured")
        return

    intents = discord.Intents.default()
    intents.reactions = True

    bot = DiscordReactionBot(SessionLocal, intents=intents)

    try:
        bot.run(settings.discord_bot_token)
    except discord.LoginFailure:
        logger.error("Invalid Discord bot token")


def send_to_discord(article: Article, db: Session) -> Optional[str]:
    """Send article card to Discord webhook."""
    from routers.settings import load_settings
    import httpx

    settings = load_settings()
    webhook_url = settings.get("discord_webhook_url", "")

    if not webhook_url:
        return None

    published = ""
    if article.published_at:
        published = article.published_at.strftime("%Y-%m-%d %H:%M")

    embed = {
        "title": f"📰 {article.title}",
        "url": article.url,
        "color": 5814783,  # Green
        "fields": [
            {
                "name": "🌐 来源",
                "value": article.feed.title if article.feed else "Unknown",
                "inline": True,
            },
            {"name": "⏰ 时间", "value": published, "inline": True},
        ],
        "footer": {
            "text": f"React {settings.get('discord_trigger_emoji', '📖')} to get AI summary"
        },
    }

    payload = {"content": None, "embeds": [embed]}

    try:
        response = httpx.post(webhook_url, json=payload, timeout=10)
        response.raise_for_status()

        # Discord returns 204 No Content on success
        if response.status_code == 204:
            # Create card record
            card = DiscordCard(
                article_id=article.id,
                message_id="webhook",  # Webhooks don't return message ID easily
                reaction_triggered=False,
            )
            db.add(card)
            db.commit()
            return "sent"

    except Exception as e:
        logger.error(f"Failed to send to Discord: {e}")

    return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_bot()
