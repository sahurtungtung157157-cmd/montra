from __future__ import annotations

from typing import Any, Callable

import pygame


class Component:
    """Base class shared by widgets and layout nodes."""

    focusable = False

    def __init__(
        self,
        *,
        width: int | None = None,
        height: int | None = None,
        margin: int | tuple[int, int, int, int] = 0,
        on_click: Callable[..., Any] | None = None,
        on_hover: Callable[..., Any] | None = None,
        on_enter: Callable[..., Any] | None = None,
        on_leave: Callable[..., Any] | None = None,
        on_change: Callable[..., Any] | None = None,
        on_focus: Callable[..., Any] | None = None,
        on_blur: Callable[..., Any] | None = None,
        on_resize: Callable[..., Any] | None = None,
        on_close: Callable[..., Any] | None = None,
        **style: Any,
    ):
        self.width = width
        self.height = height
        self.margin = _edges(margin)
        self.style = style
        self.callbacks = {
            "click": on_click, "hover": on_hover, "enter": on_enter,
            "leave": on_leave, "change": on_change, "focus": on_focus,
            "blur": on_blur, "resize": on_resize, "close": on_close,
        }
        self.children: list[Component] = []
        self.rect = pygame.Rect(0, 0, width or 0, height or 0)
        self.visible = True
        self.enabled = True
        self.hovered = False
        self.focused = False

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 0, self.height or 0

    def arrange(self, rect: pygame.Rect, app: Any) -> None:
        self.rect = rect

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        return None

    def handle_event(self, event: pygame.event.Event, app: Any) -> bool:
        if (
            event.type == pygame.MOUSEBUTTONUP and getattr(event, "button", None) == 1
            and self.rect.collidepoint(event.pos)
        ):
            self.emit("click")
            return True
        return False

    def emit(self, name: str, *args: Any) -> None:
        callback = self.callbacks.get(name)
        if callback is not None:
            callback(*args)


def _edges(value: int | tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    if isinstance(value, int):
        return value, value, value, value
    if len(value) != 4:
        raise ValueError("margin tuple must be (top, right, bottom, left)")
    return tuple(value)
