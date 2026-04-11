# 国内/受限网络可用镜像前缀（与 docker.1ms.run 等 registry-mirrors 二选一即可）
FROM docker.1ms.run/library/python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制代码
COPY . .

# 创建数据目录
RUN mkdir -p /app/data

# 暴露端口
EXPOSE 5000

# 生产用 Gunicorn（本地开发仍可用: python app.py）
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app"]
