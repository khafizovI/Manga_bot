from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from backend.db import get_session
from backend.models import User, ReferralEvent
from pydantic import BaseModel

router = APIRouter(prefix="/referral", tags=["referral"])


class ReferralProgress(BaseModel):
    total_referrals: int
    next_bonus_at: int
    referrals_until_bonus: int
    invite_link: str


@router.get("/progress", response_model=ReferralProgress)
async def get_referral_progress(
    tg_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Get user's referral progress
    """
    # Get user
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Count referrals
    count_result = await session.execute(
        select(func.count(ReferralEvent.id))
        .where(ReferralEvent.referrer_id == tg_id)
    )
    total_referrals = count_result.scalar() or 0
    
    # Calculate next bonus
    next_bonus_at = ((total_referrals // 5) + 1) * 5
    referrals_until_bonus = next_bonus_at - total_referrals
    
    # Generate invite link
    bot_username = "your_bot_username"  # Replace with actual bot username
    invite_link = f"https://t.me/{bot_username}?start=ref_{tg_id}"
    
    return ReferralProgress(
        total_referrals=total_referrals,
        next_bonus_at=next_bonus_at,
        referrals_until_bonus=referrals_until_bonus,
        invite_link=invite_link
    )
