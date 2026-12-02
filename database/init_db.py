"""一键初始化本地 SQLite 数据库脚本（仅使用 Python 标准库，零外部依赖）。

运行方式（在项目根目录）：
    python database/init_db.py

如需清空并重建数据库：
    python database/init_db.py --reset
"""

from pathlib import Path
import sqlite3
import sys

BASE_DIR = Path(__file__).resolve().parent
SCHEMA_FILE = BASE_DIR / "schema_sqlite.sql"
DB_FILE = BASE_DIR / "taskflow.db"


def init_db(reset: bool = False) -> None:
    if reset and DB_FILE.exists():
        DB_FILE.unlink()
        print(f"已删除旧数据库文件: {DB_FILE}")

    schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")

    with sqlite3.connect(DB_FILE) as conn:
        conn.executescript(schema_sql)
        tables = [
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;"
            ).fetchall()
        ]

    print(f"数据库初始化成功: {DB_FILE}")
    print(f"已创建的表: {', '.join(tables)}")
    print("提示: 请在实现 POST /api/auth/register 接口后，通过前端 /login 页面注册你的第一个测试账号。")


if __name__ == "__main__":
    init_db(reset="--reset" in sys.argv)
