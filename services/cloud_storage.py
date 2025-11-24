"""
Cloud Storage Service for Manga Images
Handles upload, download, and storage management with Cloudflare R2 (S3-compatible)
"""
import os
import io
import asyncio
import mimetypes
from typing import Optional, List, Dict
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
from PIL import Image
import config


def _safe_endpoint(url: str | None) -> str | None:
    """Return None if endpoint is empty/whitespace so boto3 does not raise ValueError."""
    if not url or not url.strip():
        return None
    return url


class CloudStorageService:
    """Service for managing manga images in cloud storage with multiple cloud support"""
    
    def __init__(self):
        """Initialize S3 clients for all cloud storages"""
        timeout_config = Config(
            signature_version='s3v4',
            connect_timeout=max(1, config.S3_CONNECT_TIMEOUT),
            read_timeout=max(1, config.S3_READ_TIMEOUT),
            retries={'max_attempts': max(1, config.S3_MAX_RETRIES)}
        )

        # Cloud 1 (Primary)
        endpoint_1 = _safe_endpoint(config.S3_ENDPOINT)
        endpoint_2 = _safe_endpoint(config.S3_ENDPOINT_2)
        endpoint_3 = _safe_endpoint(config.S3_ENDPOINT_3)

        self.cloud_1 = {
            'client': boto3.client(
                's3',
                endpoint_url=endpoint_1,
                aws_access_key_id=config.S3_ACCESS_KEY,
                aws_secret_access_key=config.S3_SECRET_KEY,
                region_name=config.S3_REGION,
                config=timeout_config
            ),
            'bucket': config.S3_BUCKET,
            'endpoint': endpoint_1 or "",
            'name': 'Cloud 1'
        }
        
        # Cloud 2 (Secondary)
        self.cloud_2 = {
            'client': boto3.client(
                's3',
                endpoint_url=endpoint_2,
                aws_access_key_id=config.S3_ACCESS_KEY_2,
                aws_secret_access_key=config.S3_SECRET_KEY_2,
                region_name=config.S3_REGION_2,
                config=timeout_config
            ),
            'bucket': config.S3_BUCKET_2,
            'endpoint': endpoint_2 or "",
            'name': 'Cloud 2'
        }
        
        # Cloud 3 (Tertiary)
        self.cloud_3 = {
            'client': boto3.client(
                's3',
                endpoint_url=endpoint_3,
                aws_access_key_id=config.S3_ACCESS_KEY_3,
                aws_secret_access_key=config.S3_SECRET_KEY_3,
                region_name=config.S3_REGION_3,
                config=timeout_config
            ),
            'bucket': config.S3_BUCKET_3,
            'endpoint': endpoint_3 or "",
            'name': 'Cloud 3'
        }
        
        # Active cloud storage
        self.active_cloud_id = config.ACTIVE_CLOUD_STORAGE
        self.media_base_url = config.MEDIA_BASE_URL.rstrip("/")
        
        # Set default client and bucket based on active cloud
        self._set_active_cloud(self.active_cloud_id)
        
        # Test connections only when explicitly enabled
        if config.S3_VALIDATE_ON_START:
            self._test_connections()
        else:
            print("[info] Skipping cloud storage connectivity checks (set S3_VALIDATE_ON_START=1 to enable)")
    
    def _set_active_cloud(self, cloud_id: int):
        """Set the active cloud storage"""
        clouds = {1: self.cloud_1, 2: self.cloud_2, 3: self.cloud_3}
        active = clouds.get(cloud_id, self.cloud_1)
        
        self.s3_client = active['client']
        self.bucket_name = active['bucket']
        self.endpoint = active['endpoint']
        self.active_cloud_name = active['name']
        self.active_cloud_id = cloud_id
    
    def _test_connections(self):
        """Test connections to all cloud storages"""
        for cloud_id, cloud in [(1, self.cloud_1), (2, self.cloud_2), (3, self.cloud_3)]:
            try:
                cloud['client'].head_bucket(Bucket=cloud['bucket'])
                print(f"[ok] Connected to {cloud['name']}: {cloud['bucket']}")
            except Exception as e:
                print(f"[warn] Could not connect to {cloud['name']}: {e}")
    
    def switch_cloud(self, cloud_id: int) -> bool:
        """Switch to a different cloud storage"""
        if cloud_id not in [1, 2, 3]:
            return False
        
        self._set_active_cloud(cloud_id)
        print(f"🔄 Switched to {self.active_cloud_name}")
        return True
    
    def get_cloud_info(self, cloud_id: int) -> dict:
        """Get information about a specific cloud"""
        clouds = {1: self.cloud_1, 2: self.cloud_2, 3: self.cloud_3}
        cloud = clouds.get(cloud_id)
        
        if not cloud:
            return None
        
        return {
            'id': cloud_id,
            'name': cloud['name'],
            'bucket': cloud['bucket'],
            'endpoint': cloud['endpoint']
        }
    
    async def upload_image(self, image_data: bytes, file_path: str, content_type: str = 'image/jpeg') -> str:
        """
        Upload image to cloud storage (async wrapper for boto3)
        
        Args:
            image_data: Image bytes
            file_path: Path in bucket (e.g., 'manga/one-piece/ch1/page1.jpg')
            content_type: MIME type
            
        Returns:
            Public URL of uploaded image
        """
        try:
            # Run blocking S3 operation in thread pool to avoid blocking event loop
            await asyncio.to_thread(
                self.s3_client.put_object,
                Bucket=self.bucket_name,
                Key=file_path,
                Body=image_data,
                ContentType=content_type
            )
            
            # Return media proxy URL (served via FastAPI /media endpoint)
            return self._build_media_url(file_path)
            
        except ClientError as e:
            print(f"❌ Error uploading to cloud storage: {e}")
            print(f"   File path: {file_path}")
            print(f"   Endpoint: {config.S3_ENDPOINT}")
            print(f"   Bucket: {self.bucket_name}")
            raise
    def _build_media_url(self, file_path: str) -> str:
        """Build public URL served through backend media proxy"""
        clean_path = file_path.lstrip("/")
        return f"{self.media_base_url}/{clean_path}"
    
    async def download_file(self, file_path: str) -> tuple[bytes, str]:
        """
        Download file bytes from active cloud storage
        Returns tuple (content_bytes, content_type)
        """
        try:
            obj = await asyncio.to_thread(
                self.s3_client.get_object,
                Bucket=self.bucket_name,
                Key=file_path
            )
            body = obj["Body"].read()
            content_type = obj.get("ContentType") or mimetypes.guess_type(file_path)[0] or "application/octet-stream"
            return body, content_type
        except ClientError as e:
            print(f"❌ Error downloading file {file_path}: {e}")
            raise
    
    async def upload_images_as_chapter(
        self,
        image_files: List[bytes],
        manga_slug: str,
        chapter_number: int
    ) -> List[str]:
        """
        Upload multiple images as a chapter
        
        Args:
            image_files: List of image bytes
            manga_slug: Manga identifier
            chapter_number: Chapter number
            
        Returns:
            List of image URLs
        """
        image_urls = []
        
        for page_num, image_data in enumerate(image_files, start=1):
            # Create file path in cloud
            file_path = f"manga/{manga_slug}/chapter_{chapter_number}/page_{page_num:03d}.jpg"
            
            # Upload to cloud
            url = await self.upload_image(
                image_data,
                file_path,
                'image/jpeg'
            )
            
            image_urls.append(url)
        
        return image_urls
    
    async def upload_pdf_as_images(
        self,
        pdf_path: str,
        manga_slug: str,
        chapter_number: int
    ) -> List[str]:
        """
        Convert PDF to images and upload to cloud storage using PyMuPDF

        Args:
            pdf_path: Path to PDF file
            manga_slug: Manga identifier (e.g., 'one-piece')
            chapter_number: Chapter number

        Returns:
            List of image URLs
        """
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise Exception(
                "PyMuPDF not installed.\n\nInstall with: pip install PyMuPDF"
            )

        try:
            # Open PDF document
            pdf_document = fitz.open(pdf_path)
            total_pages = len(pdf_document)
            print(f"Processing PDF: {total_pages} pages")

            # Prepare upload tasks
            upload_tasks = []

            # Process each page
            for page_num in range(total_pages):
                # Load page
                page = pdf_document.load_page(page_num)

                # Render page to pixmap (image)
                # matrix for scaling: 2.0 = 200% zoom for better quality
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)

                # Convert pixmap to PIL Image
                img_data = pix.tobytes("jpeg")

                # Optimize image with PIL
                img = Image.open(io.BytesIO(img_data))
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='JPEG', quality=85, optimize=True)
                img_byte_arr.seek(0)

                # Create file path in cloud
                file_path = f"manga/{manga_slug}/chapter_{chapter_number}/page_{page_num + 1:03d}.jpg"

                # Create upload task (don't await yet - we'll upload in parallel)
                task = self.upload_image(
                    img_byte_arr.getvalue(),
                    file_path,
                    'image/jpeg'
                )
                upload_tasks.append((page_num + 1, file_path, task))

            # Close PDF document
            pdf_document.close()

            # Upload all pages in parallel
            print(f"Uploading {total_pages} pages to cloud storage...")
            image_urls = []

            for page_num, file_path, task in upload_tasks:
                url = await task
                image_urls.append(url)
                print(f"Uploaded page {page_num}/{total_pages}: {file_path}")

            print(f"Successfully uploaded {total_pages} pages!")
            return image_urls

        except Exception as e:
            print(f"Error processing PDF: {e}")
            raise

    async def upload_cover_image(self, image_data: bytes, manga_slug: str) -> str:
        """
        Upload manga cover image
        
        Args:
            image_data: Image bytes
            manga_slug: Manga identifier
            
        Returns:
            Public URL of cover image
        """
        file_path = f"manga/{manga_slug}/cover.jpg"
        return await self.upload_image(image_data, file_path, 'image/jpeg')
    
    async def delete_manga_folder(self, manga_slug: str) -> bool:
        """
        Delete all files for a manga from cloud storage
        
        Args:
            manga_slug: Manga identifier
            
        Returns:
            True if successful
        """
        try:
            # List all objects with prefix
            prefix = f"manga/{manga_slug}/"
            
            print(f"🗑 Deleting cloud storage folder: {prefix}")
            
            # Run in thread pool to avoid blocking
            response = await asyncio.to_thread(
                self.s3_client.list_objects_v2,
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            if 'Contents' not in response:
                print(f"✅ No files to delete for: {manga_slug}")
                return True  # No files to delete
            
            # Delete all objects
            objects_to_delete = [{'Key': obj['Key']} for obj in response['Contents']]
            file_count = len(objects_to_delete)
            
            print(f"🗑 Deleting {file_count} files from cloud storage...")
            
            await asyncio.to_thread(
                self.s3_client.delete_objects,
                Bucket=self.bucket_name,
                Delete={'Objects': objects_to_delete}
            )
            
            print(f"✅ Deleted {file_count} files from cloud storage")
            return True
            
        except ClientError as e:
            print(f"❌ Error deleting manga folder: {e}")
            return False
    
    async def get_storage_stats(self) -> Dict:
        """
        Get storage usage statistics
        
        Returns:
            Dict with storage info:
            - total_size_bytes: Total storage used
            - total_size_mb: Total storage in MB
            - total_size_gb: Total storage in GB
            - file_count: Number of files
            - storage_limit_gb: Storage limit (default 10 GB)
            - usage_percentage: Percentage of storage used
            - available_gb: Available storage in GB
        """
        try:
            total_size = 0
            file_count = 0
            
            # List all objects in bucket
            paginator = self.s3_client.get_paginator('list_objects_v2')
            
            # Run in thread pool to avoid blocking
            pages = await asyncio.to_thread(
                lambda: list(paginator.paginate(Bucket=self.bucket_name))
            )
            
            for page in pages:
                if 'Contents' in page:
                    for obj in page['Contents']:
                        total_size += obj['Size']
                        file_count += 1
            
            # Storage limit (10 GB for free tier)
            storage_limit_bytes = 10 * 1024 * 1024 * 1024  # 10 GB
            storage_limit_gb = 10.0
            
            # Calculate usage
            total_size_gb = total_size / (1024 * 1024 * 1024)
            usage_percentage = (total_size / storage_limit_bytes) * 100
            available_gb = storage_limit_gb - total_size_gb
            
            return {
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'total_size_gb': round(total_size_gb, 2),
                'file_count': file_count,
                'storage_limit_gb': storage_limit_gb,
                'usage_percentage': round(usage_percentage, 2),
                'available_gb': round(available_gb, 2)
            }
            
        except ClientError as e:
            print(f"Error getting storage stats: {e}")
            return {
                'total_size_bytes': 0,
                'total_size_mb': 0,
                'total_size_gb': 0,
                'file_count': 0,
                'storage_limit_gb': 10.0,
                'usage_percentage': 0,
                'available_gb': 10.0
            }
    
    async def check_storage_limit(self, threshold_percentage: float = 95.0) -> tuple[bool, Dict]:
        """
        Check if storage usage is below threshold
        
        Args:
            threshold_percentage: Maximum allowed usage percentage (default 95%)
            
        Returns:
            Tuple of (can_upload: bool, stats: Dict)
        """
        stats = await self.get_storage_stats()
        can_upload = stats['usage_percentage'] < threshold_percentage
        
        return can_upload, stats
    
    async def get_all_clouds_stats(self) -> List[Dict]:
        """
        Get storage statistics for all cloud storages
        
        Returns:
            List of stats dictionaries for each cloud
        """
        all_stats = []
        
        for cloud_id in [1, 2, 3]:
            # Temporarily switch to this cloud
            original_cloud = self.active_cloud_id
            self.switch_cloud(cloud_id)
            
            # Get stats
            stats = await self.get_storage_stats()
            stats['cloud_id'] = cloud_id
            stats['cloud_name'] = self.active_cloud_name
            stats['is_active'] = (cloud_id == original_cloud)
            
            all_stats.append(stats)
            
            # Switch back to original cloud
            self.switch_cloud(original_cloud)
        
        return all_stats
    
    async def format_storage_stats_message(self, stats: Dict) -> str:
        """Format storage statistics as message"""
        
        # Determine status emoji
        if stats['usage_percentage'] < 50:
            status_emoji = "🟢"
        elif stats['usage_percentage'] < 80:
            status_emoji = "🟡"
        elif stats['usage_percentage'] < 95:
            status_emoji = "🟠"
        else:
            status_emoji = "🔴"
        
        # Warning message if near limit
        warning = ""
        if stats['usage_percentage'] >= 95:
            warning = "\n\n⚠️ <b>OGOHLANTIRISH:</b> Xotira to'lgan! Yangi manga qo'shish o'chirilgan."
        elif stats['usage_percentage'] >= 90:
            warning = "\n\n⚠️ Xotira tugamoqda. Eski mangalarni o'chirishni tavsiya qilamiz."
        
        return (
            f"{status_emoji} <b>Cloud Storage (Cloudflare R2)</b>\n\n"
            f"📊 <b>Ishlatilgan:</b> {stats['total_size_gb']} GB / {stats['storage_limit_gb']} GB\n"
            f"📈 <b>Foiz:</b> {stats['usage_percentage']}%\n"
            f"💾 <b>Bo'sh joy:</b> {stats['available_gb']} GB\n"
            f"📁 <b>Fayllar soni:</b> {stats['file_count']:,}\n\n"
            f"<i>Bepul limit: {stats['storage_limit_gb']} GB</i>"
            f"{warning}"
        )


# Global instance
cloud_storage = CloudStorageService()
