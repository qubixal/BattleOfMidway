import pygame
import os
from GameFrame import Level, Globals


class Title(Level):
    def __init__(self, screen, joysticks):
        super().__init__(screen, joysticks)
        #self.checkscreensize()
        self.initialize_save_data()

        self.title_sound = self.load_sound("title.mp3")
        self.title_sound.play()
        self.title_sound.set_volume(0.6)

        self.start_image = pygame.image.load(os.path.join('Images', 'qubixal.png')).convert_alpha()
        self.start_x = Globals.SCREEN_WIDTH // 2 - self.start_image.get_width() // 2
        self.start_y = -self.start_image.get_height()
        self.target_y = 150
        self.fall_speed = 6
        self.falling_done = False
        self.stall_frames = 30  # Pause
        self.stall_counter = 0

        # set up text
        font_path = os.path.join('fonts', 'font.ttf')
        self.text_font = pygame.font.Font(font_path, 50)
        self.text_surface = self.text_font.render("Qubixal Studios", True, (255, 255, 255))
        self.text_visible = False  # Show text

#actuall important stuff

    def step(self):
        if not self.falling_done:
            if self.start_y < self.target_y:
                self.start_y += self.fall_speed
            else:
                self.falling_done = True
                self.text_visible = True  # Show text now
        else:
            self.stall_counter += 1
            if self.stall_counter >= self.stall_frames:
                self.running = False  # End Title screen to move on

    def catch_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
                self.quitting = True
                Globals.exiting = True

    def run(self):
        self.running = True
        while self.running:
            self._clock.tick(Globals.FRAMES_PER_SECOND)
            events = pygame.event.get()
            self.catch_events(events)
            self.step()

            self.screen.fill((0, 0, 0))
            if self.background_image:
                self.screen.blit(self.background_image, (0, 0))

            self.screen.blit(self.start_image, (self.start_x, self.start_y))

            # Draw the text below the image if visible
            if self.text_visible:
                text_x = Globals.SCREEN_WIDTH // 2 - self.text_surface.get_width() // 2
                text_y = self.start_y + self.start_image.get_height() + 20  # 20 px below the image
                self.screen.blit(self.text_surface, (text_x, text_y))

            pygame.display.update()

        return self.quitting

    def initialize_save_data(self):
        if not os.path.exists(Globals.DATA_FILE):
            with open(Globals.DATA_FILE, "w") as f:
                f.write("vc=0\n")
                f.write("levels_unlocked=1\n")
                f.write("jet_fragments=0\n")
                f.write("ship_fragments=0\n")

        with open(Globals.DATA_FILE, "r") as f:
            for line in f:
                if "=" in line:
                    key, value = line.strip().split("=", 1)
                    if key == "vc":
                        Globals.vc = int(value)
                    elif key == "jet_fragments":
                        Globals.jet_fragments = int(value)
                        if Globals.jet_fragments >= 25:
                            Globals.Jet_Unlocked = True
                    elif key == "ship_fragments":
                        Globals.ship_fragments = int(value)
                        if Globals.ship_fragments >= 25:
                            Globals.Ship_Unlocked = True
                    elif key == "levels_unlocked":
                        #convert to dict
                        if value.strip():
                            unlocked_list = [int(x) for x in value.split(",")]
                            Globals.levels_unlocked = {level: True for level in unlocked_list}
                            Globals.unlocked_levels = max(unlocked_list)
                        else:
                            Globals.levels_unlocked = {}
                            Globals.unlocked_levels = 0

#CHECK SCREEN SIZE
    def checkscreensize(self):
        screen_info = pygame.display.Info()
        desktop_height = screen_info.current_h
        print(desktop_height)
        if desktop_height < 850:
            warning_screen = pygame.display.set_mode((600, 250))
            font = pygame.font.Font(None, 36)
            warning_text = font.render("Warning: This game uses a 600*800 window.", True, (255, 255, 255))
            cont_text = font.render("Make sure your display is at least 1080p.", True, (255, 255, 255))
            subtext = font.render("Press any key to continue.", True, (255, 255, 255))
            warning_screen.fill((0, 0, 0))
            warning_screen.blit(warning_text, (30, 60))
            warning_screen.blit(cont_text, (30, 100))
            warning_screen.blit(subtext, (30, 140))
            pygame.display.flip()

            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.KEYDOWN or event.type == pygame.QUIT:
                        pygame.display.set_mode((600, 800))
                        waiting = False