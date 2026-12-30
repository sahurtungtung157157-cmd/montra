from __future__ import annotations

from typing import Any, Sequence

import pygame

from ..component import Component
from ..layouts.layout import Container


class Text(Component):
    def __init__(
        self, value: str, *, size: int | None = None, color: Any = None,
        align: str = "left", **kwargs: Any,
    ):
        super().__init__(**kwargs)
        if align not in {"left", "center", "right"}:
            raise ValueError("text align must be left, center, or right")
        self.value = str(value)
        self.font_size = size
        self.color = color
        self.text_align = align

    def measure(self, app: Any) -> tuple[int, int]:
        image = app.font(self.font_size).render(self.value, True, self.color or app.theme.foreground)
        return self.width or image.get_width(), self.height or image.get_height()

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        image = app.font(self.font_size).render(self.value, True, self.color or app.theme.foreground)
        if self.text_align == "center":
            x = self.rect.centerx - image.get_width() // 2
        elif self.text_align == "right":
            x = self.rect.right - image.get_width()
        else:
            x = self.rect.x
        y = self.rect.y + max(0, (self.rect.height - image.get_height()) // 2)
        surface.blit(image, (x, y))


class Button(Component):
    def __init__(self, label: str, **kwargs: Any):
        super().__init__(**kwargs)
        self.label = str(label)

    def measure(self, app: Any) -> tuple[int, int]:
        text = app.font().size(self.label)
        return self.width or text[0] + 30, self.height or max(38, text[1] + 18)

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        color = self.style.get("hover_color", _mix(app.theme.accent, (255, 255, 255), 0.12)) if self.hovered else self.style.get("color", app.theme.accent)
        _round_rect(surface, color, self.rect, self.style.get("radius", app.theme.radius))
        image = app.font().render(self.label, True, self.style.get("text_color", (255, 255, 255)))
        surface.blit(image, image.get_rect(center=self.rect.center))

    def handle_event(self, event: pygame.event.Event, app: Any) -> bool:
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.emit("click")
            return True
        return False


class Input(Component):
    focusable = True

    def __init__(self, placeholder: str = "", *, value: str = "", password: bool = False, **kwargs: Any):
        super().__init__(**kwargs)
        self.placeholder = placeholder
        self.value = value
        self.password = password

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 280, self.height or 42

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        _field_background(surface, self, app)
        value = ("*" * len(self.value) if self.password else self.value) or self.placeholder
        color = app.theme.foreground if self.value else (145, 149, 159)
        image = app.font().render(value, True, color)
        _blit_clipped(surface, image, (self.rect.x + 12, self.rect.y + (self.rect.height - image.get_height()) // 2), self.rect)
        if self.focused and pygame.time.get_ticks() % 1000 < 500:
            caret_x = self.rect.x + 12 + app.font().size(value)[0]
            pygame.draw.line(surface, app.theme.accent, (caret_x, self.rect.y + 10), (caret_x, self.rect.bottom - 10), 1)

    def handle_event(self, event: pygame.event.Event, app: Any) -> bool:
        if event.type == pygame.MOUSEBUTTONUP:
            return super().handle_event(event, app)
        if event.type != pygame.KEYDOWN:
            return False
        if event.key == pygame.K_BACKSPACE:
            self.value = self.value[:-1]
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return True
        elif event.unicode and event.unicode.isprintable():
            self.value += event.unicode
        else:
            return False
        self.emit("change", self.value)
        return True


class TextArea(Input):
    def __init__(self, placeholder: str = "", *, value: str = "", **kwargs: Any):
        super().__init__(placeholder, value=value, **kwargs)
        self._cursor = len(value)

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 320, self.height or 120

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        _field_background(surface, self, app)
        lines = (self.value or self.placeholder).splitlines() or [""]
        color = app.theme.foreground if self.value else (145, 149, 159)
        for index, line in enumerate(lines):
            image = app.font().render(line, True, color)
            _blit_clipped(surface, image, (self.rect.x + 12, self.rect.y + 10 + index * (app.theme.font_size + 5)), self.rect)

    def handle_event(self, event: pygame.event.Event, app: Any) -> bool:
        if event.type == pygame.MOUSEBUTTONUP:
            return super().handle_event(event, app)
        if event.type != pygame.KEYDOWN:
            return False
        if event.key == pygame.K_BACKSPACE:
            self.value = self.value[:-1]
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.value += "\n"
        elif event.unicode and event.unicode.isprintable():
            self.value += event.unicode
        else:
            return False
        self.emit("change", self.value)
        return True


class Checkbox(Component):
    def __init__(self, label: str = "", *, value: bool = False, **kwargs: Any):
        super().__init__(**kwargs)
        self.label = label
        self.value = value

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or app.font().size(self.label)[0] + 30, self.height or 28

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        box = pygame.Rect(self.rect.x, self.rect.centery - 9, 18, 18)
        pygame.draw.rect(surface, app.theme.accent if self.value else app.theme.surface, box, border_radius=4)
        pygame.draw.rect(surface, app.theme.border, box, 1, border_radius=4)
        if self.value:
            pygame.draw.line(surface, (255, 255, 255), (box.x + 4, box.y + 9), (box.x + 8, box.y + 13), 2)
            pygame.draw.line(surface, (255, 255, 255), (box.x + 8, box.y + 13), (box.x + 15, box.y + 5), 2)
        surface.blit(app.font().render(self.label, True, app.theme.foreground), (box.right + 8, self.rect.y + 5))

    def handle_event(self, event: pygame.event.Event, app: Any) -> bool:
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.rect.collidepoint(event.pos):
            self.value = not self.value
            self.emit("change", self.value)
            self.emit("click")
            return True
        return False


class Switch(Checkbox):
    def draw(self, surface: pygame.Surface, app: Any) -> None:
        track = pygame.Rect(self.rect.x, self.rect.centery - 10, 36, 20)
        pygame.draw.rect(surface, app.theme.accent if self.value else app.theme.border, track, border_radius=10)
        knob_x = track.right - 10 if self.value else track.x + 10
        pygame.draw.circle(surface, (255, 255, 255), (knob_x, track.centery), 7)
        surface.blit(app.font().render(self.label, True, app.theme.foreground), (track.right + 8, self.rect.y + 5))

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or app.font().size(self.label)[0] + 48, self.height or 28


class Slider(Component):
    def __init__(self, *, min: float = 0, max: float = 100, value: float | None = None, **kwargs: Any):
        super().__init__(**kwargs)
        if max <= min:
            raise ValueError("max must be greater than min")
        self.minimum, self.maximum = min, max
        self.value = min if value is None else _clamp(value, min, max)
        self._dragging = False

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 240, self.height or 32

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        center_y = self.rect.centery
        x0, x1 = self.rect.x + 8, self.rect.right - 8
        ratio = (self.value - self.minimum) / (self.maximum - self.minimum)
        x = x0 + round((x1 - x0) * ratio)
        pygame.draw.line(surface, app.theme.border, (x0, center_y), (x1, center_y), 4)
        pygame.draw.line(surface, app.theme.accent, (x0, center_y), (x, center_y), 4)
        pygame.draw.circle(surface, app.theme.accent, (x, center_y), 8)

    def handle_event(self, event: pygame.event.Event, app: Any) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._dragging = True
            self._set_from_x(event.pos[0])
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._dragging = False
            return True
        if self._dragging and event.type == pygame.MOUSEMOTION:
            self._set_from_x(event.pos[0])
            return True
        return self._dragging

    def _set_from_x(self, x: int) -> None:
        start, end = self.rect.x + 8, self.rect.right - 8
        ratio = _clamp((x - start) / max(1, end - start), 0, 1)
        value = self.minimum + ratio * (self.maximum - self.minimum)
        if value != self.value:
            self.value = value
            self.emit("change", value)


class Progress(Component):
    def __init__(self, value: float = 0, *, max: float = 100, **kwargs: Any):
        super().__init__(**kwargs)
        if max <= 0:
            raise ValueError("max must be greater than zero")
        self.maximum = max
        self.value = _clamp(value, 0, max)

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 220, self.height or 10

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        _round_rect(surface, app.theme.border, self.rect, max(1, self.rect.height // 2))
        filled = self.rect.copy()
        filled.width = round(self.rect.width * self.value / self.maximum)
        _round_rect(surface, self.style.get("color", app.theme.accent), filled, max(1, self.rect.height // 2))


class Separator(Component):
    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 1, self.height or 1

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        color = self.style.get("color", app.theme.border)
        if self.rect.width <= 2:
            pygame.draw.line(surface, color, self.rect.midtop, self.rect.midbottom)
        else:
            pygame.draw.line(surface, color, self.rect.midleft, self.rect.midright)


class Image(Component):
    def __init__(self, source: str, *, size: tuple[int, int] | None = None, **kwargs: Any):
        super().__init__(**kwargs)
        self.image = pygame.image.load(source)
        if size:
            self.image = pygame.transform.smoothscale(self.image, size)
        self.width = self.width or self.image.get_width()
        self.height = self.height or self.image.get_height()

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 0, self.height or 0

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        image = pygame.transform.smoothscale(self.image, self.rect.size) if self.image.get_size() != self.rect.size else self.image
        surface.blit(image, self.rect)


class Select(Component):
    def __init__(self, options: Sequence[str], *, value: str | None = None, **kwargs: Any):
        super().__init__(**kwargs)
        if not options:
            raise ValueError("select requires at least one option")
        self.options = [str(option) for option in options]
        self.value = value if value in self.options else self.options[0]
        self.open = False

    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 240, self.height or 40

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        _field_background(surface, self, app)
        text = app.font().render(self.value, True, app.theme.foreground)
        surface.blit(text, (self.rect.x + 12, self.rect.y + (self.rect.height - text.get_height()) // 2))
        pygame.draw.polygon(surface, app.theme.foreground, [
            (self.rect.right - 20, self.rect.centery - 2),
            (self.rect.right - 12, self.rect.centery - 2),
            (self.rect.right - 16, self.rect.centery + 3),
        ])
        if self.open:
            for index, option in enumerate(self.options):
                row = pygame.Rect(self.rect.x, self.rect.bottom + index * self.rect.height, self.rect.width, self.rect.height)
                pygame.draw.rect(surface, app.theme.surface, row)
                pygame.draw.rect(surface, app.theme.border, row, 1)
                surface.blit(app.font().render(option, True, app.theme.foreground), (row.x + 12, row.y + 10))

    def contains(self, point: tuple[int, int]) -> bool:
        if self.rect.collidepoint(point):
            return True
        return self.open and any(
            pygame.Rect(self.rect.x, self.rect.bottom + i * self.rect.height, self.rect.width, self.rect.height).collidepoint(point)
            for i in range(len(self.options))
        )

    def handle_event(self, event: pygame.event.Event, app: Any) -> bool:
        if event.type != pygame.MOUSEBUTTONUP or event.button != 1:
            return False
        x, y = event.pos
        self.emit("click")
        if self.open and y >= self.rect.bottom:
            index = (y - self.rect.bottom) // self.rect.height
            if index < len(self.options):
                self.value = self.options[index]
                self.emit("change", self.value)
        self.open = not self.open if self.rect.collidepoint((x, y)) else False
        return True


def _field_background(surface: pygame.Surface, component: Component, app: Any) -> None:
    _round_rect(surface, app.theme.surface, component.rect, app.theme.radius)
    border = app.theme.accent if component.focused else app.theme.border
    pygame.draw.rect(surface, border, component.rect, 1, border_radius=app.theme.radius)


def _round_rect(surface: pygame.Surface, color: Any, rect: pygame.Rect, radius: int) -> None:
    pygame.draw.rect(surface, color, rect, border_radius=max(0, min(radius, rect.height // 2, rect.width // 2)))


def _mix(a: tuple[int, ...], b: tuple[int, ...], amount: float) -> tuple[int, ...]:
    return tuple(round(left * (1 - amount) + right * amount) for left, right in zip(a, b))


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def _blit_clipped(surface: pygame.Surface, image: pygame.Surface, pos: tuple[int, int], clip: pygame.Rect) -> None:
    previous = surface.get_clip()
    surface.set_clip(previous.clip(clip))
    surface.blit(image, pos)
    surface.set_clip(previous)
