import os
import pygame
from GameFrame.Globals import Globals


class Level:
    def set_animated_ocean_background(self, base_name, frame_count=4, tile_size=32, scroll_speed=1, anim_speed=10):
        self.background_set = True
        self.background_scrolling = True
        self.background_scroll_speed = scroll_speed
        self.tile_size = tile_size
        self.anim_speed = anim_speed
        self.anim_timer = 0
        self.anim_frame_index = 0
        self.background_y = 0

        self.anim_frames = [
            pygame.image.load(os.path.join('Images', f"{base_name}_{i}.png")).convert_alpha()
            for i in range(frame_count)
        ]

    def set_background_image(self, image_file):
        self.background_set = True
        self.background_image = pygame.image.load(os.path.join('Images', image_file)).convert_alpha()

    def __init__(self, screen, joysticks):
        self.screen = screen
        self.objects = []
        self.keyboard_objects = []
        self.mouse_objects = []
        self._clock = pygame.time.Clock()
        self.running = False
        self.quitting = False
        self.background_set = False
        self.background_image = None
        self.background_y = 0
        self.background_scroll_speed = 0
        self.background_scrolling = False
        self.user_events = []
        self.joysticks = joysticks
        self.p1_btns = []
        self.p2_btns = []
        self.anim_frames = []
        if len(self.joysticks) > 0:
            self.anim_frames = []  # not using anim
            self.anim_timer = 0
            self.anim_frame_index = 0
            self.tile_size = 32
            buttons = self.joysticks[0].get_numbuttons()
            for i in range(buttons):
                self.p1_btns.append(self.joysticks[0].get_button(i))
            if len(self.joysticks) > 1:
                buttons = self.joysticks[1].get_numbuttons()
                for i in range(buttons):
                    self.p2_btns.append(self.joysticks[1].get_button(i))

    def run(self):
        self.running = True
        for obj in self.objects:
            self.init_collision_list(obj)

        while self.running:
            self._clock.tick(Globals.FRAMES_PER_SECOND)

            for obj in self.objects:
                obj.prev_x = obj.x
                obj.prev_y = obj.y

            # - Process user events - #
            self.process_user_events()

            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    self.quitting = True
                    Globals.exiting = True
                    pass
                # - mouse events - #
                if event.type == pygame.MOUSEBUTTONUP:
                    mouse_pos = pygame.mouse.get_pos()
                    for obj in self.mouse_objects:
                        if obj.rect.collidepoint(mouse_pos):
                            obj.clicked(event.button)

            # -  Check for joystick events and pass  - #
            # - to objects registered for key events - #
            signals = False
            for i in range(len(self.p1_btns)):
                self.p1_btns[i] = self.joysticks[0].get_button(i)
                if self.p1_btns[i] == 1:
                    signals = True
            for i in range(len(self.p2_btns)):
                self.p2_btns[i] = self.joysticks[1].get_button(i)
                if self.p2_btns[i] == 1:
                    signals = True
            if signals:
                for obj in self.keyboard_objects:
                    obj.joy_pad_signal(self.p1_btns, self.p2_btns)

            # - Check for a keyboard event and pass - #
            # - to objects registered for key events - #
            keys = pygame.key.get_pressed()
            if len(keys):
                for obj in self.keyboard_objects:
                    obj.key_pressed(keys)

            # - Check for a mouse event and pass - #
            # - to objects registered for mouse events - #
            (mouse_x, mouse_y) = pygame.mouse.get_pos()
            (button_left, button_middle, button_right) = pygame.mouse.get_pressed()
            for obj in self.mouse_objects:
                    obj.mouse_event(mouse_x, mouse_y, button_left, button_middle, button_right)

            # - Handle all other events - #
            self.catch_events(events)

            # - Clear the screen - #
            self.screen.fill((0, 0, 0))
            # --- Draw Background ---
            if self.background_set:
                if self.anim_frames:
                    self.anim_timer += 1
                    if self.anim_timer >= self.anim_speed:
                        self.anim_timer = 0
                        self.anim_frame_index = (self.anim_frame_index + 1) % len(self.anim_frames)

                    self.background_y += self.background_scroll_speed
                    if self.background_y >= self.tile_size:
                        self.background_y = 0

                    frame = self.anim_frames[self.anim_frame_index]

                    for y in range(-self.tile_size, Globals.SCREEN_HEIGHT + self.tile_size, self.tile_size):
                        for x in range(0, Globals.SCREEN_WIDTH, self.tile_size):
                            self.screen.blit(frame, (x, y + self.background_y))

                elif self.background_image:  # Static background
                    self.screen.blit(self.background_image, (0, 0))
            # Call Update on all objects
            for item in self.objects:
                item.update()
                item.step()

            # Check collisions
            for item in self.objects:
                item.check_collisions()

            for item in self.objects:
                self.screen.blit(item.image, (item.x, item.y))

            pygame.display.update()

        return self.quitting

    def set_background_scroll(self, speed):
        self.background_scrolling = True
        self.background_scroll_speed = speed

    def add_room_object(self, room_object):
        # - Add to room objects list - #
        if len(self.objects) == 0:
            self.objects.append(room_object)
        else:
            for index, item in enumerate(self.objects):
                if item.depth >= room_object.depth:
                    self.objects.insert(index, room_object)
                    break
                elif index == len(self.objects) - 1:
                    self.objects.append(room_object)
                    break

        # - Add objects that handle key events to array - #
        if room_object.handle_key_events:
            self.keyboard_objects.append(room_object)

        # - Add objects that handle mouse events to array - #
        if room_object.handle_mouse_events:
            self.mouse_objects.append(room_object)

        if self.running:
            for obj in self.objects:
                self.init_collision_list(obj)

    def load_sound(self, sound_file):
        fq_filename = os.path.join('Sounds', sound_file)
        return pygame.mixer.Sound(fq_filename)

    def load_image(self, file_name):
        return os.path.join('Images', file_name)

    def init_collision_list(self, room_object):
        # - Initialise collision list for object - #
        for obj_name in room_object.collision_object_types:
            for obj_instance in self.objects:
                if type(obj_instance).__name__ == obj_name and obj_instance is not room_object:
                    room_object.collision_objects.append(obj_instance)

    def catch_events(self, events):
        pass

    def delete_object(self, obj):
        for index, list_obj in self.enumerate_backwards(self.objects):
            if list_obj is obj:
                self.objects.pop(index)
            else:
                list_obj.remove_object(obj)
        for index, list_obj in self.enumerate_backwards(self.keyboard_objects):
            if list_obj is obj:
                self.keyboard_objects.pop(index)
        for index, list_obj in self.enumerate_backwards(self.mouse_objects):
            if list_obj is obj:
                self.mouse_objects.pop(index)
        for index, event_method in self.enumerate_backwards(self.user_events):
            try:
                obj_inst = event_method[1].__self__
                if obj_inst is obj:
                    self.user_events.pop(index)
            except AttributeError:
                continue

    def set_timer(self, ticks, function_call):
        self.user_events.append([ticks, function_call])

    def process_user_events(self):
        for index, user_event in self.enumerate_backwards(self.user_events):
            user_event[0] -= 1
            if user_event[0] <= 0:
                user_event[1]()
                self.user_events.pop(index)

    # Iterate backwards over a list, using an index and item iterator
    def enumerate_backwards(self, object_list):
        index = len(object_list)
        for item in reversed(object_list):
            index -= 1
            yield index, item
