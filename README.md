## How to Run

### 使用 Docker（推荐）

```bash
docker-compose up --build -d
```

访问游戏：http://localhost:8081/vnc.html

点击 "Connect" 按钮开始游戏。

停止服务：
```bash
docker-compose down
```

### 本地开发

环境要求：
- Python 3.11+
- pygame 2.5.2

安装运行：
```bash
cd frontend-user
pip install -r requirements.txt
python lianliankan.py
```

### 运行测试

```bash
cd frontend-user
python -m pytest tests/ -v
```

## Services

| 服务 | 端口 | 描述 |
|------|------|------|
| frontend-user | 8081 | 连连看游戏（通过 noVNC 网页访问） |

## 测试账号

这是一个单机游戏，无需登录。

## 题目内容

帮我用python做一个连连看的小游戏

---

## 游戏介绍

连连看是一款经典的消除类益智游戏。

### 游戏规则

1. 棋盘上有成对的方块，每对方块带有相同的符号（A-L）
2. 点击两个相同符号的方块进行选择
3. 如果两个方块可以用最多两个拐角的路径连接，它们将被消除
4. 连接路径不能穿过其他方块
5. 消除所有方块即可获胜
6. 如果没有可消除的方块，游戏会提示

### 操作方式

- 鼠标左键：选择方块
- 点击 "Restart" 按钮或按 R 键：重新开始游戏

### 游戏特色

- 12 种不同颜色的方块类型
- 连击系统：2 秒内连续消除可获得额外分数
- 消除成功时的粒子特效
- 悬停和选中动画效果
- 渐变背景和现代化 UI 设计

## 项目结构

```
.
├── docker-compose.yml
├── .gitignore
├── README.md
└── frontend-user/
    ├── Dockerfile
    ├── requirements.txt
    ├── start.sh
    ├── supervisord.conf
    ├── lianliankan.py      # 入口文件，包含错误处理
    ├── game.py             # 主游戏逻辑
    ├── board.py            # 棋盘状态和连接判断逻辑
    ├── renderer.py         # UI 渲染
    ├── particle.py         # 粒子特效
    ├── config.py           # 游戏配置
    └── tests/
        ├── __init__.py
        ├── test_board.py
        └── test_connection.py
```

## 技术栈

- Python 3.11
- Pygame 2.5.2
- Docker + noVNC 实现浏览器访问
- 跨平台支持（ARM64 / AMD64）
