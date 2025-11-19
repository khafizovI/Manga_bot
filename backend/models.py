from datetime import datetime
from sqlalchemy import BigInteger, Integer, String, Text, DateTime, JSON, Enum, ForeignKey, Boolean, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import Optional, List
import enum


class Base(DeclarativeBase):
    pass


class PaymentType(enum.Enum):
    subscribe = "subscribe"
    donate = "donate"


class PaymentStatus(enum.Enum):
    """Payment status for tracking refunds and cancellations"""
    active = "active"
    refunded = "refunded"
    cancelled = "cancelled"


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint('tg_id', name='uq_users_tg_id'),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    username: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    subscription_until: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    subscription_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    referred_by: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("users.tg_id", ondelete="SET NULL"), nullable=True)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    payments: Mapped[List["Payment"]] = relationship("Payment", back_populates="user")
    referrals_made: Mapped[List["ReferralEvent"]] = relationship(
        "ReferralEvent", 
        foreign_keys="ReferralEvent.referrer_id",
        back_populates="referrer"
    )
    referrals_received: Mapped[List["ReferralEvent"]] = relationship(
        "ReferralEvent",
        foreign_keys="ReferralEvent.referred_id", 
        back_populates="referred"
    )
    ratings: Mapped[List["MangaRating"]] = relationship("MangaRating", back_populates="user")


class Manga(Base):
    __tablename__ = "manga"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    cover_url: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    genre: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Comma-separated genres: "Action,Horror,Romance"
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, default="Ongoing")  # "Ongoing" or "Completed"
    rating: Mapped[Optional[float]] = mapped_column(nullable=True, default=0.0)  # Average user rating
    rating_count: Mapped[int] = mapped_column(Integer, default=0)  # Number of ratings
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chapters: Mapped[List["Chapter"]] = relationship("Chapter", back_populates="manga")
    ratings: Mapped[List["MangaRating"]] = relationship("MangaRating", back_populates="manga")


class Chapter(Base):
    __tablename__ = "chapters"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    manga_id: Mapped[int] = mapped_column(Integer, ForeignKey("manga.id"), nullable=False)
    number: Mapped[int] = mapped_column(Integer, nullable=False)
    pages_manifest: Mapped[dict] = mapped_column(JSON, nullable=False)  # {"pages": ["url1", "url2", ...]}
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    manga: Mapped["Manga"] = relationship("Manga", back_populates="chapters")


class ReferralEvent(Base):
    __tablename__ = "referral_events"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    referrer_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    referred_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    referrer: Mapped["User"] = relationship(
        "User",
        foreign_keys=[referrer_id],
        back_populates="referrals_made"
    )
    referred: Mapped["User"] = relationship(
        "User",
        foreign_keys=[referred_id],
        back_populates="referrals_received"
    )


class Payment(Base):
    __tablename__ = "payments"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    type: Mapped[PaymentType] = mapped_column(Enum(PaymentType), nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus), default=PaymentStatus.active, nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    refunded_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="payments")


class Complaint(Base):
    """For admin panel - user complaints/reports"""
    __tablename__ = "complaints"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Admin(Base):
    """Admin users table"""
    __tablename__ = "admins"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    username: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    added_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)  # Who added this admin
    is_super_admin: Mapped[bool] = mapped_column(Boolean, default=False)  # Can add/remove other admins
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ReferralReward(Base):
    """Track referral rewards given to users"""
    __tablename__ = "referral_rewards"
    __table_args__ = (
        UniqueConstraint('user_id', 'milestone', name='uq_user_milestone'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    milestone: Mapped[int] = mapped_column(Integer, nullable=False)  # Which milestone (1st reward, 2nd reward, etc.)
    qualifying_referrals: Mapped[str] = mapped_column(Text, nullable=False)  # JSON array of referred user IDs that qualified
    reward_type: Mapped[str] = mapped_column(String(50), nullable=False)  # "monthly_pass", "3_months", etc.
    days_granted: Mapped[int] = mapped_column(Integer, nullable=False)  # Number of days added
    granted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class DonationLog(Base):
    """Track donation button clicks and user interactions"""
    __tablename__ = "donation_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    username: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    method: Mapped[str] = mapped_column(String(50), nullable=False)  # "clicked_donate" or "declined"
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class MangaRating(Base):
    """User ratings for manga"""
    __tablename__ = "manga_ratings"
    __table_args__ = (
        UniqueConstraint('user_id', 'manga_id', name='uq_user_manga_rating'),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    manga_id: Mapped[int] = mapped_column(Integer, ForeignKey("manga.id"), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5 stars
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="ratings")
    manga: Mapped["Manga"] = relationship("Manga", back_populates="ratings")
