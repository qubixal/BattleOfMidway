from GameFrame import RoomObject
from GameFrame import Globals

class Bullet(RoomObject):
    def __init__(self, room, x, y):
        RoomObject.__init__(self, room, x, y)

        image = self.load_image('bullet.png')
        self.set_image(image, 9, 20)

        self.y_speed = -8
        self.register_collision_object('Enemy')
        self.register_collision_object('EnemyHeli')

    def step(self):
        if self.y < 0 - self.height:
            self.room.delete_object(self)

    def handle_collision(self, other):
        other_type = type(other).__name__
        if other_type == 'Enemy' or other_type == 'EnemyHeli':
            if other_type == 'Enemy':
                Globals.destroyed_planes += 1
            else:
                Globals.destroyed_helis += 1
            self.room.explosion_sound.play()
            self.room.explosion_sound.set_volume(0.8)
            Globals.destroyed_count += 1

            self.room.delete_object(other)
            Globals.total_count -= 1
            self.room.delete_object(self)