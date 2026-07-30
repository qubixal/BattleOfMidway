import pygame


from GameFrame import Globals
from GameFrame import RoomObject
from Objects.Bullet import Bullet


class Plane(RoomObject):
    def __init__(self, room, x, y):
        RoomObject.__init__(self, room, x, y)
        if Globals.Jet_Unlocked:
            self.width = 54
            self.height = 56
            self.image1 = self.load_image('jet.png')
            self.set_image(self.image1, 54, 56)
            self.move_speed_x = 12
            self.move_speed_y = 6
            self.shoot_cooldown = 10
        else:
            self.width = 64
            self.height = 51
            self.image1 = self.load_image('plane1.png')
            self.image2 = self.load_image('plane2.png')
            self.image3 = self.load_image('plane3.png')
            self.image4 = self.load_image('plane4.png')
            self.set_image(self.image1, 64, 51)
            self.curr_img = 1
            self.move_speed_x = 8
            self.move_speed_y = 4
            self.shoot_cooldown = 20

        self.depth = 100
        # - Register the Plane to handle key events - #
        self.handle_key_events = True
        # - Allow bullet fire (limit firing) - #
        self.can_shoot = True
        # - Register collisions with enemy - #
        self.register_collision_object('Enemy')
        self.register_collision_object('EnemyHeli')
        self.set_timer(5, self.update_image)
        self.register_collision_object('EnemyBullet')

        self.invulnerable = False
        self.invuln_time_ms = 1000

    def update_image(self):
        current_x, current_y = self.x, self.y
        if Globals.Jet_Unlocked:
            pass
        else:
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
        self.x = current_x
        self.y = current_y
        self.set_timer(5, self.update_image)

    def step(self):
        # - Keep object in the room - #
        if self.x <= 0:
            self.x = 0
        elif self.x + self.width >= Globals.SCREEN_WIDTH:
            self.x = Globals.SCREEN_WIDTH - self.width
        if self.y <= 0:
            self.y = 0
        elif self.y + self.height >= Globals.SCREEN_HEIGHT - 60:
            self.y = Globals.SCREEN_HEIGHT - 60 - self.height

        if self.invulnerable and pygame.time.get_ticks() % 200 < 100:
            self.visible = False
        else:
            self.visible = True

    def key_pressed(self, key):
        if hasattr(self.room, "auto_landing") and self.room.auto_landing:
            return  #disabled
        else:
            if key[pygame.K_LEFT]:
                self.x -= self.move_speed_x
            if key[pygame.K_RIGHT]:
                self.x += self.move_speed_x
            if key[pygame.K_UP]:
                self.y -= self.move_speed_y
            if key[pygame.K_DOWN]:
                self.y += self.move_speed_y
            if key[pygame.K_SPACE]:
                self.fire_bullet()

    def fire_bullet(self):
        if self.can_shoot:
            self.room.fire_bullet_sound.play()
            self.room.fire_bullet_sound.set_volume(0.5)
            new_bullet = Bullet(self.room, self.rect.centerx, self.y)
            if Globals.Jet_Unlocked:
                new_bullet.x -= self.width // 10
            else:
                new_bullet.x -= self.width // 16
            self.room.add_room_object(new_bullet)
            self.room.set_timer(self.shoot_cooldown, self.reset_shooting)
            self.can_shoot = False

    def reset_shooting(self):
        self.can_shoot = True

    def handle_collision(self, other):
        if self.invulnerable:
            return
        other_type = type(other).__name__
        if other_type in ('Enemy', 'EnemyHeli'):
            self.room.explosion_sound.play()
            self.room.explosion_sound.set_volume(1.0)
            if other_type == 'Enemy':
                Globals.destroyed_planes += 1
            else:
                Globals.destroyed_helis += 1
            self.delete_object(other)
            Globals.destroyed_count += 1
            Globals.total_count -= 1
            self.room.update_score(-1)
            Globals.LIVES -= 1
            if Globals.LIVES <= 0:
                self.room.game_failed_screen()
                return
            self.become_invulnerable()
        elif other_type == 'EnemyBullet':
            self.room.explosion_sound.play()
            self.room.explosion_sound.set_volume(0.5)
            other.delete()
            Globals.LIVES -= 1
            if Globals.LIVES <= 0:
                self.room.game_failed_screen()
                return
            self.become_invulnerable()

    def become_invulnerable(self):
        self.invulnerable = True
        self.set_timer(int(self.invuln_time_ms / 20), self.reset_invulnerability)

    def reset_invulnerability(self):
        self.invulnerable = False