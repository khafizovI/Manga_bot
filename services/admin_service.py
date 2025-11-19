"""
Admin Management Service
Handles admin operations and permissions
"""
from typing import List, Optional
from sqlalchemy import select, delete
from backend.models import Admin
from backend.db import async_session_maker
import config


class AdminService:
    """Service for managing admin users"""
    
    @staticmethod
    async def initialize_default_admins():
        """Initialize default admins from config if not already in database"""
        async with async_session_maker() as session:
            for admin_id in config.ADMINS:
                # Check if admin already exists
                result = await session.execute(
                    select(Admin).where(Admin.tg_id == admin_id)
                )
                existing_admin = result.scalar_one_or_none()
                
                if not existing_admin:
                    # Add as super admin (default admins have full permissions)
                    new_admin = Admin(
                        tg_id=admin_id,
                        is_super_admin=True,
                        added_by=None  # Default admin
                    )
                    session.add(new_admin)
            
            await session.commit()
    
    @staticmethod
    async def is_admin(tg_id: int) -> bool:
        """Check if user is an admin"""
        # First check hardcoded admins (fallback)
        if tg_id in config.ADMINS:
            return True
        
        # Then check database
        async with async_session_maker() as session:
            result = await session.execute(
                select(Admin).where(Admin.tg_id == tg_id)
            )
            admin = result.scalar_one_or_none()
            return admin is not None
    
    @staticmethod
    async def is_super_admin(tg_id: int) -> bool:
        """Check if user is a super admin (can manage other admins)"""
        # Hardcoded admins are always super admins
        if tg_id in config.ADMINS:
            return True
        
        async with async_session_maker() as session:
            result = await session.execute(
                select(Admin).where(Admin.tg_id == tg_id)
            )
            admin = result.scalar_one_or_none()
            return admin is not None and admin.is_super_admin
    
    @staticmethod
    async def add_admin(
        tg_id: int, 
        username: Optional[str], 
        added_by: int,
        is_super_admin: bool = False
    ) -> bool:
        """
        Add a new admin
        
        Args:
            tg_id: Telegram ID of new admin
            username: Username of new admin
            added_by: Telegram ID of admin who is adding this user
            is_super_admin: Whether new admin can manage other admins
            
        Returns:
            True if successful, False if already exists
        """
        async with async_session_maker() as session:
            # Check if already admin
            result = await session.execute(
                select(Admin).where(Admin.tg_id == tg_id)
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                return False  # Already an admin
            
            # Add new admin
            new_admin = Admin(
                tg_id=tg_id,
                username=username,
                added_by=added_by,
                is_super_admin=is_super_admin
            )
            session.add(new_admin)
            await session.commit()
            return True
    
    @staticmethod
    async def remove_admin(tg_id: int) -> bool:
        """
        Remove an admin
        
        Args:
            tg_id: Telegram ID of admin to remove
            
        Returns:
            True if successful, False if not found or is default admin
        """
        # Cannot remove default admins
        if tg_id in config.ADMINS:
            return False
        
        async with async_session_maker() as session:
            result = await session.execute(
                delete(Admin).where(Admin.tg_id == tg_id)
            )
            await session.commit()
            return result.rowcount > 0
    
    @staticmethod
    async def get_all_admins() -> List[Admin]:
        """Get all admins from database"""
        async with async_session_maker() as session:
            result = await session.execute(select(Admin))
            return list(result.scalars().all())
    
    @staticmethod
    async def get_admin_info(tg_id: int) -> Optional[Admin]:
        """Get admin information"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Admin).where(Admin.tg_id == tg_id)
            )
            return result.scalar_one_or_none()
    
    @staticmethod
    async def format_admin_list_message(admins: List[Admin]) -> str:
        """Format list of admins as message"""
        if not admins:
            return "📋 <b>Adminlar ro'yxati</b>\n\nHozircha adminlar yo'q."
        
        message = "📋 <b>Adminlar ro'yxati</b>\n\n"
        
        # Separate default and added admins
        default_admins = [a for a in admins if a.tg_id in config.ADMINS]
        added_admins = [a for a in admins if a.tg_id not in config.ADMINS]
        
        if default_admins:
            message += "👑 <b>Asosiy adminlar:</b>\n"
            for admin in default_admins:
                username = f"@{admin.username}" if admin.username else "Username yo'q"
                super_badge = " 🔑" if admin.is_super_admin else ""
                message += f"  • {username} (ID: {admin.tg_id}){super_badge}\n"
            message += "\n"
        
        if added_admins:
            message += "➕ <b>Qo'shilgan adminlar:</b>\n"
            for admin in added_admins:
                username = f"@{admin.username}" if admin.username else "Username yo'q"
                super_badge = " 🔑" if admin.is_super_admin else ""
                message += f"  • {username} (ID: {admin.tg_id}){super_badge}\n"
        
        message += "\n<i>🔑 = Super admin (boshqa adminlarni boshqarishi mumkin)</i>"
        
        return message


# Global instance
admin_service = AdminService()
