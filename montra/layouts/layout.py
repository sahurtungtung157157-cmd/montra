from __future__ import annotations

from typing import Any

import pygame

from ..component import Component


class Container(Component):
    def __init__(
        self, *, gap: int = 10, padding: int | tuple[int, int, int, int] = 0,
        align: str = "stretch", background: Any = None, border: Any = None,
        radius: int | None = None, **kwargs: Any,
    ):
        super().__init__(**kwargs)
        if gap < 0:
            raise ValueError("gap cannot be negative")
        self.gap = gap
        self.padding = _padding(padding)
        self.align = align
        self.background = background
        self.border_color = border
        self.radius = radius

    def measure(self, app: Any) -> tuple[int, int]:
        sizes = [child.measure(app) for child in self.children if child.visible]
        if isinstance(self, LinearLayout):
            if self.direction == "column":
                content_width = max((width for width, _ in sizes), default=0)
                content_height = sum(height for _, height in sizes) + self.gap * max(0, len(sizes) - 1)
            else:
                content_width = sum(width for width, _ in sizes) + self.gap * max(0, len(sizes) - 1)
                content_height = max((height for _, height in sizes), default=0)
        elif isinstance(self, Grid):
            rows = (len(sizes) + self.columns - 1) // self.columns
            content_width = max((width for width, _ in sizes), default=0) * min(self.columns, len(sizes))
            content_width += self.gap * max(0, min(self.columns, len(sizes)) - 1)
            content_height = max((height for _, height in sizes), default=0) * rows + self.gap * max(0, rows - 1)
        elif type(self) is Container:
            content_width = max((width for width, _ in sizes), default=0)
            content_height = sum(height for _, height in sizes) + self.gap * max(0, len(sizes) - 1)
        else:
            content_width = max((width for width, _ in sizes), default=0)
            content_height = max((height for _, height in sizes), default=0)
        top, right, bottom, left = self.padding
        return (
            self.width or content_width + left + right,
            self.height or content_height + top + bottom,
        )

    def __enter__(self) -> Container:
        from .. import _push_parent

        _push_parent(self)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        from .. import _pop_parent

        _pop_parent(self)

    def draw(self, surface: pygame.Surface, app: Any) -> None:
        if self.background is not None:
            fill = {"theme_surface": app.theme.surface}.get(self.background, self.background)
            pygame.draw.rect(surface, fill, self.rect, border_radius=self.radius or app.theme.radius)
        if self.border_color is not None:
            border = {"theme_border": app.theme.border}.get(self.border_color, self.border_color)
            pygame.draw.rect(
                surface, border, self.rect, width=1,
                border_radius=self.radius or app.theme.radius,
            )

    def arrange(self, rect: pygame.Rect, app: Any) -> None:
        self.rect = rect
        top, right, bottom, left = self.padding
        inner = pygame.Rect(
            rect.x + left, rect.y + top,
            max(0, rect.width - left - right), max(0, rect.height - top - bottom),
        )
        self._arrange_children(inner, app)

    def _arrange_children(self, rect: pygame.Rect, app: Any) -> None:
        visible = [child for child in self.children if child.visible]
        if not visible:
            return
        heights = [child.measure(app)[1] + child.margin[0] + child.margin[2] for child in visible]
        flex = [index for index, child in enumerate(visible) if isinstance(child, Spacer) or child.style.get("expand", False)]
        free = max(0, rect.height - sum(heights) - self.gap * max(0, len(visible) - 1))
        y = rect.y
        for index, child in enumerate(visible):
            top, right, bottom, left = child.margin
            width, height = child.measure(app)
            if index in flex:
                allocated = free // max(1, len(flex))
                free -= allocated
                flex.remove(index)
                height = max(0, allocated - top - bottom)
            child_width = rect.width - left - right if self.align == "stretch" and child.width is None else width
            if child_width == 0:
                child_width = rect.width - left - right
            x = rect.x + left + _cross_offset(self.align, rect.width - left - right, child_width)
            child.arrange(
                pygame.Rect(x, y + top, max(0, child_width), max(0, height)),
                app,
            )
            y += height + top + bottom + self.gap


class LinearLayout(Container):
    def __init__(self, direction: str, **kwargs: Any):
        if direction not in {"row", "column"}:
            raise ValueError("direction must be row or column")
        super().__init__(**kwargs)
        self.direction = direction

    def _arrange_children(self, rect: pygame.Rect, app: Any) -> None:
        visible = [child for child in self.children if child.visible]
        if not visible:
            return
        horizontal = self.direction == "row"
        available = rect.width if horizontal else rect.height
        fixed = 0
        flex_count = 0
        measured: list[tuple[Component, int, int, tuple[int, int, int, int]]] = []
        for child in visible:
            width, height = child.measure(app)
            margins = child.margin
            axis_size = width + margins[1] + margins[3] if horizontal else height + margins[0] + margins[2]
            if isinstance(child, Spacer) or child.style.get("expand", False):
                flex_count += 1
                axis_size = 0
            fixed += axis_size
            measured.append((child, width, height, margins))
        free = max(0, available - fixed - self.gap * max(0, len(visible) - 1))
        cursor = rect.x if horizontal else rect.y
        for child, width, height, margins in measured:
            top, right, bottom, left = margins
            flexible = isinstance(child, Spacer) or child.style.get("expand", False)
            if flexible:
                axis = free // max(1, flex_count)
                free -= axis
                flex_count -= 1
            else:
                axis = (width if horizontal else height) + (left + right if horizontal else top + bottom)
            if horizontal:
                x = cursor + left
                child_height = rect.height - top - bottom if ((self.align == "stretch" and child.height is None) or height == 0) else height
                child_width = max(0, axis - left - right) if flexible else (width or max(0, axis - left - right))
                y = rect.y + top + _cross_offset(self.align, rect.height - top - bottom, child_height)
            else:
                y = cursor + top
                child_width = rect.width - left - right if ((self.align == "stretch" and child.width is None) or width == 0) else width
                child_height = max(0, axis - top - bottom) if flexible else (height or max(0, axis - top - bottom))
                x = rect.x + left + _cross_offset(self.align, rect.width - left - right, child_width)
            child.arrange(pygame.Rect(x, y, max(0, child_width), max(0, child_height)), app)
            cursor += axis + self.gap


class Grid(Container):
    def __init__(self, columns: int = 2, **kwargs: Any):
        if columns < 1:
            raise ValueError("columns must be at least 1")
        super().__init__(**kwargs)
        self.columns = columns

    def _arrange_children(self, rect: pygame.Rect, app: Any) -> None:
        rows = (len(self.children) + self.columns - 1) // self.columns
        if rows == 0:
            return
        cell_width = max(0, (rect.width - self.gap * (self.columns - 1)) // self.columns)
        cell_height = max(0, (rect.height - self.gap * (rows - 1)) // rows)
        for index, child in enumerate(self.children):
            row, col = divmod(index, self.columns)
            top, right, bottom, left = child.margin
            child.arrange(pygame.Rect(
                rect.x + col * (cell_width + self.gap) + left,
                rect.y + row * (cell_height + self.gap) + top,
                max(0, cell_width - left - right),
                max(0, cell_height - top - bottom),
            ), app)


class Center(Container):
    def _arrange_children(self, rect: pygame.Rect, app: Any) -> None:
        for child in self.children:
            width, height = child.measure(app)
            width = min(rect.width, width or rect.width)
            height = min(rect.height, height or rect.height)
            child.arrange(pygame.Rect(rect.centerx - width // 2, rect.centery - height // 2, width, height), app)


class Spacer(Component):
    def measure(self, app: Any) -> tuple[int, int]:
        return self.width or 0, self.height or 0


def _padding(value: int | tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    if isinstance(value, int):
        if value < 0:
            raise ValueError("padding cannot be negative")
        return value, value, value, value
    if len(value) != 4 or any(item < 0 for item in value):
        raise ValueError("padding must be a non-negative int or (top, right, bottom, left)")
    return tuple(value)


def _cross_offset(align: str, available: int, actual: int) -> int:
    if align == "center":
        return max(0, (available - actual) // 2)
    if align == "end":
        return max(0, available - actual)
    if align not in {"start", "stretch"}:
        raise ValueError("align must be stretch, start, center, or end")
    return 0
