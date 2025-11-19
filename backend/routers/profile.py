from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.db import get_session
from backend.models import User, Payment
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/profile", tags=["profile"])


class PaymentHistory(BaseModel):
    id: int
    amount: int
    type: str
    date: str

    class Config:
        from_attributes = True


class ProfileResponse(BaseModel):
    tg_id: int
    username: str | None
    subscription_until: str | None
    subscription_started_at: str | None
    has_subscription: bool
    payments: list[PaymentHistory]


@router.get("/api/profile/{tg_id}", response_model=ProfileResponse)
async def get_profile(
    tg_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Get user profile with subscription status and payment history
    """
    # Get user
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get payments
    payments_result = await session.execute(
        select(Payment)
        .where(Payment.user_id == tg_id)
        .order_by(Payment.date.desc())
        .limit(20)
    )
    payments = payments_result.scalars().all()
    
    # Check subscription
    has_subscription = user.subscription_until and user.subscription_until > datetime.utcnow()
    
    return ProfileResponse(
        tg_id=user.tg_id,
        username=user.username,
        subscription_until=user.subscription_until.isoformat() if user.subscription_until else None,
        subscription_started_at=user.subscription_started_at.isoformat() if user.subscription_started_at else None,
        has_subscription=has_subscription,
        payments=[
            PaymentHistory(
                id=p.id,
                amount=p.amount,
                type=p.type.value,
                date=p.date.isoformat()
            ) for p in payments
        ]
    )
