"""
Initialize database tables
Run this script once to create all tables

Note: This only creates tables. If the database doesn't exist,
use create_database.py or drop_and_recreate_db.py instead.
"""
import asyncio
from backend.db import init_db


async def main():
    print("Creating database tables...")
    await init_db()
    print("[SUCCESS] Database tables created successfully!")


if __name__ == "__main__":
    asyncio.run(main())
