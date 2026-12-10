import random

import pygame

from ...package import Collider, Gameobject, Sprite, Transform

FALL_SPEED = 200  # px/sec
FLY_SPEED = (200, 400)  # px/sec, once knocked away
FLY_SPIN = -360  # deg/sec
ENEMY_COLOR = (211, 211, 211)
ITEM_COLOR = (0, 255, 255)
CELL = 16  # spawn grid cell size (px); also the player's size
SPAWN_Y = -60


class Enemy(Gameobject):
    freezes_on_gameover = True

    def __init__(self, context, x=None):
        super().__init__(context)
        self.tags.append("Enemy")

        if x is None:
            screen_w, _ = self.engine.screen.get_size()
            x = random.randrange(0, screen_w // CELL) * CELL

        self.transform = self.add_component(Transform)
        self.transform.position = (x, SPAWN_Y)
        self.transform.scale = (1, 1)
        self.transform.layer = 1

        surface = pygame.Surface((8, 8))
        surface.fill(ENEMY_COLOR)
        self.sprite = self.add_component(Sprite, surface=surface)

        collider = self.add_component(Collider)
        collider.add_hitbox((0, 0), (8, 8), (0, 255, 0, 200))

    def update(self):
        self.transform.position.y += FALL_SPEED * self.engine.delta_time

        if self.transform.position.y > self.engine.screen.get_height():
            self.destroy()

    def send_flying(self):
        self.scene.add_gameobject(
            FlyingEnemy,
            surface=self.sprite.surface,
            position=self.transform.position.xy,
            scale=self.transform.scale.xy,
            layer=self.transform.layer,
        )
        self.destroy()


class FlyingEnemy(Gameobject):
    freezes_on_gameover = True

    def __init__(self, context, surface, position, scale, layer):
        super().__init__(context)

        self.transform = self.add_component(Transform)
        self.transform.position = position
        self.transform.scale = scale
        self.transform.layer = layer

        self.sprite = self.add_component(Sprite, surface=surface)
        self.rotation_angle = 0

    def update(self):
        dt = self.engine.delta_time

        self.transform.position.x += FLY_SPEED[0] * dt
        self.transform.position.y += FLY_SPEED[1] * dt

        self.rotation_angle += FLY_SPIN * dt
        self.sprite.rotation_angle = self.rotation_angle % 360

        if self.transform.position.y > self.engine.screen.get_height():
            self.destroy()


class DashItem(Gameobject):
    freezes_on_gameover = True

    def __init__(self, context, x):
        super().__init__(context)
        self.tags.append("DashItem")

        self.transform = self.add_component(Transform)
        self.transform.position = (x, SPAWN_Y)
        self.transform.scale = (1, 1)
        self.transform.layer = 1

        surface = pygame.Surface((8, 8))
        surface.fill(ITEM_COLOR)
        self.sprite = self.add_component(Sprite, surface=surface)

        collider = self.add_component(Collider)
        collider.add_hitbox((0, 0), (8, 8), (0, 255, 0, 200))

    def update(self):
        self.transform.position.y += FALL_SPEED * self.engine.delta_time

        if self.transform.position.y > self.engine.screen.get_height():
            self.destroy()
