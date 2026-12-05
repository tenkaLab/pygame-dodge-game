import pygame

from ..util.get_scaled_surface import get_scaled_surface
from ..core.component import Component
from ..core.render_data import RenderData
from ..core.transform import RectTransform, Transform


class Sprite(Component):

    def __init__(
        self,
        context,
        surface: pygame.Surface | None = None
    ) -> None:
        super().__init__(context)

        self._original_surface: pygame.Surface = surface
        self._offset_position = pygame.Vector2()
        self._flag = True
        self._rotation_angle = 0

        self._parent_transform: Transform = self.parent.get_component("Transform")
        if self._parent_transform is None:
            self._parent_transform: RectTransform = self.parent.get_component("RectTransform")

        self.render_data.set_active(self._parent_transform.__class__.__name__)

    @property
    def surface(self) -> pygame.Surface:
        return self._original_surface

    @surface.setter
    def surface(self, surface : pygame.Surface):
        self._original_surface = surface
        self._flag = True

    @property
    def scaled_size(self) -> tuple[float, float]:
        return (
            self._original_surface.get_width() * self._parent_transform.scale.x,
            self._original_surface.get_height() * self._parent_transform.scale.y
        )

    @property
    def offset_position(self) -> pygame.Vector2:
        return self._offset_position

    @offset_position.setter
    def offset_position(self, value: tuple[float, float]):
        self._offset_position = pygame.Vector2(value)

    def update(self):

        if self._flag:
            scaled_surface = pygame.transform.scale(
                self._original_surface,
                self.scaled_size
            )

            padded_surface = pygame.Surface(
                (scaled_surface.get_width() * 2, scaled_surface.get_height() * 2),
                pygame.SRCALPHA
            )
            padded_surface.blit(
                scaled_surface,
                (
                    scaled_surface.get_width() / 2,
                    scaled_surface.get_height() / 2
                )
            )

            rotated_surface = pygame.transform.rotate(
                padded_surface,
                self.rotation_angle
            )

            self.render_data.surface = rotated_surface

            self._flag = False

        rotated_w, rotated_h = self.render_data.surface.get_size()

        if isinstance(self._parent_transform, RectTransform):
            pivot_x = rotated_w / 4
            pivot_y = rotated_h / 4
        else:
            scaled_w, scaled_h = self.scaled_size
            pivot_x = rotated_w / 2 - scaled_w / 2
            pivot_y = rotated_h / 2 - scaled_h / 2

        self.render_data.position.xy = (
            self._parent_transform.position.x + self._offset_position.x - pivot_x,
            self._parent_transform.position.y + self._offset_position.y - pivot_y
        )
        
        self.render_data.layer = self._parent_transform.layer

        return super().update()

    @property
    def rotation_angle(self):
        return self._rotation_angle

    @rotation_angle.setter
    def rotation_angle(self, value):
        self._rotation_angle = value
        self._flag = True