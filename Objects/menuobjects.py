from GameFrame import RoomObject, Globals, TextObject
import pygame

class menuobjects(RoomObject):
    def __init__(self, room, x, y):
        RoomObject.__init__(self, room, x, y)

        image = self.load_image('creditback.png')
        self.set_image(image, Globals.SCREEN_WIDTH-50, Globals.SCREEN_HEIGHT-150)

        self.depth = 50