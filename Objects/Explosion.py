import pygame
from GameFrame import RoomObject, Globals
import os

class Explosion(RoomObject):
    def __init__(self, room, x, y):
        super().__init__(room, x, y)

        self.sprite_sheet = pygame.image.load(os.path.join('Images', 'explosion.png')).convert_alpha()
        self.frames = []
        self.move_down = True
        for i in range(12):
            col = i
            row = 0
            frame_rect = pygame.Rect(col * 96, row * 96, 96, 96)
            frame = self.sprite_sheet.subsurface(frame_rect)
            self.frames.append(pygame.transform.scale(frame, (96, 96)))
        self.current_frame = 0
        self.set_image(self.frames[self.current_frame], 96, 96)
        self.set_timer(3, self.next_frame)

    def next_frame(self):
        self.current_frame += 1
        if self.move_down:
            self.y += 6
        if self.current_frame >= len(self.frames):
            self.room.delete_object(self)
        else:
            self.set_image(self.frames[self.current_frame], 96, 96)
            self.set_timer(10, self.next_frame)
    def step(self):
        if self.move_down:
            self.y += 6
        if self.y > Globals.SCREEN_HEIGHT:
            self.room.delete_object(self)