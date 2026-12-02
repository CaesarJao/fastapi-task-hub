# Backend 开发指引（留给你自己实现）

所有接口的输入、输出、状态码和错误格式请严格参考根目录的 [API_SPEC.md](../API_SPEC.md)。

## 推荐目录结构（贴合 W1 路线里的分层规范）

```text
backend/
├── requirements.txt
├── .env.example
└── app/
    ├── main.py              # FastAPI 实例、CORS、路由挂载、全局异常处理
    ├── core/
    │   ├── config.py        # 用 pydantic-settings 读取 .env 配置
    │   ├── database.py      # SQLAlchemy 2.0 Engine、SessionLocal、Base、get_db
    │   └── security.py      # bcrypt 密码加密/校验 + JWT 签发/解析
    ├── models/
    │   ├── user.py          # User ORM 模型（对应 users 表）
    │   └── item.py          # Item ORM 模型（对应 items 表）
    ├── schemas/
    │   ├── response.py      # 统一响应模型 { code, data, message }
    │   ├── auth.py          # RegisterRequest, LoginRequest, UserOut
    │   └── item.py          # ItemCreate, ItemUpdate, ItemOut
    ├── api/
    │   ├── deps.py          # get_current_user 鉴权依赖
    │   ├── auth.py          # /api/auth/register, /login, /me
    │   └── items.py         # /api/items CRUD
    └── services/            # 业务逻辑层（可选，推荐练手分层）
```

## 自检清单（每完成一项就去前端点一下验收）

- [ ] 1. `GET /api/health` 返回 `{ "code": 200, "data": { "status": "ok" }, "message": "success" }`
- [ ] 2. 配置 SQLAlchemy 2.0 连接 `../database/taskflow.db`（或 PostgreSQL）并写好 `User` / `Item` 模型
- [ ] 3. 编写全局异常处理（`HTTPException` / `RequestValidationError` / 兜底 `Exception` 均返回统一 JSON）
- [ ] 4. 实现 `POST /api/auth/register`（校验邮箱唯一 + bcrypt 哈希 + 签发 7 天 JWT）
- [ ] 5. 实现 `POST /api/auth/login`（校验密码 + 签发 7 天 JWT）
- [ ] 6. 实现鉴权依赖 `get_current_user` 和 `GET /api/auth/me`
- [ ] 7. 实现 `POST /api/items`（创建归属于当前用户的记录）
- [ ] 8. 实现 `GET /api/items`（支持 `status` 筛选、`search` 模糊搜索、`page`/`limit` 分页 + `stats` 统计）
- [ ] 9. 实现 `PATCH /api/items/{id}`（校验归属权后局部更新）
- [ ] 10. 实现 `DELETE /api/items/{id}`（校验归属权后删除）
