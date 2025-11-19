"""
Utility script to import existing manga files from Cloudflare R2 into Postgres.

Usage:
    source venv/bin/activate
    python import_cloud_manga.py
"""
import asyncio
from collections import defaultdict
from typing import Dict, List

import boto3
from botocore.client import Config
from sqlalchemy import select

import config
from backend.db import async_session_maker
from backend.models import Manga, Chapter


def _build_media_url(key: str) -> str:
    return f"{config.MEDIA_BASE_URL.rstrip('/')}/{key.lstrip('/')}"


def _title_from_slug(slug: str) -> str:
    return slug.replace("-", " ").title()


def _collect_objects() -> Dict[str, Dict]:
    """Scan R2 bucket and group objects by manga slug and chapter."""
    client = boto3.client(
        "s3",
        endpoint_url=config.S3_ENDPOINT,
        aws_access_key_id=config.S3_ACCESS_KEY,
        aws_secret_access_key=config.S3_SECRET_KEY,
        region_name=config.S3_REGION,
        config=Config(signature_version="s3v4"),
    )
    paginator = client.get_paginator("list_objects_v2")
    prefix = "manga/"
    slugs: Dict[str, Dict] = {}

    for page in paginator.paginate(Bucket=config.S3_BUCKET, Prefix=prefix):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            parts = key.split("/")
            if len(parts) < 3:
                continue
            _, slug, *rest = parts
            slug_info = slugs.setdefault(
                slug, {"cover": None, "chapters": defaultdict(list)}
            )
            if rest[0] == "cover.jpg":
                slug_info["cover"] = key
                continue
            if rest[0].startswith("chapter_") and len(rest) >= 2:
                chapter_str = rest[0].split("_")[-1]
                try:
                    chapter_num = int(chapter_str)
                except ValueError:
                    continue
                slug_info["chapters"][chapter_num].append(key)

    return slugs


async def _import_slug(
    slug: str, data: Dict, overwrite_description: bool = False
) -> None:
    """Create manga and chapters for a single slug."""
    async with async_session_maker() as session:
        title = _title_from_slug(slug)
        description = f"{title} (imported from Cloudflare R2)"

        result = await session.execute(select(Manga).where(Manga.title == title))
        manga = result.scalar_one_or_none()
        if manga is None:
            manga = Manga(
                title=title,
                cover_url=_build_media_url(data["cover"])
                if data.get("cover")
                else "",
                description=description,
            )
            session.add(manga)
            await session.flush()
        else:
            if overwrite_description:
                manga.description = description
            if data.get("cover"):
                manga.cover_url = _build_media_url(data["cover"])

        for chapter_num, pages in sorted(data["chapters"].items()):
            existing = await session.execute(
                select(Chapter).where(
                    Chapter.manga_id == manga.id, Chapter.number == chapter_num
                )
            )
            if existing.scalar_one_or_none():
                continue

            page_urls = [
                _build_media_url(key) for key in sorted(pages)
            ]
            chapter = Chapter(
                manga_id=manga.id,
                number=chapter_num,
                pages_manifest={"pages": page_urls},
            )
            session.add(chapter)

        await session.commit()


async def main():
    slugs = _collect_objects()
    if not slugs:
        print("No manga files found in cloud storage.")
        return

    for slug, data in slugs.items():
        await _import_slug(slug, data)
        print(f"Imported manga '{slug}'")


if __name__ == "__main__":
    asyncio.run(main())

