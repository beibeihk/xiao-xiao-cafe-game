# 小小咖啡厅 / Tiny Cafe Game

一个使用 **Python + Pygame** 编写的咖啡厅经营小游戏。你需要在有限时间内接待顾客、制作餐品、上菜收款、清理桌面，并通过服务质量提升声誉与收入。

An arcade-style cafe management game built with **Python + Pygame**. Serve guests, cook food, deliver correct orders, collect payments, and keep tables clean before the day ends.

---

## 中文说明

### 游戏特色
- 顾客系统：顾客会经历入座、点单、等餐、用餐、买单、离店等状态。
- 耐心与满意度：等待越久耐心越低，影响满意度和小费。
- 小费系统：满意度高可获得额外小费。
- 声誉系统：成功收款会提升声誉，声誉越高顾客来得越快。
- 每日经营循环：每天有时间限制，日结时会扣除租金并进入下一天。
- 视觉反馈：包含动画、浮动文字、进度条和粒子效果。

### 核心玩法循环
1. 点击右侧厨房工作台开始制作（会先扣除成本）。
2. 点击待取餐区的成品，拿起食物。
3. 点击对应顾客的桌位完成上菜。
4. 顾客用餐结束后再次点击该桌收款（可能包含小费）。
5. 桌面变脏后点击清理，否则新顾客无法入座。

### 操作说明
- 鼠标左键：主要交互（开始游戏、制作、取餐、上菜、收款、清理）
- `Space`：暂停 / 继续
- `Esc`：游戏中返回菜单；菜单界面退出游戏

### 运行环境与安装
- Python 3.10+（推荐）
- 依赖：`pygame`

```bash
pip install pygame
```

### 启动游戏
```bash
python cafe_game.py
```

### 项目结构
```text
.
├─ cafe_game.py   # 游戏主程序
└─ README.md      # 项目说明文档
```

### 经营机制（与当前代码一致）
- 初始资金：`200`
- 初始声誉：`50`
- 初始天数：`1`
- 每天时长：`1800` 帧（60 FPS 下约 30 秒）
- 顾客刷新间隔：`max(60, 180 - reputation)`
- 成功收款：声誉 `+3`（上限 100）
- 小费规则：
  - 耐心比例 > 80%：小费约为餐品价格的 25%
  - 耐心比例 > 50%：小费约为餐品价格的 10%
  - 否则：无小费
- 日结租金：每天结束后扣 `50 + day * 10`

### 游玩提示
- 优先处理“等待点单/等餐”顾客，避免耐心见底离店。
- 先看顾客气泡中的餐品图标，再取餐上菜，可减少错单。
- 及时清理脏桌可保持客流不断。

### 常见问题
- 无法安装 `pygame`：先升级 pip 后重试：`python -m pip install --upgrade pip`
- 运行时报音频设备错误（部分环境）：可尝试设置 `SDL_AUDIODRIVER=dummy` 后再启动
- 中文/Emoji 显示异常：请确认系统安装中文字体与 Emoji 字体

---

## English

### Features
- Customer lifecycle: seat -> order -> wait -> eat -> pay -> leave.
- Patience and satisfaction affect outcomes.
- Tip system based on service speed.
- Reputation system increases customer flow.
- Day cycle with rent deduction at end of each day.
- Visual feedback: animation, floating texts, progress bars, particles.

### Core Gameplay Loop
1. Click a kitchen station to start cooking (cost is deducted first).
2. Click cooked food in the pickup area to hold it.
3. Click the correct customer/table to serve.
4. Click again when the customer is ready to pay (tips possible).
5. Clean dirty tables so new customers can sit.

### Controls
- Left mouse button: all core interactions
- `Space`: pause/resume
- `Esc`: back to menu (in-game) / quit (from menu)

### Requirements & Install
- Python 3.10+ (recommended)
- Dependency: `pygame`

```bash
pip install pygame
```

### Run
```bash
python cafe_game.py
```

### Current Gameplay Values (from code)
- Starting money: `200`
- Starting reputation: `50`
- Day length: `1800` frames (~30s at 60 FPS)
- Customer spawn interval: `max(60, 180 - reputation)`
- Reputation gain on successful payment: `+3` (cap 100)
- Tip rules:
  - Patience ratio > 80%: ~25% of dish price
  - Patience ratio > 50%: ~10% of dish price
  - Otherwise: no tip
- Daily rent: `50 + day * 10`

### Notes
- The script currently initializes 4 kitchen stations from the menu list.
- The full menu list contains additional items for future expansion.

---

## License
This project currently has no explicit open-source license. Add one if you plan to distribute or accept contributions.
