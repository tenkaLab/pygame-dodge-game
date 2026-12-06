import pygame

from ...package import Collider, Component, Gameobject, Sprite, Transform


ARMORED_COLOR = (255, 255, 0)
UNARMORED_COLOR = (255, 0, 0)
DASH_MOVE_SPEED = 45
DASH_SHADOW_COUNT = 5
DASH_SHADOW_INTERVAL = 0.1
ARMOR_RECOVER_SEC = 5
MAX_DASH_ITEMS = 2

class Player(Gameobject):
    freezes_on_gameover = True

    def __init__(self, context, position, scale, layer, init_move_speed):
        super().__init__(context)

        self.transform = self.add_component(Transform)
        self.transform.position = position
        self.transform.scale = scale
        self.transform.layer = layer

        self.sprite = self.add_component(Sprite, surface=pygame.Surface((8, 8)))

        collider = self.add_component(Collider)
        collider.add_hitbox((0, 0), (8, 8), (0, 255, 0, 200))

        self.init_move_speed = init_move_speed
        self.move_speed = init_move_speed
        self.is_armored = True
        self.is_dashing = False
        self.dash_items = 0
        self._current_color = None

        self.add_component(Controller)

    def update(self):
        self._set_color(ARMORED_COLOR if self.is_armored else UNARMORED_COLOR)

    def generate_effect(self):
        self.add_child(
            ShadowEffect,
            surface=self.sprite.surface.copy(),
            position=self.transform.position,
            scale=self.transform.scale,
            layer=self.transform.layer - 1,
        )

    def _set_color(self, rgb):
        if self._current_color == rgb:
            return
        self._current_color = rgb
        surface = self.sprite.surface
        surface.fill(rgb)
        self.sprite.surface = surface


class Controller(Component):

    def __init__(self, context):
        super().__init__(context)
        self.keyboard = self.engine.keyboard
        self.dt = self.engine.delta_time
        self.transform: Transform = self.parent.get_component("Transform")
        self.sprite: Sprite = self.parent.get_component("Sprite")
        self.collider: Collider = self.parent.get_component("Collider")

        self.armor_timer = 0.0
        self.space_held = False
        self._dash_id = 0

    def update(self):
        self._move()
        self._handle_dash_input()
        self._handle_collisions()
        self._recover_armor()

    def _move(self):
        screen_w, screen_h = self.engine.screen.get_size()
        w, h = self.sprite.scaled_size
        pos = self.transform.position
        speed = self.parent.move_speed

        step_x = (w / 2) * speed * self.dt
        step_y = (h / 2) * speed * self.dt

        # Each move is undone if it would leave the screen.
        if self.keyboard.pressed("w"):
            pos.y -= step_y
            if pos.y < 0:
                pos.y += step_y

        if self.keyboard.pressed("s"):
            pos.y += step_y
            if pos.y >= screen_h - h:
                pos.y -= step_y

        if self.keyboard.pressed("a"):
            pos.x -= step_x
            if pos.x < 0:
                pos.x += step_x

        if self.keyboard.pressed("d"):
            pos.x += step_x
            if pos.x >= screen_w - w:
                pos.x -= step_x

    def _handle_dash_input(self):
        space = self.keyboard.pressed("space")
        if space and not self.space_held:
            self.space_held = True
            if self.parent.dash_items > 0:
                self.parent.dash_items -= 1
                self._dash()
        elif not space:
            self.space_held = False

    def _dash(self):
        player = self.parent
        player.move_speed = DASH_MOVE_SPEED
        player.is_dashing = True
        self._dash_id += 1
        dash_id = self._dash_id

        for i in range(DASH_SHADOW_COUNT):
            if i == 0:
                # duration_sec must be > 0, so run the first shadow immediately
                player.generate_effect()
                continue
            self.engine.event_scheduler.add(
                DASH_SHADOW_INTERVAL * i, False, player.generate_effect
            )

        end_delay = DASH_SHADOW_INTERVAL * (DASH_SHADOW_COUNT - 1)
        if end_delay > 0:
            self.engine.event_scheduler.add(
                end_delay, False, self._end_dash, dash_id=dash_id
            )
        else:
            self._end_dash(dash_id)

    def _end_dash(self, dash_id):
        if dash_id != self._dash_id:
            return  # a newer dash is still running
        self.parent.is_dashing = False
        self.parent.move_speed = self.parent.init_move_speed

    def _handle_collisions(self):
        for go in self.collider.get_colliding_gameobjects():
            if "DashItem" in go.tags:
                if self.parent.dash_items < MAX_DASH_ITEMS:
                    self.parent.dash_items += 1
                    go.destroy()
                continue

            if "Enemy" not in go.tags:
                continue

            # Dashing through an enemy is always safe; the armor breaks afterwards.
            if self.parent.is_dashing or self.parent.is_armored:
                go.send_flying()
                self.parent.is_armored = False
                self.armor_timer = 0.0
            else:
                self.scene.set_gameover()

    def _recover_armor(self):
        if self.parent.is_armored:
            return

        self.armor_timer += self.dt
        while self.armor_timer > ARMOR_RECOVER_SEC:
            self.parent.is_armored = True
            self.armor_timer -= ARMOR_RECOVER_SEC


class ShadowEffect(Gameobject):
    freezes_on_gameover = True

    def __init__(self, context, surface, position, scale, layer):
        super().__init__(context)

        transform = self.add_component(Transform)
        transform.position = position
        transform.scale = scale
        transform.layer = layer

        self.sprite = self.add_component(Sprite, surface=surface)

        self.timer = 0.0
        self.red = 255

    def update(self):
        self.timer += self.engine.delta_time
        while self.timer > 0.1:
            self.red = max(self.red - 25, 0)
            surface = self.sprite.surface.copy()
            surface.fill((self.red, 0, 0))
            self.sprite.surface = surface
            self.timer -= 0.1

        if self.red < 1:
            self.destroy()
