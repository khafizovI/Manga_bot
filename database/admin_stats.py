"""
Admin statistics and reporting functions
"""
from datetime import datetime, timedelta
from typing import Dict, List
from sqlalchemy import select, func, and_
from backend.models import User, Payment, PaymentType
from .services import DatabaseService


class AdminStats:
    """Admin statistics and reporting"""
    
    @staticmethod
    async def get_dashboard_stats() -> Dict:
        """Get comprehensive dashboard statistics"""
        async with DatabaseService.get_session() as session:
            # Total users
            total_users = await DatabaseService.get_user_count()
            
            # Active subscribers
            active_subscribers = await DatabaseService.get_active_subscriber_count()
            
            # Payment stats
            payment_stats = await DatabaseService.get_payment_stats()
            
            # New users today
            today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            result = await session.execute(
                select(func.count(User.id))
                .where(User.created_at >= today_start)
            )
            new_users_today = result.scalar_one()
            
            # Payments today
            result = await session.execute(
                select(
                    func.count(Payment.id).label("count"),
                    func.sum(Payment.amount).label("total")
                )
                .where(Payment.date >= today_start)
            )
            today_payments = result.one()
            
            # Expiring subscriptions (next 7 days)
            week_from_now = datetime.utcnow() + timedelta(days=7)
            result = await session.execute(
                select(func.count(User.id))
                .where(and_(
                    User.subscription_until > datetime.utcnow(),
                    User.subscription_until <= week_from_now
                ))
            )
            expiring_soon = result.scalar_one()
            
            return {
                "total_users": total_users,
                "active_subscribers": active_subscribers,
                "subscription_rate": f"{(active_subscribers/total_users*100):.1f}%" if total_users > 0 else "0%",
                "total_payments": payment_stats["total_payments"],
                "total_revenue": payment_stats["total_revenue"],
                "unique_payers": payment_stats["unique_payers"],
                "new_users_today": new_users_today,
                "payments_today": today_payments.count or 0,
                "revenue_today": today_payments.total or 0,
                "expiring_soon": expiring_soon
            }
    
    @staticmethod
    async def get_revenue_by_period(days: int = 30) -> Dict:
        """Get revenue statistics for a period"""
        async with DatabaseService.get_session() as session:
            period_start = datetime.utcnow() - timedelta(days=days)
            
            result = await session.execute(
                select(
                    func.count(Payment.id).label("count"),
                    func.sum(Payment.amount).label("total"),
                    func.avg(Payment.amount).label("average")
                )
                .where(Payment.date >= period_start)
            )
            stats = result.one()
            
            return {
                "period_days": days,
                "total_payments": stats.count or 0,
                "total_revenue": stats.total or 0,
                "average_payment": int(stats.average) if stats.average else 0,
                "daily_average": int((stats.total or 0) / days) if days > 0 else 0
            }
    
    @staticmethod
    async def get_top_payers(limit: int = 10) -> List[Dict]:
        """Get top paying users"""
        async with DatabaseService.get_session() as session:
            result = await session.execute(
                select(
                    Payment.user_id,
                    func.count(Payment.id).label("payment_count"),
                    func.sum(Payment.amount).label("total_amount")
                )
                .group_by(Payment.user_id)
                .order_by(func.sum(Payment.amount).desc())
                .limit(limit)
            )
            
            top_payers = []
            for row in result:
                user = await DatabaseService.get_user_by_tg_id(row.user_id)
                top_payers.append({
                    "tg_id": row.user_id,
                    "username": user.username if user else "Unknown",
                    "payment_count": row.payment_count,
                    "total_amount": row.total_amount
                })
            
            return top_payers
    
    @staticmethod
    async def format_dashboard_message(stats: Dict) -> str:
        """Format dashboard statistics as message"""
        return (
            "📊 <b>Admin Dashboard</b>\n\n"
            
            "👥 <b>Foydalanuvchilar:</b>\n"
            f"   Jami: {stats['total_users']:,}\n"
            f"   Faol obunalar: {stats['active_subscribers']:,}\n"
            f"   Obuna darajasi: {stats['subscription_rate']}\n"
            f"   Bugun yangi: {stats['new_users_today']}\n\n"
            
            "💰 <b>To'lovlar (jami):</b>\n"
            f"   To'lovlar soni: {stats['total_payments']:,}\n"
            f"   Jami daromad: {stats['total_revenue']:,} so'm\n\n"
            
            "📅 <b>Bugun:</b>\n"
            f"   To'lovlar: {stats['payments_today']}\n"
            f"   Daromad: {stats['revenue_today']:,} so'm\n\n"
            
            "⚠️ <b>Eslatma:</b>\n"
            f"   7 kun ichida tugaydigan: {stats['expiring_soon']}"
        )
