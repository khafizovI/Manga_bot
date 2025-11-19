"""
Manga Service - Handles manga operations with database and cloud storage
"""
import os
import tempfile
from typing import List, Optional, Dict
from sqlalchemy import select, delete
from backend.models import Manga, Chapter
from backend.db import async_session_maker
from .cloud_storage import cloud_storage


class MangaService:
    """Service for manga operations"""
    
    @staticmethod
    async def create_manga_from_pdf(
        title: str,
        description: str,
        pdf_file_path: str,
        cover_image_data: Optional[bytes] = None
    ) -> Dict:
        """
        Create manga from PDF file
        
        Args:
            title: Manga title
            description: Manga description
            pdf_file_path: Path to PDF file
            cover_image_data: Optional cover image bytes
            
        Returns:
            Dict with manga info and chapter URLs
        """
        # Create manga slug from title
        manga_slug = title.lower().replace(' ', '-').replace('/', '-')
        
        # Upload cover image if provided, otherwise use first page
        if cover_image_data:
            cover_url = await cloud_storage.upload_cover_image(cover_image_data, manga_slug)
        else:
            # Will use first page as cover
            cover_url = f"https://placeholder.com/cover"  # Temporary
        
        # Upload PDF as images (chapter 1)
        chapter_number = 1
        page_urls = await cloud_storage.upload_pdf_as_images(
            pdf_file_path,
            manga_slug,
            chapter_number
        )
        
        # If no cover was provided, use first page
        if not cover_image_data and page_urls:
            cover_url = page_urls[0]
        
        # Save to database
        async with async_session_maker() as session:
            # Create manga record
            manga = Manga(
                title=title,
                cover_url=cover_url,
                description=description
            )
            session.add(manga)
            await session.flush()  # Get manga ID
            
            # Create chapter record
            chapter = Chapter(
                manga_id=manga.id,
                number=chapter_number,
                pages_manifest={"pages": page_urls}
            )
            session.add(chapter)
            
            await session.commit()
            await session.refresh(manga)
            await session.refresh(chapter)
            
            return {
                "manga_id": manga.id,
                "title": manga.title,
                "cover_url": manga.cover_url,
                "chapter_id": chapter.id,
                "chapter_number": chapter.number,
                "total_pages": len(page_urls),
                "page_urls": page_urls
            }
    
    @staticmethod
    async def get_manga_by_id(manga_id: int) -> Optional[Manga]:
        """Get manga by ID"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Manga).where(Manga.id == manga_id)
            )
            return result.scalar_one_or_none()
    
    @staticmethod
    async def get_all_manga() -> List[Manga]:
        """Get all manga"""
        async with async_session_maker() as session:
            result = await session.execute(select(Manga))
            return list(result.scalars().all())
    
    @staticmethod
    async def update_manga_description(manga_id: int, new_description: str) -> bool:
        """Update manga description"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Manga).where(Manga.id == manga_id)
            )
            manga = result.scalar_one_or_none()
            
            if not manga:
                return False
            
            manga.description = new_description
            await session.commit()
            return True
    
    @staticmethod
    async def delete_manga(manga_id: int) -> bool:
        """Delete manga and all its chapters"""
        async with async_session_maker() as session:
            # Get manga
            result = await session.execute(
                select(Manga).where(Manga.id == manga_id)
            )
            manga = result.scalar_one_or_none()
            
            if not manga:
                return False
            
            # Create slug for cloud deletion
            manga_slug = manga.title.lower().replace(' ', '-').replace('/', '-')
            
            # Delete from cloud storage
            await cloud_storage.delete_manga_folder(manga_slug)
            
            # Delete chapters
            await session.execute(
                delete(Chapter).where(Chapter.manga_id == manga_id)
            )
            
            # Delete manga
            await session.execute(
                delete(Manga).where(Manga.id == manga_id)
            )
            
            await session.commit()
            return True
    
    @staticmethod
    async def get_manga_chapters(manga_id: int) -> List[Chapter]:
        """Get all chapters for a manga"""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Chapter)
                .where(Chapter.manga_id == manga_id)
                .order_by(Chapter.number)
            )
            return list(result.scalars().all())


# Global instance
manga_service = MangaService()
