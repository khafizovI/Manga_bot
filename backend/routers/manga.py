from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.db import get_session
from backend.models import Manga, Chapter
from pydantic import BaseModel

router = APIRouter(prefix="/manga", tags=["manga"])


class MangaListItem(BaseModel):
    id: int
    title: str
    cover_url: str
    description: str

    class Config:
        from_attributes = True


class ChapterListItem(BaseModel):
    id: int
    number: int
    manga_id: int

    class Config:
        from_attributes = True


class MangaDetail(BaseModel):
    id: int
    title: str
    cover_url: str
    description: str
    chapters: list[ChapterListItem]

    class Config:
        from_attributes = True


@router.get("/list", response_model=list[MangaListItem])
async def get_manga_list(
    session: AsyncSession = Depends(get_session),
    search: str | None = None,
    limit: int = 50,
    offset: int = 0
):
    """
    Get manga catalog with optional search
    """
    query = select(Manga)
    
    if search:
        query = query.where(Manga.title.ilike(f"%{search}%"))
    
    query = query.limit(limit).offset(offset).order_by(Manga.created_at.desc())
    
    result = await session.execute(query)
    manga_list = result.scalars().all()
    
    return [MangaListItem.model_validate(m) for m in manga_list]


@router.get("/{manga_id}", response_model=MangaDetail)
async def get_manga_detail(
    manga_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Get manga details with chapters list
    """
    result = await session.execute(
        select(Manga).where(Manga.id == manga_id)
    )
    manga = result.scalar_one_or_none()
    
    if not manga:
        raise HTTPException(status_code=404, detail="Manga not found")
    
    # Get chapters
    chapters_result = await session.execute(
        select(Chapter)
        .where(Chapter.manga_id == manga_id)
        .order_by(Chapter.number.desc())
    )
    chapters = chapters_result.scalars().all()
    
    return MangaDetail(
        id=manga.id,
        title=manga.title,
        cover_url=manga.cover_url,
        description=manga.description,
        chapters=[ChapterListItem.model_validate(c) for c in chapters]
    )


@router.get("/{manga_id}/chapters", response_model=list[ChapterListItem])
async def get_manga_chapters(
    manga_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Get chapters list for a manga
    """
    result = await session.execute(
        select(Chapter)
        .where(Chapter.manga_id == manga_id)
        .order_by(Chapter.number.desc())
    )
    chapters = result.scalars().all()
    
    return [ChapterListItem.model_validate(c) for c in chapters]
