"""
Database service layer for bot operations
Handles all database interactions for users, payments, and subscriptions
"""
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from sqlalchemy import select, update, delete, func
from sqlalchemy.ext.asyncio import AsyncSession
from backend.models import User, Payment, PaymentType, PaymentStatus
from backend.db import async_session_maker


class DatabaseService:
    """Service class for database operations"""
    
    @staticmethod
    def get_session() -> AsyncSession:
        """Get database session context manager"""
        return async_session_maker()
    
    # ==================== USER OPERATIONS ====================
    
    @staticmethod
    async def get_or_create_user(tg_id: int, username: Optional[str] = None, referred_by: Optional[int] = None) -> User:
        """Get existing user or create new one"""
        async with async_session_maker() as session:
            # Try to find existing user
            result = await session.execute(
                select(User).where(User.tg_id == tg_id)
            )
            user = result.scalar_one_or_none()
            
            if user:
                # Update username if changed
                if username and user.username != username:
                    user.username = username
                    await session.commit()
                    await session.refresh(user)
                return user
            
            # Create new user
            new_user = User(
                tg_id=tg_id,
                username=username,
                referred_by=referred_by,
                created_at=datetime.utcnow()
            )
            session.add(new_user)
            
            # If this is a referral, create referral event
            if referred_by and referred_by != tg_id:
                from backend.models import ReferralEvent
                referral_event = ReferralEvent(
                    referrer_id=referred_by,
                    referred_id=tg_id,
                    date=datetime.utcnow()
                )
                session.add(referral_event)
            
            await session.commit()
            await session.refresh(new_user)
            return new_user
    
    @staticmethod
    async def get_user_by_tg_id(tg_id: int) -> Optional[User]:
        """Get user by Telegram ID"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(User).where(User.tg_id == tg_id)
            )
            return result.scalar_one_or_none()
    
    @staticmethod
    async def has_active_subscription(tg_id: int) -> bool:
        """Check if user has active subscription"""
        user = await DatabaseService.get_user_by_tg_id(tg_id)
        if not user or not user.subscription_until:
            return False
        return user.subscription_until > datetime.utcnow()
    
    @staticmethod
    async def get_subscription_expiry(tg_id: int) -> Optional[datetime]:
        """Get user's subscription expiry date"""
        user = await DatabaseService.get_user_by_tg_id(tg_id)
        return user.subscription_until if user else None
    
    @staticmethod
    async def grant_subscription(tg_id: int, days: int = 30) -> datetime:
        """Grant subscription to user for specified days"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(User).where(User.tg_id == tg_id)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                # Create user if doesn't exist
                user = User(tg_id=tg_id, created_at=datetime.utcnow())
                session.add(user)
            
            # Calculate new expiry date
            now = datetime.utcnow()
            if user.subscription_until and user.subscription_until > now:
                # Extend existing subscription
                new_expiry = user.subscription_until + timedelta(days=days)
            else:
                # New subscription
                new_expiry = now + timedelta(days=days)
            
            user.subscription_until = new_expiry
            await session.commit()
            await session.refresh(user)
            return new_expiry
    
    @staticmethod
    async def revoke_subscription(tg_id: int) -> bool:
        """Revoke user's subscription"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(User).where(User.tg_id == tg_id)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return False
            
            user.subscription_until = None
            await session.commit()
            return True
    
    @staticmethod
    async def get_user_stats(tg_id: int) -> Dict:
        """Get user statistics"""
        async with async_session_maker() as session:
            user = await DatabaseService.get_user_by_tg_id(tg_id)
            
            if not user:
                return {
                    "exists": False,
                    "tg_id": tg_id
                }
            
            # Get payment count and total amount
            payment_result = await session.execute(
                select(
                    func.count(Payment.id).label("count"),
                    func.sum(Payment.amount).label("total")
                ).where(Payment.user_id == tg_id)
            )
            payment_stats = payment_result.one()
            
            return {
                "exists": True,
                "tg_id": user.tg_id,
                "username": user.username,
                "subscription_until": user.subscription_until,
                "has_active_subscription": await DatabaseService.has_active_subscription(tg_id),
                "created_at": user.created_at,
                "total_payments": payment_stats.count or 0,
                "total_amount_paid": payment_stats.total or 0
            }
    
    # ==================== PAYMENT OPERATIONS ====================
    
    @staticmethod
    async def create_payment(
        tg_id: int,
        amount: int,
        payment_type: PaymentType = PaymentType.subscribe,
        status: PaymentStatus = PaymentStatus.active
    ) -> Payment:
        """Create payment record"""
        async with async_session_maker() as session:
            # Ensure user exists
            await DatabaseService.get_or_create_user(tg_id)
            
            payment = Payment(
                user_id=tg_id,
                amount=amount,
                type=payment_type,
                status=status,
                date=datetime.utcnow()
            )
            session.add(payment)
            await session.commit()
            await session.refresh(payment)
            return payment
    
    @staticmethod
    async def get_user_payments(tg_id: int) -> List[Payment]:
        """Get all payments for a user"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Payment)
                .where(Payment.user_id == tg_id)
                .order_by(Payment.date.desc())
            )
            return list(result.scalars().all())
    
    @staticmethod
    async def get_recent_payments(limit: int = 10) -> List[Payment]:
        """Get recent payments across all users"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Payment)
                .order_by(Payment.date.desc())
                .limit(limit)
            )
            return list(result.scalars().all())
    
    @staticmethod
    async def get_payment_stats() -> Dict:
        """Get overall payment statistics"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(
                    func.count(Payment.id).label("total_payments"),
                    func.sum(Payment.amount).label("total_revenue"),
                    func.count(func.distinct(Payment.user_id)).label("unique_payers")
                )
            )
            stats = result.one()
            
            return {
                "total_payments": stats.total_payments or 0,
                "total_revenue": stats.total_revenue or 0,
                "unique_payers": stats.unique_payers or 0
            }
    
    # ==================== ADMIN OPERATIONS ====================
    
    @staticmethod
    async def get_all_users(limit: int = 100, offset: int = 0) -> List[User]:
        """Get all users with pagination"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(User)
                .order_by(User.created_at.desc())
                .limit(limit)
                .offset(offset)
            )
            return list(result.scalars().all())
    
    @staticmethod
    async def get_active_subscribers() -> List[User]:
        """Get all users with active subscriptions"""
        async with async_session_maker() as session:
            now = datetime.utcnow()
            result = await session.execute(
                select(User)
                .where(User.subscription_until > now)
                .order_by(User.subscription_until.desc())
            )
            return list(result.scalars().all())
    
    @staticmethod
    async def get_user_count() -> int:
        """Get total user count"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(func.count(User.id))
            )
            return result.scalar_one()
    
    @staticmethod
    async def get_active_subscriber_count() -> int:
        """Get count of active subscribers"""
        async with async_session_maker() as session:
            now = datetime.utcnow()
            result = await session.execute(
                select(func.count(User.id))
                .where(User.subscription_until > now)
            )
            return result.scalar_one()
    
    # ==================== DONATION OPERATIONS ====================
    
    @staticmethod
    async def log_donation_action(tg_id: int, username: Optional[str], method: str) -> None:
        """Log donation button interaction (clicked_donate or declined)"""
        async with async_session_maker() as session:
            from backend.models import DonationLog
            
            # Ensure user exists
            await DatabaseService.get_or_create_user(tg_id, username)
            
            log_entry = DonationLog(
                user_id=tg_id,
                username=username,
                method=method,
                created_at=datetime.utcnow()
            )
            session.add(log_entry)
            await session.commit()
    
    @staticmethod
    async def get_donation_stats() -> Dict:
        """Get donation statistics"""
        async with async_session_maker() as session:
            from backend.models import DonationLog
            
            # Total clicks
            total_result = await session.execute(
                select(func.count(DonationLog.id))
            )
            total_interactions = total_result.scalar_one()
            
            # Donate clicks
            donate_result = await session.execute(
                select(func.count(DonationLog.id))
                .where(DonationLog.method == 'clicked_donate')
            )
            donate_clicks = donate_result.scalar_one()
            
            # Declined clicks
            declined_result = await session.execute(
                select(func.count(DonationLog.id))
                .where(DonationLog.method == 'declined')
            )
            declined_clicks = declined_result.scalar_one()
            
            # Unique users who clicked donate
            unique_donors_result = await session.execute(
                select(func.count(func.distinct(DonationLog.user_id)))
                .where(DonationLog.method == 'clicked_donate')
            )
            unique_donors = unique_donors_result.scalar_one()
            
            return {
                "total_interactions": total_interactions,
                "donate_clicks": donate_clicks,
                "declined_clicks": declined_clicks,
                "unique_donors": unique_donors
            }
