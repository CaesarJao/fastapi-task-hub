"""FastAPI 后端极简入口骨架（业务接口与数据库逻辑留给你自己实现）。

启动命令（在 backend/ 目录下）：
    uvicorn app.main:app --reload --port 8000

接口规范请查看根目录的 API_SPEC.md。
"""
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User

from app.api.auth import router as auth_router
from app.api.items import router as items_router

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
@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    user_count = db.scalar(select(func.count(User.id)))
    return {
        "code": 200,
        "data": {"status": "ok", "user_count": user_count},
        "message": "success",
    }
# TODO 2: 注册全局异常处理器，统一返回 {"code": ..., "data": None, "message": ...}
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "data": None, "message": str(exc.detail)},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"code": 422, "data": None, "message": "请求参数格式有误"},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"code": 500, "data": None, "message": "服务器内部错误"},
    )
# TODO 3: 挂载认证路由 app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
# TODO 4: 挂载业务路由 app.include_router(items_router, prefix="/api/items", tags=["Items"])
app.include_router(items_router, prefix="/api/items", tags=["Items"])
