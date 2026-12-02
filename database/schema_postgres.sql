-- ============================================================
-- TaskFlow Starter - PostgreSQL 标准建表脚本
-- 用法：在 PostgreSQL (psql / DBeaver) 中执行，方便后续从 SQLite 切到 PG
-- ============================================================

-- 1. 枚举类型定义
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'user_role') THEN
        CREATE TYPE user_role AS ENUM ('USER', 'ADMIN');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'item_status') THEN
        CREATE TYPE item_status AS ENUM ('PENDING', 'IN_PROGRESS', 'COMPLETED');
    END IF;
END$$;

-- 2. 用户表 (users)
CREATE TABLE IF NOT EXISTS users (
    id            VARCHAR(36) PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name          VARCHAR(100),
    role          user_role NOT NULL DEFAULT 'USER',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. 核心业务数据表 (items)
CREATE TABLE IF NOT EXISTS items (
    id          VARCHAR(36) PRIMARY KEY,
    user_id     VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title       VARCHAR(255) NOT NULL,
    description TEXT,
    status      item_status NOT NULL DEFAULT 'PENDING',
    priority    SMALLINT NOT NULL DEFAULT 1 CHECK (priority IN (1, 2, 3)),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. 索引（贴合最左前缀原则：user_id 在前）
CREATE INDEX IF NOT EXISTS idx_items_user_status ON items (user_id, status);
CREATE INDEX IF NOT EXISTS idx_items_created_at ON items (created_at DESC);

-- 5. 自动更新 updated_at 触发器
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_items_updated_at ON items;
CREATE TRIGGER trg_items_updated_at
BEFORE UPDATE ON items
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();
