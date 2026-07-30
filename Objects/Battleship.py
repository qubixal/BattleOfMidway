from GameFrame import RoomObject, Globals
import pygame
import random

class Battleship(RoomObject):
    def __init__(self, room, x, y, extra):
        RoomObject.__init__(self, room, x, y, extra)
        self.y = y
        self.target_y = extra
        self.x = x
        self.depth = 10
        self.speed = 8
        if Globals.Ship_Unlocked:
            image = self.load_image('ship.png')
        else:
            image = self.load_image('AircraftCarrier.png')
        self.set_image(image, 400, 1000)

    def step(self):
        is_menu = self.room.__class__.__name__ == "Menu"
        if is_menu:
            if self.y > self.target_y:
                self.y -= self.speed
                if self.y <= self.target_y:
                    self.y = self.target_y
                    Globals.BattleshipDocked = True
            if Globals.BattleshipDocked:
                self.room.drawMenu()

        else:
            if self.y < self.target_y:
                self.y += self.speed
                if self.y >= self.target_y:
                    self.y = self.target_y

    def is_docked(self):
        return self.y <= self.target_y