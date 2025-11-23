import sys
from time import sleep
import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from ship import Ship
from bullet import Bullet
from alien_bullet import AlienBullet 
from alien import Alien
from button import Button

class AlienInvasion:
    """管理游戏资源和行为的类"""

    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        self.clock=pygame.time.Clock()
        self.settings=Settings()
        #设置屏幕为全屏
        self.screen=pygame.display.set_mode(
            (self.settings.screen_width,self.settings.screen_height))
        pygame.display.set_caption("Alien Invasion")

        # 初始化声音
        self._initialize_sounds()

        #创建存储游戏统计信息的实例，并创建记分牌
        self.stats=GameStats(self)
        self.sb=Scoreboard(self)
        self.ship = Ship(self)
        self.bullets=pygame.sprite.Group()
        self.alien_bullets=pygame.sprite.Group() 
        self.aliens=pygame.sprite.Group()
        self._create_fleet()

        #创建play按钮
        self.play_button=Button(self,"play")

    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()
            if self.stats.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_alien_bullets() 
                self._update_aliens()
                self._check_alien_shooting()  

            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """响应按键和鼠标事件"""
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                self.stats.save_high_score()
                sys.exit()
            elif event.type==pygame.MOUSEBUTTONDOWN:
                mouse_pos=pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)
            elif event.type==pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type==pygame.KEYUP:
                self._check_keyup_events(event)

    def _check_play_button(self,mouse_pos):
        """让玩家单击Play按钮时开始新游戏"""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.stats.game_active:
            #还原游戏设置
            self.settings.initialize_dynamic_settings()
            #重置游戏的统计信息
            self.stats.reset_stats()
            self.stats.game_active = True
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()

            #清空外星人列表和子弹列表
            self.aliens.empty()
            self.bullets.empty()
            self.alien_bullets.empty()  
            #创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()

            #隐藏光标
            pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event):
        """响应按下"""
        if event.key==pygame.K_DELETE:
            self.stats.save_high_score()
            sys.exit()
        elif event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key==pygame.K_ESCAPE:
            self.stats.save_high_score()
            sys.exit()
        elif event.key==pygame.K_SPACE:
            self._fire_bullet()

    def _check_keyup_events(self, event):
        """响应释放"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _check_alien_shooting(self):
        """检查外星人是否应该射击"""
        for alien in self.aliens:
            if alien.can_shoot():
                self._fire_alien_bullet(alien)

    def _fire_alien_bullet(self, alien):
        """外星人发射子弹"""
        new_bullet = AlienBullet(self, alien)
        self.alien_bullets.add(new_bullet)

    def _update_bullets(self):
        """更新子弹的位置并删除已消失的子弹"""
        # 更新子弹的位置
        self.bullets.update()

        # 删除已经消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _update_alien_bullets(self):
        """更新外星人子弹的位置并处理碰撞"""
        # 更新外星人子弹的位置
        self.alien_bullets.update()

        # 删除已经消失的外星人子弹
        for bullet in self.alien_bullets.copy():
            if bullet.rect.top >= self.settings.screen_height:
                self.alien_bullets.remove(bullet)

        # 检查外星人子弹与飞船的碰撞
        self._check_alien_bullet_ship_collisions()

    def _check_alien_bullet_ship_collisions(self):
        """响应外星人子弹和飞船的碰撞"""
        collisions = pygame.sprite.spritecollide(self.ship, self.alien_bullets, True)
        
        for bullet in collisions:
            result = self.ship.take_damage(bullet)
            if result == 'ship_hit':
                self._ship_hit()
            # 如果是 'shield_hit' 或 'blocked'，只删除子弹，不处理其他逻辑

    def _check_bullet_alien_collisions(self):
        """响应子弹和外星人的碰撞"""
        #删除发生碰撞的子弹和外星人
        collisions=pygame.sprite.groupcollide(self.bullets,self.aliens,True,True)
        if collisions:
            # 播放爆炸声音
            if self.explosion_sound:
                self.explosion_sound.play()
                
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
                self.sb.prep_score()
                self.sb.check_high_score()
            
            if not self.aliens:
                #删除现有的子弹并创建一个新的外星舰队
                self.bullets.empty()
                self.alien_bullets.empty()
                self._create_fleet()
                self.settings.increase_speed()
                #提高等级
                self.stats.level+=1
                self.sb.prep_level()

    def _create_fleet(self):
        """创建一个外星舰队"""
        #创建一个外星人,再不断添加，直到没有空间添加外星人为止
        #外星人的间距为外星人的宽度和外星人的高度
        alien=Alien(self)
        alien_width,alien_height=alien.rect.size
        current_x,current_y=alien_width,alien_height
        while current_y<(self.settings.screen_height-3*alien_height):
            while current_x<(self.settings.screen_width-2*alien_width ):
                self._create_alien(current_x,current_y)
                current_x+=2*alien_width
            #添加一行外星人后，重置x值并递增y值
            current_x=alien_width
            current_y+=2*alien_height

    def _create_alien(self,x_position,y_position):
        """创建一个外星人并将其放在当前行中"""
        new_alien=Alien(self)
        new_alien.x=x_position
        new_alien.rect.x=x_position
        new_alien.rect.y=y_position
        self.aliens.add(new_alien)

    def _initialize_sounds(self):
        """初始化游戏声音"""
        try:
            # 初始化pygame的mixer模块
            pygame.mixer.init()
            # 加载射击声音
            self.shoot_sound = pygame.mixer.Sound(self.settings.shoot_sound_file)
            # 加载爆炸声音
            self.explosion_sound = pygame.mixer.Sound(self.settings.explosion_sound_file)
            # 设置音量
            self.shoot_sound.set_volume(0.5)
            self.explosion_sound.set_volume(0.7)
        except pygame.error as e:
            print(f"声音加载失败: {e}")
            # 如果声音加载失败，设置None以便后续检查
            self.shoot_sound = None
            self.explosion_sound = None

    def _fire_bullet(self):
        """创建一颗子弹，并将其加入编组bullets"""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)
            # 只有在成功创建子弹时才播放射击声音
            if self.shoot_sound:
                self.shoot_sound.play()

    def _update_aliens(self):
        """检查是否有外星人位于屏幕边缘，并更新整个外星舰队的位置"""
        self._check_fleet_edges()
        self.aliens.update()

        #检查外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        #检查是否有外星人到达屏幕的下边缘
        self._check_aliens_bottom()

    def _check_fleet_edges(self):
        """在有外星人到达边缘时采取相应的措施"""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """将整个外星舰队向下移动，并改变它们的方向"""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _ship_hit(self):
        """响应飞船和外星人的碰撞"""
        if self.stats.ships_left > 0:
            #将ships_left减1并更新记分牌
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            #清空外星人列表和子弹列表
            self.aliens.empty()
            self.bullets.empty()
            self.alien_bullets.empty()  

            #创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()

            #暂停
            sleep(0.5)
        else:
            self.stats.game_active = False
            pygame.mouse.set_visible(True)

    def _check_aliens_bottom(self):
        """检查是否有外星人到达屏幕的下边缘"""
        screen_rect = self.screen.get_rect()
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= screen_rect.bottom:
                # 像飞船被撞到一样进行处理
                self._ship_hit()
                break

    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        self.screen.fill(self.settings.bg_color)
        self.ship.blitme()
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        for alien_bullet in self.alien_bullets.sprites():  
            alien_bullet.draw_bullet()
        self.aliens.draw(self.screen)

        #显示得分
        self.sb.show_score()

        #如果游戏处于非活动状态，就绘制play按钮
        if not self.stats.game_active:
            self.play_button.draw_button()

        pygame.display.flip()

if __name__ == '__main__':
    ai=AlienInvasion()
    ai.run_game()