import os
import re
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.db import get_session
from backend.models import Manga, Chapter, Complaint
from pydantic import BaseModel
from services.cloud_storage import cloud_storage

router = APIRouter(prefix="/admin", tags=["admin"])


class CreateMangaRequest(BaseModel):
    title: str
    cover_url: str
    description: str


class MangaResponse(BaseModel):
    id: int
    title: str
    cover_url: str
    description: str

    class Config:
        from_attributes = True


class ChapterResponse(BaseModel):
    id: int
    manga_id: int
    number: int
    pages_count: int


class ComplaintResponse(BaseModel):
    id: int
    user_id: int
    message: str
    resolved: bool
    created_at: str

    class Config:
        from_attributes = True


@router.post("/manga/create", response_model=MangaResponse)
async def create_manga(
    data: CreateMangaRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Create new manga title
    """
    manga = Manga(
        title=data.title,
        cover_url=data.cover_url,
        description=data.description
    )
    
    session.add(manga)
    await session.commit()
    await session.refresh(manga)
    
    return MangaResponse.model_validate(manga)


def _build_slug(title: str) -> str:
    """Create filesystem-friendly slug from title"""
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower())
    slug = re.sub(r"-{2,}", "-", slug).strip("-")
    return slug or "manga"


@router.post("/chapter/upload", response_model=ChapterResponse)
async def upload_chapter(
    manga_id: int = Form(...),
    chapter_number: int = Form(...),
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session)
):
    """
    Upload chapter PDF and convert to images
    
    This is a simplified version. In production:
    1. Save PDF to temp location
    2. Convert PDF to images using pdf2image
    3. Upload images to S3/R2
    4. Create manifest with image URLs
    5. Save chapter to database
    """
    # Verify manga exists
    result = await session.execute(
        select(Manga).where(Manga.id == manga_id)
    )
    manga = result.scalar_one_or_none()
    
    if not manga:
        raise HTTPException(status_code=404, detail="Manga not found")
    
    # Save uploaded file temporarily
    temp_pdf_path = f"temp_chapter_{manga_id}_{chapter_number}.pdf"
    
    try:
        with open(temp_pdf_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Convert PDF into images and upload to active cloud storage
        manga_slug = _build_slug(manga.title)
        page_urls = await cloud_storage.upload_pdf_as_images(
            temp_pdf_path,
            manga_slug,
            chapter_number
        )
        
        if not page_urls:
            raise HTTPException(status_code=500, detail="Failed to upload pages")
        
        # Create chapter manifest
        manifest = {
            "pages": page_urls
        }
        
        # Save chapter to database
        chapter = Chapter(
            manga_id=manga_id,
            number=chapter_number,
            pages_manifest=manifest
        )
        
        session.add(chapter)
        await session.commit()
        await session.refresh(chapter)
        
        # If manga cover is empty, use first page as cover
        if not manga.cover_url and page_urls:
            manga.cover_url = page_urls[0]
            await session.commit()
        
        # Clean up temp file
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)
        
        return ChapterResponse(
            id=chapter.id,
            manga_id=chapter.manga_id,
            number=chapter.number,
            pages_count=len(page_urls)
        )
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@router.get("/complaints", response_model=list[ComplaintResponse])
async def get_complaints(
    session: AsyncSession = Depends(get_session),
    resolved: bool | None = None,
    limit: int = 50
):
    """
    Get list of user complaints
    """
    query = select(Complaint)
    
    if resolved is not None:
        query = query.where(Complaint.resolved == resolved)
    
    query = query.order_by(Complaint.created_at.desc()).limit(limit)
    
    result = await session.execute(query)
    complaints = result.scalars().all()
    
    return [
        ComplaintResponse(
            id=c.id,
            user_id=c.user_id,
            message=c.message,
            resolved=c.resolved,
            created_at=c.created_at.isoformat()
        ) for c in complaints
    ]


@router.post("/complaints/{complaint_id}/resolve")
async def resolve_complaint(
    complaint_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Mark complaint as resolved
    """
    result = await session.execute(
        select(Complaint).where(Complaint.id == complaint_id)
    )
    complaint = result.scalar_one_or_none()
    
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    
    complaint.resolved = True
    await session.commit()
    
    return {"success": True, "message": "Complaint resolved"}
