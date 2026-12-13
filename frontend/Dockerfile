# ====== 阶段 1：用 Node 容器把 Vue 源码打包成静态文件 dist/ ======
FROM node:22-alpine AS builder

WORKDIR /app

# 先拷贝依赖清单安装依赖，利用 Docker 构建缓存
COPY package.json package-lock.json ./
RUN npm ci --registry=https://registry.npmmirror.com

# 拷贝前端源码并执行生产构建
COPY . .
RUN npm run build

# ====== 阶段 2：用轻量 Nginx 托管打包好的 dist/ 并代理 /api/ ======
FROM nginx:alpine

# 替换默认 Nginx 配置（包含 SPA 路由兜底 + /api/ 反向代理）
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 只把阶段 1 构建好的静态产物拷进来，不带笨重的 node_modules
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
