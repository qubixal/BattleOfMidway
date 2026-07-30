from GameFrame import RoomObject

class TitleBanner(RoomObject):
    def __init__(self, room, x, y):
        RoomObject.__init__(self, room, x, y)

        image = self.load_image('titlebanner.png')
        self.set_image(image, 520, 120)

        self.depth = 150
