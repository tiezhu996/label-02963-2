#!/bin/bash

# 启动虚拟显示器
Xvfb :99 -screen 0 800x600x24 &
sleep 2

# 启动 VNC 服务器
x11vnc -display :99 -forever -shared -rfbport 5900 -nopw &
sleep 1

# 启动 noVNC (web 访问)
websockify --web=/usr/share/novnc/ 8080 localhost:5900 &
sleep 1

# 启动游戏
cd /app
python lianliankan.py
