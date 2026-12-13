from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
# 作用：创建数据库连接引擎（连接池）与会话工厂（SessionLocal）

from app.core.config import settings

connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)
# 连接本地 SQLite 数据库文件（相对 backend/ 目录）
# DATABASE_URL = "sqlite:///../database/taskflow.db"

# engine = create_engine(
#     DATABASE_URL,
#     # SQLite 默认禁止跨线程使用连接，而 FastAPI 同步接口跑在线程池里，所以必须加；
#     # 换成 PG（PostgreSQL，主项目正式数据库）时原生支持多线程，届时删掉此参数即可
#     connect_args={"check_same_thread": False},
# )

# 创建数据库会话工厂（类似 MyBatis 的 SqlSessionFactory）：
# bind=engine：绑定上面的数据库引擎
# autocommit=False：关闭自动提交，必须显式 db.commit() 才落盘，出错可 rollback
# autoflush=False：关闭查询前自动刷写未提交改动，行为更可控
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    # 所有 ORM 实体类的共同父类（总登记表），User/Item 继承它后才会被识别为数据库表
    # pass 表示空类体占位
    pass


def get_db():
    db = SessionLocal()
    try:
        # yield 是生成器关键字（不是创建线程）：先把 db 借给接口函数用，
        # 等接口执行完毕（即使中途报错），Python 会自动回到这里执行 finally 关闭连接
        yield db
    finally:
        db.close()
