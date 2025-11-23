import json

class GameStats:
    """跟踪游戏的统计信息（含最高分持久化）"""
    
    def __init__(self, ai_game):
        """初始化统计信息，从文件读取最高分"""
        self.settings = ai_game.settings
        self.reset_stats()

        # 让游戏在一开始处于非活动状态
        self.game_active = False

        # 最高分相关配置
        self.high_score_file = "high_score.json"  
        self.high_score = self._load_high_score() 
        
    def reset_stats(self):
        """初始化在游戏运行期间可能变化的统计信息"""
        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.level = 1

    def _load_high_score(self):
        """私有方法：从文件读取最高分"""
        try:
            # 打开文件并读取JSON格式的最高分
            with open(self.high_score_file, "r", encoding="utf-8") as f:
                saved_score = json.load(f)
                # 验证读取的数据是合法正整数（防止文件被篡改）
                if isinstance(saved_score, int) and saved_score >= 0:
                    return saved_score
                else:
                    return 0  
        except FileNotFoundError:
            # 首次运行游戏（文件不存在），返回0
            return 0
        except json.JSONDecodeError:
            # 文件格式错误（如手动修改后乱码），返回0
            return 0
        except Exception as e:
            # 其他未知错误（如权限不足），返回0并打印提示
            print(f"读取最高分失败：{e}")
            return 0

    def save_high_score(self):
        """公开方法：将当前最高分保存到文件"""
        try:
            # 仅当当前最高分高于文件中已保存的分数时，才写入
            existing_score = self._load_high_score()
            if self.high_score > existing_score:
                with open(self.high_score_file, "w", encoding="utf-8") as f:
                    json.dump(self.high_score, f)
        except Exception as e:
            # 保存失败不崩溃游戏，仅打印提示
            print(f"保存最高分失败：{e}")