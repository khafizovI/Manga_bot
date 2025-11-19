"""Services package for manga bot"""
from .cloud_storage import cloud_storage, CloudStorageService
from .manga_service import manga_service, MangaService
from .admin_service import admin_service, AdminService
from .referral_service import referral_service, ReferralService

__all__ = [
    "cloud_storage",
    "CloudStorageService",
    "manga_service",
    "MangaService",
    "admin_service",
    "AdminService",
    "referral_service",
    "ReferralService"
]
