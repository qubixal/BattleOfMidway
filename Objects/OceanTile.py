import pygame
from GameFrame import Globals

class OceanTile:
    def __init__(self, x, y, frames, frame_duration):
        self.x = x
        self.y = y
        self.frames = frames
        self.frame_duration = frame_duration
        self.frame_index = 0
        self.frame_timer = frame_duration
        self.image = frames[0]

    def update(self, dt, scroll_speed):
        self.y += scroll_speed * dt / 1000
        self.frame_timer -= dt
        if self.frame_timer <= 0:
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]
            self.frame_timer = self.frame_duration

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))
