from enum import IntEnum
import pygame


class Keyboard:

    def __init__(self):
        self._keys = {}
        self._just_pressed = set()

    def pressed_once(self, key_name):
        return key_name in self._just_pressed

    def pressed(self, key):
        return self._keys.get(key, False)

    def _update(self, events, engine):
        self._just_pressed.clear()
        for event in events:
            if event.type == pygame.KEYDOWN:
                name = pygame.key.name(event.key)
                self._keys[name] = True
                self._just_pressed.add(name)

                if engine.debug_config.print_key_events:
                    print(pygame.key.name(event.key))

            elif event.type == pygame.KEYUP:
                self._keys[pygame.key.name(event.key)] = False
                         

class MouseButton(IntEnum):

    LEFT = 1
    MIDDLE = 2
    RIGHT = 3
    X1 = 4
    X2 = 5

class Mouse:

    def __init__(self):
        self._cursor_position = pygame.Vector2()
        self._buttons = {}

    @property
    def cursor_position(self):
        return self._cursor_position.copy()

    def pressed(self, button):
        return self._buttons.get(button, False)

    def left_pressed(self):
        return self.pressed(MouseButton.LEFT)

    def right_pressed(self):
        return self.pressed(MouseButton.RIGHT)

    def middle_pressed(self):
        return self.pressed(MouseButton.MIDDLE)

    def _update(self, events):
        for event in events:
            if event.type == pygame.MOUSEMOTION:
                self._cursor_position =pygame.Vector2(event.pos)
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._buttons[event.button] = True
                    
            elif event.type == pygame.MOUSEBUTTONUP:
                self._buttons[event.button] = False