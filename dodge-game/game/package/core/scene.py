from __future__ import annotations

from typing import TYPE_CHECKING

from .exceptions import PyGamekitError
from .camera import Camera
from .collision_system import CollisionSystem

if TYPE_CHECKING:
    from .engine import Engine
    from .gameobject import Gameobject
    from .component import Component


class Scene:
    
    def __init__(self, context) -> None:
        self.engine: Engine = context["engine"]

        self._components: dict[str, Component] = dict()
        self._gameobjects: list[Gameobject] = list() 

        self.collision_system = CollisionSystem(self.engine, self)
        
        self.add_gameobject(Camera)

    def add_component(self, component_class: type[Component], **kwargs) -> Component:

        if self.engine is None:
            raise PyGamekitError(f"{self.__class__.__name__} の self.engine が None")

        context = {
            "engine" : self.engine, 
            "scene" : self, 
            "parent" : self, 
        }

        comp = component_class(context, **kwargs)
        self._components[comp.__class__.__name__] = comp

        return comp

    def remove_component(self, target_name: str) -> None:
        self._components.pop(target_name, None)

    def get_component(self, target_name: str) -> Component | None:
        return self._components.get(target_name)

    def add_gameobject(
        self, 
        gameobject_class: type[Gameobject], 
        name: str = None, 
        **kwargs
    ) -> Gameobject:
        class_name = gameobject_class.__name__

        if name is None or name == class_name:

            existing_names = {
               obj.name for obj in self._gameobjects
            }

            name = class_name
            count = 1

            while name in existing_names:
                name = f"{class_name}{count}"
                count += 1

        context = {
            "engine" : self.engine, 
            "scene" : self, 
            "parent" : None, 
            "name" : name, 
        }

        go = gameobject_class(
            context,
            **kwargs
        )

        self._gameobjects.append(go)

        return go

    def get_gameobject(self, target_gameobject_name: str) -> Gameobject | None:
        for go in self._gameobjects:
            if go.name == target_gameobject_name:
                return go
            
        return None

    def remove_gameobject(self, target_gameobject: Gameobject) -> Gameobject:
        if target_gameobject in self._gameobjects:
            self._gameobjects.remove(target_gameobject)

    def _tick(self) -> None:
        self.collision_system._update()
        self.update()
        self._tick_components()
        self._tick_gameobjects()

    def update(self):
        pass

    def _tick_components(self):
        for comp in self._components.values():
            comp._tick()

    def _tick_gameobjects(self):
        for go in self._gameobjects:
            go._tick()