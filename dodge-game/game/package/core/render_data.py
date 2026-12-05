import pygame

from ...paths import CB_IMAGE


class RenderData:
    def __init__(self):
        self._active = False
        self._transform_type = None
        self.surface: pygame.Surface | None = None
        self.position: pygame.Vector2 | None = None
        self.layer: int = 0

    def set_active(self, transform_type):
        self._active = True
        self._transform_type = transform_type
        self.surface = pygame.image.load(CB_IMAGE)
        self.position = pygame.Vector2()