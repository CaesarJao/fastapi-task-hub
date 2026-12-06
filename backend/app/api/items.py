from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import Item, User
from app.schemas.item import ItemCreate, ItemUpdate

router = APIRouter()


def serialize_item(item: Item) -> dict:
    """把 ORM 对象转成返回给前端的字典"""
    return {
        "id": item.id,
        "user_id": item.user_id,
        "title": item.title,
        "description": item.description,
        "status": item.status,
        "priority": item.priority,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


@router.get("")
def list_items(
    status: str | None = None,
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. 动态组装 WHERE 查询条件列表：
    # 第一条固定按 user_id 隔离数据（只查当前登录用户自己的任务，不是按任务 id 查）
    # 下面如果前端传了 status 或 search，就用 .append() 动态追加更多 AND 条件
    conditions = [Item.user_id == current_user.id]
    if status:
        conditions.append(Item.status == status)
    if search:
        kw = f"%{search.strip()}%"
        conditions.append(or_(Item.title.ilike(kw), Item.description.ilike(kw)))

    # 2. 查筛选后的总数 + 分页数据
    # *conditions 把列表解包成多个 AND 条件；order_by 按创建时间倒序（最新在前）；
    # offset((page-1)*limit).limit(limit) 是标准分页（如第2页每页10条 -> 跳过前10条取10条）；
    # db.scalars(...).all() 执行 SQL 并直接返回 Item 对象列表
    total = db.scalar(select(func.count(Item.id)).where(*conditions)) or 0
    rows = db.scalars(
        select(Item)
        .where(*conditions)
        .order_by(Item.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    ).all()

    # 3. 查当前用户的全量状态统计（给顶部 4 张统计卡片用）
    status_rows = db.execute(
        select(Item.status, func.count(Item.id))
        .where(Item.user_id == current_user.id)
        .group_by(Item.status)
    ).all()
    counts = {s: c for s, c in status_rows}

    return {
        "code": 200,
        "data": {
            "items": [serialize_item(item) for item in rows],
            "total": total,
            "page": page,
            "limit": limit,
            "stats": {
                "total": sum(counts.values()),
                "pending": counts.get("PENDING", 0),
                "in_progress": counts.get("IN_PROGRESS", 0),
                "completed": counts.get("COMPLETED", 0),
            },
        },
        "message": "success",
    }


@router.post("")
def create_item(
    req: ItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = Item(
        user_id=current_user.id,
        title=req.title,
        description=req.description,
        priority=req.priority,
        status=req.status,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"code": 200, "data": serialize_item(item), "message": "创建成功"}


@router.patch("/{item_id}")
def update_item(
    item_id: str,
    req: ItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="记录不存在")
    if item.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作该记录")

    # 只更新前端实际传入的字段
    for key, value in req.model_dump(exclude_unset=True).items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return {"code": 200, "data": serialize_item(item), "message": "更新成功"}


@router.delete("/{item_id}")
def delete_item(
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="记录不存在")
    if item.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作该记录")

    db.delete(item)
    db.commit()
    return {"code": 200, "data": {"id": item_id}, "message": "删除成功"}