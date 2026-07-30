import pygame
import random
from GameFrame import RoomObject

class HandObject(RoomObject):
    def __init__(self, room, x, y, image_path='Images/hand.png'):
        super().__init__(room, x, y)
        self.image = pygame.image.load(image_path).convert_alpha()
        self.depth = 200
        self.rect = self.image.get_rect(topleft=(self.x, self.y))  # ← CORRECT
        self.targets = [(310, 770), (310, 740), (350, 800)]
        self.current_target_index = 0
        self.speed = 1
        self.moving = True
        self.handle_key_events = False
        self.handle_mouse_events = False
        self.pausing = False
        self.pause_start_time = 0
        self.pause_duration_ms = random.randint(3000, 12000)

    def step(self):
        if self.pausing:
            elapsed = pygame.time.get_ticks() - self.pause_start_time
            if elapsed >= self.pause_duration_ms:
                self.pausing = False
                self.current_target_index = 0
            else:
                return
        target_x, target_y = self.targets[self.current_target_index]
        dx = target_x - self.x
        dy = target_y - self.y
        dist = (dx ** 2 + dy ** 2) ** 0.5

        if dist < self.speed:
            self.x, self.y = target_x, target_y

            if self.current_target_index == len(self.targets) - 1:
                self.pausing = True
                self.pause_start_time = pygame.time.get_ticks()
            else:
                self.current_target_index += 1
        else:
            self.x += self.speed * dx / dist
            self.y += self.speed * dy / dist

        self.rect.topleft = (self.x, self.y)