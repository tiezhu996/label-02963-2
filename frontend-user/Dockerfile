# 使用跨平台基础镜像 (支持 ARM64 和 AMD64)
FROM python:3.11-slim-bookworm

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV DISPLAY=:99
ENV SDL_VIDEODRIVER=x11

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb \
    x11vnc \
    novnc \
    websockify \
    supervisor \
    libsdl2-2.0-0 \
    libsdl2-image-2.0-0 \
    libsdl2-mixer-2.0-0 \
    libsdl2-ttf-2.0-0 \
    fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制游戏代码
COPY *.py ./
COPY tests/ ./tests/

# 复制启动脚本
COPY start.sh /start.sh
RUN chmod +x /start.sh

# 复制 supervisor 配置
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# 暴露端口 (noVNC web 端口)
EXPOSE 8080

# 启动服务
CMD ["/start.sh"]
