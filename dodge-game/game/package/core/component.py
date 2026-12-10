from __future__ import annotations

from typing import TYPE_CHECKING

from .exceptions import PyGamekitError
from .render_data import RenderData

if TYPE_CHECKING:
    from .engine import Engine
    from .gameobject import Gameobject
    from .scene import Scene


class Component:
    
    def __init__(self, context) -> None:
        
        self.engine: Engine = context["engine"]
        self.scene: Scene = context["scene"]

        self.active: bool = True
        self.tags: list[str] = []

        self._components: dict[str, Component] = dict()

        self._parent: Gameobject = context["parent"]

        self.render_data = RenderData()

    @property
    def parent(self):
        return self._parent

    def add_component(self, component_class: type[Component], **kwargs) -> Component:

        if self.engine is None:
            raise PyGamekitError(f"{self.__class__.__name__} の self.engine が None")

        context = {
            "engine" : self.engine, 
            "scene" : self.scene, 
            "parent" : self, 
        }

        comp = component_class(context, **kwargs)
        self._components[comp.__class__.__name__] = comp

        return comp

    def remove_component(self, target_name: str) -> None:
        self._components.pop(target_name, None)

    def get_component(self, target_name: str) -> Component | None:
        return self._components.get(target_name)

    def _tick(self) -> None:
        self.update()
        self._tick_components()

    def update(self) -> None:
        pass

    def _tick_components(self):
        for comp in self._components.values():       
            comp._tick()

        