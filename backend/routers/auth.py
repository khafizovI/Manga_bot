from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.db import get_session
from backend.models import User
from pydantic import BaseModel
import hmac
import hashlib
from urllib.parse import parse_qsl
import os

router = APIRouter(prefix="/auth", tags=["auth"])


class InitDataRequest(BaseModel):
    init_data: str
    referrer_id: int | None = None


class UserResponse(BaseModel):
    id: int
    tg_id: int
    username: str | None
    subscription_until: str | None
    has_subscription: bool

    class Config:
        from_attributes = True


def validate_init_data(init_data: str, bot_token: str) -> dict | None:
    """Validate Telegram WebApp initData"""
    try:
        parsed_data = dict(parse_qsl(init_data))
        hash_value = parsed_data.pop('hash', None)
        
        if not hash_value:
            return None
        
        data_check_string = '\n'.join(f"{k}={v}" for k, v in sorted(parsed_data.items()))
        secret_key = hmac.new("WebAppData".encode(), bot_token.encode(), hashlib.sha256).digest()
        calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        
        if calculated_hash != hash_value:
            return None
            
        return parsed_data
    except Exception as e:
        print(f"Init data validation error: {e}")
        return None


@router.post("/init", response_model=UserResponse)
async def init_user(
    data: InitDataRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Initialize or get user from Telegram WebApp initData
    """
    bot_token = os.getenv("BOT_TOKEN")
    
    # Validate initData
    validated = validate_init_data(data.init_data, bot_token)
    if not validated:
        raise HTTPException(status_code=401, detail="Invalid init data")
    
    # Parse user data from initData
    import json
    user_data = json.loads(validated.get('user', '{}'))
    tg_id = user_data.get('id')
    username = user_data.get('username')
    
    if not tg_id:
        raise HTTPException(status_code=400, detail="No user ID in init data")
    
    # Check if user exists
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        # Create new user
        user = User(
            tg_id=tg_id,
            username=username,
            referred_by=data.referrer_id
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    else:
        # Update username if changed
        if user.username != username:
            user.username = username
            await session.commit()
            await session.refresh(user)
    
    # Check subscription status
    from datetime import datetime
    has_subscription = user.subscription_until and user.subscription_until > datetime.utcnow()
    
    return UserResponse(
        id=user.id,
        tg_id=user.tg_id,
        username=user.username,
        subscription_until=user.subscription_until.isoformat() if user.subscription_until else None,
        has_subscription=has_subscription
    )
