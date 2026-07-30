import pygame
import os
from GameFrame.Globals import Globals
from GameFrame.RoomObject import RoomObject

class FallingText(RoomObject):
    def __init__(self, room, text, font_path, start_y, target_y, speed=4):
        RoomObject.__init__(self, room, Globals.SCREEN_WIDTH // 2, start_y)
        self.handle_key_events = False
        self.handle_mouse_events = False
        self.collision_object_types = []

        self.font = pygame.font.Font(font_path, 80)
        self.text = text
        self.image = self.font.render(self.text, True, (255, 255, 255))
        self.rect = self.image.get_rect(center=(Globals.SCREEN_WIDTH // 2, start_y))

        self.target_y = target_y
        self.speed = speed
        self.falling = True

    def update(self):
        if self.falling:
            if self.rect.y < self.target_y:
                self.rect.y += self.speed
                self.y = self.rect.y
            else:
                self.falling = False
                # Notify room to proceed to menu
                self.room.falling_text_done = True

    def step(self):
        self.image = self.font.render(self.text, True, (255, 255, 255))
