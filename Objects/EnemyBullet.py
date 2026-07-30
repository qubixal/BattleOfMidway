from GameFrame import RoomObject, Globals

class EnemyBullet(RoomObject):
    def __init__(self, room, x, y):
        RoomObject.__init__(self, room, x, y)
        image = self.load_image('enemybullet.png')
        self.set_image(image, 9, 20)
        self.y_speed = 6  #downward
        self.has_collided = False  # Prevent multiple damage
        self.register_collision_object('Plane')

    def step(self):
        self.y += self.y_speed
        if self.y > Globals.SCREEN_HEIGHT:
            self.room.delete_object(self)

    def handle_collision(self, other):
        if self.has_collided:
            return  #collision already happened

        other_type = type(other).__name__
        if other_type == 'Plane':
            self.has_collided = True  #processed
            self.room.update_score(-1)
            self.room.explosion_sound.play()
            self.room.explosion_sound.set_volume(0.8)
            self.room.delete_object(self)