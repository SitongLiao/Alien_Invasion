import pygame
from pygame.sprite import Sprite

class Ship(Sprite):
    """管理飞船的类"""

    def __init__(self,ai_game):
        """初始化飞船并设置其初始位置"""
        super().__init__()
        self.screen=ai_game.screen
        self.settings=ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()

        # 加载飞船图像并获取其外界矩形
        self.image = pygame.image.load('images/ship.bmp')
        self.rect = self.image.get_rect()

        # 每艘新飞船都放在屏幕底部的中央
        self.rect.midbottom = self.screen_rect.midbottom

        #在飞船的属性x中存储一个浮点数
        self.x=float(self.rect.x)

        #移动标志(飞船一开始不移动)
        self.moving_right=False
        self.moving_left=False

        # 新增盾牌属性
        self.shield_active = True
        self.shield_strength = 100
        self.shield_width = self.rect.width * self.settings.shield_width_scale
        self.shield_height = self.settings.shield_height

    def update(self):
        """根据移动标志调整飞船的位置"""
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed

        #根据self.x更新rect对象
        self.rect.x=self.x

    def blitme(self):
        """在指定位置绘制飞船"""
        self.screen.blit(self.image, self.rect)
        
        # 绘制盾牌
        if self.shield_active:
            self._draw_shield()

    def _draw_shield(self):
        """绘制盾牌"""
        shield_rect = pygame.Rect(0, 0, self.shield_width, self.shield_height)
        shield_rect.midbottom = self.rect.midtop
        shield_rect.y -= 5
        
        # 根据盾牌强度从settings获取颜色
        if self.shield_strength > 70:
            color = self.settings.shield_colors['high']
        elif self.shield_strength > 30:
            color = self.settings.shield_colors['medium']
        else:
            color = self.settings.shield_colors['low']
            
        pygame.draw.rect(self.screen, color, shield_rect, 2)
        
        # 绘制盾牌强度条
        fill_width = (self.shield_width - 4) * (self.shield_strength / 100)
        fill_rect = pygame.Rect(shield_rect.x + 2, shield_rect.y + 2, fill_width, self.shield_height - 4)
        pygame.draw.rect(self.screen, color, fill_rect)

    def center_ship(self):
        """将飞船放在屏幕底部的中央"""
        self.rect.midbottom=self.screen_rect.midbottom
        self.x=float(self.rect.x)
        
        # 重置盾牌
        self.shield_active = True
        self.shield_strength = 100

    def take_damage(self, bullet):
        """处理子弹对盾牌或飞船的伤害"""
        if self.shield_active:
            # 检查子弹是否从两侧射来
            bullet_center_x = bullet.rect.centerx
            ship_left = self.rect.left
            ship_right = self.rect.right
            
            # 如果子弹从飞船两侧射来（不在飞船宽度范围内）
            if bullet_center_x < ship_left or bullet_center_x > ship_right:
                self.shield_strength -= self.settings.shield_damage
                if self.shield_strength <= 0:
                    self.shield_active = False
                return 'shield_hit'
            else:
                # 从正面射来的子弹被盾牌完全阻挡
                return 'blocked'
        else:
            # 没有盾牌时，任何子弹都能摧毁飞船
            return 'ship_hit'