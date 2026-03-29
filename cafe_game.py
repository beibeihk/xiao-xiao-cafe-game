# -*- coding: utf-8 -*-
"""
☕ 小小咖啡厅 - 经营模拟游戏
使用 Pygame 制作，包含完整的经营系统
"""

import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional

# 初始化 Pygame
pygame.init()
pygame.mixer.init()

# 游戏常量
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# 颜色定义
COLORS = {
    'bg': (255, 248, 240),        # 米白色背景
    'floor': (245, 235, 220),     # 地板色
    'table': (139, 90, 43),       # 深木色桌子
    'chair': (160, 82, 45),       # 椅子色
    'wall': (255, 245, 238),      # 墙壁色
    'counter': (101, 67, 33),     # 柜台色
    'text': (60, 40, 20),         # 深褐色文字
    'money': (255, 215, 0),       # 金币色
    'happy': (255, 200, 100),     # 开心表情
    'neutral': (255, 220, 150),   # 一般表情
    'angry': (255, 120, 100),     # 生气表情
    'green': (100, 200, 100),     # 绿色按钮
    'red': (220, 80, 80),         # 红色按钮
    'blue': (100, 150, 255),      # 蓝色
    'pink': (255, 182, 193),      # 粉色
    'brown': (101, 67, 33),       # 棕色
    'cream': (255, 253, 208),     # 奶油色
    'black': (30, 30, 30),        # 黑色
    'white': (255, 255, 255),     # 白色
    'orange': (255, 165, 0),      # 橙色
    'purple': (186, 85, 211),     # 紫色
}


class MenuItem:
    """菜单项"""
    def __init__(self, name: str, price: int, cost: int, cook_time: int, emoji: str, color: Tuple[int, int, int]):
        self.name = name
        self.price = price
        self.cost = cost
        self.cook_time = cook_time
        self.emoji = emoji
        self.color = color
        self.unlocked = True


MENU_ITEMS = [
    MenuItem("美式咖啡", 25, 8, 60, "☕", (101, 67, 33)),
    MenuItem("拿铁咖啡", 35, 12, 90, "🥛", (255, 248, 220)),
    MenuItem("卡布奇诺", 40, 15, 100, "🍵", (210, 180, 140)),
    MenuItem("芝士蛋糕", 45, 18, 120, "🍰", (255, 228, 225)),
    MenuItem("巧克力蛋糕", 50, 20, 130, "🍫", (139, 69, 19)),
    MenuItem("蓝莓麦芬", 30, 10, 80, "🧁", (138, 43, 226)),
    MenuItem("三明治", 35, 12, 90, "🥪", (255, 250, 205)),
    MenuItem("水果沙拉", 40, 15, 70, "🥗", (255, 182, 193)),
]


class CustomerState(Enum):
    """顾客状态"""
    WAITING_TO_ORDER = 0
    WAITING_FOR_FOOD = 1
    EATING = 2
    PAYING = 3
    LEAVING = 4
    WAITING_FOR_SEAT = 5


class Customer:
    """顾客类"""
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.target_x = x
        self.target_y = y
        self.state = CustomerState.WAITING_FOR_SEAT
        self.patience = 100.0
        self.max_patience = 100.0
        self.order: Optional[MenuItem] = None
        self.order_time = 0
        self.eat_time = 0
        self.satisfaction = 100
        self.skin_tone = random.choice([
            (255, 220, 177), (255, 205, 160), (240, 180, 140),
            (200, 150, 120), (180, 120, 90), (140, 90, 60)
        ])
        self.shirt_color = random.choice([
            (255, 100, 100), (100, 150, 255), (100, 200, 100),
            (255, 200, 100), (200, 100, 200), (100, 200, 200),
            (255, 150, 100), (150, 100, 255)
        ])
        self.hair_color = random.choice([
            (30, 30, 30), (80, 50, 30), (200, 150, 100),
            (150, 100, 50), (100, 80, 60)
        ])
        self.hair_style = random.randint(0, 2)
        self.tip = 0
        self.bounce_offset = 0
        self.bounce_speed = 0.2
        self.table = None
        
    def update(self):
        """更新顾客状态"""
        # 移动逻辑
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        if dist > 2:
            self.x += dx * 0.08
            self.y += dy * 0.08
        
        # 等待时的弹跳动画
        if self.state in [CustomerState.WAITING_TO_ORDER, CustomerState.WAITING_FOR_FOOD]:
            self.bounce_offset = math.sin(pygame.time.get_ticks() * 0.005) * 3
            self.patience -= 0.12
            if self.patience <= 0:
                self.state = CustomerState.LEAVING
                self.satisfaction = 0
        else:
            self.bounce_offset = 0
                
    def get_expression(self) -> str:
        """根据耐心值返回表情"""
        if self.patience > 70:
            return "😊"
        elif self.patience > 40:
            return "😐"
        elif self.patience > 20:
            return "😠"
        else:
            return "😡"
            
    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """绘制顾客"""
        draw_y = self.y + self.bounce_offset
        
        # 阴影
        pygame.draw.ellipse(screen, (200, 200, 200, 100), 
                          (self.x - 20, self.y + 25, 40, 15))
        
        # 身体
        body_rect = pygame.Rect(self.x - 20, draw_y - 10, 40, 35)
        pygame.draw.ellipse(screen, self.shirt_color, body_rect)
        pygame.draw.ellipse(screen, (self.shirt_color[0]-30, 
                                    self.shirt_color[1]-30, 
                                    self.shirt_color[2]-30), body_rect, 2)
        
        # 头
        head_y = draw_y - 45
        head_rect = pygame.Rect(self.x - 18, head_y, 36, 36)
        pygame.draw.ellipse(screen, self.skin_tone, head_rect)
        
        # 头发
        if self.hair_style == 0:  # 短发
            hair_rect = pygame.Rect(self.x - 18, head_y - 5, 36, 20)
            pygame.draw.ellipse(screen, self.hair_color, hair_rect)
        elif self.hair_style == 1:  # 中发
            hair_rect = pygame.Rect(self.x - 20, head_y - 7, 40, 25)
            pygame.draw.ellipse(screen, self.hair_color, hair_rect)
            pygame.draw.ellipse(screen, self.hair_color, 
                              (self.x - 22, head_y + 5, 10, 30))
            pygame.draw.ellipse(screen, self.hair_color, 
                              (self.x + 12, head_y + 5, 10, 30))
        else:  # 卷发
            for i in range(5):
                angle = i * 0.8
                hx = self.x + math.cos(angle) * 15
                hy = head_y + 5 + math.sin(angle) * 10
                pygame.draw.circle(screen, self.hair_color, (int(hx), int(hy)), 8)
                
        # 眼睛（眨眼动画）
        eye_y = head_y + 10
        blink = (pygame.time.get_ticks() // 3000) % 10 == 0
        if blink:
            pygame.draw.line(screen, COLORS['black'], 
                           (self.x - 12, eye_y), (self.x - 2, eye_y), 2)
            pygame.draw.line(screen, COLORS['black'], 
                           (self.x + 2, eye_y), (self.x + 12, eye_y), 2)
        else:
            pygame.draw.ellipse(screen, COLORS['white'], 
                              (self.x - 12, eye_y - 4, 10, 12))
            pygame.draw.ellipse(screen, COLORS['white'], 
                              (self.x + 2, eye_y - 4, 10, 12))
            pygame.draw.circle(screen, COLORS['black'], 
                             (int(self.x - 7), eye_y + 2), 4)
            pygame.draw.circle(screen, COLORS['black'], 
                             (int(self.x + 7), eye_y + 2), 4)
            # 高光
            pygame.draw.circle(screen, COLORS['white'], 
                             (int(self.x - 8), eye_y), 2)
            pygame.draw.circle(screen, COLORS['white'], 
                             (int(self.x + 6), eye_y), 2)
        
        # 嘴巴（根据心情）
        mouth_y = head_y + 22
        if self.patience > 70:
            pygame.draw.arc(screen, COLORS['black'], 
                          (self.x - 8, mouth_y - 5, 16, 12), 0, math.pi, 2)
        elif self.patience > 40:
            pygame.draw.line(screen, COLORS['black'], 
                           (self.x - 5, mouth_y), (self.x + 5, mouth_y), 2)
        else:
            pygame.draw.arc(screen, COLORS['black'], 
                          (self.x - 8, mouth_y + 2, 16, 12), math.pi, 0, 2)
            
        # 耐心条背景
        bar_width = 44
        bar_height = 8
        bar_x = self.x - bar_width // 2
        bar_y = self.y + 35
        pygame.draw.rect(screen, (50, 50, 50), 
                        (bar_x - 2, bar_y - 2, bar_width + 4, bar_height + 4), 
                        border_radius=4)
        pygame.draw.rect(screen, (200, 200, 200), 
                        (bar_x, bar_y, bar_width, bar_height), 
                        border_radius=3)
        
        # 耐心值
        patience_width = int((bar_width - 2) * (self.patience / self.max_patience))
        if self.patience > 70:
            color = COLORS['green']
        elif self.patience > 40:
            color = COLORS['orange']
        else:
            color = COLORS['red']
        if patience_width > 0:
            pygame.draw.rect(screen, color, 
                           (bar_x + 1, bar_y + 1, patience_width, bar_height - 2), 
                           border_radius=2)
        
        # 订单气泡
        if self.state == CustomerState.WAITING_TO_ORDER:
            bubble_rect = pygame.Rect(self.x + 25, draw_y - 80, 55, 50)
            pygame.draw.ellipse(screen, COLORS['white'], bubble_rect)
            pygame.draw.ellipse(screen, COLORS['black'], bubble_rect, 2)
            # 小尖尖
            pygame.draw.polygon(screen, COLORS['white'], 
                              [(self.x + 35, draw_y - 35), 
                               (self.x + 50, draw_y - 35),
                               (self.x + 40, draw_y - 25)])
            pygame.draw.polygon(screen, COLORS['black'], 
                              [(self.x + 35, draw_y - 35), 
                               (self.x + 50, draw_y - 35),
                               (self.x + 40, draw_y - 25)], 2)
            text = font.render("❓", True, COLORS['black'])
            screen.blit(text, (self.x + 42, draw_y - 70))
            # 提示
            hint = font.render("点击点单", True, COLORS['text'])
            screen.blit(hint, (self.x + 20, draw_y - 95))
        elif self.state == CustomerState.WAITING_FOR_FOOD and self.order:
            bubble_rect = pygame.Rect(self.x + 25, draw_y - 80, 60, 55)
            pygame.draw.ellipse(screen, COLORS['white'], bubble_rect)
            pygame.draw.ellipse(screen, COLORS['black'], bubble_rect, 2)
            pygame.draw.polygon(screen, COLORS['white'], 
                              [(self.x + 35, draw_y - 30), 
                               (self.x + 55, draw_y - 30),
                               (self.x + 42, draw_y - 20)])
            text = font.render(self.order.emoji, True, COLORS['black'])
            screen.blit(text, (self.x + 40, draw_y - 70))
            # 提示
            hint = font.render("等待上菜", True, COLORS['text'])
            screen.blit(hint, (self.x + 20, draw_y - 95))


class Table:
    """桌子类"""
    def __init__(self, x: int, y: int, table_id: int):
        self.x = x
        self.y = y
        self.table_id = table_id
        self.customer: Optional[Customer] = None
        self.food: Optional[MenuItem] = None
        self.is_dirty = False
        self.dirty_timer = 0
        self.max_dirty_time = 300
        
    def update(self):
        """更新桌子状态"""
        if self.is_dirty:
            self.dirty_timer -= 1
            if self.dirty_timer <= 0:
                self.is_dirty = False
                
    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """绘制桌子"""
        # 桌面阴影
        pygame.draw.ellipse(screen, (180, 170, 160), 
                          (self.x - 35, self.y - 20, 70, 40))
        
        # 桌面
        table_rect = pygame.Rect(self.x - 40, self.y - 25, 80, 50)
        pygame.draw.ellipse(screen, COLORS['table'], table_rect)
        # 木纹效果
        for i in range(3):
            offset = i * 10
            pygame.draw.arc(screen, (100, 60, 25), 
                          (self.x - 35 + offset, self.y - 20, 70 - offset*2, 40), 
                          0, math.pi, 1)
        pygame.draw.ellipse(screen, (80, 50, 20), table_rect, 2)
        
        # 桌腿
        pygame.draw.rect(screen, (80, 50, 20), (self.x - 30, self.y, 8, 30))
        pygame.draw.rect(screen, (80, 50, 20), (self.x + 22, self.y, 8, 30))
        
        # 椅子
        chair_color = COLORS['chair']
        # 左椅子
        pygame.draw.ellipse(screen, chair_color, 
                          (self.x - 70, self.y - 15, 30, 30))
        pygame.draw.ellipse(screen, (120, 60, 30), 
                          (self.x - 70, self.y - 15, 30, 30), 2)
        pygame.draw.rect(screen, (100, 60, 30), (self.x - 65, self.y, 5, 20))
        pygame.draw.rect(screen, (100, 60, 30), (self.x - 50, self.y, 5, 20))
        # 右椅子
        pygame.draw.ellipse(screen, chair_color, 
                          (self.x + 40, self.y - 15, 30, 30))
        pygame.draw.ellipse(screen, (120, 60, 30), 
                          (self.x + 40, self.y - 15, 30, 30), 2)
        pygame.draw.rect(screen, (100, 60, 30), (self.x + 45, self.y, 5, 20))
        pygame.draw.rect(screen, (100, 60, 30), (self.x + 60, self.y, 5, 20))
        
        # 绘制食物
        if self.food:
            # 盘子
            pygame.draw.ellipse(screen, COLORS['white'], 
                              (self.x - 18, self.y - 18, 36, 30))
            pygame.draw.ellipse(screen, (200, 200, 200), 
                              (self.x - 18, self.y - 18, 36, 30), 2)
            food_text = font.render(self.food.emoji, True, COLORS['black'])
            screen.blit(food_text, (self.x - 15, self.y - 20))
            
        # 脏桌子标记
        if self.is_dirty:
            dirty_bg = pygame.Rect(self.x - 15, self.y - 40, 30, 30)
            pygame.draw.ellipse(screen, (255, 200, 200), dirty_bg)
            pygame.draw.ellipse(screen, COLORS['red'], dirty_bg, 2)
            dirty_text = font.render("🍽️", True, COLORS['black'])
            screen.blit(dirty_text, (self.x - 12, self.y - 38))
            # 清理进度
            bar_width = 50
            progress = self.dirty_timer / self.max_dirty_time
            pygame.draw.rect(screen, (200, 200, 200), 
                           (self.x - bar_width//2, self.y - 55, bar_width, 8),
                           border_radius=4)
            pygame.draw.rect(screen, COLORS['green'], 
                           (self.x - bar_width//2, self.y - 55, 
                            int(bar_width * progress), 8),
                           border_radius=4)


class KitchenStation:
    """厨房工作台"""
    def __init__(self, x: int, y: int, item: MenuItem):
        self.x = x
        self.y = y
        self.item = item
        self.is_cooking = False
        self.progress = 0
        self.max_progress = item.cook_time
        self.particles = []
        
    def start_cooking(self):
        """开始制作"""
        if not self.is_cooking:
            self.is_cooking = True
            self.progress = 0
            return True
        return False
        
    def update(self):
        """更新制作进度"""
        if self.is_cooking:
            self.progress += 1
            # 添加蒸汽粒子
            if self.progress % 10 == 0:
                self.particles.append({
                    'x': self.x + random.randint(-20, 20),
                    'y': self.y - 20,
                    'size': random.randint(5, 15),
                    'life': 30
                })
            if self.progress >= self.max_progress:
                self.is_cooking = False
                return True
        
        # 更新粒子
        for p in self.particles[:]:
            p['y'] -= 1
            p['life'] -= 1
            p['size'] -= 0.2
            if p['life'] <= 0:
                self.particles.remove(p)
        return False
        
    def draw(self, screen: pygame.Surface, font: pygame.font.Font, small_font: pygame.font.Font):
        """绘制工作台"""
        # 机器底座
        base_rect = pygame.Rect(self.x - 40, self.y - 25, 80, 60)
        pygame.draw.rect(screen, (180, 180, 180), base_rect, border_radius=8)
        pygame.draw.rect(screen, (120, 120, 120), base_rect, border_radius=8, width=3)
        
        # 机器顶部
        top_rect = pygame.Rect(self.x - 35, self.y - 35, 70, 20)
        pygame.draw.rect(screen, (150, 150, 150), top_rect, border_radius=5)
        
        # 指示灯
        light_color = (255, 100, 100) if self.is_cooking else (100, 255, 100)
        light_pulse = math.sin(pygame.time.get_ticks() * 0.01) * 10 if self.is_cooking else 0
        pygame.draw.circle(screen, light_color, (self.x, self.y - 40), 8 + int(light_pulse))
        pygame.draw.circle(screen, (50, 50, 50), (self.x, self.y - 40), 8, 2)
        
        # 食物图标背景
        food_bg = pygame.Rect(self.x - 20, self.y - 15, 40, 40)
        pygame.draw.ellipse(screen, self.item.color, food_bg)
        pygame.draw.ellipse(screen, (self.item.color[0]-30, 
                                    self.item.color[1]-30, 
                                    self.item.color[2]-30), food_bg, 2)
        
        text = font.render(self.item.emoji, True, COLORS['black'])
        screen.blit(text, (self.x - 15, self.y - 12))
        
        # 蒸汽粒子
        for p in self.particles:
            alpha = int(255 * (p['life'] / 30))
            color = (255, 255, 255, alpha)
            pygame.draw.circle(screen, (220, 220, 220), 
                             (int(p['x']), int(p['y'])), int(max(1, p['size'])))
        
        # 进度条
        if self.is_cooking:
            bar_width = 70
            bar_height = 10
            progress_pct = self.progress / self.max_progress
            pygame.draw.rect(screen, (100, 100, 100), 
                           (self.x - bar_width//2, self.y + 30, bar_width, bar_height),
                           border_radius=5)
            bar_color = (100 + int(155 * progress_pct), 200, 100)
            pygame.draw.rect(screen, bar_color, 
                           (self.x - bar_width//2, self.y + 30, 
                            int(bar_width * progress_pct), bar_height),
                           border_radius=5)
            # 百分比文字
            pct_text = small_font.render(f"{int(progress_pct * 100)}%", True, COLORS['white'])
            screen.blit(pct_text, (self.x - 10, self.y + 32))
        
        # 名称
        name_text = small_font.render(self.item.name, True, COLORS['text'])
        screen.blit(name_text, (self.x - name_text.get_width()//2, self.y + 45))


class Particle:
    """特效粒子"""
    def __init__(self, x: int, y: int, color: Tuple[int, int, int], text: str = None):
        self.x = x
        self.y = y
        self.color = color
        self.text = text
        self.life = 60
        self.vy = -2
        self.vx = random.uniform(-1, 1)
        self.alpha = 255
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.alpha = int(255 * (self.life / 60))
        
    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        if self.text:
            text_surface = font.render(self.text, True, self.color)
            text_surface.set_alpha(self.alpha)
            screen.blit(text_surface, (self.x, self.y))
        else:
            s = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, self.alpha), (5, 5), 5)
            screen.blit(s, (int(self.x), int(self.y)))


class Game:
    """游戏主类"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("☕ 小小咖啡厅 ☕")
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_state = "menu"  # menu, playing, paused, game_over
        
        # 字体
        self.font = pygame.font.SysFont("simhei", 24)
        self.big_font = pygame.font.SysFont("simhei", 48)
        self.small_font = pygame.font.SysFont("simhei", 16)
        self.emoji_font = pygame.font.SysFont("segoe ui emoji", 32)
        
        # 游戏状态
        self.money = 200
        self.reputation = 50
        self.day = 1
        self.time = 0
        self.day_time = 0
        self.max_day_time = 1800
        
        # 顾客系统
        self.customers: List[Customer] = []
        self.spawn_timer = 0
        self.spawn_interval = 180
        
        # 桌椅系统
        self.tables: List[Table] = []
        self._setup_tables()
        
        # 厨房系统
        self.kitchen_stations: List[KitchenStation] = []
        self.prepared_foods: List[MenuItem] = []
        self._setup_kitchen()
        
        # 玩家选择的菜品
        self.holding_food: Optional[MenuItem] = None
        
        # 统计数据
        self.served_customers = 0
        self.angry_customers = 0
        self.total_earnings = 0
        
        # 特效
        self.particles: List[Particle] = []
        
        # 浮动文字
        self.floating_texts: List[dict] = []
        
    def _setup_tables(self):
        """设置桌椅"""
        positions = [
            (200, 280), (380, 280),
            (200, 420), (380, 420),
            (200, 560), (380, 560)
        ]
        for i, (x, y) in enumerate(positions):
            self.tables.append(Table(x, y, i + 1))
                
    def _setup_kitchen(self):
        """设置厨房"""
        x_start = 700
        y_start = 220
        for i, item in enumerate(MENU_ITEMS[:4]):
            x = x_start + (i % 2) * 160
            y = y_start + (i // 2) * 140
            self.kitchen_stations.append(KitchenStation(x, y, item))
            
    def spawn_customer(self):
        """生成顾客"""
        empty_tables = [t for t in self.tables if t.customer is None and not t.is_dirty]
        if not empty_tables:
            return
            
        table = random.choice(empty_tables)
        # 在门口生成
        customer = Customer(50, 400)
        customer.target_x = table.x - 60
        customer.target_y = table.y
        customer.table = table
        table.customer = customer
        self.customers.append(customer)
        
    def add_floating_text(self, x: int, y: int, text: str, color: Tuple[int, int, int]):
        """添加浮动文字"""
        self.floating_texts.append({
            'x': x, 'y': y, 'text': text, 'color': color, 
            'life': 60, 'vy': -2
        })
        
    def handle_click(self, pos: Tuple[int, int]):
        """处理点击事件"""
        x, y = pos
        
        # 检查是否点击了厨房
        for station in self.kitchen_stations:
            if abs(x - station.x) < 45 and abs(y - station.y) < 45:
                if not station.is_cooking:
                    if self.money >= station.item.cost:
                        self.money -= station.item.cost
                        station.start_cooking()
                        self.add_floating_text(x, y - 30, f"-{station.item.cost}💰", COLORS['red'])
                    else:
                        self.add_floating_text(x, y - 30, "资金不足!", COLORS['red'])
                return
                
        # 检查是否点击了做好的食物
        if self.prepared_foods:
            food_y = 520
            for i, food in enumerate(self.prepared_foods):
                food_x = 720 + i * 70
                if abs(x - food_x) < 35 and abs(y - food_y) < 35:
                    self.holding_food = food
                    self.prepared_foods.remove(food)
                    return
                    
        # 检查是否点击了桌子
        for table in self.tables:
            if abs(x - table.x) < 55 and abs(y - table.y) < 45:
                if table.customer:
                    if table.customer.state == CustomerState.WAITING_TO_ORDER:
                        # 顾客点单
                        available_items = [item for item in MENU_ITEMS if item.unlocked]
                        table.customer.order = random.choice(available_items)
                        table.customer.state = CustomerState.WAITING_FOR_FOOD
                        table.customer.order_time = self.time
                        self.add_floating_text(x, y - 60, "📝 已点单", COLORS['blue'])
                    elif table.customer.state == CustomerState.WAITING_FOR_FOOD:
                        # 上菜
                        if self.holding_food and self.holding_food == table.customer.order:
                            table.food = self.holding_food
                            self.holding_food = None
                            table.customer.state = CustomerState.EATING
                            table.customer.eat_time = 180
                            self.add_floating_text(x, y - 60, "🍽️ 上菜成功!", COLORS['green'])
                        elif self.holding_food:
                            self.add_floating_text(x, y - 60, "❌ 菜品不对!", COLORS['red'])
                    elif table.customer.state == CustomerState.PAYING:
                        # 收款
                        payment = table.customer.order.price + table.customer.tip
                        self.money += payment
                        self.total_earnings += payment
                        self.reputation = min(100, self.reputation + 3)
                        self.served_customers += 1
                        self.add_floating_text(x, y - 60, f"+{payment}💰", COLORS['money'])
                        if table.customer.tip > 0:
                            self.add_floating_text(x, y - 90, f"+{table.customer.tip}小费!", COLORS['orange'])
                        table.customer.state = CustomerState.LEAVING
                        table.customer.target_x = -50
                        table.customer.target_y = 400
                        table.food = None
                        table.is_dirty = True
                        table.dirty_timer = table.max_dirty_time
                else:
                    # 清理桌子
                    if table.is_dirty:
                        table.is_dirty = False
                        self.add_floating_text(x, y - 40, "✨ 已清理", COLORS['green'])
                return
                
    def update(self):
        """更新游戏逻辑"""
        self.time += 1
        self.day_time += 1
        
        # 生成顾客
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_customer()
            self.spawn_timer = 0
            self.spawn_interval = max(60, 180 - self.reputation)
            
        # 更新顾客
        for customer in self.customers[:]:
            customer.update()
            
            # 顾客用餐完毕
            if customer.state == CustomerState.EATING:
                customer.eat_time -= 1
                if customer.eat_time <= 0:
                    customer.state = CustomerState.PAYING
                    # 根据耐心计算满意度和小费
                    satisfaction_pct = customer.patience / customer.max_patience
                    if satisfaction_pct > 0.8:
                        customer.satisfaction = 100
                        customer.tip = int(customer.order.price * 0.25)
                    elif satisfaction_pct > 0.5:
                        customer.satisfaction = 70
                        customer.tip = int(customer.order.price * 0.1)
                    else:
                        customer.satisfaction = 40
                        customer.tip = 0
                        
            # 移除离开的顾客
            if customer.state == CustomerState.LEAVING and customer.x < 0:
                self.customers.remove(customer)
                if customer.table:
                    customer.table.customer = None
                    
        # 更新桌子
        for table in self.tables:
            table.update()
            
        # 更新厨房
        for station in self.kitchen_stations:
            finished = station.update()
            if finished:
                self.prepared_foods.append(station.item)
                self.add_floating_text(station.x, station.y - 50, "✅ 完成!", COLORS['green'])
                
        # 更新浮动文字
        for ft in self.floating_texts[:]:
            ft['y'] += ft['vy']
            ft['life'] -= 1
            if ft['life'] <= 0:
                self.floating_texts.remove(ft)
                
        # 检查一天结束
        if self.day_time >= self.max_day_time:
            self._end_day()
            
    def _end_day(self):
        """结束一天"""
        self.day += 1
        self.day_time = 0
        # 扣除租金
        rent = 50 + self.day * 10
        self.money -= rent
        
        # 清理所有顾客
        self.customers.clear()
        for table in self.tables:
            table.customer = None
            table.food = None
            table.is_dirty = False
            
    def draw_menu(self):
        """绘制菜单界面"""
        self.screen.fill((255, 245, 238))
        
        # 标题
        title = self.big_font.render("☕ 小小咖啡厅 ☕", True, COLORS['brown'])
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        
        subtitle = self.font.render("经营你的梦想咖啡厅!", True, COLORS['text'])
        self.screen.blit(subtitle, (SCREEN_WIDTH//2 - subtitle.get_width()//2, 230))
        
        # 开始按钮
        btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 100, 350, 200, 60)
        mouse_pos = pygame.mouse.get_pos()
        btn_hover = btn_rect.collidepoint(mouse_pos)
        btn_color = (100, 200, 100) if btn_hover else COLORS['green']
        pygame.draw.rect(self.screen, btn_color, btn_rect, border_radius=10)
        pygame.draw.rect(self.screen, (50, 150, 50), btn_rect, 3, border_radius=10)
        
        start_text = self.font.render("开始游戏", True, COLORS['white'])
        self.screen.blit(start_text, (SCREEN_WIDTH//2 - start_text.get_width()//2, 370))
        
        # 说明
        helps = [
            "🎮 游戏说明:",
            "",
            "• 点击厨房制作食物",
            "• 点击做好的食物取餐",
            "• 点击顾客查看订单并上菜",  
            "• 顾客用餐后点击收钱",
            "• 及时清理脏桌子",
            "• 不要让顾客等待太久!"
        ]
        for i, help_text in enumerate(helps):
            text = self.small_font.render(help_text, True, COLORS['text'])
            self.screen.blit(text, (SCREEN_WIDTH//2 - 150, 450 + i * 30))
            
        # 装饰图案
        for i in range(5):
            x = 100 + i * 250
            y = 700
            pygame.draw.circle(self.screen, (255, 200, 150), (x, y), 30)
            emoji = self.emoji_font.render(random.choice(["☕", "🍰", "🧁", "🥪", "🍵"]), True, COLORS['brown'])
            self.screen.blit(emoji, (x - 15, y - 15))
            
        pygame.display.flip()
        
    def draw(self):
        """绘制游戏画面"""
        # 背景
        self.screen.fill(COLORS['bg'])
        
        # 地板区域
        pygame.draw.rect(self.screen, COLORS['floor'], (0, 150, 580, 650))
        # 木纹地板效果
        for i in range(10):
            y = 200 + i * 60
            pygame.draw.line(self.screen, (230, 220, 200), (0, y), (580, y), 1)
        
        # 墙壁和地板分界线
        pygame.draw.line(self.screen, (200, 180, 160), (0, 150), (1200, 150), 3)
        
        # 厨房区域背景
        pygame.draw.rect(self.screen, (240, 240, 240), (600, 150, 600, 650))
        # 瓷砖效果
        for i in range(8):
            for j in range(6):
                x = 620 + i * 70
                y = 170 + j * 100
                pygame.draw.rect(self.screen, (230, 230, 230), (x, y, 68, 98))
        
        pygame.draw.line(self.screen, (180, 180, 180), (600, 150), (600, 800), 3)
        
        # 柜台
        counter_rect = pygame.Rect(620, 160, 560, 90)
        pygame.draw.rect(self.screen, COLORS['counter'], counter_rect, border_radius=5)
        pygame.draw.rect(self.screen, (60, 40, 20), counter_rect, border_radius=5, width=3)
        # 柜台装饰
        for i in range(6):
            x = 650 + i * 90
            pygame.draw.rect(self.screen, (80, 50, 30), (x, 170, 70, 70), border_radius=3)
        
        # 门口
        door_rect = pygame.Rect(10, 350, 60, 120)
        pygame.draw.rect(self.screen, (139, 90, 43), door_rect, border_radius=5)
        pygame.draw.rect(self.screen, (100, 60, 30), door_rect, border_radius=5, width=3)
        pygame.draw.rect(self.screen, (200, 180, 160), (20, 360, 40, 100), border_radius=3)
        door_text = self.small_font.render("出口", True, COLORS['white'])
        self.screen.blit(door_text, (25, 410))
        
        # 绘制标题
        title = self.big_font.render("☕ 小小咖啡厅 ☕", True, COLORS['brown'])
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 20))
        
        # 绘制UI信息面板
        panel_rect = pygame.Rect(10, 60, 300, 80)
        pygame.draw.rect(self.screen, (255, 255, 255, 200), panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, (200, 180, 160), panel_rect, border_radius=10, width=2)
        
        # 金钱
        money_text = self.font.render(f"💰 {self.money}元", True, (180, 140, 40))
        self.screen.blit(money_text, (20, 70))
        
        # 声誉
        rep_color = (100, 200, 100) if self.reputation > 70 else (
            255, 200, 100) if self.reputation > 40 else (255, 100, 100)
        rep_text = self.font.render(f"⭐ 声誉: {self.reputation}", True, rep_color)
        self.screen.blit(rep_text, (20, 105))
        
        # 天数和时间
        day_text = self.font.render(f"📅 第{self.day}天", True, COLORS['text'])
        self.screen.blit(day_text, (200, 70))
        
        # 时间条
        time_pct = self.day_time / self.max_day_time
        bar_color = (100, 200, 100) if time_pct < 0.7 else (
            255, 200, 100) if time_pct < 0.9 else (255, 100, 100)
        pygame.draw.rect(self.screen, (200, 200, 200), (200, 110, 100, 18), border_radius=9)
        pygame.draw.rect(self.screen, bar_color, (200, 110, int(100 * (1 - time_pct)), 18), border_radius=9)
        pygame.draw.rect(self.screen, COLORS['text'], (200, 110, 100, 18), border_radius=9, width=2)
        
        # 已服务顾客数
        served_text = self.font.render(f"🍽️ 已服务: {self.served_customers}", True, COLORS['text'])
        self.screen.blit(served_text, (950, 70))
        
        # 绘制厨房工作台
        for station in self.kitchen_stations:
            station.draw(self.screen, self.emoji_font, self.small_font)
            
        # 绘制做好的食物区域
        food_area_rect = pygame.Rect(620, 480, 560, 140)
        pygame.draw.rect(self.screen, (220, 240, 220), food_area_rect, border_radius=15)
        pygame.draw.rect(self.screen, (150, 180, 150), food_area_rect, border_radius=15, width=3)
        
        # 区域标题
        ready_text = self.font.render("🍽️ 待取餐区 (点击取餐)", True, COLORS['text'])
        self.screen.blit(ready_text, (640, 495))
        
        # 做好的食物
        for i, food in enumerate(self.prepared_foods):
            x = 720 + (i % 6) * 80
            y = 540 + (i // 6) * 60
            # 食物背景
            pygame.draw.circle(self.screen, food.color, (x, y), 30)
            pygame.draw.circle(self.screen, (food.color[0]-30, food.color[1]-30, food.color[2]-30), 
                             (x, y), 30, 2)
            text = self.emoji_font.render(food.emoji, True, COLORS['black'])
            self.screen.blit(text, (x - 15, y - 15))
            
        # 绘制桌子
        for table in self.tables:
            table.draw(self.screen, self.emoji_font)
            
        # 绘制顾客
        for customer in self.customers:
            customer.draw(self.screen, self.emoji_font)
            
        # 绘制玩家手持的食物（跟随鼠标）
        if self.holding_food:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            # 手持食物的光晕
            pygame.draw.circle(self.screen, (255, 255, 200), (mouse_x, mouse_y), 40)
            pygame.draw.circle(self.screen, self.holding_food.color, (mouse_x, mouse_y), 35)
            pygame.draw.circle(self.screen, (self.holding_food.color[0]-30, 
                                            self.holding_food.color[1]-30, 
                                            self.holding_food.color[2]-30), 
                             (mouse_x, mouse_y), 35, 3)
            text = self.emoji_font.render(self.holding_food.emoji, True, COLORS['black'])
            self.screen.blit(text, (mouse_x - 15, mouse_y - 15))
            # 提示文字
            hint = self.small_font.render("点击对应顾客上菜", True, (100, 100, 100))
            self.screen.blit(hint, (mouse_x - 60, mouse_y - 55))
            
        # 绘制浮动文字
        for ft in self.floating_texts:
            alpha = int(255 * (ft['life'] / 60))
            text_surface = self.font.render(ft['text'], True, ft['color'])
            text_surface.set_alpha(alpha)
            self.screen.blit(text_surface, (ft['x'], ft['y']))
            
        # 绘制菜单说明
        self._draw_menu_help()
        
        # 游戏说明
        help_panel = pygame.Rect(620, 640, 560, 150)
        pygame.draw.rect(self.screen, (255, 250, 240), help_panel, border_radius=10)
        pygame.draw.rect(self.screen, (200, 180, 160), help_panel, border_radius=10, width=2)
        
        helps = [
            "🎮 操作说明:",
            "1. 点击厨房机器制作食物 (需要花费成本)",
            "2. 点击做好的食物取餐",
            "3. 点击顾客查看订单并上菜",
            "4. 顾客用餐后点击收钱",
            "5. 及时清理脏桌子以获得新顾客"
        ]
        for i, help_text in enumerate(helps):
            text = self.small_font.render(help_text, True, COLORS['text'])
            self.screen.blit(text, (640, 650 + i * 22))
            
        pygame.display.flip()
        
    def _draw_menu_help(self):
        """绘制菜单帮助"""
        x = 1050
        y = 160
        
        # 面板背景
        panel_rect = pygame.Rect(x - 10, y - 10, 140, 260)
        pygame.draw.rect(self.screen, (255, 255, 255), panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, (200, 180, 160), panel_rect, border_radius=10, width=2)
        
        title = self.font.render("📋 菜单", True, COLORS['brown'])
        self.screen.blit(title, (x + 30, y))
        
        for i, item in enumerate(MENU_ITEMS[:6]):
            # 食物颜色块
            pygame.draw.circle(self.screen, item.color, (x + 10, y + 40 + i * 35), 8)
            text = self.small_font.render(
                f"{item.emoji} {item.name}", True, COLORS['text'])
            self.screen.blit(text, (x + 25, y + 32 + i * 35))
            price_text = self.small_font.render(
                f"¥{item.price}", True, (150, 120, 50))
            self.screen.blit(price_text, (x + 95, y + 32 + i * 35))
            
    def run(self):
        """游戏主循环"""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if self.game_state == "menu":
                            # 检查是否点击开始按钮
                            btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 100, 350, 200, 60)
                            if btn_rect.collidepoint(event.pos):
                                self.game_state = "playing"
                        elif self.game_state == "playing":
                            self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.game_state == "playing":
                            self.game_state = "menu"
                        elif self.game_state == "menu":
                            self.running = False
                    elif event.key == pygame.K_SPACE:
                        if self.game_state == "playing":
                            self.game_state = "paused"
                        elif self.game_state == "paused":
                            self.game_state = "playing"
                            
            if self.game_state == "menu":
                self.draw_menu()
            elif self.game_state == "playing":
                self.update()
                self.draw()
            elif self.game_state == "paused":
                # 暂停时继续绘制但不更新
                self.draw()
                pause_text = self.big_font.render("⏸️ 暂停", True, COLORS['text'])
                self.screen.blit(pause_text, 
                               (SCREEN_WIDTH//2 - pause_text.get_width()//2, 400))
                pygame.display.flip()
                
            self.clock.tick(FPS)
            
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
