"""FastAPI main entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from database import init_db, SessionLocal
from config import get_settings
from routers import feeds, articles, summarize, settings
from services.fetcher import schedule_feeds


# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Scheduler instance
scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("Starting RSS AI Reader...")

    # Initialize database
    init_db()
    logger.info("Database initialized")

    # Schedule feeds
    db = SessionLocal()
    try:
        if get_settings().scheduler_enabled:
            count = schedule_feeds(db, scheduler)
            logger.info(f"Scheduled {count} feeds")

            # Start scheduler
            scheduler.start()
            logger.info("Scheduler started")
    finally:
        db.close()

    yield

    # Shutdown
    logger.info("Shutting down RSS AI Reader...")
    scheduler.shutdown()


# Create FastAPI app
app = FastAPI(
    title="RSS AI Reader",
    description="Local RSS reader with AI summarization",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(feeds.router)
app.include_router(articles.router)
app.include_router(summarize.router)
app.include_router(settings.router)


# Root endpoint
@app.get("/")
async def root():
    """Serve the frontend."""
    from fastapi.responses import FileResponse
    import os

    # Check for built frontend
    index_path = os.path.join(
        os.path.dirname(__file__), "..", "frontend", "dist", "index.html"
    )

    if os.path.exists(index_path):
        return FileResponse(index_path)

    return {"message": "RSS AI Reader API", "docs": "/docs"}


# Health check
@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


# Manual fetch trigger
@app.post("/api/fetch-all")
async def fetch_all():
    """Manually trigger fetch for all feeds."""
    from services.fetcher import fetch_all_feeds

    db = SessionLocal()
    try:
        result = fetch_all_feeds(db, concurrency=get_settings().fetch_concurrency)
        return result
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
