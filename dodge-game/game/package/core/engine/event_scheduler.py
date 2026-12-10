from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ScheduledEvent:
    callback: Callable[..., Any]
    duration_sec: float
    is_repeating: bool = False
    kwargs: dict[str, Any] = field(default_factory=dict)
    elapsed_time: float = 0.0
    is_cancelled: bool = False

    def cancel(self) -> None:
        self.is_cancelled = True


class EventScheduler:

    def __init__(self):
        self._events: list[ScheduledEvent] = []
        
    def add(
        self,
        duration_sec: float,
        is_repeating: bool,
        callback_method: Callable[..., Any],
        **kwargs: dict[str, Any]
    ) -> None:
        if duration_sec <= 0:
            raise ValueError("duration_sec で 0以下はうけつけません。0より大きい数値を入力してください。")
        
        self._events.append(ScheduledEvent(callback_method, duration_sec, is_repeating, kwargs))

    def _update(self, dt):

        for e in self._events.copy():
            if e.is_cancelled:
                self._events.remove(e)
                continue

            e.elapsed_time += dt
            while e.elapsed_time >= e.duration_sec and not e.is_cancelled:
                e.callback(**e.kwargs)
                if not e.is_repeating:
                    e.cancel()
                e.elapsed_time -= e.duration_sec

            if e.is_cancelled:
                self._events.remove(e)