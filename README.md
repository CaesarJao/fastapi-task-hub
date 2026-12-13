# TaskFlow Starter — 全栈练习项目（前端 + 数据库 + 接口契约已就绪）

> 本项目为你的学习路线全栈练手项目：
> - **已为你建好**：Vue 3 前端（`frontend/`）、SQLite & PostgreSQL 标准建表脚本（`database/`）、完整 RESTful 接口规范（[API_SPEC.md](API_SPEC.md)）和后端空骨架（`backend/`）。
> - **留给你自己写**：使用 **Python + FastAPI + SQLAlchemy 2.0 + Pydantic v2 + PyJWT** 实现 `backend/` 中的所有接口与业务逻辑。

---

## 目录结构

```text
taskflow-starter/
├── README.md                    # 本文件：启动指南与后端开发顺序
├── API_SPEC.md                  # 完整 API 接口契约规范（必读！）
├── database/
│   ├── schema_sqlite.sql        # SQLite 标准建表 SQL（本地零配置）
│   ├── schema_postgres.sql      # PostgreSQL 标准建表 SQL（后续切 PG 用）
│   └── init_db.py               # 一键初始化本地 SQLite 数据库（生成 database/taskflow.db）
├── backend/                     # 后端目录（留给你自己实现 FastAPI + SQLAlchemy）
│   ├── README.md                # 后端开发步骤与验收清单
│   ├── requirements.txt         # 推荐 Python 依赖
│   ├── .env.example             # 环境变量模板
│   └── app/
│       └── main.py              # 极简入口骨架（仅含 CORS 配置与 TODO）
└── frontend/                    # Vue 3 + Vite 前端（已完整实现，可直接联调）
    ├── package.json
    ├── vite.config.js           # 已配置 /api 代理转发至 http://127.0.0.1:8000
    ├── index.html
    └── src/
        ├── api/                 # API 请求封装（client.js / auth.js / items.js）
        ├── components/          # 弹窗表单 & Toast 组件
        ├── router/              # 路由与全局登录守卫
        └── views/               # 登录注册页 (/login) & 主工作台 (/dashboard)
```

---

## 一键 Docker Compose 部署（推荐 · 生产架构）

已编排完整三容器架构：**浏览器 → Nginx (8080) → FastAPI (8000) → PostgreSQL / pgvector (5432)**。

```powershell
# 一键构建并启动前端、后端、PostgreSQL（首次自动建表 + 数据卷持久化）
docker compose up -d --build

# 查看容器健康状态
docker compose ps

# 重启服务验证持久化
docker compose restart
```

- 前端入口：`http://localhost:8080`（Nginx 静态托管 + `/api/` 反向代理，已关闭代理缓冲兼容 SSE）
- 后端 Swagger 文档：`http://localhost:8000/docs`
- PostgreSQL 连接（DBeaver）：`localhost:5432`，库名/用户 `taskflow`，密码 `taskflow_password_123`

### 常见排障记录
1. **`Bind for 0.0.0.0:8000 failed: port is already allocated`**：宿主机已有本地 `uvicorn` 或旧容器占用 8000 端口，先用 `docker ps` + `docker rm -f <id>` 或停掉本地进程后再 `docker compose up -d`。
2. **PostgreSQL 报 `DatatypeMismatch (user_role vs character varying)`**：PG 原生 `ENUM` 类型校验比 SQLite 严格，在 `models.py` 中使用 SQLAlchemy `Enum("USER", "ADMIN", name="user_role")` 即可同时兼容 PG 与 SQLite。

---

## 本地非容器启动（开发调试）

### 1. 初始化本地 SQLite 数据库（零配置，无需安装数据库服务）

```powershell
python database/init_db.py
```

运行后会生成 `database/taskflow.db`，并创建好 `users` 和 `items` 两张表。

> 如果你已经按 W1 计划装好了 PostgreSQL，也可以直接在 DBeaver 或 `psql` 中执行 `database/schema_postgres.sql`。

### 2. 启动前端（Vue 3 + Vite）

```powershell
cd frontend
npm install
npm run dev
```

前端默认运行在 `http://localhost:5173`，所有 `/api/*` 请求会自动代理转发到你的 FastAPI 后端 `http://127.0.0.1:8000`。

### 3. 启动你自己的后端（FastAPI）

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

启动后访问 `http://127.0.0.1:8000/docs` 即可看到 Swagger 文档，并与前端联调。

---

## 推荐的后端实现顺序（写通一个，前端立即可测一个）

1. **`GET /api/health`**：返回健康状态 → 登录页右上角指示灯变绿
2. **SQLAlchemy Models + `get_db` 依赖**：映射 `users` 和 `items` 两张表
3. **统一响应格式 & 全局异常处理**：确保正常/报错都返回 `{ "code": ..., "data": ..., "message": ... }`
4. **认证模块**：`POST /api/auth/register` → `POST /api/auth/login` → JWT 依赖 `get_current_user` → `GET /api/auth/me`
5. **业务模块**：`POST /api/items` → `GET /api/items`（分页/筛选/搜索）→ `PATCH /api/items/:id` → `DELETE /api/items/:id`

详细字段和返回示例请严格对照 [API_SPEC.md](API_SPEC.md)。
