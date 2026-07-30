import pygame
import os
from GameFrame import Level, Globals, TextObject
from Objects import Battleship, LevelsButton, CreditsButton, TitleBanner, menuobjects, ShopButton, GachaMachine, DailyGift

class Menu(Level):
    def __init__(self, screen, joysticks):
        Level.__init__(self, screen, joysticks)
        self.showing_credits = False
        self.level_select_active = False
        #init everythingelse
        self.font_path = os.path.join('fonts', 'font.ttf')
        self.menu_font = pygame.font.Font(self.font_path, 48)
        self.title_font = pygame.font.Font(self.font_path, 64)
        self.temp_message = None
        self.temp_message_timer = 0
        self.fragment_bars = []
        self.old_jet_fragments = Globals.jet_fragments
        self.old_ship_fragments = Globals.ship_fragments

        self.level_options = ['Level 1', 'Level 2', 'Level 3', 'Level 4', 'Level 5']
        self.level_selected_index = 0
        self.level_option_objects = []
        self.options = ['Start Game', 'Credits']
        self.selected_index = 0

        #init sound
        self.level_select_sound = pygame.mixer.Sound(os.path.join('Sounds', 'levelselect.mp3'))
        pygame.mixer.music.load(os.path.join('Sounds', 'soundtrack.mp3'))
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)

        #init objects
        self.set_animated_ocean_background("ocean", frame_count=4, tile_size=32, scroll_speed=2, anim_speed=8)
        self.add_room_object(Battleship(self,100, 800, -400))

        self.CreditsButton = CreditsButton(os.path.join('Images', 'CreditsButton.png'), (302, 620), self.open_credits)
        self.LevelsButton = LevelsButton(os.path.join('Images', 'LevelsButton.png'), (302, 680), self.activate_level_select)
        self.ShopButton = ShopButton(os.path.join("Images", "shopbutton.png"), (298, 630), self.open_shop)
        self.gacha_machine = GachaMachine(self, 70, 250)
        self.credits_open = False
        self.levels_open = False
        self.shop_hasopened = False
        self.shop_open = False
        self.gacha_machine = None

#DRAWING STUFF
    def drawMenu(self):
        self.add_room_object(TitleBanner(self, 45, 100))

        self.CreditsButton.draw(self.screen)
        self.LevelsButton.draw(self.screen)
        self.ShopButton.draw(self.screen)

        if self.showing_credits and not self.credits_open:
            self.draw_credits_popup()
            self.credits_open = True
        if self.level_select_active and not self.levels_open:
            self.draw_level_select()
            self.levels_open = True
        if self.shop_open and not self.shop_hasopened:
            self.open_shop()
            pygame.mixer.music.stop()
            pygame.mixer.music.load(os.path.join('Sounds', 'shop.mp3'))
            pygame.mixer.music.set_volume(0.4)
            pygame.mixer.music.play(-1)
            self.shop_hasopened = True

        if self.shop_open and self.gacha_machine:
            self.gacha_machine.step()
            if self.vc_display:
                self.vc_display.text = f"Victory Credits: {Globals.vc}"
                self.vc_display.update_text()
            if self.old_jet_fragments != Globals.jet_fragments or self.old_ship_fragments != Globals.ship_fragments:
                if Globals.jet_fragments > 25 or Globals.ship_fragments > 25:
                    Globals.jet_fragments = 25
                    Globals.ship_fragments = 25
                else:
                    for bar in self.fragment_bars:
                        self.delete_object(bar["label_obj"])
                        self.delete_object(bar["bar_obj"])
                    self.fragment_bars.clear()
                    self.create_fragment_bar("Jet Fragments", Globals.jet_fragments, 25, 480, (255, 200, 0))
                    self.create_fragment_bar("Ship Fragments", Globals.ship_fragments, 25, 530, (0, 200, 255))
                    self.old_jet_fragments = Globals.jet_fragments
                    self.old_ship_fragments = Globals.ship_fragments

        if self.temp_message_timer > 0:
            self.temp_message_timer -= 1
            if self.temp_message_timer == 0 and self.temp_message is not None:
                self.delete_object(self.temp_message)
                self.temp_message = None

    def draw_credits_popup(self):
        self.add_room_object(menuobjects(self, 25, 75))

        credit_lines = [
            "inspired by the Battle of Midway",
            "Battleship inspired by USS Midway",
            "Boss inspired by Hiryu Carrier",
            "",
            "Originally War Aviator",
            "Re-Programmed by Qubixal Studios",
            "All art assets courtesy of QBS.",
            "",
            "Royalty Free SFX from Pixabay",
            "Soundtracks from Kevin MacLeod,",
            "Ian Aisling, and Capturez",
            "",
            "",
            "©2025, Qubixal Studios (QBS)"
            "",
            "Press [Enter] to return..."
        ]

        start_y = 250
        spacing = 25

        for i, line in enumerate(credit_lines):
            line_text = TextObject(self, 50, start_y + i * spacing, line)
            line_text.font = os.path.join('fonts', 'font.ttf')
            line_text.size = 25
            line_text.colour = (255, 255, 255)
            line_text.depth = 200
            line_text.update_text()
            self.add_room_object(line_text)

    def draw_level_select(self):
        #clear
        for obj in self.level_option_objects:
            self.delete_object(obj)
        self.level_option_objects.clear()

        self.add_room_object(menuobjects(self, 25, 75))

        #select level
        title = TextObject(self, 60, 200, "Select Level...")
        title.font = self.font_path
        title.size = 54
        title.colour = (255, 255, 255)
        title.depth = 200
        title.update_text()
        title.rect.centerx = Globals.SCREEN_WIDTH // 2
        self.add_room_object(title)

        level_nav_lines = [
            "Use [Arrow Keys] to select, enter to confirm",
            "[Esc] to return to menu...",
        ]

        start_y = 260
        spacing = 25

        for i, line in enumerate(level_nav_lines):
            line_text = TextObject(self, 60, start_y + i * spacing, line)
            line_text.font = os.path.join('fonts', 'font.ttf')
            line_text.size = 22
            line_text.colour = (255, 255, 255)
            line_text.depth = 200
            line_text.update_text()
            self.add_room_object(line_text)

        #levels
        start_y = 320
        spacing = 50

        for i, option in enumerate(self.level_options):
            level_num = i + 1
            unlocked = Globals.levels_unlocked.get(level_num, False)
            if i == self.level_selected_index:
                if unlocked:
                    display_text = f"> | {option} | <"
                    color = (0, 255, 200)
                else:
                    cost = level_num * 10
                    display_text = f"> | {option} (Unlock: {cost} VC) | <"
                    color = (255, 180, 120)
            else:
                if unlocked:
                    display_text = f"  | {option} |"
                    color = (255, 255, 255)
                else:
                    display_text = f"  | {option} (Locked) |"
                    color = (150, 150, 150)

            level_text = TextObject(self, 60, start_y + i * spacing, display_text)
            level_text.font = self.font_path
            level_text.size = 35
            level_text.colour = color
            level_text.depth = 200
            level_text.update_text()
            level_text.rect.centerx = Globals.SCREEN_WIDTH // 2

            self.add_room_object(level_text)
            self.level_option_objects.append(level_text)

    def open_shop(self):
        if self.gacha_machine is not None:
            return

        for obj in self.level_option_objects:
            self.delete_object(obj)

        self.shop_open = True
        self.add_room_object(menuobjects(self, 25, 75))  # dark overlay
        self.gacha_machine = GachaMachine(self, 50, 250)
        self.add_room_object(self.gacha_machine)
        self.gacha_machine.show_text()

        self.vc_display = TextObject(self, 300, 210, f"Victory Credits: {Globals.vc}")
        self.vc_display.font = self.font_path
        self.vc_display.size = 26
        self.vc_display.colour = (255, 255, 255)
        self.vc_display.depth = 200
        self.vc_display.update_text()
        self.add_room_object(self.vc_display)

        self.create_fragment_bar("Jet Fragments", Globals.jet_fragments, 25, 480, (255, 200, 0))
        self.create_fragment_bar("Ship Fragments", Globals.ship_fragments, 25, 530, (0, 200, 255))

        self.daily_gift = DailyGift(self, 50, 600)
        self.add_room_object(self.daily_gift)

#PROGRESS BAR FOR SHOP
    def create_fragment_bar(self, label, current, maximum, y_pos, colour):
        label_text = TextObject(self, 50, y_pos, label)
        label_text.font = os.path.join('fonts', 'font.ttf')
        label_text.size = 25
        label_text.colour = colour
        label_text.depth = 200
        label_text.update_text()
        self.add_room_object(label_text)

        filled_blocks = int((current / maximum) * 25)
        empty_blocks = 25 - filled_blocks
        bar_str = f"[{'█' * filled_blocks}{'░' * empty_blocks}] {current} / {maximum}"

        bar_text = TextObject(self, 50, y_pos + 30, bar_str)
        bar_text.font = os.path.join('fonts', 'progressfont.ttf')
        bar_text.size = 18
        bar_text.colour = colour
        bar_text.depth = 200
        bar_text.update_text()
        self.add_room_object(bar_text)

        self.fragment_bars.append({
            "label_obj": label_text,
            "bar_obj": bar_text,
            "current_fn": lambda: getattr(Globals, f"{label.lower().split()[0]}_fragments"),
            "max": maximum,
            "colour": colour
        })
#USELESS STUFF
    def open_credits(self):
        self.showing_credits = True
    def activate_level_select(self):
        self.level_select_active = True

#DETECTION
    def catch_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
                self.quitting = True
                Globals.exiting = True

            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.CreditsButton.check_click(event.pos)
                self.LevelsButton.check_click(event.pos)
                self.ShopButton.check_click(event.pos)
                if hasattr(self, "daily_gift") and self.daily_gift:
                    self.daily_gift.check_click(event.pos)
                self.level_select_sound.play()

            elif event.type == pygame.KEYDOWN:
                if self.showing_credits:
                    if event.key == pygame.K_RETURN:
                        self.showing_credits = False
                        self.credits_open = False
                        for obj in list(self.objects):
                            if isinstance(obj, TextObject) and obj.colour == (255, 255, 255) and obj.depth == 200:
                                self.delete_object(obj)
                            elif isinstance(obj, menuobjects):
                                self.delete_object(obj)

                elif self.level_select_active:
                    if event.key == pygame.K_UP:
                        self.level_selected_index = (self.level_selected_index - 1) % len(self.level_options)
                        self.draw_level_select()
                        self.level_select_sound.play()
                    elif event.key == pygame.K_DOWN:
                        self.level_selected_index = (self.level_selected_index + 1) % len(self.level_options)
                        self.draw_level_select()
                        self.level_select_sound.play()
                    elif event.key == pygame.K_RETURN:
                        selected_level = self.level_selected_index + 1
                        Globals.LevelSelected = selected_level
                        if Globals.levels_unlocked.get(selected_level, False):
                            self.running = False
                        else:
                            unlock_cost = selected_level * 10
                            if Globals.vc >= unlock_cost:
                                Globals.vc -= unlock_cost
                                self.update_data_file("vc", Globals.vc)
                                Globals.levels_unlocked[selected_level] = True
                                self.show_temp_message(f"Unlocked Level {selected_level}!", (100, 255, 100))
                                self.draw_level_select()
                                Globals.unlocked_levels = max(
                                Globals.levels_unlocked.keys()) if Globals.levels_unlocked else 0
                                self.update_data_file("levels_unlocked", Globals.levels_unlocked)
                            else:
                                self.show_temp_message("Not enough Victory Credits!", (255, 80, 80))
                    elif event.key == pygame.K_ESCAPE:
                            self.level_select_active = False
                            self.level_option_objects.clear()
                            self.levels_open = False
                            for obj in list(self.objects):
                                if isinstance(obj, TextObject) and obj.depth >= 200:
                                    self.delete_object(obj)
                                elif isinstance(obj, menuobjects):
                                    self.delete_object(obj)

                elif self.shop_open:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.shop_open = False
                            self.shop_hasopened = False
                            for obj in list(self.objects):
                                if isinstance(obj, GachaMachine):
                                    self.delete_object(obj)
                                elif isinstance(obj, menuobjects):
                                    self.delete_object(obj)
                                elif isinstance(obj, TextObject):
                                    self.delete_object(obj)
                                elif isinstance(obj, DailyGift):
                                    self.delete_object(obj)
                            self.gacha_machine = None
                            pygame.mixer.music.stop()
                            pygame.mixer.music.load(os.path.join('Sounds', 'soundtrack.mp3'))
                            pygame.mixer.music.set_volume(0.4)
                            pygame.mixer.music.play(-1)
                        elif event.key == pygame.K_g:
                            self.gacha_machine.roll()

                else:
                    pass

#TEMPORARY MESSAGE (used in level)
    def show_temp_message(self, message, color):
        # Clear existing message first
        if self.temp_message is not None:
            self.delete_object(self.temp_message)
            self.temp_message = None
            self.temp_message_timer = 0

        temp_text = TextObject(self, Globals.SCREEN_WIDTH // 2 - 150, 680, message)
        temp_text.font = self.font_path
        temp_text.size = 28
        temp_text.colour = color
        temp_text.depth = 220
        temp_text.update_text()
        self.add_room_object(temp_text)

        self.temp_message = temp_text
        self.temp_message_timer = 60  # About 1 second
#UPDATING DATA
    def update_data_file(self, key, value):
        data = {}
        if os.path.exists(Globals.DATA_FILE):
            with open(Globals.DATA_FILE, "r") as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        data[k] = v

        if key == "levels_unlocked":
            unlocked_str = ",".join(str(k) for k, v in value.items() if v)
            data[key] = unlocked_str
        else:
            data[key] = str(value)

        with open(Globals.DATA_FILE, "w") as f:
            for k, v in data.items():
                f.write(f"{k}={v}\n")