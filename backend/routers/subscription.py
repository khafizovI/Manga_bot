from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.db import get_session
from backend.models import User, Payment, PaymentType, ReferralEvent
from pydantic import BaseModel
from datetime import datetime, timedelta

router = APIRouter(prefix="/payment", tags=["subscription"])


class PaymentConfirmRequest(BaseModel):
    tg_id: int
    amount: int
    payment_type: str  # "subscribe" or "donate"


class PaymentResponse(BaseModel):
    success: bool
    message: str
    subscription_until: str | None = None


@router.post("/confirm", response_model=PaymentResponse)
async def confirm_payment(
    data: PaymentConfirmRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Confirm payment and update user subscription
    Also handles referral bonus logic
    """
    # Get user
    result = await session.execute(
        select(User).where(User.tg_id == data.tg_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Validate payment type
    try:
        payment_type = PaymentType[data.payment_type]
    except KeyError:
        raise HTTPException(status_code=400, detail="Invalid payment type")
    
    # Create payment record
    payment = Payment(
        user_id=user.tg_id,
        amount=data.amount,
        type=payment_type,
        date=datetime.utcnow()
    )
    session.add(payment)
    
    # Update subscription if subscribe type
    if payment_type == PaymentType.subscribe:
        # Add 30 days to subscription
        if user.subscription_until and user.subscription_until > datetime.utcnow():
            user.subscription_until += timedelta(days=30)
        else:
            user.subscription_until = datetime.utcnow() + timedelta(days=30)
        
        # Handle referral bonus
        if user.referred_by:
            # Create referral event
            referral_event = ReferralEvent(
                referrer_id=user.referred_by,
                referred_id=user.tg_id,
                date=datetime.utcnow()
            )
            session.add(referral_event)
            
            # Check if referrer should get bonus
            referrer_result = await session.execute(
                select(User).where(User.tg_id == user.referred_by)
            )
            referrer = referrer_result.scalar_one_or_none()
            
            if referrer:
                # Count referrals
                count_result = await session.execute(
                    select(ReferralEvent).where(ReferralEvent.referrer_id == referrer.tg_id)
                )
                referral_count = len(count_result.scalars().all())
                
                # Every 5 referrals -> +30 days
                if referral_count % 5 == 0:
                    if referrer.subscription_until and referrer.subscription_until > datetime.utcnow():
                        referrer.subscription_until += timedelta(days=30)
                    else:
                        referrer.subscription_until = datetime.utcnow() + timedelta(days=30)
    
    await session.commit()
    await session.refresh(user)
    
    return PaymentResponse(
        success=True,
        message="Payment confirmed successfully",
        subscription_until=user.subscription_until.isoformat() if user.subscription_until else None
    )
