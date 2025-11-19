from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.db import get_session
from backend.models import Chapter, User
from pydantic import BaseModel
from datetime import datetime
import os

router = APIRouter(prefix="/chapter", tags=["chapters"])

# Free chapters configuration
FREE_CHAPTERS = int(os.getenv("FREE_CHAPTERS", "3"))


class ChapterPages(BaseModel):
    chapter_id: int
    number: int
    pages: list[str]
    paywall_flag: bool
    total_pages: int
    available_pages: int


async def get_user_from_tg_id(tg_id: int, session: AsyncSession) -> User | None:
    """Get user by Telegram ID"""
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    return result.scalar_one_or_none()


@router.get("/{chapter_id}/pages", response_model=ChapterPages)
async def get_chapter_pages(
    chapter_id: int,
    session: AsyncSession = Depends(get_session),
    x_telegram_user_id: int | None = Header(None),
    limit: float | None = None
):
    """
    Get chapter pages with subscription check
    
    - Chapters 1-3: Full access for everyone (free)
    - Chapters 4+: Requires monthly pass subscription
    - If user has subscription: Full access to all chapters
    """
    # Get chapter
    result = await session.execute(
        select(Chapter).where(Chapter.id == chapter_id)
    )
    chapter = result.scalar_one_or_none()
    
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    pages = chapter.pages_manifest.get("pages", [])
    total_pages = len(pages)
    
    # Check user subscription
    has_subscription = False
    if x_telegram_user_id:
        user = await get_user_from_tg_id(x_telegram_user_id, session)
        if user and user.subscription_until:
            has_subscription = user.subscription_until > datetime.utcnow()
    
    # Determine access based on chapter number and subscription
    if chapter.number <= FREE_CHAPTERS:
        # Chapters 1-3 are free for everyone
        available_pages = pages
        paywall_flag = False
    elif has_subscription:
        # User has subscription - full access
        available_pages = pages
        paywall_flag = False
    else:
        # Chapter 4+ without subscription - show paywall
        # Return empty pages to indicate subscription required
        available_pages = []
        paywall_flag = True
    
    return ChapterPages(
        chapter_id=chapter.id,
        number=chapter.number,
        pages=available_pages,
        paywall_flag=paywall_flag,
        total_pages=total_pages,
        available_pages=len(available_pages)
    )
