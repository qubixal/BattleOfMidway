import random
from GameFrame import Globals, RoomObject
from Objects.Explosion import Explosion

class HiryuBoss(RoomObject):
    def __init__(self, room, x, y):
        RoomObject.__init__(self, room, x, y)
        self.image = self.load_image('hiryu.png')
        self.set_image(self.image, 300, 75)
        if Globals.LevelSelected == 3:
            self.max_health = 40
            self.health = 40
        else:
            self.max_health = 75
            self.health = 75
        self.depth = 40
        self.width = 300
        self.height = 75

        self.entering = True
        self.enter_speed = -4
        self.oscillating_left = False
        self.register_collision_object('Bullet')

        # Timers for shooting/spawning objects
        self.set_timer(30, self.spawn_enemy)
        self.set_timer(45, self.spawn_helicopters)
        self.set_timer(60, self.spawn_bullets)

    def step(self):
        if self.entering:
            self.x += self.enter_speed
            if self.x <= 100:
                self.entering = False
            return

        speed = 3.5
        if self.oscillating_left:
            self.x -= speed
            if self.x <= 20:
                self.oscillating_left = False
        else:
            self.x += speed
            if self.x >= 280:
                self.oscillating_left = True

        # self.y = constant_y_value  # If needed to enforce y level

    def spawn_enemy(self):
        from Objects.Enemy import Enemy
        for _ in range(3):
            spawn_x = random.randint(int(self.x), int(self.x +  self.width))
            spawn_y = self.y + self.height
            self.room.add_room_object(Enemy(self.room, spawn_x, spawn_y))
            Globals.total_count += 1
        self.set_timer(150, self.spawn_enemy)

    def spawn_helicopters(self):
        from Objects.EnemyHeli import EnemyHeli
        for _ in range(3):
            spawn_x = random.randint(int(self.x), int(self.x + self.width))
            spawn_y = self.y + self.height
            self.room.add_room_object(EnemyHeli(self.room, spawn_x, spawn_y))
            Globals.total_count += 1
        self.set_timer(180, self.spawn_helicopters)

    def spawn_bullets(self):
        from Objects.EnemyBullet import EnemyBullet
        for _ in range(5):
            spawn_x = random.randint(int(self.x), int(self.x + self.width))
            spawn_y = self.y
            self.room.add_room_object(EnemyBullet(self.room, spawn_x, spawn_y))
            Globals.total_count += 1
        self.set_timer(120, self.spawn_bullets)

    def handle_collision(self, other):
        from Objects.Bullet import Bullet
        if isinstance(other, Bullet):
            self.health -= 1
            self.room.delete_object(other)
            if self.health <= 0 and not self.room.boss_defeated:
                Globals.destroyed_bosses += 1
                self.room.boss_defeated = True
                self.room.boss_defeated_timer = 0
