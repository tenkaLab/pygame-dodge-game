from ...package import Scene, Text


WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)

CHOICES = ("Easy", "Normal", "Hard")


class DifficultySelectionScreen(Scene):

    def __init__(self, context):
        super().__init__(context)

        self.add_gameobject(
            Text,
            position=(0.5, 0.2),
            scale=(0.5, 0.5),
            layer=1,
            text="Difficulty Selection",
            size=120,
            color=WHITE,
            init_active=True,
        )

        self.choice_texts = [
            self.add_gameobject(
                Text,
                position=(0.5, 0.45 + 0.12 * i),
                scale=(0.25, 0.25),
                layer=1,
                text=label,
                size=160,
                color=WHITE,
                init_active=True,
            )
            for i, label in enumerate(CHOICES)
        ]

        self.add_gameobject(
            Text,
            position=(0.5, 0.85),
            scale=(0.25, 0.25),
            layer=1,
            text="Press the Space key to select",
            size=100,
            color=WHITE,
            init_active=True,
        )

        self.index = 1
        self._refresh_colors()


    def update(self):
        if self.engine.keyboard.pressed("escape"):
            self.engine.shutdown()

        if self.engine.keyboard.pressed_once("space"):
            self.engine.change_scene(2)
            return

        if (
            self.engine.keyboard.pressed_once("w") or
            self.engine.keyboard.pressed_once("up")
        ):
            self.index = (self.index - 1) % len(CHOICES)
            self._refresh_colors()

        if (
            self.engine.keyboard.pressed_once("s") or
            self.engine.keyboard.pressed_once("down")
        ):
            self.index = (self.index + 1) % len(CHOICES)
            self._refresh_colors()

    def _refresh_colors(self):
        for i, text in enumerate(self.choice_texts):
            text.set_color(YELLOW if i == self.index else WHITE)
