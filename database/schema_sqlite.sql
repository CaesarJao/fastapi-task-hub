-- ============================================================
-- TaskFlow Starter - SQLite 标准建表脚本
-- 用法：运行 `python database/init_db.py` 自动执行本脚本
-- ============================================================

PRAGMA foreign_keys = ON;

-- ------------------------------------------------------------
-- 1. 用户表 (users)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            TEXT PRIMARY KEY,                                          -- UUID 字符串
    email         TEXT NOT NULL UNIQUE,                                      -- 登录邮箱（唯一）
    password_hash TEXT NOT NULL,                                             -- bcrypt 加密后的密码
    name          TEXT,                                                      -- 用户昵称（可空）
    role          TEXT NOT NULL DEFAULT 'USER' CHECK (role IN ('USER', 'ADMIN')), -- 角色权限
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP                -- 注册时间
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users (email);

-- ------------------------------------------------------------
-- 2. 核心业务数据表 (items)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS items (
    id          TEXT PRIMARY KEY,                                            -- UUID 字符串
    user_id     TEXT NOT NULL,                                               -- 所属用户 ID
    title       TEXT NOT NULL,                                               -- 标题 / 名称
    description TEXT,                                                        -- 详细描述（可空）
    status      TEXT NOT NULL DEFAULT 'PENDING'
                CHECK (status IN ('PENDING', 'IN_PROGRESS', 'COMPLETED')),   -- 状态枚举
    priority    INTEGER NOT NULL DEFAULT 1
                CHECK (priority IN (1, 2, 3)),                               -- 优先级: 1-低, 2-中, 3-高
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,                 -- 创建时间
    updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,                 -- 最后更新时间
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- 常用查询索引：按用户查列表、按状态筛选、按创建时间排序
CREATE INDEX IF NOT EXISTS idx_items_user_id ON items (user_id);
CREATE INDEX IF NOT EXISTS idx_items_user_status ON items (user_id, status);
CREATE INDEX IF NOT EXISTS idx_items_created_at ON items (created_at DESC);

-- 自动维护 updated_at 字段的触发器
CREATE TRIGGER IF NOT EXISTS trg_items_updated_at
AFTER UPDATE ON items
FOR EACH ROW
WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE items SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
