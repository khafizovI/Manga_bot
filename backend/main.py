import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from backend.db import init_db, close_db
from backend.routers import auth, manga, chapters, subscription, referral, profile, admin, manga_api, ratings, media


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    await init_db()
    print("[ok] Database initialized")
    yield
    # Shutdown
    await close_db()
    print("[ok] Database connection closed")


app = FastAPI(
    title="Manga Bot API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(manga.router)
app.include_router(manga_api.router)  # New API for mini web
app.include_router(chapters.router)
app.include_router(subscription.router)
app.include_router(referral.router)
app.include_router(profile.router)
app.include_router(admin.router)
app.include_router(ratings.router)  # User ratings for manga
app.include_router(media.router)  # Media proxy for cloud storage


@app.get("/")
async def root():
    return {
        "message": "Manga Bot API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", "9100"))
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
