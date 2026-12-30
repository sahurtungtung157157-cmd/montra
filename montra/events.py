from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from typing import Any


class Event:
    def __init__(self, source: Any, **data: Any):
        self.source = source
        self.data = data
        self.handled = False

    def stop_propagation(self) -> None:
        self.handled = True


class EventEmitter:
    def __init__(self) -> None:
        self._handlers: dict[str, list[Callable[..., Any]]] = defaultdict(list)

    def on(self, name: str, callback: Callable[..., Any]) -> Callable[[], None]:
        self._handlers[name].append(callback)

        def unsubscribe() -> None:
            self.off(name, callback)

        return unsubscribe

    def off(self, name: str, callback: Callable[..., Any]) -> None:
        if callback in self._handlers.get(name, []):
            self._handlers[name].remove(callback)

    def emit(self, name: str, *args: Any, **kwargs: Any) -> None:
        for callback in tuple(self._handlers.get(name, [])):
            callback(*args, **kwargs)
