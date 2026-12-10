import json

from ... import paths
from ...package import Scene, Text


WHITE = (255, 255, 255)
HISCORE_PATH = paths.APP_ASSET_DIR / "data.json"


class ResultScene(Scene):

    def __init__(self, context):
        super().__init__(context)

        score = self.engine.global_values["score"]
        hiscore = max(score, self._load_hiscore())
        self._save_hiscore(hiscore)

        # (position, scale, size, text)
        rows = [
            ((0.5, 0.3), (0.5, 0.5), 200, "Result"),
            ((0.5, 0.6), (0.25, 0.25), 100, "score"),
            ((0.5, 0.65), (0.25, 0.25), 100, str(score)),
            ((0.5, 0.75), (0.25, 0.25), 100, "hiscore"),
            ((0.5, 0.8), (0.25, 0.25), 100, str(hiscore)),
        ]
        for position, scale, size, text in rows:
            self.add_gameobject(
                Text,
                position=position,
                scale=scale,
                layer=1,
                text=text,
                size=size,
                color=WHITE,
                init_active=True,
            )


    def update(self):
        if self.engine.keyboard.pressed("escape"):
            self.engine.shutdown()

        if self.engine.keyboard.pressed_once("r"):
            self.engine.change_scene(2)

        if self.engine.keyboard.pressed_once("t"):
            self.engine.change_scene(0)

    def _load_hiscore(self) -> float:
        try:
            with open(HISCORE_PATH, "r", encoding="utf-8") as f:
                hiscore = json.load(f)["hiscore"]
            print("リザルトシーンのデータロードが成功しました。")
        except (OSError, ValueError, KeyError):
            hiscore = 0
            print("リザルトシーンのデータロードエラーが発生しました。")
        return hiscore

    def _save_hiscore(self, hiscore) -> None:
        with open(HISCORE_PATH, "w", encoding="utf-8") as f:
            json.dump({"hiscore": hiscore}, f)
