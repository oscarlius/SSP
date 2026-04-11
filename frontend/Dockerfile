# 使用轻量级 nginx 镜像
FROM docker.1ms.run/library/nginx:alpine

# 复制构建好的静态文件到 nginx 目录
COPY dist /usr/share/nginx/html

# 复制 nginx 配置文件
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
