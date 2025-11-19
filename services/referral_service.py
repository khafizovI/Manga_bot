"""
Referral Service - Handle referral rewards with purchase tracking

Rules:
- Each user has a unique referral link (contains their user_id)
- When a new user signs up from a referral link, record the referral
- If TWO DISTINCT referred users of a referrer both buy a paid subscription, 
  automatically grant a subscription to the referrer
- A referrer must not refer themselves
- Count each referred user only once (no duplicates)
- Ensure awarding is idempotent (do not grant the same reward twice for the same milestone)
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from sqlalchemy import select, func, and_, or_
from backend.db import async_session_maker
from backend.models import User, ReferralEvent, ReferralReward, Payment, PaymentType, PaymentStatus
import json


class ReferralService:
    """Service for managing referral rewards with purchase tracking"""
    
    PURCHASES_REQUIRED = 2  # Number of paying referrals needed for reward
    REWARD_DAYS = 30  # Days of subscription to grant
    
    async def record_referral(
        self, 
        referrer_tg_id: int, 
        referred_tg_id: int
    ) -> tuple[bool, str]:
        """
        Record a referral signup
        
        Args:
            referrer_tg_id: Telegram ID of the referrer
            referred_tg_id: Telegram ID of the new user
            
        Returns:
            (success: bool, message: str)
        """
        # Validate: cannot refer yourself
        if referrer_tg_id == referred_tg_id:
            return False, "Cannot refer yourself"
        
        async with async_session_maker() as session:
            # Check if referrer exists and is not banned
            referrer_result = await session.execute(
                select(User).where(User.tg_id == referrer_tg_id)
            )
            referrer = referrer_result.scalar_one_or_none()
            
            if not referrer:
                return False, "Referrer not found"
            
            if referrer.is_banned:
                return False, "Referrer is banned"
            
            # Check if referred user already exists (duplicate check)
            referred_result = await session.execute(
                select(User).where(User.tg_id == referred_tg_id)
            )
            referred = referred_result.scalar_one_or_none()
            
            if referred:
                return False, "User already registered"
            
            # Check if referral already exists
            existing_referral = await session.execute(
                select(ReferralEvent).where(
                    and_(
                        ReferralEvent.referrer_id == referrer_tg_id,
                        ReferralEvent.referred_id == referred_tg_id
                    )
                )
            )
            
            if existing_referral.scalar_one_or_none():
                return False, "Referral already recorded"
            
            return True, "Valid referral"
    
    async def check_and_grant_reward(
        self, 
        referrer_tg_id: int,
        bot = None
    ) -> Dict[str, any]:
        """
        Check if referrer has enough paying referrals and grant reward
        
        This is called after a referred user makes a purchase.
        
        Args:
            referrer_tg_id: Telegram ID of the referrer
            bot: Bot instance for sending notifications (optional)
            
        Returns:
            {
                "reward_granted": bool,
                "milestone": int or None,
                "total_paying_referrals": int,
                "next_reward_in": int
            }
        """
        async with async_session_maker() as session:
            # Get referrer
            referrer_result = await session.execute(
                select(User).where(User.tg_id == referrer_tg_id)
            )
            referrer = referrer_result.scalar_one_or_none()
            
            if not referrer or referrer.is_banned:
                return {
                    "reward_granted": False,
                    "milestone": None,
                    "total_paying_referrals": 0,
                    "next_reward_in": self.PURCHASES_REQUIRED
                }
            
            # Get all distinct referred users who made active subscription payments
            paying_referrals_result = await session.execute(
                select(User.tg_id, User.username)
                .join(ReferralEvent, ReferralEvent.referred_id == User.tg_id)
                .join(Payment, Payment.user_id == User.tg_id)
                .where(
                    and_(
                        ReferralEvent.referrer_id == referrer_tg_id,
                        Payment.type == PaymentType.subscribe,
                        Payment.status == PaymentStatus.active,
                        User.is_banned == False
                    )
                )
                .distinct()
            )
            
            paying_referrals = list(paying_referrals_result.all())
            total_paying = len(paying_referrals)
            
            # Calculate how many rewards should be granted
            rewards_earned = total_paying // self.PURCHASES_REQUIRED
            
            # Get already granted rewards count
            granted_rewards_result = await session.execute(
                select(func.max(ReferralReward.milestone))
                .where(ReferralReward.user_id == referrer_tg_id)
            )
            last_milestone = granted_rewards_result.scalar() or 0
            
            # Check if new reward should be granted
            if rewards_earned > last_milestone:
                # Grant new reward(s)
                new_milestone = last_milestone + 1
                
                # Get the qualifying referrals for this milestone
                qualifying_count = new_milestone * self.PURCHASES_REQUIRED
                qualifying_referrals = [ref[0] for ref in paying_referrals[:qualifying_count]]
                
                # Check idempotency - ensure this milestone hasn't been granted
                existing_milestone = await session.execute(
                    select(ReferralReward).where(
                        and_(
                            ReferralReward.user_id == referrer_tg_id,
                            ReferralReward.milestone == new_milestone
                        )
                    )
                )
                
                if existing_milestone.scalar_one_or_none():
                    # Already granted, skip
                    return {
                        "reward_granted": False,
                        "milestone": new_milestone,
                        "total_paying_referrals": total_paying,
                        "next_reward_in": self.PURCHASES_REQUIRED - (total_paying % self.PURCHASES_REQUIRED)
                    }
                
                # Grant subscription
                await self._grant_subscription(session, referrer, new_milestone, qualifying_referrals)
                
                await session.commit()
                
                return {
                    "reward_granted": True,
                    "milestone": new_milestone,
                    "total_paying_referrals": total_paying,
                    "next_reward_in": self.PURCHASES_REQUIRED - (total_paying % self.PURCHASES_REQUIRED)
                }
            
            # No reward
            return {
                "reward_granted": False,
                "milestone": None,
                "total_paying_referrals": total_paying,
                "next_reward_in": self.PURCHASES_REQUIRED - (total_paying % self.PURCHASES_REQUIRED)
            }
    
    async def _grant_subscription(
        self,
        session,
        referrer: User,
        milestone: int,
        qualifying_referrals: List[int]
    ):
        """Grant subscription to referrer"""
        now = datetime.utcnow()
        
        # Extend subscription
        if referrer.subscription_until and referrer.subscription_until > now:
            referrer.subscription_until += timedelta(days=self.REWARD_DAYS)
        else:
            referrer.subscription_until = now + timedelta(days=self.REWARD_DAYS)
        
        # Record reward
        reward = ReferralReward(
            user_id=referrer.tg_id,
            milestone=milestone,
            qualifying_referrals=json.dumps(qualifying_referrals),
            reward_type="monthly_pass",
            days_granted=self.REWARD_DAYS
        )
        session.add(reward)
    
    async def get_referral_stats(self, user_tg_id: int) -> dict:
        """
        Get referral statistics for a user
        
        Returns:
            {
                "total_referrals": int,
                "paying_referrals": int,
                "rewards_earned": int,
                "next_reward_in": int,
                "total_days_earned": int
            }
        """
        async with async_session_maker() as session:
            # Count total referrals
            result = await session.execute(
                select(func.count(ReferralEvent.id))
                .where(ReferralEvent.referrer_id == user_tg_id)
            )
            total_referrals = result.scalar() or 0
            
            # Count paying referrals (distinct users who made active subscription payments)
            paying_result = await session.execute(
                select(func.count(func.distinct(User.tg_id)))
                .join(ReferralEvent, ReferralEvent.referred_id == User.tg_id)
                .join(Payment, Payment.user_id == User.tg_id)
                .where(
                    and_(
                        ReferralEvent.referrer_id == user_tg_id,
                        Payment.type == PaymentType.subscribe,
                        Payment.status == PaymentStatus.active,
                        User.is_banned == False
                    )
                )
            )
            paying_referrals = paying_result.scalar() or 0
            
            # Count rewards
            result = await session.execute(
                select(func.count(ReferralReward.id))
                .where(ReferralReward.user_id == user_tg_id)
            )
            rewards_earned = result.scalar() or 0
            
            # Calculate total days earned
            result = await session.execute(
                select(func.sum(ReferralReward.days_granted))
                .where(ReferralReward.user_id == user_tg_id)
            )
            total_days_earned = result.scalar() or 0
            
            # Calculate next reward
            next_reward_in = self.PURCHASES_REQUIRED - (paying_referrals % self.PURCHASES_REQUIRED)
            
            return {
                "total_referrals": total_referrals,
                "paying_referrals": paying_referrals,
                "rewards_earned": rewards_earned,
                "next_reward_in": next_reward_in,
                "total_days_earned": total_days_earned
            }
    
    async def get_admin_stats(self) -> dict:
        """
        Get referral statistics for admin panel
        
        Returns:
            {
                "total_referrals": int,
                "total_rewards_given": int,
                "total_days_granted": int,
                "users_with_rewards": int
            }
        """
        async with async_session_maker() as session:
            # Total referrals
            result = await session.execute(
                select(func.count(ReferralEvent.id))
            )
            total_referrals = result.scalar() or 0
            
            # Total rewards given
            result = await session.execute(
                select(func.count(ReferralReward.id))
            )
            total_rewards_given = result.scalar() or 0
            
            # Total days granted
            result = await session.execute(
                select(func.sum(ReferralReward.days_granted))
            )
            total_days_granted = result.scalar() or 0
            
            # Users who received rewards
            result = await session.execute(
                select(func.count(func.distinct(ReferralReward.user_id)))
            )
            users_with_rewards = result.scalar() or 0
            
            return {
                "total_referrals": total_referrals,
                "total_rewards_given": total_rewards_given,
                "total_days_granted": total_days_granted,
                "users_with_rewards": users_with_rewards
            }
    
    async def get_top_referrers(self, limit: int = 10) -> list:
        """
        Get top referrers
        
        Returns:
            List of (user_tg_id, username, referral_count, paying_count)
        """
        async with async_session_maker() as session:
            # Get total referrals per user
            total_refs = await session.execute(
                select(
                    ReferralEvent.referrer_id,
                    User.username,
                    func.count(ReferralEvent.id).label('referral_count')
                )
                .join(User, User.tg_id == ReferralEvent.referrer_id)
                .group_by(ReferralEvent.referrer_id, User.username)
                .order_by(func.count(ReferralEvent.id).desc())
                .limit(limit)
            )
            
            results = []
            for row in total_refs.all():
                referrer_id, username, total_count = row
                
                # Get paying referrals count
                paying_count_result = await session.execute(
                    select(func.count(func.distinct(User.tg_id)))
                    .join(ReferralEvent, ReferralEvent.referred_id == User.tg_id)
                    .join(Payment, Payment.user_id == User.tg_id)
                    .where(
                        and_(
                            ReferralEvent.referrer_id == referrer_id,
                            Payment.type == PaymentType.subscribe,
                            Payment.status == PaymentStatus.active,
                            User.is_banned == False
                        )
                    )
                )
                paying_count = paying_count_result.scalar() or 0
                
                results.append((referrer_id, username, total_count, paying_count))
            
            return results
    
    async def handle_payment_refund(self, payment_id: int) -> Dict[str, any]:
        """
        Handle payment refund - may revoke referral rewards if necessary
        
        Args:
            payment_id: ID of the payment being refunded
            
        Returns:
            {
                "success": bool,
                "rewards_revoked": int,
                "affected_users": List[int]
            }
        """
        async with async_session_maker() as session:
            # Get payment
            payment_result = await session.execute(
                select(Payment).where(Payment.id == payment_id)
            )
            payment = payment_result.scalar_one_or_none()
            
            if not payment:
                return {"success": False, "rewards_revoked": 0, "affected_users": []}
            
            # Mark payment as refunded
            payment.status = PaymentStatus.refunded
            payment.refunded_at = datetime.utcnow()
            
            # Check if this user was referred
            user_result = await session.execute(
                select(User).where(User.tg_id == payment.user_id)
            )
            user = user_result.scalar_one_or_none()
            
            affected_users = []
            rewards_revoked = 0
            
            if user and user.referred_by:
                # Check if referrer has rewards that should be revoked
                # This is complex - we need to recalculate if they still qualify
                # For now, we'll just log it and let admin handle manually
                affected_users.append(user.referred_by)
            
            await session.commit()
            
            return {
                "success": True,
                "rewards_revoked": rewards_revoked,
                "affected_users": affected_users
            }
    
    async def ban_user(self, user_tg_id: int) -> bool:
        """
        Ban a user - their referrals won't count anymore
        
        Args:
            user_tg_id: Telegram ID of user to ban
            
        Returns:
            True if banned successfully
        """
        async with async_session_maker() as session:
            user_result = await session.execute(
                select(User).where(User.tg_id == user_tg_id)
            )
            user = user_result.scalar_one_or_none()
            
            if not user:
                return False
            
            user.is_banned = True
            await session.commit()
            return True
    
    async def unban_user(self, user_tg_id: int) -> bool:
        """
        Unban a user
        
        Args:
            user_tg_id: Telegram ID of user to unban
            
        Returns:
            True if unbanned successfully
        """
        async with async_session_maker() as session:
            user_result = await session.execute(
                select(User).where(User.tg_id == user_tg_id)
            )
            user = user_result.scalar_one_or_none()
            
            if not user:
                return False
            
            user.is_banned = False
            await session.commit()
            return True
    
    async def get_referral_details(self, user_tg_id: int) -> Dict[str, any]:
        """
        Get detailed referral information for a user
        
        Returns:
            {
                "total_referrals": List[dict],
                "paying_referrals": List[dict],
                "rewards": List[dict]
            }
        """
        async with async_session_maker() as session:
            # Get all referrals
            referrals_result = await session.execute(
                select(User, ReferralEvent)
                .join(ReferralEvent, ReferralEvent.referred_id == User.tg_id)
                .where(ReferralEvent.referrer_id == user_tg_id)
                .order_by(ReferralEvent.date.desc())
            )
            
            all_referrals = []
            for user, event in referrals_result.all():
                # Check if they have active payment
                payment_result = await session.execute(
                    select(Payment)
                    .where(
                        and_(
                            Payment.user_id == user.tg_id,
                            Payment.type == PaymentType.subscribe,
                            Payment.status == PaymentStatus.active
                        )
                    )
                    .limit(1)
                )
                has_paid = payment_result.scalar_one_or_none() is not None
                
                all_referrals.append({
                    "tg_id": user.tg_id,
                    "username": user.username,
                    "joined_at": event.date,
                    "has_paid": has_paid,
                    "is_banned": user.is_banned
                })
            
            # Get rewards
            rewards_result = await session.execute(
                select(ReferralReward)
                .where(ReferralReward.user_id == user_tg_id)
                .order_by(ReferralReward.granted_at.desc())
            )
            
            rewards = []
            for reward in rewards_result.scalars().all():
                rewards.append({
                    "milestone": reward.milestone,
                    "reward_type": reward.reward_type,
                    "days_granted": reward.days_granted,
                    "granted_at": reward.granted_at,
                    "qualifying_referrals": json.loads(reward.qualifying_referrals)
                })
            
            paying_referrals = [r for r in all_referrals if r["has_paid"]]
            
            return {
                "total_referrals": all_referrals,
                "paying_referrals": paying_referrals,
                "rewards": rewards
            }


# Singleton instance
referral_service = ReferralService()
