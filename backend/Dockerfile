FROM python:3.13-slim
# 基于精简版 Python 3.13 镜像

WORKDIR /app
# 相当于 cd /app，切换容器内工作目录

COPY requirements.txt .
# 先只拷贝依赖清单，充分利用 Docker 构建缓存
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
# 安装依赖（加清华源加速），RUN 表示构建镜像时在内部执行

COPY . .
# 再拷贝业务代码（第一个点是本机当前目录，第二个点是容器内 /app）

EXPOSE 8000
# 声明暴露 8000 端口（仅作文档说明，实际端口映射看 -p 或 compose 的 ports）

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
# 容器启动时默认执行的命令