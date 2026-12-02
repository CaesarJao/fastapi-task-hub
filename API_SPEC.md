# RESTful API 接口契约规范 (API Spec)

> 前端（`frontend/src/api/`）已经严格按照本规范编写好请求与解析逻辑。
> 你在 `backend/` 中用 FastAPI 实现以下接口后，即可直接与前端完成联调。

---

## 1. 通用约定

- **后端默认地址**：`http://127.0.0.1:8000`（前端 Vite 已自动代理 `/api` → `http://127.0.0.1:8000`）
- **数据格式**：请求体与响应体均为 `application/json; charset=utf-8`
- **鉴权方式**：需要登录的接口在请求头携带：
  ```http
  Authorization: Bearer <jwt_token>
  ```
- **统一响应结构**：
  ```json
  {
    "code": 200,
    "data": {},
    "message": "success"
  }
  ```
- **常用错误响应（HTTP 状态码与业务 `code` 保持一致）**：

| HTTP 状态码 | 场景 | 示例响应 |
|---|---|---|
| `400` | 参数校验失败 / 业务校验失败（如邮箱已注册） | `{ "code": 400, "data": null, "message": "该邮箱已被注册" }` |
| `401` | 未携带 Token / Token 无效或过期 / 账号密码错误 | `{ "code": 401, "data": null, "message": "未登录或登录已过期" }` |
| `403` | 无权操作他人的数据 | `{ "code": 403, "data": null, "message": "无权操作该记录" }` |
| `404` | 资源不存在 | `{ "code": 404, "data": null, "message": "记录不存在" }` |
| `500` | 服务器内部异常 | `{ "code": 500, "data": null, "message": "服务器内部错误" }` |

> 提示：前端会自动兼容读取 `message` 或 `msg` 字段，且收到 `401` 时会自动清除本地 Token 并跳回 `/login`。

---

## 2. 健康检查接口（用于确认后端服务已启动）

### `GET /api/health`
- **鉴权**：不需要
- **成功响应 (`200`)**：
  ```json
  {
    "code": 200,
    "data": { "status": "ok" },
    "message": "success"
  }
  ```

---

## 3. 认证模块 (`/api/auth`)

### 3.1 用户注册：`POST /api/auth/register`
- **鉴权**：不需要
- **请求体**：
  ```json
  {
    "email": "alice@example.com",
    "password": "password123",
    "name": "Alice"
  }
  ```
  - `email`: 必填，有效邮箱格式，数据库内唯一
  - `password`: 必填，长度 ≥ 6（入库前必须使用 `bcrypt` 哈希加密，严禁明文存储）
  - `name`: 可选，用户昵称
- **成功响应 (`200` 或 `201`)**：
  ```json
  {
    "code": 200,
    "data": {
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "user": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "alice@example.com",
        "name": "Alice",
        "role": "USER",
        "created_at": "2026-12-01T14:30:00Z"
      }
    },
    "message": "注册成功"
  }
  ```
- **异常情况**：邮箱已存在时返回 `400`。

---

### 3.2 用户登录：`POST /api/auth/login`
- **鉴权**：不需要
- **请求体**：
  ```json
  {
    "email": "alice@example.com",
    "password": "password123"
  }
  ```
- **处理逻辑**：
  1. 根据 `email` 查询用户
  2. 使用 `bcrypt` 校验 `password` 与 `password_hash`
  3. 校验通过，签发有效期为 **7 天** 的 JWT Token（payload 建议包含 `sub: user.id`、`exp`）
- **成功响应 (`200`)**：
  ```json
  {
    "code": 200,
    "data": {
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "user": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "alice@example.com",
        "name": "Alice",
        "role": "USER",
        "created_at": "2026-12-01T14:30:00Z"
      }
    },
    "message": "登录成功"
  }
  ```
- **异常情况**：邮箱不存在或密码错误时返回 `401`（`邮箱或密码错误`）。

---

### 3.3 获取当前用户资料：`GET /api/auth/me`
- **鉴权**：**需要** `Authorization: Bearer <token>`
- **成功响应 (`200`)**：
  ```json
  {
    "code": 200,
    "data": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "alice@example.com",
      "name": "Alice",
      "role": "USER",
      "created_at": "2026-12-01T14:30:00Z"
    },
    "message": "success"
  }
  ```
  > 注意：**绝对不要**在任何接口中返回 `password_hash` 字段！

---

## 4. 核心业务模块 (`/api/items`)

> 本模块**所有接口均需要登录鉴权**，并且只能查询和操作 `item.user_id == current_user.id` 的记录。

### 枚举值约定
- `status`: `"PENDING"`（待处理） | `"IN_PROGRESS"`（进行中） | `"COMPLETED"`（已完成），默认 `"PENDING"`
- `priority`: `1`（低） | `2`（中） | `3`（高），默认 `1`

---

### 4.1 分页查询列表：`GET /api/items`
- **鉴权**：**需要**
- **Query 参数**：
  - `status` (string, 可选)：按状态筛选，如 `PENDING` / `IN_PROGRESS` / `COMPLETED`；不传或为空表示全部
  - `search` (string, 可选)：模糊搜索 `title` 或 `description`
  - `page` (int, 可选，默认 `1`)：页码，从 1 开始
  - `limit` (int, 可选，默认 `10`)：每页条数
- **示例请求**：`GET /api/items?status=PENDING&page=1&limit=10&search=FastAPI`
- **成功响应 (`200`)**：
  ```json
  {
    "code": 200,
    "data": {
      "items": [
        {
          "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
          "user_id": "550e8400-e29b-41d4-a716-446655440000",
          "title": "实现 FastAPI 用户登录接口",
          "description": "使用 bcrypt 校验密码并签发 7 天 JWT",
          "status": "IN_PROGRESS",
          "priority": 3,
          "created_at": "2026-12-01T14:35:00Z",
          "updated_at": "2026-12-01T14:40:00Z"
        }
      ],
      "total": 1,
      "page": 1,
      "limit": 10,
      "stats": {
        "total": 5,
        "pending": 2,
        "in_progress": 2,
        "completed": 1
      }
    },
    "message": "success"
  }
  ```
  > 说明：`stats` 为当前用户的全量状态统计（不受当前筛选条件影响），用于工作台顶部统计卡片。如果初期你还没写 `stats`，前端会自动退化为基于当前列表统计，等你补上 `stats` 后会自动展示精确总数。

---

### 4.2 创建记录：`POST /api/items`
- **鉴权**：**需要**
- **请求体**：
  ```json
  {
    "title": "学习 SQLAlchemy 2.0",
    "description": "完成 User 和 Item 模型映射与外键关联",
    "priority": 2
  }
  ```
  - `title`: 必填，非空字符串
  - `description`: 可选，字符串或 `null`
  - `priority`: 可选，整数 `1 | 2 | 3`，默认 `1`
  - `status`: 可选，默认 `"PENDING"`
- **成功响应 (`200` 或 `201`)**：
  ```json
  {
    "code": 200,
    "data": {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "学习 SQLAlchemy 2.0",
      "description": "完成 User 和 Item 模型映射与外键关联",
      "status": "PENDING",
      "priority": 2,
      "created_at": "2026-12-01T14:35:00Z",
      "updated_at": "2026-12-01T14:35:00Z"
    },
    "message": "创建成功"
  }
  ```

---

### 4.3 局部更新记录：`PATCH /api/items/{id}`
- **鉴权**：**需要**（必须校验记录归属权 `item.user_id == current_user.id`）
- **请求体（所有字段均可选，仅更新传入的字段）**：
  ```json
  {
    "title": "新标题",
    "description": "新描述",
    "status": "COMPLETED",
    "priority": 3
  }
  ```
- **成功响应 (`200`)**：
  ```json
  {
    "code": 200,
    "data": {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "新标题",
      "description": "新描述",
      "status": "COMPLETED",
      "priority": 3,
      "created_at": "2026-12-01T14:35:00Z",
      "updated_at": "2026-12-01T15:00:00Z"
    },
    "message": "更新成功"
  }
  ```
- **异常情况**：记录不存在返回 `404`；属于其他用户返回 `403`。

---

### 4.4 删除记录：`DELETE /api/items/{id}`
- **鉴权**：**需要**（必须校验记录归属权 `item.user_id == current_user.id`）
- **成功响应 (`200`)**：
  ```json
  {
    "code": 200,
    "data": { "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890" },
    "message": "删除成功"
  }
  ```
- **异常情况**：记录不存在返回 `404`；属于其他用户返回 `403`。
