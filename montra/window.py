from __future__ import annotations

from typing import Any

import pygame

from .app import _Interaction
from .layouts.layout import LinearLayout


class Window(LinearLayout):
    """A secondary SDL window. Its widgets are built with ``with window:``."""

    def __init__(
        self, app: Any, title: str, *, size: tuple[int, int] = (400, 300),
        resizable: bool = True, transparent: bool = False, icon: str | None = None,
        position: tuple[int, int] | None = None, x: int | None = None, y: int | None = None,
        fullscreen: bool = False, on_close: Any = None,
    ):
        super().__init__("column", gap=app.theme.spacing, padding=20, on_close=on_close)
        if min(size) <= 0:
            raise ValueError("size values must be positive")
        self.app = app
        self._interaction = _Interaction()
        self.title = title
        self.size = tuple(map(int, size))
        self.resizable = resizable
        self.transparent = transparent
        self.icon = icon
        self.position = position or ((x, y) if x is not None and y is not None else None)
        self.fullscreen = fullscreen
        self._native: Any = None
        self._renderer: Any = None
        self.visible = False
        app.add_window(self)

    @property
    def native_id(self) -> int | None:
        return self._native.id if self._native is not None else None

    def show(self) -> Window:
        if self._native is None:
            pygame.display.init()
            try:
                from pygame._sdl2 import Renderer, Window as SDLWindow
            except ImportError as error:
                raise RuntimeError("secondary windows require pygame's SDL2 window support") from error
            options: dict[str, Any] = {"resizable": self.resizable, "hidden": True}
            if self.position is not None:
                options["position"] = self.position
            self._native = SDLWindow(self.title, size=self.size, **options)
            self._renderer = Renderer(self._native)
            if self.icon:
                self._native.set_icon(pygame.image.load(self.icon))
            if self.transparent:
                self._native.opacity = 0.96
            if self.fullscreen:
                self._native.set_fullscreen(True)
        self._native.show()
        self.visible = True
        if self not in self.app.windows:
            self.app.add_window(self)
        return self

    def close(self) -> None:
        was_open = self.visible or self._native is not None
        if self._native is not None:
            self._native.destroy()
            self._native = None
            self._renderer = None
        self.visible = False
        if self in self.app.windows:
            self.app.windows.remove(self)
        self.app.focus(None, self._interaction)
        if was_open:
            self.emit("close")

    def minimize(self) -> None:
        self._require_native().minimize()

    def maximize(self) -> None:
        self._require_native().maximize()

    def set_fullscreen(self, enabled: bool = True) -> None:
        self._require_native().set_fullscreen(enabled)

    def _require_native(self) -> Any:
        if self._native is None:
            raise RuntimeError("call show() before controlling the window")
        return self._native

    def _draw(self, app: Any) -> None:
        if not self.visible or self._native is None or self._renderer is None:
            return
        self.size = tuple(self._native.size)
        surface = pygame.Surface(self.size, pygame.SRCALPHA if self.transparent else 0)
        surface.fill((*app.theme.background, 255) if self.transparent else app.theme.background)
        self.arrange(pygame.Rect(0, 0, *self.size), app)
        from .app import _draw_tree

        _draw_tree(self.children, surface, app)
        from pygame._sdl2 import Texture

        renderer = self._renderer
        renderer.draw_color = (*app.theme.background[:3], 255)
        renderer.clear()
        renderer.blit(Texture.from_surface(renderer, surface), None, pygame.Rect(0, 0, *self.size))
        renderer.present()

    def _handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.WINDOWRESIZED and event.size:
            self.size = tuple(event.size)
            self.app._invoke_resize(self.size, self.children)
        elif event.type == pygame.MOUSEMOTION:
            self.app._update_hover(event.pos, self.children, self._interaction)
            self.app._dispatch_mouse(event, self.children, self._interaction)
        elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            self.app._dispatch_mouse(event, self.children, self._interaction)
        elif event.type == pygame.KEYDOWN and self._interaction.focused is not None:
            self._interaction.focused.handle_event(event, self.app)
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.app.focus(None, self._interaction)
