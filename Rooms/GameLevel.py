import random
import pygame
import os
from GameFrame import Level, Globals, TextObject
from Objects import Banner, Plane, Island1, Island2, Island3, Enemy, HiryuBoss, Explosion, Battleship, menuobjects
from Objects.EnemyHeli import EnemyHeli
from Objects.HandObject import HandObject

class GameLevel(Level):
    def __init__(self, screen, joysticks, level_number=None):
        super().__init__(screen, joysticks)
        pygame.mixer.music.stop()
        self.level_number = level_number if level_number is not None else Globals.LevelSelected
        Globals.total_count = 0
        Globals.destroyed_count = 0
        Globals.LIVES = 3

        #ENEMY SPAWNING
        self.boss_label_text = None
        self.boss_health_bar = None
        self.boss_health_bar_text = None
        self.spawn_tick = 0
        self.boss_spawned = False
        self.boss = None
        self.boss_defeated = False
        self.boss_defeated_timer = 0
        self.font = pygame.font.Font(os.path.join('fonts', 'font.ttf'), 55)
        self.enemy_plane_spawned = 0
        self.enemy_heli_spawned = 0
        self.level_completed = False

        #EVERYTHING ELSE
        self.set_animated_ocean_background("ocean", frame_count=4, tile_size=32, scroll_speed=2, anim_speed=8)
        self.add_room_object(Plane(self, 245, Globals.SCREEN_HEIGHT - 200))
        for y in [-100, -300, -500]:
            island_cls = random.choice([Island1, Island2, Island3])
            self.add_room_object(island_cls(self, random.randint(65, Globals.SCREEN_WIDTH - 130), y))
        self.hand = HandObject(self, 350, 800, image_path='Images/hand.png')
        self.add_room_object(self.hand)
        self.add_room_object(Banner(self, 0, 680))
        self.score_text = TextObject(self, 68, 733, f'Lives: {Globals.LIVES}')
        self.score_text.depth = 200
        self.score_text.font = os.path.join('fonts', 'font.ttf')
        self.score_text.size = 45
        self.score_text.colour = (255, 255, 255)
        self.score_text.update_text()
        self.add_room_object(self.score_text)
        self.fire_bullet_sound = self.load_sound("fire_bullet.mp3")
        self.explosion_sound = self.load_sound("explosion.mp3")
        self.boss_explosion_sound = self.load_sound("bossexplosion.mp3")
        self.crash_sound = self.load_sound("crash.mp3")
        self.game_music = self.load_sound("game.mp3")
        self.finish_music = self.load_sound("finish.mp3")
        self.game_music.set_volume(0.4)
        self.game_music.play(-1)

        #spawning
        self.level_config = {
            1: {'planes': 15, 'plane_freq': 45, 'helis': 0, 'heli_freq': 0, 'boss': False},
            2: {'planes': 15, 'plane_freq': 35, 'helis': 2, 'heli_freq': 150, 'boss': False},
            3: {'planes': 0, 'plane_freq': 0, 'helis': 0, 'heli_freq': 0, 'boss': True},
            4: {'planes': 20, 'plane_freq': 30, 'helis': 10, 'heli_freq': 58, 'boss': False},
            5: {'planes': 15, 'plane_freq': 25, 'helis': 15, 'heli_freq': 24, 'boss': True},
        }

        self.config = self.level_config.get(self.level_number, self.level_config[1])
        Globals.expected_enemies = self.config['planes'] + self.config['helis']

    def update_score(self, value):
        Globals.LIVES += value
        if Globals.LIVES <= 0:
            self.game_failed_screen()
        self.score_text.text = f'Lives: {Globals.LIVES}'
        self.score_text.update_text()

    def step(self):
        if self.boss and self.boss_health_bar_text:
            hp = max(0, self.boss.health)
            filled = int((hp / self.boss.max_health) * 25)
            bar = f"[{'█' * filled}{'░' * (25 - filled)}]"
            self.boss_health_bar_text.text = bar
            self.boss_health_bar_text.update_text()
        total_spawned = self.enemy_plane_spawned + self.enemy_heli_spawned
        if total_spawned >= (self.config['planes'] + self.config['helis']) and Globals.total_count <= 0 and not self.config['boss']:
            self.boss_defeated_timer += 1
            if self.boss_defeated_timer == 1:
                for obj in list(self.objects):
                    if obj.__class__.__name__ in ['Enemy', 'EnemyHeli', 'EnemyBullet']:
                        self.delete_object(obj)
                self.show_level_complete()
                if self.game_music:
                    self.game_music.stop()
                if self.finish_music:
                    self.finish_music.play()
                    self.finish_music.set_volume(0.4)
                Globals.total_count = 0
                Globals.destroyed_count = 0
            if self.boss_defeated_timer > 90:
                self.spawn_battleship_and_land()
        if hasattr(self, "auto_landing") and self.auto_landing:
            if self.landing_plane:
                dx = self.plane_target_x - self.landing_plane.x
                dy = self.plane_target_y - self.landing_plane.y
                dist = (dx ** 2 + dy ** 2) ** 0.5
                if self.landing_plane:
                    dx = self.plane_target_x - self.landing_plane.x
                    dy = self.plane_target_y - self.landing_plane.y
                    dist = (dx ** 2 + dy ** 2) ** 0.5
                    if dist > 100:
                        self.plane_slowdown_speed = 6
                    elif dist > 25:
                        self.plane_slowdown_speed = max(3, self.plane_slowdown_speed - 0.05)
                    else:
                        self.plane_slowdown_speed = max(1, self.plane_slowdown_speed - 0.05)
                    if dist > 4:
                        self.landing_plane.x += dx / dist * self.plane_slowdown_speed
                        self.landing_plane.y += dy / dist * self.plane_slowdown_speed
                    else:
                        if not self.score_displayed:
                            self.show_score_screen()
                            self.score_displayed = True

    def catch_events(self, events):
        self.spawn_tick += 1

        if self.enemy_plane_spawned < self.config['planes'] and self.spawn_tick % self.config['plane_freq'] == 0:
            self.spawn_enemy_plane()

        if self.enemy_heli_spawned < self.config['helis'] and self.spawn_tick % self.config['heli_freq'] == 0:
            self.spawn_enemy_heli()

        if self.config['boss'] and not self.boss_spawned:
            total_spawned = self.enemy_plane_spawned + self.enemy_heli_spawned
            if total_spawned >= (self.config['planes'] + self.config['helis']) and Globals.total_count == 0:
                self.spawn_boss()
                self.boss_spawned = True

        if hasattr(self, "awaiting_menu_input") and self.awaiting_menu_input:
            for event in events:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    Globals.return_to_menu_after_level = True
                    from Rooms.Menu import Menu
                    self.next_room = Menu(self.screen, self.joysticks)
                    self.finish_music.stop()
                    self.crash_sound.stop()
                    self.running = False
                    self.quitting = False
                    return

        self.step()
        self.check_boss_status()

    def spawn_enemy_plane(self):
        self.add_room_object(Enemy(self, random.randint(0, Globals.SCREEN_WIDTH - 80), -200))
        Globals.total_count += 1
        self.enemy_plane_spawned += 1

    def spawn_enemy_heli(self):
        self.add_room_object(EnemyHeli(self, random.randint(0, Globals.SCREEN_WIDTH - 60), -200))
        Globals.total_count += 1
        self.enemy_heli_spawned += 1

    def spawn_boss(self):
        self.boss = HiryuBoss(self, Globals.SCREEN_WIDTH + 100, 100)
        self.add_room_object(self.boss)
        import os

        x_center = Globals.SCREEN_WIDTH // 2 - 150
        self.boss_health_bar_text = TextObject(self, x_center, 35, "")
        self.boss_health_bar_text.font = os.path.join('fonts', 'progressfont.ttf')
        self.boss_health_bar_text.size = 18
        self.boss_health_bar_text.colour = (255, 20, 20)
        self.boss_health_bar_text.depth = 999
        self.add_room_object(self.boss_health_bar_text)

        self.boss_label_text = TextObject(self, Globals.SCREEN_WIDTH // 2 - 85, 0, "Hiryu Carrier")
        self.boss_label_text.font = os.path.join('fonts', 'font.ttf')
        self.boss_label_text.size = 26
        self.boss_label_text.colour = (0, 0, 0)
        self.boss_label_text.depth = 200
        self.boss_label_text.update_text()
        self.add_room_object(self.boss_label_text)

    def check_boss_status(self):
        if self.boss_defeated:
            self.boss_defeated_timer += 1
            if self.boss and self.boss_defeated_timer == 1:
                self.boss_explosion_sound.play()
                self.boss_explosion_sound.set_volume(1.0)
                self.show_level_complete()
                for obj in list(self.objects):
                    if obj.__class__.__name__ in ['Enemy', 'EnemyHeli', 'EnemyBullet']:
                        self.delete_object(obj)

                if self.game_music:
                    self.game_music.stop()
                if self.finish_music:
                    self.finish_music.play()
                    self.finish_music.set_volume(0.4)

                ex_y = self.boss.y + self.boss.height // 2 - 50
                self.add_room_object(Explosion(self, self.boss.x + 0, ex_y + 40))
                self.add_room_object(Explosion(self, self.boss.x + 150, ex_y + 40))
                self.add_room_object(Explosion(self, self.boss.x + 300, ex_y + 40))

                self.delete_object(self.boss)
                self.boss = None
                Globals.total_count = 0
                Globals.destroyed_count = 0

            if self.boss_defeated_timer > 90:
                self.spawn_battleship_and_land()
                if self.boss_health_bar_text:
                    self.delete_object(self.boss_health_bar_text)
                    self.boss_health_bar_text = None
                if self.boss_label_text:
                    self.delete_object(self.boss_label_text)
                    self.boss_label_text = None

    def show_level_complete(self):
        complete_text = TextObject(self, Globals.SCREEN_WIDTH // 2 - 165, Globals.SCREEN_HEIGHT // 2, "LEVEL COMPLETE!")
        complete_text.font = os.path.join('fonts', 'font.ttf')
        complete_text.size = 40
        complete_text.colour = (255, 255, 0)
        complete_text.depth = 300
        complete_text.update_text()
        self.add_room_object(complete_text)

    def spawn_battleship_and_land(self):
        if getattr(self, "battleship_spawned", False):
            return
        self.add_room_object(Battleship(self, Globals.SCREEN_WIDTH // 2 - 200, -1100, 100))  # spawn from top
        self.auto_landing = True
        self.landing_plane = self.get_plane()
        self.plane_target_x = Globals.SCREEN_WIDTH // 2 - 6
        self.plane_target_y = 300
        self.plane_slowdown_speed = 4
        self.score_displayed = False
        self.battleship_spawned = True

    def get_plane(self):
        for obj in self.objects:
            if isinstance(obj, Plane):
                return obj
        return None

    def show_score_screen(self):
        if getattr(self, "score_screen_displayed", False):
            return

        x = 50
        y = 100
        font_path = os.path.join('fonts', 'font.ttf')

        overlay = menuobjects(self, 25, 75)
        overlay.depth = 101
        self.add_room_object(overlay)

        stats = [
            f"Planes Destroyed: {Globals.destroyed_planes}",
            f"Helicopters Destroyed: {Globals.destroyed_helis}",
            f"Bosses Destroyed: {Globals.destroyed_bosses}",
        ]
        earned_vc = Globals.destroyed_planes + Globals.destroyed_helis * 2 + Globals.destroyed_bosses * 5
        Globals.vc += earned_vc
        self.update_data_file("vc", Globals.vc)
        stats.append(f"Victory Credits Earned: {earned_vc}")
        stats.append("Press [ENTER] to return to Menu")

        for i, line in enumerate(stats):
            final_text = TextObject(self, x, y + i * 50, line)
            final_text.font = font_path
            final_text.size = 30
            final_text.colour = (255, 255, 255)
            final_text.depth = 250
            final_text.update_text()
            self.add_room_object(final_text)
        self.awaiting_menu_input = True
        self.score_screen_displayed = True

    def game_failed_screen(self):
        if getattr(self, "failed_screen_displayed", False):
            return
        for obj in list(self.objects):
            if obj.__class__.__name__ in ['Enemy', 'EnemyHeli', 'EnemyBullet']:
                self.delete_object(obj)

        x = 50
        y = 100
        font_path = os.path.join('fonts', 'font.ttf')
        overlay = menuobjects(self, 25, 75)
        overlay.depth = 101
        self.add_room_object(overlay)

        self.game_music.stop()
        self.crash_sound.play()
        stats = [
            "MISSION FAILED",
            f"Planes Destroyed: {Globals.destroyed_planes}",
            f"Helicopters Destroyed: {Globals.destroyed_helis}",
            f"Bosses Destroyed: {Globals.destroyed_bosses}",
        ]
        stats.append("Press [ENTER] to return to Menu")

        for i, line in enumerate(stats):
            final_text = TextObject(self, x, y + i * 50, line)
            final_text.font = font_path
            final_text.size = 30
            final_text.colour = (255, 255, 255)
            final_text.depth = 250
            final_text.update_text()
            self.add_room_object(final_text)

        self.awaiting_menu_input = True
        self.failed_screen_displayed = True

    def update_data_file(self, key, value):
        data = {}
        if os.path.exists(Globals.DATA_FILE):
            with open(Globals.DATA_FILE, "r") as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        data[k] = v

        if key == "levels_unlocked":
            unlocked_str = ",".join(str(k) for k, v in value.items() if v)
            data[key] = unlocked_str
        else:
            data[key] = str(value)

        with open(Globals.DATA_FILE, "w") as f:
            for k, v in data.items():
                f.write(f"{k}={v}\n")