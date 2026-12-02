"""FastAPI 后端极简入口骨架（业务接口与数据库逻辑留给你自己实现）。

启动命令（在 backend/ 目录下）：
    uvicorn app.main:app --reload --port 8000

接口规范请查看根目录的 API_SPEC.md。
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="TaskFlow Starter API",
    version="0.1.0",
    description="前端与数据库已就绪，请按 API_SPEC.md 实现本后端服务。",
)

# 允许本地 Vue 前端跨域访问（前端开发默认端口 5173）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# TODO 1: 实现 GET /api/health，返回 {"code": 200, "data": {"status": "ok"}, "message": "success"}
# TODO 2: 注册全局异常处理器，统一返回 {"code": ..., "data": None, "message": ...}
# TODO 3: 挂载认证路由 app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
# TODO 4: 挂载业务路由 app.include_router(items_router, prefix="/api/items", tags=["Items"])
