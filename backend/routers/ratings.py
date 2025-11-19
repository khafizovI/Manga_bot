"""
Manga Rating API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field
from backend.db import get_session
from backend.models import MangaRating, Manga, User

router = APIRouter(prefix="/api/ratings", tags=["ratings"])


class RatingRequest(BaseModel):
    user_id: int
    manga_id: int
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5 stars")


class RatingResponse(BaseModel):
    success: bool
    message: str
    average_rating: float
    rating_count: int


class MangaRatingsResponse(BaseModel):
    manga_id: int
    average_rating: float
    rating_count: int
    user_rating: int | None  # User's own rating if exists


@router.post("/rate", response_model=RatingResponse)
async def rate_manga(
    rating_data: RatingRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Rate a manga (1-5 stars)
    Creates new rating or updates existing one
    """
    # Validate user exists
    user_result = await session.execute(
        select(User).where(User.tg_id == rating_data.user_id)
    )
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Validate manga exists
    manga_result = await session.execute(
        select(Manga).where(Manga.id == rating_data.manga_id)
    )
    manga = manga_result.scalar_one_or_none()
    if not manga:
        raise HTTPException(status_code=404, detail="Manga not found")
    
    # Check if user already rated this manga
    existing_rating_result = await session.execute(
        select(MangaRating).where(
            MangaRating.user_id == rating_data.user_id,
            MangaRating.manga_id == rating_data.manga_id
        )
    )
    existing_rating = existing_rating_result.scalar_one_or_none()
    
    if existing_rating:
        # Update existing rating
        existing_rating.rating = rating_data.rating
        message = "Rating updated successfully"
    else:
        # Create new rating
        new_rating = MangaRating(
            user_id=rating_data.user_id,
            manga_id=rating_data.manga_id,
            rating=rating_data.rating
        )
        session.add(new_rating)
        message = "Rating added successfully"
    
    # Recalculate average rating for manga
    ratings_result = await session.execute(
        select(
            func.avg(MangaRating.rating).label('avg_rating'),
            func.count(MangaRating.id).label('count')
        ).where(MangaRating.manga_id == rating_data.manga_id)
    )
    rating_stats = ratings_result.one()
    
    # Update manga rating
    manga.rating = float(rating_stats.avg_rating) if rating_stats.avg_rating else 0.0
    manga.rating_count = rating_stats.count
    
    await session.commit()
    
    return RatingResponse(
        success=True,
        message=message,
        average_rating=round(manga.rating, 1),
        rating_count=manga.rating_count
    )


@router.get("/manga/{manga_id}", response_model=MangaRatingsResponse)
async def get_manga_ratings(
    manga_id: int,
    user_id: int = None,
    session: AsyncSession = Depends(get_session)
):
    """
    Get ratings for a specific manga
    Optionally include user's own rating
    """
    # Get manga
    manga_result = await session.execute(
        select(Manga).where(Manga.id == manga_id)
    )
    manga = manga_result.scalar_one_or_none()
    if not manga:
        raise HTTPException(status_code=404, detail="Manga not found")
    
    # Get user's rating if user_id provided
    user_rating = None
    if user_id:
        user_rating_result = await session.execute(
            select(MangaRating.rating).where(
                MangaRating.user_id == user_id,
                MangaRating.manga_id == manga_id
            )
        )
        user_rating_row = user_rating_result.scalar_one_or_none()
        user_rating = user_rating_row if user_rating_row else None
    
    return MangaRatingsResponse(
        manga_id=manga.id,
        average_rating=round(manga.rating or 0.0, 1),
        rating_count=manga.rating_count or 0,
        user_rating=user_rating
    )
