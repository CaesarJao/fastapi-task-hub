from typing import Literal
from pydantic import BaseModel, Field

# Literal 表示“枚举字面量限制”：规定该字段的值只能是这 3 个字符串之一，乱传别的会被 Pydantic 拦截报 422
ItemStatus = Literal["PENDING", "IN_PROGRESS", "COMPLETED"]


class ItemCreate(BaseModel):
    # 标题长度控制：最少 1 个字符、最多 200 个字符（防止传空串）
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    # default=1：不传默认是 1；ge=1 (greater or equal >= 1)；le=3 (less or equal <= 3)，即只允许 1/2/3
    priority: int = Field(default=1, ge=1, le=3)
    # 类型为上面定义的 ItemStatus（只能是 3 个合法状态之一），新建时前端不传则默认 "PENDING"
    status: ItemStatus = "PENDING"


class ItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: ItemStatus | None = None
    priority: int | None = Field(default=None, ge=1, le=3)