import pygame
import json
import os
import random
from GameFrame import RoomObject, Globals, TextObject

class GachaMachine(RoomObject):
    def __init__(self, room, x, y):
        super().__init__(room, x, y)
        self.image = pygame.image.load(os.path.join("Images", "gacha.png")).convert_alpha()
        self.rect = self.image.get_rect(topleft=(x, y))
        self.depth = 150

        self.result_text_obj = None
        self.result_timer = 0
        self.result_duration = 90  # show

        self.prompt_font_path = os.path.join('fonts', 'font.ttf')
        self.prompt_text = TextObject(self.room, Globals.SCREEN_WIDTH // 2 - 150, self.y - 10,"Press [G] to roll (5 VCs)")
        self.prompt_text.colour = (255, 255, 255)
        self.prompt_text.size = 30
        self.prompt_text.depth = 180
        self.prompt_text.font = self.prompt_font_path
        self.prompt_text.update_text()
        self.exit_text = TextObject(self.room, Globals.SCREEN_WIDTH // 2 - 150, self.y + 25, "Press [Esc] to close")
        self.exit_text.colour = (255, 255, 255)
        self.exit_text.size = 28
        self.exit_text.depth = 180
        self.exit_text.font = self.prompt_font_path
        self.exit_text.update_text()

        #anim
        self.shake_timer = 0
        self.shake_intensity = 3
        self.original_pos = self.x, self.y

    #i can't put this in draw so ig i have to create a new one
    def show_text(self):
        self.room.add_room_object(self.prompt_text)
        self.room.add_room_object(self.exit_text)

        tier_info = [
            ("[Tier: COMMON] 55% chance", (255, 255, 255)),
            ("[Tier: UNCOMMON] 25% chance", (255, 255, 120)),
            ("[Tier: RARE] 15% chance", (100, 180, 255)),
            ("[Tier: EPIC] 5% chance", (255, 80, 255)),
        ]

        start_y = self.y + 95
        for i, (text, color) in enumerate(tier_info):
            tier_text = TextObject(self.room, Globals.SCREEN_WIDTH // 2 - 240, start_y + i * 25, text)
            tier_text.colour = color
            tier_text.size = 25
            tier_text.font = self.prompt_font_path
            tier_text.depth = 180
            tier_text.update_text()
            self.room.add_room_object(tier_text)

    def draw(self, surface):
        surface.blit(self.image, (self.x, self.y))

    def roll(self):
        if Globals.vc < 5:
            self.show_result("Not enough Victory Credits!", (255, 80, 80))
            return

        Globals.vc -= 5
        self.update_data_file("vc", Globals.vc)

        tier_colors = {
            "common": (255, 255, 255),  # white
            "uncommon": (255, 255, 120),  # yellow
            "rare": (100, 180, 255),  # blue
            "epic": (255, 80, 255),  # purple
        }

        rewards = [
            #rarity doesn't actually mean anything :)
            #credits (55%)
            ("Nothing :( Try again.", None, 0.20, "common"),
            ("+1 Credit", lambda: setattr(Globals, "vc", Globals.vc + 1), 0.12, "common"),
            ("Free Spin (5 Credits)", lambda: setattr(Globals, "vc", Globals.vc + 5), 0.09, "uncommon"),
            ("10 Credits!", lambda: setattr(Globals, "vc", Globals.vc + 10), 0.06, "rare"),
            ("Bonus Level Unlock!", lambda: Globals.levels_unlocked.update({max(Globals.levels_unlocked) + 1: True}), 0.04, "rare"),
            ("25 Credits!", lambda: setattr(Globals, "vc", Globals.vc + 20), 0.03, "epic"),
            ("50 Credits!", lambda: setattr(Globals, "vc", Globals.vc + 20), 0.01, "epic"),
            #frags (45%)
            ("+1 Jet Fragment", lambda: setattr(Globals, "jet_fragments", Globals.jet_fragments + 1), 0.25, "uncommon"),
            ("+1 Ship Fragment!", lambda: setattr(Globals, "ship_fragments", Globals.ship_fragments + 1), 0.20, "rare"),
        ]
        weighted_rewards = [(r[0], r[1], r[3]) for r in rewards]
        weights = [r[2] for r in rewards]
        name, effect, tier = random.choices(weighted_rewards, weights=weights, k=1)[0]
        color = tier_colors.get(tier, (255, 255, 255))

        if effect:
            effect()
        if name == "+1 Credit" or name == "10 Credits!" or name == "Free Spin (5 Credits)" or name == "25 Credits!" or name == "50 Credits!":
            self.update_data_file("vc", Globals.vc)
        elif name == "Bonus Level Unlock!":
            Globals.unlocked_levels = max(Globals.levels_unlocked.keys()) if Globals.levels_unlocked else 0
            self.update_data_file("unlocked_levels", Globals.unlocked_levels)
        elif name == "+1 Ship Fragment!":
            self.update_data_file("ship_fragments", Globals.ship_fragments)
            if Globals.ship_fragments >= 25:
                Globals.Ship_Unlocked = True
        elif name == "+1 Jet Fragment":
            self.update_data_file("jet_fragments", Globals.jet_fragments)
            if Globals.jet_fragments >= 25:
                Globals.Jet_Unlocked = True
        self.show_result(f"You got: {name}", color)
        self.shake_timer = 10  #time

    def show_result(self, message, color):
        if self.result_text_obj is not None:
            self.room.delete_object(self.result_text_obj)
            self.result_text_obj = None

        self.result_text_obj = TextObject(self.room, Globals.SCREEN_WIDTH // 2 - 150, self.y + 55, message)
        self.result_text_obj.colour = color
        self.result_text_obj.size = 26
        self.result_text_obj.font = self.prompt_font_path
        self.result_text_obj.depth = 200
        self.result_text_obj.update_text()

        self.room.add_room_object(self.result_text_obj)
        self.result_timer = self.result_duration

    def step(self):
        #shaking
        if self.shake_timer > 0:
            self.shake_timer -= 1
            offset_x = random.randint(-self.shake_intensity, self.shake_intensity)
            offset_y = random.randint(-self.shake_intensity, self.shake_intensity)
            self.x, self.y = self.original_pos[0] + offset_x, self.original_pos[1] + offset_y
        else:
            self.x, self.y = self.original_pos  #reset

        #timing
        if self.result_timer > 0:
            self.result_timer -= 1
        elif self.result_text_obj is not None:
            self.room.delete_object(self.result_text_obj)
            self.result_text_obj = None

    def update_data_file(self, key, value):
        data = {}

        # Read the current file into a dictionary
        if os.path.exists(Globals.DATA_FILE):
            with open(Globals.DATA_FILE, "r") as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        data[k] = v

        # Update the key
        if key == "levels_unlocked":
            # Save only the keys where the level is unlocked (value = True)
            unlocked_str = ",".join(str(k) for k, v in value.items() if v)
            data[key] = unlocked_str
        else:
            data[key] = str(value)

        # Write back to file
        with open(Globals.DATA_FILE, "w") as f:
            for k, v in data.items():
                f.write(f"{k}={v}\n")