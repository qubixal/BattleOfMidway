import pygame
import os
import datetime
from GameFrame import Globals, RoomObject, TextObject

class DailyGift(RoomObject):
    def __init__(self, room, x, y):
        super().__init__(room, x, y)
        raw_image = pygame.image.load(os.path.join("Images", "gift.png")).convert_alpha()
        self.image = pygame.transform.smoothscale(raw_image, (64, 64))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.depth = 150

        self.last_claim_time = None
        self.load_last_claim_time()

        self.claim_message_obj = None
        self.claim_message_timer = 0
        self.claim_message_duration = 90

        self.label = TextObject(self.room, x + 70, y + 20, "Daily Gift")
        self.label.colour = (255, 255, 255)
        self.label.size = 28
        self.label.depth = 150
        self.label.update_text()
        self.room.add_room_object(self.label)

    def check_click(self, pos):
        if self.rect.collidepoint(pos):
            self.try_claim_gift()

    def try_claim_gift(self):
        now = datetime.datetime.now()

        if self.last_claim_time:
            diff = now - self.last_claim_time
            if diff < datetime.timedelta(hours=24):
                self.show_claim_message(f"Daily gift already claimed! Try again in {str(datetime.timedelta(hours=24) - diff).split('.')[0]}")
                return

        Globals.vc += 50
        self.update_data_file("vc", Globals.vc)

        self.last_claim_time = now
        self.save_last_claim_time()
        self.show_claim_message("Daily gift claimed! +50 VCs")

    def load_last_claim_time(self):
        if os.path.exists(Globals.DATA_FILE):
            with open(Globals.DATA_FILE, "r") as f:
                for line in f:
                    if line.startswith("last_daily_gift_claim="):
                        timestamp_str = line.strip().split("=")[1]
                        try:
                            self.last_claim_time = datetime.datetime.fromisoformat(timestamp_str)
                        except Exception:
                            self.last_claim_time = None

    def save_last_claim_time(self):
        # Load all data
        data = {}
        if os.path.exists(Globals.DATA_FILE):
            with open(Globals.DATA_FILE, "r") as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        data[k] = v

        # Update or add last_daily_gift_claim
        data["last_daily_gift_claim"] = self.last_claim_time.isoformat()

        # Write back all data
        with open(Globals.DATA_FILE, "w") as f:
            for k, v in data.items():
                f.write(f"{k}={v}\n")

    def show_claim_message(self, message):
        if self.claim_message_obj:
            self.room.delete_object(self.claim_message_obj)
            self.claim_message_obj = None

        from GameFrame import TextObject
        self.claim_message_obj = TextObject(self.room, self.rect.x-10, self.rect.y + 65, message)
        self.claim_message_obj.colour = (255, 255, 255)
        self.claim_message_obj.size = 24
        self.claim_message_obj.depth = 200
        self.claim_message_obj.update_text()
        self.room.add_room_object(self.claim_message_obj)
        self.claim_message_timer = self.claim_message_duration

    def step(self):
        # Remove message after timer ends
        if self.claim_message_timer > 0:
            self.claim_message_timer -= 1
            if self.claim_message_timer == 0 and self.claim_message_obj:
                self.room.delete_object(self.claim_message_obj)
                self.claim_message_obj = None

    def draw(self, surface):
        surface.blit(self.image, (self.rect.x, self.rect.y))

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