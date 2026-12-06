import json
import random

from ... import paths
from ...package import Scene, Text

from ..gameobjects.enemy import CELL, SPAWN_Y, DashItem, Enemy
from ..gameobjects.player import Player

WHITE = (255, 255, 255)
SCORE_INTERVAL = 0.1
MIN_SPAWN_INTERVAL = 0.02
ITEM_SPAWN_RANGE = (10, 15)  # one item per 10-15 spawns


class GameScene(Scene):

    def __init__(self, context):
        super().__init__(context)

        with open(paths.APP_ASSET_DIR / "parameter.json", "r") as f:
            parameter = json.load(f)

        self.player_init_move_speed = parameter["player"]["init_move_speed"]
        self.enemy_spawn_interval = parameter["enemy"]["init_spawn_speed"]
        self.spawn_interval_decrease = parameter["difficulty"]["enemy_spawn_interval_decrease"]
        self.difficulty_increase_interval = parameter["difficulty"]["increase_interval"]

        self.score: float = 0.0
        self.level: int = 0
        self.is_gameover: bool = False

        self._score_elapsed = 0.0
        self._spawn_elapsed = 0.0
        self._difficulty_elapsed = 0.0

        screen_w, screen_h = self.engine.screen.get_size()

        self._spawns_until_item = random.randint(*ITEM_SPAWN_RANGE)

        self.player = self.add_gameobject(
            Player,
            position=(screen_w // 2, screen_h // 1.5),
            scale=(2, 2),
            layer=0,
            init_move_speed=self.player_init_move_speed,
        )

        self.score_text = self.add_gameobject(
            Text,
            position=(0.1, 0.1),
            scale=(1, 1),
            layer=1,
            text="0",
            size=50,
            color=WHITE,
            init_active=True,
        )

        self.dash_text = self.add_gameobject(
            Text,
            position=(0.9, 0.1),
            scale=(1, 1),
            layer=1,
            text="Dash: 0",
            size=40,
            color=WHITE,
            init_active=True,
        )

        self.gameover_text = self.add_gameobject(
            Text,
            position=(0.5, 0.5),
            scale=(1, 1),
            layer=1,
            text="Gameover",
            size=50,
            color=WHITE,
            init_active=False,
        )

    def update(self):
        if self.engine.keyboard.pressed("escape"):
            self.engine.shutdown()

        if not self.is_gameover:
            self._update_timers()
            self.dash_text.set_text(f"Dash: {self.player.dash_items}")

    def _update_timers(self):
        dt = self.engine.delta_time

        self._score_elapsed += dt
        while self._score_elapsed >= SCORE_INTERVAL:
            self._score_elapsed -= SCORE_INTERVAL
            self._count_score()

        self._spawn_elapsed += dt
        while self._spawn_elapsed >= self.enemy_spawn_interval:
            self._spawn_elapsed -= self.enemy_spawn_interval
            self._spawn_enemy()

        self._difficulty_elapsed += dt
        while self._difficulty_elapsed >= self.difficulty_increase_interval:
            self._difficulty_elapsed -= self.difficulty_increase_interval
            self._up_difficulty()

    def set_gameover(self):
        if self.is_gameover:
            return
        self.is_gameover = True

        self.gameover_text.active = True

        self.engine.global_values["score"] = self.score
        self.engine.event_scheduler.add(1, False, self.engine.change_scene, index=3)

    def _tick_gameobjects(self):
        # After game over, the play field freezes; only UI keeps updating.
        for go in list(self._gameobjects):
            if self.is_gameover and getattr(go, "freezes_on_gameover", False):
                continue
            go._tick()

    def _count_score(self):
        self.score = round(self.score + 0.1, 1)
        self.score_text.set_text(f"{self.score:.1f}")

    def _spawn_enemy(self):
        self._spawns_until_item -= 1
        if self._spawns_until_item <= 0:
            self._spawns_until_item = random.randint(*ITEM_SPAWN_RANGE)
            x = self._pick_safe_column(near=("Enemy",))
            if x is not None:
                self.add_gameobject(DashItem, x=x)
                return
            # No safe spot: skip the item this time.

        x = self._pick_safe_column(near=("DashItem",))
        if x is None:
            return
        self.add_gameobject(Enemy, x=x)

    def _pick_safe_column(self, near):
        """Random spawn column whose 8 neighbours (and itself) hold none of
        the `near` tagged objects; None if every column is blocked."""
        screen_w, _ = self.engine.screen.get_size()
        blockers = [
            go.transform.position
            for go in self._gameobjects
            if not go.is_destroy and any(t in go.tags for t in near)
        ]
        columns = list(range(screen_w // CELL))
        random.shuffle(columns)
        for col in columns:
            x = col * CELL
            if all(
                abs(p.x - x) > CELL or abs(p.y - SPAWN_Y) > CELL
                for p in blockers
            ):
                return x
        return None

    def _up_difficulty(self):
        self.level += 1
        self.enemy_spawn_interval = max(
            MIN_SPAWN_INTERVAL, self.enemy_spawn_interval - self.spawn_interval_decrease
        )
