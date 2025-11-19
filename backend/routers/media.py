from fastapi import APIRouter, HTTPException, Response
from botocore.exceptions import ClientError

from services.cloud_storage import cloud_storage

router = APIRouter(prefix="/media", tags=["media"])


@router.get("/{file_path:path}")
async def serve_media(file_path: str):
    """
    Stream files from cloud storage through backend.
    Files are stored in Cloudflare R2 (S3 compatible) and proxied to clients
    to avoid exposing S3 credentials or requiring public buckets.
    """
    if not file_path:
        raise HTTPException(status_code=400, detail="Invalid file path")
    
    try:
        content, content_type = await cloud_storage.download_file(file_path)
    except ClientError:
        raise HTTPException(status_code=404, detail="File not found")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to load media: {exc}") from exc
    
    headers = {
        "Cache-Control": "public, max-age=86400"
    }
    return Response(content=content, media_type=content_type, headers=headers)

