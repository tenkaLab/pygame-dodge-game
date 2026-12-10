import pygame

from ...paths import CB_IMAGE
from .exceptions import PyGamekitError


class RenderData:

    def __init__(self):
        self._active = False
        self._transform_type = None
        self.surface: pygame.Surface | None = None
        self.position: pygame.Vector2 = pygame.Vector2()
        self.layer: int = 0

    def set_active(self, transform_type):
        if self._active:
            raise PyGamekitError("RenderData: set_active() は既に呼び出されています。")

        self._active = True
        self._transform_type = transform_type
        self.surface = pygame.image.load(CB_IMAGE)