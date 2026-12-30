from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import pygame

from .core.notifications import Notification
from .core.theme import Theme
from .layouts.layout import LinearLayout


class _Interaction:
    def __init__(self) -> None:
        self.focused: Any = None
        self.hovered: Any = None
        self.captured: Any = None


class App:
    """Owns the SDL event loop, main window, component tree, and theme."""

    def __init__(
        self, title: str = "Montra", *, size: tuple[int, int] = (800, 600),
        theme: str | Theme = "light", resizable: bool = True,
        colors: dict[str, object] | None = None, fps: int = 60,
        on_close: Any = None, fullscreen: bool = False,
    ):
        if len(size) != 2 or min(size) <= 0:
            raise ValueError("size must contain two positive integers")
        if fps < 1:
            raise ValueError("fps must be positive")
        self.title = title
        self.size = tuple(map(int, size))
        self._windowed_size = self.size
        self.resizable = resizable
        self.fullscreen = fullscreen
        self.theme = theme if isinstance(theme, Theme) else Theme.create(theme, colors)
        self.fps = fps
        self.on_close = on_close
        self.running = False
        self.components: list[Any] = []
        self.notifications: list[Notification] = []
        self.windows: list[Any] = []
        self._surface: pygame.Surface | None = None
        self._clock: pygame.time.Clock | None = None
        self._interaction = _Interaction()
        self._fonts: dict[int, pygame.font.Font] = {}
        self._closed = False
        self._layout = LinearLayout("column", padding=20, gap=self.theme.spacing)
        self._layout.children = self.components
        from . import _set_active_app

        _set_active_app(self)

    @contextmanager
    def activate(self) -> Iterator[App]:
        from . import _active_app, _set_active_app

        previous = _active_app()
        _set_active_app(self)
        try:
            yield self
        finally:
            _set_active_app(previous)

    def run(self) -> None:
        if self.running:
            raise RuntimeError("application is already running")
        pygame.init()
        self.running = True
        self._closed = False
        flags = pygame.FULLSCREEN if self.fullscreen else pygame.RESIZABLE if self.resizable else 0
        display_size = (0, 0) if self.fullscreen else self.size
        self._surface = pygame.display.set_mode(display_size, flags)
        self.size = self._surface.get_size()
        pygame.display.set_caption(self.title)
        self._clock = pygame.time.Clock()
        try:
            while self.running:
                dt = self._clock.tick(self.fps)
                self._process_events(pygame.event.get())
                if self.running:
                    self._draw()
                    self._update(dt)
        finally:
            self.running = False
            for window in tuple(self.windows):
                window.close()
            pygame.display.quit()
            pygame.quit()
            self._surface = None
            self._fonts.clear()

    def quit(self) -> None:
        if self.running and not self._closed:
            self._closed = True
            if self.on_close is not None:
                self.on_close()
        self.running = False

    close = quit

    def set_theme(self, theme: str | Theme, **colors: object) -> None:
        self.theme = theme if isinstance(theme, Theme) else Theme.create(theme, colors or None)
        self._layout.gap = self.theme.spacing
        self._fonts.clear()

    def set_fullscreen(self, enabled: bool = True) -> None:
        if self.fullscreen == enabled:
            return
        if enabled:
            self._windowed_size = self.size
        self.fullscreen = enabled
        if self._surface is not None:
            flags = pygame.FULLSCREEN if enabled else pygame.RESIZABLE if self.resizable else 0
            display_size = (0, 0) if enabled else self._windowed_size
            self._surface = pygame.display.set_mode(display_size, flags)
            self.size = self._surface.get_size()
            self._layout.arrange(pygame.Rect(0, 0, *self.size), self)

    def font(self, size: int | None = None) -> pygame.font.Font:
        font_size = size or self.theme.font_size
        if font_size not in self._fonts:
            self._fonts[font_size] = pygame.font.SysFont(self.theme.font_family, font_size)
        return self._fonts[font_size]

    def notify(self, message: str, *, type: str = "info", duration: int = 3000) -> Notification:
        if type not in {"success", "error", "warning", "info"}:
            raise ValueError("notification type must be success, error, warning, or info")
        if duration < 0:
            raise ValueError("duration cannot be negative")
        notification = Notification(str(message), type, duration)
        self.notifications.append(notification)
        return notification

    def add_window(self, window: Any) -> None:
        self.windows.append(window)

    def focus(self, component: Any, state: _Interaction | None = None) -> None:
        interaction = state or self._interaction
        if component is interaction.focused:
            return
        previous, interaction.focused = interaction.focused, component
        if previous is not None:
            previous.focused = False
            previous.emit("blur")
        if component is not None:
            component.focused = True
            component.emit("focus")

    def _process_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            window_id = getattr(event, "window", None)
            window = next((
                item for item in self.windows
                if window_id is not None and item.native_id == window_id
            ), None)
            if event.type == pygame.QUIT:
                self.quit()
                continue
            if event.type == pygame.WINDOWCLOSE and window is not None:
                window.close()
                continue
            if window is not None:
                window._handle_event(event)
                continue
            if event.type == pygame.VIDEORESIZE:
                self.size = event.size
                if not self.fullscreen:
                    self._windowed_size = self.size
                self._layout.arrange(pygame.Rect(0, 0, *self.size), self)
                self._invoke_resize(event.size)
            elif event.type == pygame.MOUSEMOTION:
                self._update_hover(event.pos, self.components)
                self._dispatch_mouse(event, self.components)
            elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                self._dispatch_mouse(event, self.components)
                if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self._interaction.focused is not None:
                    if not self._interaction.focused.rect.collidepoint(event.pos):
                        self.focus(None)
            elif event.type == pygame.KEYDOWN and self._interaction.focused is not None:
                self._interaction.focused.handle_event(event, self)
            elif event.type == pygame.WINDOWFOCUSLOST:
                self.focus(None)

    def _dispatch_mouse(
        self, event: pygame.event.Event, roots: list[Any],
        state: _Interaction | None = None,
    ) -> None:
        interaction = state or self._interaction
        if interaction.captured is not None and event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
            interaction.captured.handle_event(event, self)
            if event.type == pygame.MOUSEBUTTONUP:
                interaction.captured = None
            return
        for component in reversed(tuple(_walk(roots))):
            contains = getattr(component, "contains", None)
            inside = contains(event.pos) if contains else component.rect.collidepoint(event.pos)
            if component.visible and component.enabled and inside:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.focus(component if component.focusable else None, interaction)
                    interaction.captured = component
                component.handle_event(event, self)
                break

    def _update_hover(
        self, pos: tuple[int, int], roots: list[Any],
        state: _Interaction | None = None,
    ) -> None:
        interaction = state or self._interaction
        target = next((
            component for component in reversed(tuple(_walk(roots)))
            if component.visible and component.enabled and (
                component.contains(pos) if hasattr(component, "contains") else component.rect.collidepoint(pos)
            )
        ), None)
        if target is interaction.hovered:
            if target:
                target.emit("hover")
            return
        if interaction.hovered is not None:
            interaction.hovered.hovered = False
            interaction.hovered.emit("leave")
        interaction.hovered = target
        if target is not None:
            target.hovered = True
            target.emit("enter")
            target.emit("hover")

    def _draw(self) -> None:
        if self._surface is None:
            return
        self._layout.arrange(pygame.Rect(0, 0, *self._surface.get_size()), self)
        self._surface.fill(self.theme.background)
        _draw_tree(self.components, self._surface, self)
        for index, notification in enumerate(self.notifications):
            notification.draw(self._surface, self, index)
        pygame.display.flip()
        for window in tuple(self.windows):
            if window.visible:
                window._draw(self)

    def _update(self, milliseconds: int) -> None:
        for notification in self.notifications:
            notification.update(milliseconds)
        self.notifications[:] = [item for item in self.notifications if not item.finished]

    def _invoke_resize(self, size: tuple[int, int], roots: list[Any] | None = None) -> None:
        for component in _walk(self.components if roots is None else roots):
            callback = component.callbacks.get("resize")
            if callback:
                callback(size)


def _walk(roots: list[Any]):
    for component in roots:
        if component.visible:
            yield component
            yield from _walk(component.children)


def _draw_tree(roots: list[Any], surface: pygame.Surface, app: App) -> None:
    for component in roots:
        if component.visible:
            component.draw(surface, app)
            _draw_tree(component.children, surface, app)
