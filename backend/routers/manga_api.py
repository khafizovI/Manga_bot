"""
Manga API endpoints for mini web app
"""
from fastapi import APIRouter, HTTPException, Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import os
import config

from backend.db import get_session
from backend.models import Manga, Chapter, User

router = APIRouter(prefix="/api/manga", tags=["manga"])

# Free chapters configuration
FREE_CHAPTERS = int(os.getenv("FREE_CHAPTERS", "3"))
MEDIA_BASE_URL = config.MEDIA_BASE_URL.rstrip("/")


def _normalize_media_url(url: Optional[str]) -> Optional[str]:
    """
    Rewrites old media URLs to the current backend media proxy.
    If the URL already points to the active media base, it is returned unchanged.
    """
    if not url:
        return url

    if url.startswith(MEDIA_BASE_URL):
        return url

    # If the URL contains /media/, keep the path and re-attach to the active base
    if "/media/" in url:
        path = url.split("/media/", 1)[1]
        return f"{MEDIA_BASE_URL}/{path}"

    # If it's a relative key/path, attach it to the media base
    if not url.startswith("http"):
        clean = url.lstrip("/")
        return f"{MEDIA_BASE_URL}/{clean}"

    # Unknown format, return as-is
    return url


class ChapterResponse(BaseModel):
    id: int
    number: int
    pages_count: int
    created_at: datetime
    is_free: bool  # True if chapter is free (1-3), False if requires subscription
    is_locked: bool  # True if user cannot access (chapter 4+ without subscription)
    
    class Config:
        from_attributes = True


class MangaListResponse(BaseModel):
    id: int
    title: str
    cover_url: str
    description: str
    genre: Optional[List[str]] = None  # Will be split from comma-separated string
    year: Optional[int] = None
    status: Optional[str] = "Ongoing"
    rating: Optional[float] = 4.5
    chapters_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class MangaDetailResponse(BaseModel):
    id: int
    title: str
    cover_url: str
    description: str
    genre: Optional[List[str]] = None
    year: Optional[int] = None
    status: Optional[str] = "Ongoing"
    rating: Optional[float] = 4.5
    created_at: datetime
    chapters: List[ChapterResponse]
    
    class Config:
        from_attributes = True


class ChapterDetailResponse(BaseModel):
    id: int
    manga_id: int
    number: int
    pages: List[str]  # List of image URLs
    is_free: bool
    is_locked: bool
    
    class Config:
        from_attributes = True


async def check_user_subscription(tg_id: Optional[int], session: AsyncSession) -> bool:
    """Check if user has active subscription"""
    if not tg_id:
        return False
    
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    user = result.scalar_one_or_none()
    
    if not user or not user.subscription_until:
        return False
    
    return user.subscription_until > datetime.utcnow()


@router.get("/list", response_model=List[MangaListResponse])
async def get_manga_list(session: AsyncSession = Depends(get_session)):
    """Get list of all manga"""
    result = await session.execute(
        select(Manga).order_by(Manga.created_at.desc())
    )
    manga_list = result.scalars().all()
    
    response = []
    for manga in manga_list:
        # Count chapters
        chapters_result = await session.execute(
            select(Chapter).where(Chapter.manga_id == manga.id)
        )
        chapters_count = len(list(chapters_result.scalars().all()))
        
        # Parse genre from comma-separated string
        genre_list = manga.genre.split(",") if manga.genre else []
        
        response.append(MangaListResponse(
            id=manga.id,
            title=manga.title,
            cover_url=_normalize_media_url(manga.cover_url),
            description=manga.description,
            genre=genre_list,
            year=manga.year,
            status=manga.status or "Ongoing",
            rating=manga.rating or 4.5,
            chapters_count=chapters_count,
            created_at=manga.created_at
        ))
    
    return response


@router.get("/{manga_id}", response_model=MangaDetailResponse)
async def get_manga_detail(
    manga_id: int, 
    session: AsyncSession = Depends(get_session),
    x_telegram_user_id: Optional[int] = Header(None)
):
    """Get manga details with chapters"""
    # Get manga
    result = await session.execute(
        select(Manga).where(Manga.id == manga_id)
    )
    manga = result.scalar_one_or_none()
    
    if not manga:
        raise HTTPException(status_code=404, detail="Manga not found")
    
    # Check user subscription
    has_subscription = await check_user_subscription(x_telegram_user_id, session)
    
    # Get chapters
    chapters_result = await session.execute(
        select(Chapter)
        .where(Chapter.manga_id == manga_id)
        .order_by(Chapter.number)
    )
    chapters = chapters_result.scalars().all()
    
    chapters_response = [
        ChapterResponse(
            id=ch.id,
            number=ch.number,
            pages_count=len(ch.pages_manifest.get("pages", [])),
            created_at=ch.created_at,
            is_free=ch.number <= FREE_CHAPTERS,
            is_locked=(ch.number > FREE_CHAPTERS and not has_subscription)
        )
        for ch in chapters
    ]
    
    # Parse genre from comma-separated string
    genre_list = manga.genre.split(",") if manga.genre else []
    
    return MangaDetailResponse(
        id=manga.id,
        title=manga.title,
        cover_url=_normalize_media_url(manga.cover_url),
        description=manga.description,
        genre=genre_list,
        year=manga.year,
        status=manga.status or "Ongoing",
        rating=manga.rating or 4.5,
        created_at=manga.created_at,
        chapters=chapters_response
    )


@router.get("/{manga_id}/chapter/{chapter_number}", response_model=ChapterDetailResponse)
async def get_chapter_pages(
    manga_id: int, 
    chapter_number: int, 
    session: AsyncSession = Depends(get_session),
    x_telegram_user_id: Optional[int] = Header(None)
):
    """
    Get chapter pages with subscription check
    
    - Chapters 1-3: Full access for everyone (free)
    - Chapters 4+: Requires monthly pass subscription
    """
    result = await session.execute(
        select(Chapter)
        .where(Chapter.manga_id == manga_id, Chapter.number == chapter_number)
    )
    chapter = result.scalar_one_or_none()
    
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    # Check user subscription
    has_subscription = await check_user_subscription(x_telegram_user_id, session)
    
    # Determine access
    is_free = chapter.number <= FREE_CHAPTERS
    is_locked = chapter.number > FREE_CHAPTERS and not has_subscription
    
    # Return pages based on access
    if is_free or has_subscription:
        pages = [
            _normalize_media_url(url)
            for url in chapter.pages_manifest.get("pages", [])
        ]
    else:
        # Locked chapter - return empty pages
        pages = []
    
    return ChapterDetailResponse(
        id=chapter.id,
        manga_id=chapter.manga_id,
        number=chapter.number,
        pages=pages,
        is_free=is_free,
        is_locked=is_locked
    )
