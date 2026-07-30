import pygame

class CreditsButton:
    def __init__(self, image_path, pos, callback):
        self.image = pygame.image.load(image_path).convert_alpha()
        self.rect = self.image.get_rect(topleft=pos)
        self.callback = callback
        self.depth = 99

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def check_click(self, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.callback()
