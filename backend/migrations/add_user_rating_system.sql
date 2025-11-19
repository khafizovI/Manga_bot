-- Migration: add_user_rating_system.sql
-- Purpose: Add missing columns to manga, add subscription_started_at to users, and create manga_ratings table
-- Note: Uses IF NOT EXISTS to be idempotent.

-- ===== Users table changes =====
ALTER TABLE users ADD COLUMN IF NOT EXISTS subscription_started_at TIMESTAMP NULL;

-- ===== Manga table changes =====
ALTER TABLE manga ADD COLUMN IF NOT EXISTS genre TEXT;
ALTER TABLE manga ADD COLUMN IF NOT EXISTS year INTEGER;
ALTER TABLE manga ADD COLUMN IF NOT EXISTS status VARCHAR(50);
ALTER TABLE manga ADD COLUMN IF NOT EXISTS rating DOUBLE PRECISION;
ALTER TABLE manga ADD COLUMN IF NOT EXISTS rating_count INTEGER;

-- Set defaults
ALTER TABLE manga ALTER COLUMN status SET DEFAULT 'Ongoing';
ALTER TABLE manga ALTER COLUMN rating SET DEFAULT 0.0;
ALTER TABLE manga ALTER COLUMN rating_count SET DEFAULT 0;

-- Backfill existing rows
UPDATE manga SET status = 'Ongoing' WHERE status IS NULL;
UPDATE manga SET rating = 0.0 WHERE rating IS NULL;
UPDATE manga SET rating_count = 0 WHERE rating_count IS NULL;

-- ===== Manga ratings table =====
CREATE TABLE IF NOT EXISTS manga_ratings (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    manga_id INTEGER NOT NULL,
    rating INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_manga_ratings_user FOREIGN KEY (user_id) REFERENCES users(tg_id) ON DELETE CASCADE,
    CONSTRAINT fk_manga_ratings_manga FOREIGN KEY (manga_id) REFERENCES manga(id) ON DELETE CASCADE,
    CONSTRAINT uq_user_manga_rating UNIQUE (user_id, manga_id)
);
