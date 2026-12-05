from ...package import Scene, Text


WHITE = (255, 255, 255)


class TitleScene(Scene):

    def __init__(self, context):
        super().__init__(context)

        self.add_gameobject(
            Text,
            position=(0.5, 0.3),
            scale=(0.5, 0.5),
            layer=1,
            text="DODGE GAME",
            size=200,
            color=WHITE,
            init_active=True,
        )
        self.add_gameobject(
            Text,
            position=(0.5, 0.7),
            scale=(0.25, 0.25),
            layer=1,
            text="Press the Enter key to start the game",
            size=100,
            color=WHITE,
            init_active=True,
        )


    def update(self):
        if self.engine.keyboard.pressed("escape"):
            self.engine.shutdown()

        if self.engine.keyboard.pressed_once("return"):
            self.engine.change_scene(1)
