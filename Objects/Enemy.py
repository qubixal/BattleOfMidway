import random
from GameFrame import Globals
from GameFrame import RoomObject


class Enemy(RoomObject):

    def __init__(self, room, x, y):
        RoomObject.__init__(self, room, x, y)

        self.image1 = self.load_image('enemy1.png')
        self.image2 = self.load_image('enemy2.png')
        self.image3 = self.load_image('enemy3.png')
        self.image4 = self.load_image('enemy4.png')
        self.set_image(self.image1, 64, 51)
        self.curr_img = 1
        self.width = 64
        self.height = 51
        self.depth = 50
        self.y_speed = 6
        self.set_timer(5, self.update_image)
        self.set_timer(random.randint(60, 120), self.shoot_bullet)

    def shoot_bullet(self):
        from Objects.EnemyBullet import EnemyBullet
        bullet = EnemyBullet(self.room, self.x + self.width // 2 - 4, self.y + self.height)
        self.room.add_room_object(bullet)
        self.set_timer(random.randint(60, 120), self.shoot_bullet)

    def update_image(self):
        self.curr_img += 1
        if self.curr_img > 3:
            self.curr_img = 0
        if self.curr_img == 0:
            self.set_image(self.image1, 64, 51)
        elif self.curr_img == 1:
            self.set_image(self.image2, 64, 51)
        elif self.curr_img == 2:
            self.set_image(self.image3, 64, 51)
        elif self.curr_img == 3:
            self.set_image(self.image4, 64, 51)
        elif self.curr_img == 4:
            self.set_image(self.image1, 64, 51)
        self.set_timer(5, self.update_image)

    def step(self):
        if self.y >= Globals.SCREEN_HEIGHT:
            self.room.delete_object(self)
            Globals.total_count -= 1